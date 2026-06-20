import unittest
import os
import tempfile
import json
import pandas as pd
from chatbot.preprocessing import TextPreprocessor
from chatbot.retrieval import HybridRetriever
from chatbot.response_engine import ResponseEngine

class TestChatbotUpgrade(unittest.TestCase):
    def setUp(self) -> None:
        self.preprocessor = TextPreprocessor()
        
        # Setup temporary valid JSON FAQ dataset
        self.temp_json = tempfile.NamedTemporaryFile(delete=False, mode='w', suffix='.json')
        self.sample_data = [
            {"id": 1, "tag": "python", "category": "Programming", "question": "What is Python?", "answer": "Python is a language."},
            {"id": 2, "tag": "git", "category": "DevOps", "question": "How to use Git?", "answer": "Use git commit."}
        ]
        json.dump(self.sample_data, self.temp_json)
        self.temp_json.close()
        
        self.retriever = HybridRetriever(self.temp_json.name)

    def tearDown(self) -> None:
        if os.path.exists(self.temp_json.name):
            os.remove(self.temp_json.name)

    def test_preprocessor(self) -> None:
        text = "Hello! Preprocessing the python strings..."
        cleaned = self.preprocessor.preprocess(text)
        self.assertIn("preprocess", cleaned)
        self.assertIn("python", cleaned)
        self.assertNotIn("the", cleaned)  # Stopword removed

    def test_json_validation(self) -> None:
        # Valid JSON structure
        success, msg = HybridRetriever.validate_dataset(self.sample_data)
        self.assertTrue(success)
        
        # Invalid JSON structure (missing tag)
        invalid_data = [
            {"question": "No tag?", "answer": "Missing."}
        ]
        success, msg = HybridRetriever.validate_dataset(invalid_data)
        self.assertFalse(success)
        self.assertIn("missing required fields", msg.lower())

    def test_csv_validation(self) -> None:
        # Valid CSV structure
        df_valid = pd.DataFrame({
            "question": ["Is CSV supported?"],
            "answer": ["Yes it is."],
            "tag": ["csv_support"]
        })
        success, msg = HybridRetriever.validate_dataset(df_valid)
        self.assertTrue(success)
        
        # Invalid CSV structure (missing answer column)
        df_invalid = pd.DataFrame({
            "question": ["Is CSV supported?"],
            "tag": ["csv_support"]
        })
        success, msg = HybridRetriever.validate_dataset(df_invalid)
        self.assertFalse(success)
        self.assertIn("missing required column headers", msg.lower())

    def test_hybrid_retrieval(self) -> None:
        scored = self.retriever.retrieve("Python programming language explanation")
        self.assertTrue(len(scored) > 0)
        # Top match should be Python query
        best = scored[0]
        self.assertEqual(best["faq"]["tag"], "python")
        self.assertGreater(best["score"], 0.2)

if __name__ == "__main__":
    unittest.main()
