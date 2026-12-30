from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

DATA_PATH = BASE_DIR / "data" / "Flipkart.csv"
OUTPUT_PATH = BASE_DIR / "output" / "review_analysis.json"
ACTION_SUMMARY_PATH = BASE_DIR / "output" / "action_summary.md"

TOTAL_RECORDS = 100
BATCH_SIZE = 5          # Small batches for open-source model accuracy & TPM limits
REPLY_BATCH_SIZE = 3    # Small batches for reply drafting
MAX_RETRIES = 3
DELAY = 10              # Pause between API calls (seconds)
RANDOM_STATE = 42

INPUT_COLUMNS = ["Rate", "Review", "Summary"]

LLM_MODEL = "openai/gpt-oss-20b"

REPLY_TONES = ["empathetic", "professional", "apologetic", "friendly"]
DEFAULT_REPLY_TONE = "empathetic"
