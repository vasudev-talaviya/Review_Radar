import json

import pandas as pd

from src.config import ACTION_SUMMARY_PATH, DATA_PATH, OUTPUT_PATH, URGENT_LEVELS


def make_stats(data, sample, results, failed_ids):
    df = pd.DataFrame(results, columns=["row_number", "sentiment", "topic", "urgency"])
    urgent_ids = df[df["urgency"].isin(URGENT_LEVELS)]["row_number"].tolist()
    suspicious_ids = [r["row_number"] for r in results if r.get("is_suspicious")]

    stats = {
        "source_file": DATA_PATH.name,
        "original_dataset_size": len(data),
        "selected_records": len(sample),
        "total_classified": len(results),
        "total_failed": len(failed_ids),
        "total_suspicious": len(suspicious_ids),
        "sentiment_distribution": df["sentiment"].value_counts().to_dict(),
        "topic_distribution": df["topic"].value_counts().to_dict(),
        "urgency_distribution": df["urgency"].value_counts().to_dict(),
        "urgent_review_ids": urgent_ids,
        "suspicious_review_ids": suspicious_ids,
        "failed_row_ids": failed_ids,
    }
    return stats, df


def save_report(data, sample, results, failed_ids, grouped=None, summary=None, replies=None):
    result_map = {r["row_number"]: r for r in results}
    records = json.loads(sample.to_json(orient="records", force_ascii=False))

    final_records = []
    for record in records:
        row_id = record.pop("AI_Row_ID")
        source_id = record.pop("Source_Row_ID")
        ai_result = result_map.get(row_id)

        final_records.append({
            "ai_row_id": row_id,
            "source_reference": {
                "file_name": DATA_PATH.name,
                "source_row_id": source_id,
            },
            "original_data": record,
            "ai_classification": ai_result,
            "status": "Success" if ai_result else "Failed",
        })

    stats, df = make_stats(data, sample, results, failed_ids)

    findings = []
    for topic, group in df.groupby("topic"):
        negative = group[group["sentiment"] == "Negative"]
        urgent = group[group["urgency"].isin(URGENT_LEVELS)]
        findings.append({
            "topic": topic,
            "total_reviews": len(group),
            "negative_reviews": len(negative),
            "urgent_reviews": len(urgent),
            "supporting_review_ids": group["row_number"].tolist(),
            "negative_review_ids": negative["row_number"].tolist(),
            "urgent_review_ids": urgent["row_number"].tolist(),
        })

    report = {
        "project_name": "ReviewRadar: Customer Review Insights",
        "summary": stats,
        "business_findings": findings,
        "grouped_insights": grouped,
        "action_summary": summary,
        "negative_replies": replies,
        "records": final_records,
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False, allow_nan=False)

    if summary:
        ACTION_SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(ACTION_SUMMARY_PATH, "w", encoding="utf-8") as file:
            file.write(summary)
        print("Action Summary Saved:", ACTION_SUMMARY_PATH)

    print("\nSummary:")
    print(json.dumps(stats, indent=4))
    print("\nReport Saved:", OUTPUT_PATH)

    return report
