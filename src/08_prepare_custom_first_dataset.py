import json
import random
from pathlib import Path

from datasets import load_from_disk

from config import BASE_DIR, RAW_DATA_DIR, FINAL_DATA_DIR


RANDOM_SEED = 42
random.seed(RANDOM_SEED)


CUSTOM_FILE = BASE_DIR / "data" / "custom" / "network_documentation_v2.jsonl"


def clean_text(text):
    if text is None:
        return ""
    return str(text).strip()


def save_jsonl(records, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_custom_records():
    records = []

    with open(CUSTOM_FILE, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            row = json.loads(line)

            instruction = clean_text(row.get("instruction"))
            input_text = clean_text(row.get("input"))
            output_text = clean_text(row.get("output"))

            if not instruction or not output_text:
                continue

            records.append(
                {
                    "source": "custom_v2",
                    "task_type": "network_documentation",
                    "instruction": instruction,
                    "input": input_text,
                    "output": output_text,
                }
            )

    return records


def load_neteval_records(limit=120):
    dataset_path = RAW_DATA_DIR / "neteval_exam"
    records = []

    if not dataset_path.exists():
        print("neteval_exam not found. Skipping.")
        return records

    dataset = load_from_disk(str(dataset_path))

    for split_name in dataset.keys():
        split = dataset[split_name]

        for row in split:
            question = clean_text(row.get("Question"))
            option_a = clean_text(row.get("A"))
            option_b = clean_text(row.get("B"))
            option_c = clean_text(row.get("C"))
            option_d = clean_text(row.get("D"))
            answer = clean_text(row.get("Answer"))
            explanation = clean_text(row.get("Explanation"))

            if not question or not answer or not explanation:
                continue

            choices = (
                f"A. {option_a}\n"
                f"B. {option_b}\n"
                f"C. {option_c}\n"
                f"D. {option_d}"
            )

            records.append(
                {
                    "source": "neteval_exam",
                    "task_type": "network_qa",
                    "instruction": "Answer the following network administration question and explain the answer.",
                    "input": f"Question:\n{question}\n\nChoices:\n{choices}",
                    "output": f"The correct answer is: {answer}.\n\nExplanation:\n{explanation}",
                }
            )

    random.shuffle(records)
    return records[:limit]


def load_cisco_ccna_records(limit=80):
    dataset_path = RAW_DATA_DIR / "cisco_ccna"
    records = []

    if not dataset_path.exists():
        print("cisco_ccna not found. Skipping.")
        return records

    dataset = load_from_disk(str(dataset_path))

    for split_name in dataset.keys():
        split = dataset[split_name]

        for row in split:
            question = clean_text(row.get("Question"))
            choices = clean_text(row.get("Choices"))
            answer = clean_text(row.get("Answer"))
            domain = clean_text(row.get("Domain"))

            if not question or not choices or not answer:
                continue

            records.append(
                {
                    "source": "cisco_ccna",
                    "task_type": "network_qa",
                    "instruction": "Answer the following Cisco networking multiple-choice question.",
                    "input": f"Domain: {domain}\n\nQuestion:\n{question}\n\nChoices:\n{choices}",
                    "output": f"The correct answer is: {answer}.\n\nThis question is related to {domain}.",
                }
            )

    random.shuffle(records)
    return records[:limit]


def split_records(records):
    random.shuffle(records)

    total = len(records)
    train_end = int(total * 0.8)
    validation_end = int(total * 0.9)

    train_records = records[:train_end]
    validation_records = records[train_end:validation_end]
    test_records = records[validation_end:]

    return train_records, validation_records, test_records


def main():
    all_records = []

    custom_records = load_custom_records()
    neteval_records = load_neteval_records(limit=120)
    ccna_records = load_cisco_ccna_records(limit=80)

    # Make custom documentation style the majority of the training dataset.
    # 50 custom examples x 8 = 400 custom-style examples.
    for _ in range(8):
        all_records.extend(custom_records)

    all_records.extend(neteval_records)
    all_records.extend(ccna_records)

    train_records, validation_records, test_records = split_records(all_records)

    FINAL_DATA_DIR.mkdir(parents=True, exist_ok=True)

    save_jsonl(all_records, FINAL_DATA_DIR / "network_instruction_dataset.jsonl")
    save_jsonl(train_records, FINAL_DATA_DIR / "train.jsonl")
    save_jsonl(validation_records, FINAL_DATA_DIR / "validation.jsonl")
    save_jsonl(test_records, FINAL_DATA_DIR / "test.jsonl")

    print("Custom-first dataset preparation completed.")
    print(f"Custom records: {len(custom_records)}")
    print(f"Network exam records: {len(neteval_records)}")
    print(f"CCNA records: {len(ccna_records)}")
    print(f"Total records: {len(all_records)}")
    print(f"Train records: {len(train_records)}")
    print(f"Validation records: {len(validation_records)}")
    print(f"Test records: {len(test_records)}")
    print(f"Saved to: {FINAL_DATA_DIR}")


if __name__ == "__main__":
    main()