from pathlib import Path

# Main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directories
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
FINAL_DATA_DIR = DATA_DIR / "final"

# Output directories
OUTPUTS_DIR = BASE_DIR / "outputs"
CHECKPOINTS_DIR = OUTPUTS_DIR / "checkpoints"
FINAL_MODEL_DIR = OUTPUTS_DIR / "final_model"

# First model for experiment
MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"

# Hugging Face datasets
DATASETS = {
    "netbench": "NetoAISolutions/NetBench",
    "cisco_ccna": "Elfsong/Cisco_CCNA",
    "neteval_exam": "NASP/neteval-exam",
    "cisco_exams": "dvilasuero/cisco-exams",
}