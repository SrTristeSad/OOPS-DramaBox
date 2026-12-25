import tempfile
import unittest
from pathlib import Path
from core.storage import import_file, publish_staged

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

    def test_publish_staged(self):
        with tempfile.TemporaryDirectory() as directory:
            library = Path(directory)
            staged = library / "temporary.mp4"
            staged.write_bytes(b"fixture")
            media = publish_staged(staged, library)
            target = library / media["relative_path"]
            self.assertEqual(staged.stat().st_ino, target.stat().st_ino)
            staged.unlink()
            self.assertEqual(target.read_bytes(), b"fixture")
            another = library / "another.mp4"
            another.write_bytes(b"fixture")
            self.assertEqual(publish_staged(another, library), media)
            another.unlink()
            self.assertEqual(len(list(library.iterdir())), 1)
