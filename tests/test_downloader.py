import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from core.downloader import download_with_retry

class RetryTests(unittest.TestCase):
    @patch("time.sleep")
    @patch("core.downloader.download")
    def test_transient(self, transfer, sleep):
        transfer.side_effect = [URLError("temporary"), "file.mp4"]
        self.assertEqual(download_with_retry("https://example.com/a.mp4", ".", 0, 100), "file.mp4")
        self.assertEqual(transfer.call_count, 2)

    @patch("core.downloader.download")
    def test_denied(self, transfer):
        transfer.side_effect = HTTPError("https://example.com", 403, "Denied", {}, None)
        with self.assertRaises(HTTPError):
            download_with_retry("https://example.com/a.mp4", ".", 0, 100)
        self.assertEqual(transfer.call_count, 1)
