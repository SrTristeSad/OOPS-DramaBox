"""Import authorized catalog entries into the persistent library."""
import argparse
import fcntl
import json
import logging
import os
from pathlib import Path
from providers.manifest import load_catalog, load_remote_catalog
import shutil
import psycopg
from main import plan
from core.storage import import_file, publish_staged
from core.downloader import download_with_retry
from core.validation import validate_video
from core.database import register, record_failure
from core.metadata import save_metadata

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.json")
    parser.add_argument("--catalog", default="catalog.json")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    entries = load_remote_catalog(config['catalog_url']) if config.get('catalog_url') else load_catalog(args.catalog)
    if config.get('catalog_url'):
        entries = [e for e in entries if 'local_path' not in e]
    library = Path(config["library"])
    library.mkdir(parents=True, exist_ok=True)
    reserve = config["reserve_bytes"]
    if type(reserve) is not int or reserve < 0:
        raise ValueError("Invalid disk reserve")
    with (library / ".import.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            logging.warning("Another import is already running")
            return 0
        return run_import(config, entries, library, reserve)

def run_import(config, entries, library, reserve):
    dsn = os.environ["DRAMABOX_DSN"]
    with psycopg.connect(dsn) as conn:
        conn.execute(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
        for migration in sorted(Path(__file__).with_name("migrations").glob("*.sql")):
            conn.execute(migration.read_text(encoding="utf-8"))
        existing = set(conn.execute("SELECT source, external_id FROM episodes").fetchall())
    pending = [e for e in entries if isinstance(e.get("source"), str)
               and e.get("source") and isinstance(e.get("id"), str) and e["id"] and (isinstance(e.get("local_path"), str) or isinstance(e.get("download_url"), str))
               and (e["source"], e.get("id")) not in existing]
    failed = False
    for entry in plan(pending, shutil.disk_usage(library).free, reserve):
        temporary = None
        try:
            source = entry.get("local_path")
            if not source:
                temporary = download_with_retry(entry["download_url"], library, reserve, min(entry["size_bytes"], config.get("max_episode_bytes", 100_000_000)))
                source = temporary
            validate_video(source)
            media = publish_staged(temporary, library) if temporary is not None else import_file(source, library, reserve)
            save_metadata(library, entry)
            register(dsn, entry["source"], entry["id"], media, entry)
            logging.info("Imported %s", entry["id"])
        except Exception as error:
            try:
                record_failure(dsn, entry["source"], entry["id"], error)
            except Exception:
                logging.exception("Could not persist failure")
            logging.exception("Import failed for %s", entry["id"])
            failed = True
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return int(failed)

if __name__ == "__main__":
    raise SystemExit(main())
