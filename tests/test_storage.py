import tempfile
import unittest
from pathlib import Path
from core.storage import import_file

class StorageTests(unittest.TestCase):
    def test_duplicate_and_reserve(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "test.mp4"
            source.write_bytes(b"fixture")
            library = root / "library"
            first = import_file(source, library, 0)
            self.assertEqual(first, import_file(source, library, 0))
            self.assertEqual(len(list(library.iterdir())), 1)
            with self.assertRaises(OSError):
                import_file(source, library, 10**18)
            self.assertEqual(len(list(library.iterdir())), 1)
