import time

from src.config import BATCH_SIZE, DELAY, MAX_RETRIES
from src.llm.chain import create_classification_chain


def classify_reviews(llm_data):
    chain = create_classification_chain()
    results = []
    failed_ids = []

    def process_batch(batch):
        json_data = batch.to_json(orient="records", force_ascii=False)
        expected_ids = batch["AI_Row_ID"].tolist()

        for attempt in range(MAX_RETRIES):
            try:
                response = chain.invoke({"json_data": json_data})
                reviews = response.model_dump()["reviews"]
                returned_ids = [r["row_number"] for r in reviews]

                if sorted(returned_ids) != sorted(expected_ids):
                    raise ValueError("Invalid or missing row IDs")

                return reviews

            except Exception as error:
                print(f"Attempt {attempt + 1} Failed: {error}")

                status = getattr(error, "status_code", None)
                if isinstance(error, KeyError) or status in [401, 403, 404]:
                    raise

                if attempt < MAX_RETRIES - 1:
                    time.sleep(DELAY * (attempt + 1))

        # Split failed batches in half and retry
        if len(batch) > 1:
            middle = len(batch) // 2

            time.sleep(DELAY)
            first = process_batch(batch.iloc[:middle])

            time.sleep(DELAY)
            second = process_batch(batch.iloc[middle:])

            return first + second

        failed_ids.extend(expected_ids)
        return []

    total_batches = (len(llm_data) + BATCH_SIZE - 1) // BATCH_SIZE

    for start in range(0, len(llm_data), BATCH_SIZE):
        batch = llm_data.iloc[start:start + BATCH_SIZE]

        print(f"\nBatch {start // BATCH_SIZE + 1}/{total_batches}")
        results.extend(process_batch(batch))
        print("Completed Records:", len(results))

        if start + BATCH_SIZE < len(llm_data):
            time.sleep(DELAY)

    return results, failed_ids
