import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
from config import MODEL_NAME, FINAL_MODEL_DIR, OUTPUTS_DIR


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
        f"Instruction:\n{user_prompt}\n\n"
        "Input:\n\n"
        "Response:\n"
    )


def main():
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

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

    output_file = OUTPUTS_DIR / "finetuned_answers.md"

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("# Fine-Tuned Model Answers\n\n")
        file.write(f"Base model: `{MODEL_NAME}`\n\n")
        file.write(f"LoRA adapter: `{FINAL_MODEL_DIR}`\n\n")

        for index, prompt in enumerate(TEST_PROMPTS, start=1):
            full_prompt = build_prompt(prompt)

            inputs = tokenizer(
                full_prompt,
                return_tensors="pt",
            ).to(model.device)

            with torch.no_grad():
                output_ids = model.generate(
                    **inputs,
                    max_new_tokens=350,
                    temperature=0.4,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id,
                )

            generated_text = tokenizer.decode(
                output_ids[0],
                skip_special_tokens=True,
            )

            answer = generated_text.replace(full_prompt, "").strip()

            print("=" * 80)
            print(f"Prompt {index}: {prompt}")
            print(answer)

            file.write(f"## Prompt {index}\n\n")
            file.write(f"**User request:** {prompt}\n\n")
            file.write("**Fine-tuned model answer:**\n\n")
            file.write(answer + "\n\n")

    print(f"\nFine-tuned answers saved to: {output_file}")


if __name__ == "__main__":
    main()