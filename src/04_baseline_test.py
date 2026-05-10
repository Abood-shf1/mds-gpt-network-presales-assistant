import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from config import MODEL_NAME, OUTPUTS_DIR


TEST_PROMPTS = [
    "Explain the purpose of VLANs in enterprise networks.",
    "Generate a professional Low-Level Design section for VLAN segmentation. The customer has Sales, Finance, and IT departments.",
    "Suggest troubleshooting steps for a user who has an IP address but cannot reach the default gateway.",
    "Explain OSPF in simple technical language for a network engineer.",
    "Rewrite this network note professionally: We will use OSPF between HQ and branches so routers learn routes automatically.",
]


def build_prompt(user_prompt: str) -> str:
    return (
        "You are a professional networking documentation assistant.\n"
        "Answer clearly, technically, and in a documentation-friendly style.\n\n"
        f"User request:\n{user_prompt}\n\n"
        "Assistant response:"
    )


def main():
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Loading tokenizer: {MODEL_NAME}")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)

    print(f"Loading model: {MODEL_NAME}")
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        torch_dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
    )

    output_file = OUTPUTS_DIR / "baseline_answers.md"

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("# Baseline Model Answers\n\n")
        file.write(f"Model: `{MODEL_NAME}`\n\n")

        for index, prompt in enumerate(TEST_PROMPTS, start=1):
            full_prompt = build_prompt(prompt)

            inputs = tokenizer(full_prompt, return_tensors="pt").to(model.device)

            with torch.no_grad():
                output_ids = model.generate(
                    **inputs,
                    max_new_tokens=350,
                    temperature=0.7,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id,
                )

            generated_text = tokenizer.decode(output_ids[0], skip_special_tokens=True)
            answer = generated_text.replace(full_prompt, "").strip()

            print("=" * 80)
            print(f"Prompt {index}: {prompt}")
            print(answer)

            file.write(f"## Prompt {index}\n\n")
            file.write(f"**User request:** {prompt}\n\n")
            file.write("**Model answer:**\n\n")
            file.write(answer + "\n\n")


    print(f"\nBaseline answers saved to: {output_file}")


if __name__ == "__main__":
    main()