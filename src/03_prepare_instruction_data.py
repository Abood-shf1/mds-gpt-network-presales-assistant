import json
import random
from datasets import load_from_disk
from config import RAW_DATA_DIR, FINAL_DATA_DIR, BASE_DIR


RANDOM_SEED = 42
random.seed(RANDOM_SEED)


def save_jsonl(records, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def clean_text(text):
    if text is None:
        return ""
    return str(text).strip()


def convert_cisco_ccna():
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
            chapter = clean_text(row.get("ChapterTitle"))

            if not question or not choices or not answer:
                continue

            instruction = "Answer the following Cisco networking multiple-choice question."
            input_text = (
                f"Domain: {domain}\n"
                f"Chapter: {chapter}\n\n"
                f"Question:\n{question}\n\n"
                f"Choices:\n{choices}"
            )
            output_text = (
                f"The correct answer is: {answer}.\n\n"
                f"This question is related to {domain}."
            )

            records.append(
                {
                    "source": "cisco_ccna",
                    "task_type": "multiple_choice",
                    "instruction": instruction,
                    "input": input_text,
                    "output": output_text,
                }
            )

    return records


def convert_neteval_exam():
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

            if not question or not answer:
                continue

            choices = (
                f"A. {option_a}\n"
                f"B. {option_b}\n"
                f"C. {option_c}\n"
                f"D. {option_d}"
            )

            instruction = "Answer the following network administration question and explain the answer."
            input_text = f"Question:\n{question}\n\nChoices:\n{choices}"
            output_text = f"The correct answer is: {answer}.\n\nExplanation:\n{explanation}"

            records.append(
                {
                    "source": "neteval_exam",
                    "task_type": "troubleshooting_qa",
                    "instruction": instruction,
                    "input": input_text,
                    "output": output_text,
                }
            )

    return records


def convert_cisco_exams():
    dataset_path = RAW_DATA_DIR / "cisco_exams"
    records = []

    if not dataset_path.exists():
        print("cisco_exams not found. Skipping.")
        return records

    dataset = load_from_disk(str(dataset_path))

    for split_name in dataset.keys():
        split = dataset[split_name]

        for row in split:
            prompt = clean_text(row.get("prompt"))
            completion = clean_text(row.get("completion"))

            if not prompt or not completion:
                continue

            instruction = "Continue and improve the following Cisco networking technical explanation."
            input_text = prompt
            output_text = completion

            records.append(
                {
                    "source": "cisco_exams",
                    "task_type": "technical_explanation",
                    "instruction": instruction,
                    "input": input_text,
                    "output": output_text,
                }
            )

    return records


def create_custom_documentation_examples():
    records = [
        {
            "source": "custom",
            "task_type": "documentation_generation",
            "instruction": "Generate a professional Low-Level Design section for VLAN segmentation.",
            "input": (
                "Customer environment includes three departments: Sales, Finance, and IT. "
                "Each department requires separated network traffic. VLAN 10 is for Sales, "
                "VLAN 20 is for Finance, and VLAN 30 is for IT."
            ),
            "output": (
                "The proposed VLAN design provides logical segmentation between the Sales, "
                "Finance, and IT departments. VLAN 10 will be assigned to Sales users, VLAN 20 "
                "to Finance users, and VLAN 30 to IT users. This separation improves security, "
                "simplifies traffic management, and reduces unnecessary broadcast traffic across "
                "the campus network. Inter-VLAN routing should be controlled through the core or "
                "distribution layer using appropriate access control policies."
            ),
        },
        {
            "source": "custom",
            "task_type": "documentation_generation",
            "instruction": "Generate a professional High-Level Design paragraph for a three-tier campus network.",
            "input": (
                "The network includes core, distribution, and access layers. The design should "
                "support scalability, redundancy, and centralized management."
            ),
            "output": (
                "The proposed campus network follows a three-tier architecture consisting of "
                "core, distribution, and access layers. The core layer provides high-speed backbone "
                "connectivity, the distribution layer enforces routing and policy control, and the "
                "access layer connects end-user devices. This architecture improves scalability, "
                "supports redundancy, and simplifies network operations and troubleshooting."
            ),
        },
        {
            "source": "custom",
            "task_type": "troubleshooting",
            "instruction": "Suggest troubleshooting steps for a user who cannot access the internet.",
            "input": (
                "The user device has an IP address, but the default gateway is unreachable."
            ),
            "output": (
                "The first step is to verify Layer 1 and Layer 2 connectivity between the user "
                "device and the access switch. The engineer should check the cable, switch port "
                "status, VLAN assignment, and MAC address table. Next, verify that the user's IP "
                "address, subnet mask, and default gateway are correct. If the default gateway is "
                "still unreachable, check the SVI or router interface status and confirm that the "
                "gateway IP address is configured and active."
            ),
        },
        {
            "source": "custom",
            "task_type": "documentation_generation",
            "instruction": "Rewrite the following network note in a professional documentation style.",
            "input": (
                "We will use OSPF between HQ and branches. It will help routers learn routes automatically."
            ),
            "output": (
                "OSPF will be implemented as the dynamic routing protocol between the headquarters "
                "and branch locations. This approach enables routers to automatically exchange routing "
                "information, improves scalability, and reduces the need for manual static route management."
            ),
        },
    ]

    return records


def split_records(records):
    random.shuffle(records)

    total = len(records)
    train_end = int(total * 0.8)
    validation_end = int(total * 0.9)

    train_records = records[:train_end]
    validation_records = records[train_end:validation_end]
    test_records = records[validation_end:]

    return train_records, validation_records, test_records

def load_custom_documentation_examples():
    custom_file = BASE_DIR / "data" / "custom" / "network_documentation_examples.jsonl"
    records = []

    if not custom_file.exists():
        print("Custom documentation examples file not found. Skipping.")
        return records

    with open(custom_file, "r", encoding="utf-8") as file:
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
                    "source": "custom_file",
                    "task_type": "documentation_generation",
                    "instruction": instruction,
                    "input": input_text,
                    "output": output_text,
                }
            )

    print(f"Loaded custom documentation examples: {len(records)}")
    return records

def main():
    all_records = []

    all_records.extend(convert_cisco_ccna())
    all_records.extend(convert_neteval_exam())
    #all_records.extend(convert_cisco_exams())
    all_records.extend(create_custom_documentation_examples())
    custom_records = load_custom_documentation_examples()

# Oversample custom documentation examples to improve documentation style
    for _ in range(30):
     all_records.extend(custom_records)

    # Remove exact duplicates based on instruction + input + output
    unique_records = []
    seen = set()

    for record in all_records:
        key = (
            record["instruction"],
            record["input"],
            record["output"],
        )

        if key not in seen:
            seen.add(key)
            unique_records.append(record)

    train_records, validation_records, test_records = split_records(unique_records)

    FINAL_DATA_DIR.mkdir(parents=True, exist_ok=True)

    save_jsonl(unique_records, FINAL_DATA_DIR / "network_instruction_dataset.jsonl")
    save_jsonl(train_records, FINAL_DATA_DIR / "train.jsonl")
    save_jsonl(validation_records, FINAL_DATA_DIR / "validation.jsonl")
    save_jsonl(test_records, FINAL_DATA_DIR / "test.jsonl")

    print("Dataset preparation completed.")
    print(f"Total records: {len(unique_records)}")
    print(f"Train records: {len(train_records)}")
    print(f"Validation records: {len(validation_records)}")
    print(f"Test records: {len(test_records)}")
    print(f"Saved to: {FINAL_DATA_DIR}")


if __name__ == "__main__":
    main()