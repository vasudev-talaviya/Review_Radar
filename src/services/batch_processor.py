import time

import pandas as pd

from src.config import BATCH_SIZE, DELAY, SUMMARY_CHAR_LIMIT
from src.llm.chain import get_classify_chain


def classify_reviews(llm_data):
    chain = get_classify_chain()
    results = []
    failed_ids = []
    total_batches = (len(llm_data) + BATCH_SIZE - 1) // BATCH_SIZE

    for start in range(0, len(llm_data), BATCH_SIZE):
        batch = llm_data.iloc[start:start + BATCH_SIZE].copy()
        for col in batch.columns:
            if col != "AI_Row_ID" and not pd.api.types.is_numeric_dtype(batch[col]):
                batch[col] = batch[col].fillna("").astype(str).str[:SUMMARY_CHAR_LIMIT]
        print(f"\nBatch {start // BATCH_SIZE + 1}/{total_batches}")

        expected_ids = batch["AI_Row_ID"].tolist()
        try:
            response = chain.invoke({"json_data": batch.to_json(orient="records", force_ascii=False)})
            reviews = response.model_dump()["reviews"]
            if sorted(r["row_number"] for r in reviews) != sorted(expected_ids):
                raise ValueError("Invalid or missing row IDs")
            results.extend(reviews)
        except Exception as error:
            print(f"Batch Failed: {error}")
            failed_ids.extend(expected_ids)

        print("Completed Records:", len(results))
        if start + BATCH_SIZE < len(llm_data):
            time.sleep(DELAY)

    return results, failed_ids
