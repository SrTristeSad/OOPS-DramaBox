"""Preserve original catalog metadata without age-based filtering."""
import hashlib
import json
import os
import tempfile
from pathlib import Path

def save_metadata(library, entry):
    identity = json.dumps([entry["source"], entry["id"]], ensure_ascii=False)
    key = hashlib.sha256(identity.encode("utf-8")).hexdigest()
    directory = Path(library) / "metadata"
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / (key + ".json")
    public = {k: v for k, v in entry.items() if k not in {"local_path", "download_url", "headers", "token"}}
    fd, temporary = tempfile.mkstemp(dir=directory, suffix=".part")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(public, stream, ensure_ascii=False, indent=2)
        os.replace(temporary, target)
    finally:
        Path(temporary).unlink(missing_ok=True)
    return target
