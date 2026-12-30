import json

import pandas as pd

from src.config import DATA_PATH, OUTPUT_PATH


def generate_report(data, sample, results, failed_ids):
    result_map = {r["row_number"]: r for r in results}

    records = json.loads(
        sample.to_json(
            orient="records",
            force_ascii=False,
            double_precision=15,
        )
    )

    final_records = []
    for record in records:
        row_id = record.pop("AI_Row_ID")
        source_id = record.pop("Source_Row_ID")
        classification = result_map.get(row_id)

        final_records.append({
            "ai_row_id": row_id,
            "source_reference": {
                "file_name": DATA_PATH.name,
                "source_row_id": source_id,
            },
            "original_data": record,
            "ai_classification": classification,
            "status": "Success" if classification else "Failed",
        })

    df = pd.DataFrame(
        results,
        columns=["row_number", "sentiment", "topic", "urgency"],
    )

    urgent = df[df["urgency"].isin(["High", "Critical"])]

    summary = {
        "source_file": DATA_PATH.name,
        "original_dataset_size": len(data),
        "selected_records": len(sample),
        "total_classified": len(results),
        "total_failed": len(failed_ids),
        "sentiment_distribution": df["sentiment"].value_counts().to_dict(),
        "topic_distribution": df["topic"].value_counts().to_dict(),
        "urgency_distribution": df["urgency"].value_counts().to_dict(),
        "urgent_review_ids": urgent["row_number"].tolist(),
        "failed_row_ids": failed_ids,
    }

    business_findings = []
    for topic, group in df.groupby("topic"):
        negative = group[group["sentiment"] == "Negative"]
        urgent_group = group[group["urgency"].isin(["High", "Critical"])]

        business_findings.append({
            "topic": topic,
            "total_reviews": len(group),
            "negative_reviews": len(negative),
            "urgent_reviews": len(urgent_group),
            "supporting_review_ids": group["row_number"].tolist(),
            "negative_review_ids": negative["row_number"].tolist(),
            "urgent_review_ids": urgent_group["row_number"].tolist(),
        })

    report = {
        "project_name": "AI Customer Review Analysis",
        "summary": summary,
        "business_findings": business_findings,
        "records": final_records,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False, allow_nan=False)

    print("\nBusiness Analysis Summary:")
    print(json.dumps(summary, indent=4))
    print("\nReport Saved:", OUTPUT_PATH)

    return report
