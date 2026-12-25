import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import psycopg

ROOT = Path(__file__).resolve().parents[1]

def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        video = root / "fixture.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=64x64:d=1", "-c:v", "mpeg4", str(video)], check=True)
        library = root / "library"
        config = root / "config.json"
        config.write_text(json.dumps({"library": str(library), "reserve_bytes": 0}))
        catalog = root / "catalog.json"
        entry = {"source": "fixture", "id": "ep1", "series_id": "series1", "series_title": "Test", "episode_number": 1, "language": "pt-BR", "free": True, "download_authorized": True, "local_path": str(video), "size_bytes": video.stat().st_size}
        catalog.write_text(json.dumps([entry, dict(entry, id="ep2", episode_number=2)]))
        command = [sys.executable, str(ROOT / "import_catalog.py"), "--config", str(config), "--catalog", str(catalog)]
        for _ in range(2):
            subprocess.run(command, cwd=ROOT, check=True)
        with psycopg.connect(os.environ["DRAMABOX_DSN"]) as conn:
            assert conn.execute("SELECT count(*) FROM series WHERE source='fixture'").fetchone()[0] == 1
            assert conn.execute("SELECT count(*) FROM episodes WHERE source='fixture'").fetchone()[0] == 2
        assert len(list(library.glob("*.mp4"))) == 1
        assert len(list((library / "metadata").glob("*.json"))) == 2

if __name__ == "__main__":
    main()
