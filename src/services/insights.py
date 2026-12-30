import json
import time

from src.config import (
    ASK_REVIEW_LIMIT,
    DEFAULT_REPLY_TONE,
    DELAY,
    REPLY_BATCH_SIZE,
    REPLY_TONES,
    REVIEW_CHAR_LIMIT,
    SUMMARY_CHAR_LIMIT,
    URGENT_LEVELS,
)
from src.llm.chain import get_ask_chain, get_group_chain, get_reply_chain, get_summary_chain


def count_topics(results, sentiments):
    groups = {}
    for r in results:
        if r["sentiment"] not in sentiments:
            continue
        topic = r["topic"]
        if topic not in groups:
            groups[topic] = {"topic": topic, "count": 0, "high_urgent_count": 0, "supporting_review_ids": []}
        groups[topic]["count"] += 1
        if r["urgency"] in URGENT_LEVELS:
            groups[topic]["high_urgent_count"] += 1
        groups[topic]["supporting_review_ids"].append(r["row_number"])
    return list(groups.values())


def group_reviews(results):
    complaints = count_topics(results, ["Negative", "Mixed"])
    praises = count_topics(results, ["Positive", "Mixed"])
    if not complaints and not praises:
        return {"top_5_complaints": [], "top_5_praises": []}

    response = get_group_chain().invoke({
        "complaints_json": json.dumps(complaints, ensure_ascii=False),
        "praises_json": json.dumps(praises, ensure_ascii=False),
    })
    return response.model_dump()


def make_summary(stats, grouped):
    response = get_summary_chain().invoke({
        "summary_json": json.dumps(stats, ensure_ascii=False),
        "insights_json": json.dumps(grouped, ensure_ascii=False),
    })
    return response.strip()


def make_replies(sample, results, tone=DEFAULT_REPLY_TONE):
    if tone not in REPLY_TONES:
        raise ValueError(f"Invalid tone '{tone}'. Choose from: {REPLY_TONES}")

    negative_reviews = []
    for r in results:
        if r["sentiment"] == "Negative":
            row = sample[sample["AI_Row_ID"] == r["row_number"]].iloc[0]
            text = " | ".join(
                str(row[col])[:SUMMARY_CHAR_LIMIT]
                for col in sample.columns
                if col not in ["AI_Row_ID", "Source_Row_ID"] and row[col] == row[col]
            )
            negative_reviews.append({
                "row_number": r["row_number"],
                "topic": r["topic"],
                "urgency": r["urgency"],
                "text": text[:SUMMARY_CHAR_LIMIT * 2],
            })

    if not negative_reviews:
        return []

    chain = get_reply_chain()
    replies = []
    for start in range(0, len(negative_reviews), REPLY_BATCH_SIZE):
        batch = negative_reviews[start:start + REPLY_BATCH_SIZE]
        response = chain.invoke({"tone": tone, "reviews_json": json.dumps(batch, ensure_ascii=False)})
        replies.extend(response.model_dump()["replies"])
        if start + REPLY_BATCH_SIZE < len(negative_reviews):
            time.sleep(DELAY)

    return replies


def find_relevant_reviews(question, records, limit=ASK_REVIEW_LIMIT):
    words = [w.lower() for w in question.split() if len(w) > 2]
    scored = []

    for rec in records:
        orig = rec.get("original_data") or {}
        ai = rec.get("ai_classification") or {}
        text = " ".join(str(v) for v in list(orig.values()) + list(ai.values())).lower()
        score = sum(1 for w in words if w in text)
        if score > 0:
            scored.append((score, rec))

    scored.sort(key=lambda item: item[0], reverse=True)
    selected = [rec for _, rec in scored[:limit]] or records[:limit]

    return [
        {
            "id": rec["ai_row_id"],
            "data": {k: str(v)[:REVIEW_CHAR_LIMIT] for k, v in (rec.get("original_data") or {}).items()},
            "sentiment": (rec.get("ai_classification") or {}).get("sentiment"),
            "topic": (rec.get("ai_classification") or {}).get("topic"),
            "urgency": (rec.get("ai_classification") or {}).get("urgency"),
            "suspicious": (rec.get("ai_classification") or {}).get("is_suspicious", False),
        }
        for rec in selected
    ]


def ask_reviews(question, report, history=None):
    question = question.strip()
    if not question:
        return "Please enter a question about your reviews."

    print(f"\n[Ask] Answering question: {question}", flush=True)
    reviews = find_relevant_reviews(question, report.get("records", []))
    recent_chat = (history or [])[-6:]
    response = get_ask_chain().invoke({
        "summary_json": json.dumps(report.get("summary", {}), ensure_ascii=False),
        "insights_json": json.dumps(report.get("grouped_insights") or {}, ensure_ascii=False),
        "reviews_json": json.dumps(reviews, ensure_ascii=False),
        "history_json": json.dumps(recent_chat, ensure_ascii=False),
        "question": question,
    })
    print("[Ask] Answer ready.", flush=True)
    return response.strip()
