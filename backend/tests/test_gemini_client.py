import unittest

from ai import gemini_client as gc


class ExtractJsonBlockTests(unittest.TestCase):
    def test_extract_direct_json(self):
        payload = gc._extract_json_block('{"category":"感情","explanation":"測試內容"}')
        self.assertEqual(payload["category"], "感情")
        self.assertEqual(payload["explanation"], "測試內容")

    def test_extract_fenced_json(self):
        text = """Here is the JSON:
```json
{"category":"人際","explanation":"保持溫和溝通。"}
```"""
        payload = gc._extract_json_block(text)
        self.assertEqual(payload["category"], "人際")

    def test_extract_brace_slice_json(self):
        text = 'prefix {"category":"財務","explanation":"先記帳"} suffix'
        payload = gc._extract_json_block(text)
        self.assertEqual(payload["category"], "財務")

    def test_extract_raises_when_not_json(self):
        with self.assertRaises(ValueError):
            gc._extract_json_block("Here is the JSON requested:\n```json")


class ErrorClassifierTests(unittest.TestCase):
    def test_invalid_api_key_detection(self):
        err = ValueError("401 API key not valid. Please pass a valid API key.")
        self.assertTrue(gc._is_invalid_api_key_error(err))

    def test_model_unavailable_detection(self):
        err = ValueError("404 model not found for generateContent")
        self.assertTrue(gc._is_model_unavailable_error(err))

    def test_quota_detection(self):
        err = ValueError("429 quota exceeded for project")
        self.assertTrue(gc._is_quota_error(err))

    def test_permanent_quota_detection_limit_zero(self):
        err = ValueError("limit: 0")
        self.assertTrue(gc._is_permanent_quota_block(err))


class FinishReasonTests(unittest.TestCase):
    def test_finish_reason_int_from_int(self):
        self.assertEqual(gc._finish_reason_int(2), 2)

    def test_finish_reason_int_from_unknown(self):
        self.assertEqual(gc._finish_reason_int("unknown"), 0)


if __name__ == "__main__":
    unittest.main()

