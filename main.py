from src.data_loader import load_data
from src.services.batch_processor import classify_reviews
from src.services.report_generator import generate_report


def main():
    data, sample, llm_data = load_data()
    results, failed_ids = classify_reviews(llm_data)
    generate_report(data, sample, results, failed_ids)


if __name__ == "__main__":
    main()
