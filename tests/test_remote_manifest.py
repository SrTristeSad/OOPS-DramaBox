import io
import unittest
from unittest.mock import patch
from providers.manifest import load_remote_catalog

class Response(io.BytesIO):
    def geturl(self):
        return "https://example.com/catalog.json"

class RemoteManifestTests(unittest.TestCase):
    @patch("urllib.request.urlopen")
    def test_valid(self, request):
        request.return_value = Response(b'[{"id":"1"}]')
        self.assertEqual(load_remote_catalog("https://example.com/catalog.json"), [{"id":"1"}])

    @patch("urllib.request.urlopen")
    def test_invalid(self, request):
        request.return_value = Response(b'{"id":"1"}')
        with self.assertRaises(ValueError):
            load_remote_catalog("https://example.com/catalog.json")

    def test_http_rejected(self):
        with self.assertRaises(ValueError):
            load_remote_catalog("http://example.com/catalog.json")
