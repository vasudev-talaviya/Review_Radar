import json
import time

from src.config import DEFAULT_REPLY_TONE, DELAY, REPLY_BATCH_SIZE, REPLY_TONES
from src.llm.chain import get_group_chain, get_reply_chain, get_summary_chain


def count_topics(results, sentiments):
    groups = {}

    for r in results:
        if r["sentiment"] not in sentiments:
            continue

        topic = r["topic"]
        if topic not in groups:
            groups[topic] = {
                "topic": topic,
                "count": 0,
                "high_urgent_count": 0,
                "supporting_review_ids": [],
            }

        groups[topic]["count"] += 1
        if r["urgency"] in ["High", "Critical"]:
            groups[topic]["high_urgent_count"] += 1
        groups[topic]["supporting_review_ids"].append(r["row_number"])

    return list(groups.values())


# Step 2: Top 5 Complaints & Praises
def group_reviews(results):
    complaints = count_topics(results, ["Negative", "Mixed"])
    praises = count_topics(results, ["Positive", "Mixed"])

    if not complaints and not praises:
        return {"top_5_complaints": [], "top_5_praises": []}

    print("\nStep 2: Grouping Top 5 Complaints & Praises...")
    response = get_group_chain().invoke({
        "complaints_json": json.dumps(complaints, ensure_ascii=False),
        "praises_json": json.dumps(praises, ensure_ascii=False),
    })
    return response.model_dump()


# Step 3: One-page summary for the manager
def make_summary(stats, grouped):
    print("\nStep 3: Writing Manager Summary...")
    response = get_summary_chain().invoke({
        "summary_json": json.dumps(stats, ensure_ascii=False),
        "insights_json": json.dumps(grouped, ensure_ascii=False),
    })
    return response.strip()


# Step 4: Polite replies for negative reviews
def make_replies(sample, results, tone=DEFAULT_REPLY_TONE):
    if tone not in REPLY_TONES:
        raise ValueError(f"Invalid tone '{tone}'. Choose from: {REPLY_TONES}")

    negative_reviews = []
    for r in results:
        if r["sentiment"] == "Negative":
            row = sample[sample["AI_Row_ID"] == r["row_number"]].iloc[0]
            negative_reviews.append({
                "row_number": r["row_number"],
                "topic": r["topic"],
                "urgency": r["urgency"],
                "review": str(row["Review"])[:120],
                "summary": str(row["Summary"])[:120],
            })

    if not negative_reviews:
        return []

    print(f"\nDrafting {len(negative_reviews)} negative replies ({tone})...")
    chain = get_reply_chain()
    replies = []

    for start in range(0, len(negative_reviews), REPLY_BATCH_SIZE):
        batch = negative_reviews[start:start + REPLY_BATCH_SIZE]
        response = chain.invoke({
            "tone": tone,
            "reviews_json": json.dumps(batch, ensure_ascii=False),
        })
        replies.extend(response.model_dump()["replies"])

        if start + REPLY_BATCH_SIZE < len(negative_reviews):
            time.sleep(DELAY)

    return replies
