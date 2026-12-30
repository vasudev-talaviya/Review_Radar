import json

import pandas as pd

from src.config import DATA_PATH, INPUT_COLUMNS, RANDOM_STATE, TOTAL_RECORDS
from src.llm.chain import get_column_chain


def detect_columns(data):
    columns = data.columns.tolist()
    sample_rows = data.head(2).to_dict(orient="records")

    try:
        response = get_column_chain().invoke({
            "columns": columns,
            "sample_rows": json.dumps(sample_rows, ensure_ascii=False, default=str),
        })
        # Keep only exact column names that truly exist in the uploaded CSV
        selected = [col for col in response.columns if col in columns]
    except Exception as error:
        print(f"Column detection failed: {error}")
        selected = []

    if not selected:
        selected = [col for col in INPUT_COLUMNS if col in columns] or columns

    print("Selected Columns:", selected)
    return selected


def pick_unique_balanced_sample(data, selected_columns, max_rows):
    unique = data.drop_duplicates(subset=selected_columns).copy()
    group_col = "Sentiment" if "Sentiment" in unique.columns else selected_columns[0]

    groups = [
        group.sample(frac=1, random_state=RANDOM_STATE)
        for _, group in unique.groupby(group_col, dropna=False)
    ]

    picked = []
    index = 0
    while len(picked) < min(max_rows, len(unique)):
        added = False
        for group in groups:
            if index < len(group) and len(picked) < max_rows:
                picked.append(group.iloc[index])
                added = True
        if not added:
            break
        index += 1

    return pd.DataFrame(picked).sample(frac=1, random_state=RANDOM_STATE)


def load_data(source=DATA_PATH, max_rows=TOTAL_RECORDS):
    data = pd.read_csv(source)
    selected_columns = detect_columns(data)
    sample = pick_unique_balanced_sample(data, selected_columns, max_rows)

    sample["Source_Row_ID"] = sample.index + 1
    sample["AI_Row_ID"] = range(1, len(sample) + 1)

    llm_data = sample[["AI_Row_ID"] + selected_columns].copy()

    print("Original Dataset:", data.shape)
    print("Selected Records:", len(sample))

    return data, sample, llm_data
