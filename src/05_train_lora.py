import torch
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
from peft import LoraConfig
from trl import SFTTrainer
from config import MODEL_NAME, FINAL_DATA_DIR, CHECKPOINTS_DIR, FINAL_MODEL_DIR


def format_example(example):
    prompt = (
        "You are a professional networking documentation assistant.\n"
        "Answer clearly, technically, and in a documentation-friendly style.\n\n"
        f"Instruction:\n{example['instruction']}\n\n"
        f"Input:\n{example['input']}\n\n"
        "Response:\n"
        f"{example['output']}"
    )
    return prompt


def main():
    train_file = FINAL_DATA_DIR / "train.jsonl"
    validation_file = FINAL_DATA_DIR / "validation.jsonl"

    print("Loading dataset...")
    dataset = load_dataset(
        "json",
        data_files={
            "train": str(train_file),
            "validation": str(validation_file),
        },
    )

    print(dataset)

    print(f"Loading tokenizer: {MODEL_NAME}")
    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME,
        trust_remote_code=True,
    )

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    print(f"Loading model: {MODEL_NAME}")
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        dtype=torch.bfloat16,
        device_map="auto",
        trust_remote_code=True,
    )

    model.config.use_cache = False

    lora_config = LoraConfig(
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=[
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj",
            "gate_proj",
            "up_proj",
            "down_proj",
        ],
    )

    training_args = TrainingArguments(
        output_dir=str(CHECKPOINTS_DIR),
        num_train_epochs=2,
        per_device_train_batch_size=1,
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=8,
        learning_rate=2e-4,
        warmup_ratio=0.03,
        logging_steps=10,
        eval_strategy="steps",
        eval_steps=50,
        save_steps=50,
        save_total_limit=2,
        bf16=True,
        report_to="none",
        optim="adamw_torch",
    )

    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=dataset["train"],
        eval_dataset=dataset["validation"],
        peft_config=lora_config,
        formatting_func=format_example,
    )

    print("Starting LoRA fine-tuning...")
    trainer.train()

    print(f"Saving final LoRA adapter to: {FINAL_MODEL_DIR}")
    trainer.model.save_pretrained(str(FINAL_MODEL_DIR))
    tokenizer.save_pretrained(str(FINAL_MODEL_DIR))

    print("Training completed successfully.")


if __name__ == "__main__":
    main()