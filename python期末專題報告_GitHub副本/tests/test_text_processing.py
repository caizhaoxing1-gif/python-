import unittest
from services.text_cleaner import clean_html_text
from services.summarizer import summarize


class TextProcessingTests(unittest.TestCase):
    def test_html_is_removed(self):
        source = '<ol><li><a href="https://example.com">測試新聞</a>&nbsp;<font>UDN</font></li></ol>'
        cleaned = clean_html_text(source)
        self.assertIn("測試新聞", cleaned)
        self.assertNotIn("href", cleaned)
        self.assertNotIn("https://", cleaned)
        self.assertNotIn("&nbsp;", cleaned)

    def test_summary_is_single_and_deduplicated(self):
        result = summarize("第一則新聞。第一則新聞。第二則新聞！")
        self.assertEqual(result, "第一則新聞。第二則新聞。")

    def test_summary_is_at_most_100_chars(self):
        result = summarize("這是一段很長的新聞內容。" * 30)
        self.assertLessEqual(len(result), 100)


if __name__ == "__main__":
    unittest.main()
