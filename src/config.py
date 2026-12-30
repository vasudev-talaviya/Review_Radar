from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

DATA_PATH = BASE_DIR / "data" / "Flipkart.csv"
OUTPUT_PATH = BASE_DIR / "output" / "review_analysis.json"

TOTAL_RECORDS = 100
BATCH_SIZE = 10
MAX_RETRIES = 3
DELAY = 5
RANDOM_STATE = 42

INPUT_COLUMNS = ["Rate", "Review", "Summary"]

LLM_MODEL = "openai/gpt-oss-20b"
