"""Read a publisher-provided or manually maintained authorized catalog."""
import json
from pathlib import Path

def load_catalog(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("Catalog must be a list")
    if any(not isinstance(entry, dict) for entry in data):
        raise ValueError("Each catalog entry must be an object")
    return data
