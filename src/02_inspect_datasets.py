from datasets import load_from_disk
from config import RAW_DATA_DIR


def inspect_dataset(dataset_key: str):
    dataset_path = RAW_DATA_DIR / dataset_key

    if not dataset_path.exists():
        print(f"\nDataset not found: {dataset_key}")
        return

    print("=" * 80)
    print(f"Dataset: {dataset_key}")
    print(f"Path: {dataset_path}")

    dataset = load_from_disk(str(dataset_path))

    print("\nSplits:")
    print(dataset)

    for split_name in dataset.keys():
        print("-" * 80)
        print(f"Split: {split_name}")
        print("Columns:", dataset[split_name].column_names)
        print("Number of rows:", len(dataset[split_name]))

        print("\nFirst sample:")
        print(dataset[split_name][0])
        print()


def main():
    dataset_keys = [
        "cisco_ccna",
        "cisco_exams",
        "neteval_exam",
        "netbench",
    ]

    for dataset_key in dataset_keys:
        inspect_dataset(dataset_key)


if __name__ == "__main__":
    main()