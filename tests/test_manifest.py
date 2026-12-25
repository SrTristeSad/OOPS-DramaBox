import tempfile
import unittest
from pathlib import Path
from providers.manifest import load_catalog

class ManifestTests(unittest.TestCase):
    def test_manifest(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "catalog.json"
            path.write_text('[{"id":"1"}]', encoding="utf-8")
            self.assertEqual(load_catalog(path), [{"id":"1"}])
            path.write_text('[1]', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_catalog(path)
