from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

DATA_PATH = BASE_DIR / "data" / "Flipkart.csv"
OUTPUT_PATH = BASE_DIR / "output" / "review_analysis.json"
ACTION_SUMMARY_PATH = BASE_DIR / "output" / "action_summary.md"

INPUT_COLUMNS = ["Rate", "Review", "Summary"]
URGENT_LEVELS = ["High", "Critical"]

TOTAL_RECORDS = 10
RANDOM_STATE = 42
BATCH_SIZE = 20
REPLY_BATCH_SIZE = 2
ASK_REVIEW_LIMIT = 8
REVIEW_CHAR_LIMIT = 80
SUMMARY_CHAR_LIMIT = 100

DELAY = 10

LLM_MODEL = "openai/gpt-oss-20b"
LLM_TEMPERATURE = 0
LLM_TIMEOUT = 120
LLM_REASONING_EFFORT = "low"

# Separate RPD/TPM quota per model: if one hits 429, LangChain auto-switches to the next
CHAIN_MODELS = {
    "columns": ["qwen/qwen3.8-27b", "openai/gpt-oss-20b", "openai/gpt-oss-120b"],
    "classify": ["openai/gpt-oss-20b", "qwen/qwen3.8-27b", "openai/gpt-oss-120b"],
    "group": ["qwen/qwen3.8-27b", "openai/gpt-oss-120b", "openai/gpt-oss-20b"],
    "summary": ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"],
    "reply": ["qwen/qwen3.8-27b", "openai/gpt-oss-20b", "openai/gpt-oss-120b"],
    "ask": ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"],
}

REPLY_TONES = ["empathetic", "professional", "apologetic", "friendly"]
DEFAULT_REPLY_TONE = "empathetic"
