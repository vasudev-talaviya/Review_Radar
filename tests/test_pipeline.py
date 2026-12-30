import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.config import OUTPUT_PATH
from src.data_loader import load_data
from src.schemas import DatasetClassification, ReviewClassification
from src.services.batch_processor import classify_reviews
from src.services.report_generator import generate_report


class TestSimplePipeline(unittest.TestCase):
    def test_load_data(self):
        data, sample, llm_data = load_data()
        self.assertEqual(len(sample), 100)
        self.assertEqual(
            list(llm_data.columns), ["AI_Row_ID", "Rate", "Review", "Summary"]
        )
        self.assertTrue(len(data) >= len(sample))

    def test_classify_reviews_with_mock_chain(self):
        _, _, llm_data = load_data()
        sample_batch = llm_data.iloc[:2]

        class FakeChain:
            def invoke(self, payload):
                rows = json.loads(payload["json_data"])
                return DatasetClassification(reviews=[
                    ReviewClassification(
                        row_number=r["AI_Row_ID"],
                        sentiment="Positive",
                        topic="Product Quality",
                        urgency="Low",
                    )
                    for r in rows
                ])

        with patch(
            "src.services.batch_processor.create_classification_chain",
            return_value=FakeChain(),
        ):
            results, failed = classify_reviews(sample_batch)

        self.assertEqual(len(results), 2)
        self.assertEqual(failed, [])

    def test_report_matches_existing_output(self):
        with open(OUTPUT_PATH, "r", encoding="utf-8") as file:
            baseline = json.load(file)

        results = [r["ai_classification"] for r in baseline["records"]]
        data, sample, _ = load_data()

        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_file = Path(tmp_dir) / "review_analysis.json"
            with patch("src.services.report_generator.OUTPUT_PATH", tmp_file):
                report = generate_report(data, sample, results, [])

        self.assertEqual(report, baseline)


if __name__ == "__main__":
    unittest.main()
