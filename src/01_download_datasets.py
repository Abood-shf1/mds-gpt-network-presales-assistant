from datasets import load_dataset
from config import RAW_DATA_DIR, DATASETS


def download_dataset(dataset_key: str, dataset_name: str):
    print(f"\nDownloading dataset: {dataset_key}")
    print(f"Hugging Face name: {dataset_name}")

    try:
        dataset = load_dataset(dataset_name)

        output_path = RAW_DATA_DIR / dataset_key
        output_path.mkdir(parents=True, exist_ok=True)

        dataset.save_to_disk(str(output_path))

        print(f"Saved to: {output_path}")
        print(dataset)

    except Exception as error:
        print(f"Failed to download {dataset_key}")
        print(f"Error: {error}")


def main():
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    for dataset_key, dataset_name in DATASETS.items():
        download_dataset(dataset_key, dataset_name)


if __name__ == "__main__":
    main()