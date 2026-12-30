import pandas as pd

from src.config import DATA_PATH, INPUT_COLUMNS, RANDOM_STATE, TOTAL_RECORDS


def load_data():
    data = pd.read_csv(DATA_PATH)

    missing = [col for col in INPUT_COLUMNS if col not in data.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    sample = data.sample(
        n=min(TOTAL_RECORDS, len(data)),
        random_state=RANDOM_STATE,
    ).copy()

    # Keep original row numbers and create sequential AI row IDs
    sample["Source_Row_ID"] = sample.index + 1
    sample["AI_Row_ID"] = range(1, len(sample) + 1)

    llm_data = sample[["AI_Row_ID"] + INPUT_COLUMNS].copy()

    print("Original Dataset:", data.shape)
    print("Selected Records:", len(sample))

    return data, sample, llm_data
