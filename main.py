import time

from src.config import DATA_PATH, DEFAULT_REPLY_TONE, DELAY, REPLY_TONES
from src.data_loader import load_data
from src.services.batch_processor import classify_reviews
from src.services.insights import group_reviews, make_replies, make_summary
from src.services.report_generator import make_stats, save_report


def run_analysis(source=DATA_PATH, tone=DEFAULT_REPLY_TONE):
    print("\n[1/5] Loading CSV and detecting sentiment columns...", flush=True)
    data, sample, llm_data = load_data(source=source)

    print("[2/5] Classifying reviews...", flush=True)
    results, failed_ids = classify_reviews(llm_data)
    stats, _ = make_stats(data, sample, results, failed_ids)

    print("[3/5] Grouping Top 5 complaints and praises...", flush=True)
    time.sleep(DELAY)
    grouped = group_reviews(results)

    print("[4/5] Writing manager action summary...", flush=True)
    time.sleep(DELAY)
    summary = make_summary(stats, grouped)

    print(f"[5/5] Drafting replies to negative reviews ({tone})...", flush=True)
    time.sleep(DELAY)
    replies = make_replies(sample, results, tone)

    report = save_report(data, sample, results, failed_ids, grouped, summary, replies)
    print("\n[Done] All stages completed.", flush=True)
    return report


def main():
    print("Reply tones:", ", ".join(REPLY_TONES))
    tone = input(f"Enter tone (default {DEFAULT_REPLY_TONE}): ").strip().lower()
    if tone == "" or tone not in REPLY_TONES:
        tone = DEFAULT_REPLY_TONE

    run_analysis(tone=tone)


if __name__ == "__main__":
    main()
