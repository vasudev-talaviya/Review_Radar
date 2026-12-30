import time

from src.config import DEFAULT_REPLY_TONE, DELAY, REPLY_TONES
from src.data_loader import load_data
from src.services.batch_processor import classify_reviews
from src.services.insights import group_reviews, make_replies, make_summary
from src.services.report_generator import make_stats, save_report


def main():
    print("Reply tones:", ", ".join(REPLY_TONES))
    tone = input(f"Enter tone (default {DEFAULT_REPLY_TONE}): ").strip().lower()
    if tone == "" or tone not in REPLY_TONES:
        tone = DEFAULT_REPLY_TONE

    data, sample, llm_data = load_data()

    # Step 1: Classify reviews
    results, failed_ids = classify_reviews(llm_data)
    stats, _ = make_stats(data, sample, results, failed_ids)

    # Step 2: Top 5 Complaints & Praises
    time.sleep(DELAY)
    grouped = group_reviews(results)

    # Step 3: Manager action summary
    time.sleep(DELAY)
    summary = make_summary(stats, grouped)

    # Step 4: Negative review replies
    time.sleep(DELAY)
    replies = make_replies(sample, results, tone)

    # Save outputs
    save_report(data, sample, results, failed_ids, grouped, summary, replies)


if __name__ == "__main__":
    main()
