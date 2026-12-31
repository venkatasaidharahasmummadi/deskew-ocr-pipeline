"""Unit tests for RAG-ready overlapping text chunking in shared_ocr."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from shared_ocr import chunk_text


class TestChunking(unittest.TestCase):
    def test_splits_with_overlap_and_preserves_spans(self):
        sample = "\n".join(
            f"Line {i}: database normalization reduces redundancy and update anomalies."
            for i in range(1, 10)
        )
        chunks = chunk_text(sample, chunk_chars=220, overlap_chars=50)
        self.assertGreaterEqual(len(chunks), 3)
        self.assertEqual(chunks[0]["index"], 0)
        self.assertEqual(chunks[0]["start_char"], 0)
        self.assertEqual(chunks[-1]["end_char"], len(sample))
        # Consecutive chunks overlap in character offsets
        self.assertLess(chunks[1]["start_char"], chunks[0]["end_char"])
        for ch in chunks:
            self.assertTrue(ch["text"])

    def test_handles_empty_short_and_invalid_args(self):
        self.assertEqual(chunk_text("   \n\t  "), [])
        short = chunk_text("Single short sentence.", chunk_chars=100, overlap_chars=20)
        self.assertEqual(len(short), 1)
        self.assertEqual(short[0]["text"], "Single short sentence.")
        with self.assertRaises(ValueError):
            chunk_text("abc", chunk_chars=0, overlap_chars=0)
        with self.assertRaises(ValueError):
            chunk_text("abc", chunk_chars=20, overlap_chars=20)


if __name__ == "__main__":
    unittest.main()
