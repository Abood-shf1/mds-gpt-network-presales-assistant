import torch
import pandas as pd
from pathlib import Path
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

from config import MODEL_NAME, FINAL_MODEL_DIR
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent
PRODUCT_FILE = BASE_DIR / "data" / "product_knowledge" / "cisco_products_production.csv"


SEARCH_COLUMNS = [
    "vendor",
    "product_category",
    "product_family",
    "series",
    "model",
    "role",
    "deployment_layer",
    "port_count",
    "port_type",
    "poe_support",
    "uplink_options",
    "stacking_support",
    "routing_support",
    "sdwan_support",
    "wireless_support",
    "management",
    "license_tier",
    "software",
    "recommended_use_case",
    "presales_notes",
]


def load_products():
    if not PRODUCT_FILE.exists():
        raise FileNotFoundError(f"Product file not found: {PRODUCT_FILE}")

    data = pd.read_csv(PRODUCT_FILE)
    return data.fillna("")


def score_row(row, query_words, original_query):
    combined_text = " ".join(str(row.get(col, "")) for col in SEARCH_COLUMNS).lower()
    original_query = original_query.lower()

    score = 0

    # Basic keyword matching
    for word in query_words:
        if word in combined_text:
            score += 1

    poe_support = str(row.get("poe_support", "")).lower()

    # Strong match: 48 ports
    if "48" in original_query and str(row.get("port_count", "")).strip() == "48":
        score += 5

    # Strong match: 24 ports
    if "24" in original_query and str(row.get("port_count", "")).strip() == "24":
        score += 5

    # Positive PoE requirement
    poe_required_words = [
        "poe",
        "phone",
        "phones",
        "access point",
        "access points",
        "ap",
        "aps",
        "wireless",
    ]

    poe_negative_words = [
        "without poe",
        "non-poe",
        "no poe",
        "without power over ethernet",
    ]

    non_poe_required = any(phrase in original_query for phrase in poe_negative_words)

    if non_poe_required:
        if "no poe" in poe_support:
            score += 10
        elif "poe" in poe_support and "no poe" not in poe_support:
            score -= 15
    else:
        poe_required = any(word in original_query for word in poe_required_words)

        if poe_required:
            if "poe" in poe_support and "no poe" not in poe_support:
                score += 10
            elif "no poe" in poe_support:
                score -= 20

    # Strong match: access layer
    if "access" in original_query:
        deployment_layer = str(row.get("deployment_layer", "")).lower()
        role = str(row.get("role", "")).lower()

        if "access" in deployment_layer or "access" in role:
            score += 5

    # Router / SD-WAN requirement
    router_required = any(
        phrase in original_query
        for phrase in ["router", "wan edge", "sd-wan", "sdwan", "branch router", "cpe"]
    )

    if router_required:
        category = str(row.get("product_category", "")).lower()
        role = str(row.get("role", "")).lower()
        deployment_layer = str(row.get("deployment_layer", "")).lower()
        sdwan_support = str(row.get("sdwan_support", "")).lower()
        presales_notes = str(row.get("presales_notes", "")).lower()

        if "router" in category or "router" in role or "wan edge" in deployment_layer:
            score += 15
        else:
            score -= 20

        if "supported" in sdwan_support or "sd-wan" in presales_notes or "sdwan" in presales_notes:
            score += 10

    # Router penalty if user is asking for switch/access ports
    if "port" in original_query or "switch" in original_query or "access" in original_query:
        category = str(row.get("product_category", "")).lower()
        if "router" in category:
            score -= 10

    return score


def search_products(query, top_k=3):
    data = load_products()

    if data.empty:
        return []

    query_words = query.lower().split()

    scored = []

    for _, row in data.iterrows():
        score = score_row(row, query_words, query)

        if score > 0:
            scored.append((score, row))

    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[:top_k]


def build_product_context(search_results):
    if not search_results:
        return "No matching Cisco product records were found in the local product knowledge base."

    context_blocks = []

    for index, (score, row) in enumerate(search_results, start=1):
        block = f"""
Product Option {index}
Model: {row['model']}
Vendor: {row['vendor']}
Category: {row['product_category']}
Family: {row['product_family']}
Series: {row['series']}
Role: {row['role']}
Deployment Layer: {row['deployment_layer']}
Port Count: {row['port_count']}
Port Type: {row['port_type']}
PoE Support: {row['poe_support']}
PoE Budget: {row['poe_budget_watts']}
Uplink Options: {row['uplink_options']}
Stacking Support: {row['stacking_support']}
Stacking Bandwidth: {row['stacking_bandwidth']}
Routing Support: {row['routing_support']}
SD-WAN Support: {row['sdwan_support']}
Wireless Support: {row['wireless_support']}
Management: {row['management']}
License Tier: {row['license_tier']}
Software: {row['software']}
Recommended Use Case: {row['recommended_use_case']}
Pre-Sales Notes: {row['presales_notes']}
Validation Required: {row['validation_required']}
EoS/EoL Status: {row['eos_eol_status']}
EoS/EoL Source: {row['eos_eol_source']}
Datasheet Source: {row['datasheet_source']}
Last Verified Date: {row['last_verified_date']}
Verified By: {row['verified_by']}
"""
        context_blocks.append(block.strip())

    return "\n\n".join(context_blocks)


def build_prompt(customer_requirement, product_context):
    instruction = (
        "Generate a professional Pre-Sales recommendation report based on the provided "
        "customer requirement and Cisco product context. Use only the provided product "
        "context. Do not invent specifications. Treat PoE, port count, deployment layer, "
        "and product category as mandatory requirements. Do not recommend a product that "
        "does not meet a mandatory requirement. If a retrieved product does not match, "
        "mention it under 'Products Not Suitable and Why'. Never say a product is validated, "
        "confirmed, approved, or final if the Verified By field says Pending technical validation "
        "or if EoS/EoL status says Must be checked before proposal. Use the phrase 'suitable candidate' "
        "instead of 'confirmed solution'. Always include validation points for PoE budget, power supply, "
        "uplink module, license tier, exact SKU, and EoS/EoL status."
    )

    input_text = f"""
Customer Requirement:
{customer_requirement}

Cisco Product Context:
{product_context}

Required Output Format:

## 1. Recommended Product Option
State the best suitable candidate from the retrieved product context.

## 2. Why It Matches the Requirement
Explain clearly why the selected product matches the customer requirement.

## 3. Alternative Product Option
Mention another suitable candidate if available. If no alternative is suitable, say so.

## 4. Products Not Suitable and Why
Mention any retrieved product that does not meet mandatory requirements, such as missing PoE or wrong port count.

## 5. Important Validation Points Before BoQ
List the items that must be validated before submitting the final BoQ:
- exact SKU
- PoE budget
- power supply
- uplink module
- license tier
- stacking requirement
- EoS/EoL status
- availability in Cisco CCW or approved internal source

## 6. Assumptions and Risks
Mention assumptions and risks based only on the provided context.

## 7. Professional Pre-Sales Summary
Write a short professional summary suitable for a Pre-Sales proposal.

Important Rules:
- If the customer asks for PoE, do not recommend a product with "No PoE".
- If the customer asks for 48 ports, prefer products with port_count = 48.
- If Verified By is "Pending technical validation", do not say the product is validated.
- If EoS/EoL Status is "Must be checked before proposal", do not say the product is approved or final.
- Use "suitable candidate" instead of "confirmed solution".
- Keep the tone professional and safe for Pre-Sales use.
""".strip()

    prompt = (
        "You are a professional networking Pre-Sales and documentation assistant.\n"
        "Answer clearly, technically, and in a documentation-friendly style.\n\n"
        f"Instruction:\n{instruction}\n\n"
        f"Input:\n{input_text}\n\n"
        "Response:\n"
    )

    return prompt

def load_finetuned_model():
    print(f"Loading tokenizer from: {FINAL_MODEL_DIR}")
    tokenizer = AutoTokenizer.from_pretrained(
        str(FINAL_MODEL_DIR),
        trust_remote_code=True,
    )

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    print(f"Loading base model: {MODEL_NAME}")
    base_model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
    )

    print(f"Loading LoRA adapter from: {FINAL_MODEL_DIR}")
    model = PeftModel.from_pretrained(
        base_model,
        str(FINAL_MODEL_DIR),
    )

    model.eval()

    return tokenizer, model


def generate_recommendation(tokenizer, model, prompt):
    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=4096,
    ).to(model.device)

    with torch.no_grad():
        output_ids = model.generate(
        **inputs,
        max_new_tokens=1200,
        temperature=0.1,
        top_p=0.85,
        do_sample=True,
        repetition_penalty=1.1,
        pad_token_id=tokenizer.eos_token_id,
)

    generated_text = tokenizer.decode(
        output_ids[0],
        skip_special_tokens=True,
    )

    answer = generated_text.replace(prompt, "").strip()
    return answer

def requirement_flags(customer_requirement):
    query = customer_requirement.lower()

    poe_negative_words = [
        "without poe",
        "non-poe",
        "no poe",
        "without power over ethernet",
    ]

    poe_positive_words = [
        "poe",
        "ip phone",
        "ip phones",
        "access point",
        "access points",
        "ap",
        "aps",
        "wireless",
    ]

    poe_not_required = any(word in query for word in poe_negative_words)

    if poe_not_required:
        poe_required = False
    else:
        poe_required = any(word in query for word in poe_positive_words)

    required_port_count = None
    if "48" in query:
        required_port_count = "48"
    elif "24" in query:
        required_port_count = "24"

    router_required_words = [
        "router",
        "wan edge",
        "sd-wan",
        "sdwan",
        "branch router",
        "cpe",
    ]

    switch_required_words = [
        "switch",
        "access switch",
        "access ports",
        "access port",
    ]

    router_required = any(word in query for word in router_required_words)
    switch_required = any(word in query for word in switch_required_words)

    access_required = switch_required or "access" in query

    higher_scale_required = any(
        word in query
        for word in [
            "higher-scale",
            "higher scale",
            "advanced layer 3",
            "advanced",
            "distribution",
        ]
    )

    return {
        "poe_required": poe_required,
        "poe_not_required": poe_not_required,
        "required_port_count": required_port_count,
        "access_required": access_required,
        "router_required": router_required,
        "switch_required": switch_required,
        "higher_scale_required": higher_scale_required,
    }


def is_product_suitable(row, flags):
    reasons = []
    not_suitable_reasons = []

    port_count = str(row.get("port_count", "")).strip()
    poe_support = str(row.get("poe_support", "")).lower()
    category = str(row.get("product_category", "")).lower()
    deployment_layer = str(row.get("deployment_layer", "")).lower()
    role = str(row.get("role", "")).lower()
    routing_support = str(row.get("routing_support", "")).lower()
    sdwan_support = str(row.get("sdwan_support", "")).lower()
    presales_notes = str(row.get("presales_notes", "")).lower()

    if flags["router_required"]:
        if "router" in category or "router" in role or "wan edge" in deployment_layer:
            reasons.append("matches the router or WAN edge requirement")
        else:
            not_suitable_reasons.append("does not match the required router or WAN edge product category")

        if "sd-wan" in presales_notes or "sdwan" in presales_notes or "supported" in sdwan_support:
            reasons.append("supports or is positioned for SD-WAN based on the product context")
        else:
            not_suitable_reasons.append("does not clearly support the SD-WAN requirement in the product context")

    if flags["switch_required"] or flags["access_required"]:
        if "switch" in category and ("access" in deployment_layer or "access" in role):
            reasons.append("fits the access layer switch requirement")
        else:
            not_suitable_reasons.append("does not clearly match the access layer switch requirement")

    if flags["required_port_count"]:
        if port_count == flags["required_port_count"]:
            reasons.append(f"matches the required {flags['required_port_count']} access ports")
        elif flags["router_required"] and port_count.lower() == "multiple":
            reasons.append("has multiple interfaces depending on the selected router SKU")
        else:
            not_suitable_reasons.append(
                f"does not match the required {flags['required_port_count']} ports; available port count is {port_count}"
            )

    if flags["poe_required"]:
        if "poe" in poe_support and "no poe" not in poe_support:
            reasons.append("supports PoE for IP phones or wireless access points")
        else:
            not_suitable_reasons.append("does not support PoE, which is required for the customer requirement")

    if flags["poe_not_required"]:
        if "no poe" in poe_support or "not applicable" in poe_support:
            reasons.append("matches the non-PoE requirement")
        else:
            not_suitable_reasons.append("includes PoE support, while the customer requested a non-PoE option")

    if flags["higher_scale_required"]:
        if "advanced" in routing_support or "9300" in str(row.get("series", "")).lower():
            reasons.append("matches the higher-scale or advanced Layer 3 requirement")
        else:
            not_suitable_reasons.append("does not clearly match the higher-scale or advanced Layer 3 requirement")

    suitable = len(not_suitable_reasons) == 0

    return suitable, reasons, not_suitable_reasons


def build_deterministic_report(customer_requirement, search_results, model_summary):
    flags = requirement_flags(customer_requirement)

    suitable_products = []
    unsuitable_products = []

    for score, row in search_results:
        suitable, reasons, not_suitable_reasons = is_product_suitable(row, flags)

        if suitable:
            suitable_products.append((row, reasons))
        else:
            unsuitable_products.append((row, not_suitable_reasons))

    if suitable_products:
        recommended_row, recommended_reasons = suitable_products[0]
    else:
        recommended_row = None
        recommended_reasons = []

    alternative_row = None
    alternative_reasons = []

    if len(suitable_products) > 1:
        alternative_row, alternative_reasons = suitable_products[1]

    report = []

    report.append("# Pre-Sales Recommendation Report\n")
    report.append("## Customer Requirement\n")
    report.append(f"{customer_requirement}\n")

    report.append("## 1. Recommended Product Option\n")

    if recommended_row is not None:
        report.append(
            f"**{recommended_row['model']}** is a suitable candidate based on the current local product knowledge base.\n"
        )
        report.append(f"- Series: {recommended_row['series']}")
        report.append(f"- Role: {recommended_row['role']}")
        report.append(f"- Deployment Layer: {recommended_row['deployment_layer']}")
        report.append(f"- Port Count: {recommended_row['port_count']}")
        report.append(f"- Port Type: {recommended_row['port_type']}")
        report.append(f"- PoE Support: {recommended_row['poe_support']}")
        report.append(f"- Uplink Options: {recommended_row['uplink_options']}\n")
    else:
        report.append(
            "No retrieved product fully matches the mandatory customer requirements. "
            "The Pre-Sales team should review the product knowledge base or add more verified product records.\n"
        )

    report.append("## 2. Why It Matches the Requirement\n")

    if recommended_row is not None:
        for reason in recommended_reasons:
            report.append(f"- The product {reason}.")
        report.append(f"- Pre-Sales note: {recommended_row['presales_notes']}\n")
    else:
        report.append("- No suitable product was identified from the retrieved context.\n")

    report.append("## 3. Alternative Product Option\n")

    if alternative_row is not None:
        report.append(
            f"**{alternative_row['model']}** may be considered as an alternative suitable candidate.\n"
        )
        for reason in alternative_reasons:
            report.append(f"- The product {reason}.")
        report.append(f"- Pre-Sales note: {alternative_row['presales_notes']}\n")
    else:
        report.append("No alternative suitable product was identified from the retrieved context.\n")

    report.append("## 4. Products Not Suitable and Why\n")

    if unsuitable_products:
        for row, reasons in unsuitable_products:
            report.append(f"**{row['model']}** is not suitable as the primary option for this requirement:")
            for reason in reasons:
                report.append(f"- {reason}.")
            report.append("")
    else:
        report.append("No unsuitable retrieved products were identified based on the mandatory requirements.\n")

    report.append("## 5. Important Validation Points Before BoQ\n")
    report.append("Before submitting the final BoQ, the Pre-Sales or Technical team must validate:")
    report.append("- Exact Cisco SKU and configuration")
    report.append("- PoE budget based on the number and type of connected endpoints")
    report.append("- Power supply requirement and redundancy")
    report.append("- Required uplink module and uplink speed")
    report.append("- License tier, such as Network Essentials or Network Advantage")
    report.append("- Stacking requirement and stacking accessories")
    report.append("- Cisco CCW availability or approved internal source")
    report.append("- EoS/EoL status from Cisco official sources")
    report.append("- Final approval from the Pre-Sales or Technical team\n")

    report.append("## 6. Assumptions and Risks\n")
    report.append("- The recommendation assumes that 1G Ethernet access ports are acceptable for the endpoints.")
    report.append("- The recommendation assumes that PoE+ is sufficient for the connected IP phones and wireless access points.")
    report.append("- The recommendation is based only on the current local product knowledge base.")
    report.append("- Product lifecycle, availability, licensing, and power details must be validated before proposal submission.")
    report.append("- The product record currently shows technical validation as pending, so it must not be treated as a final approved BoQ item.\n")

    report.append("## 7. Professional Pre-Sales Summary\n")

    if model_summary:
        report.append(model_summary.strip())
    else:
        report.append(
            "Based on the retrieved product context, the recommended option should be treated as a suitable candidate only. "
            "The final selection must be validated against Cisco official sources and internal Pre-Sales approval before submission."
        )

    report.append("\n## Production Safety Note\n")
    report.append(
        "This recommendation is based on the current local product knowledge base only. "
        "The selected product must not be treated as final until the Pre-Sales or Technical team validates "
        "the exact SKU, PoE budget, power supply, uplink module, license tier, Cisco CCW availability, "
        "and EoS/EoL status using approved Cisco or internal sources."
    )

    return "\n".join(report)

def main():
    print("Loading fine-tuned networking assistant...")
    tokenizer, model = load_finetuned_model()

    print("\nPre-Sales Assistant Ready")
    print("Example:")
    print("Customer needs 48 access ports with PoE for IP phones and wireless access points.")
    print("Type 'exit' to quit.\n")

    while True:
        customer_requirement = input("Customer requirement: ").strip()

        if customer_requirement.lower() in ["exit", "quit"]:
            break

        search_results = search_products(customer_requirement, top_k=3)
        product_context = build_product_context(search_results)

        print("\nRetrieved product context:\n")
        print(product_context)
        print("\n" + "-" * 100 + "\n")

        prompt = build_prompt(customer_requirement, product_context)

        print("\nGenerating Pre-Sales recommendation...\n")

        model_summary = generate_recommendation(tokenizer, model, prompt)

        unsafe_phrases = [
            "validated last verified date",
            "confirmed as compatible",
            "validated against",
            "approved solution",
            "final solution",
            "confirmed solution",
            "validated solution",
        ]

        for phrase in unsafe_phrases:
            model_summary = model_summary.replace(phrase, "requires validation against")

        final_answer = build_deterministic_report(
            customer_requirement=customer_requirement,
            search_results=search_results,
            model_summary=model_summary,
        )

        print("=" * 100)
        print(final_answer)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = BASE_DIR / "outputs" / "presales_tests"
        output_dir.mkdir(parents=True, exist_ok=True)

        output_file = output_dir / f"presales_recommendation_{timestamp}.md"

        with open(output_file, "w", encoding="utf-8") as file:
            file.write("# Pre-Sales Recommendation\n\n")
            file.write("## Customer Requirement\n\n")
            file.write(customer_requirement + "\n\n")
            file.write("## Retrieved Product Context\n\n")
            file.write("```text\n")
            file.write(product_context)
            file.write("\n```\n\n")
            file.write("## Assistant Recommendation\n\n")
            file.write(final_answer + "\n")

        print(f"\nSaved recommendation to: {output_file}")
        print("=" * 100)
        print()
if __name__ == "__main__":
    main()