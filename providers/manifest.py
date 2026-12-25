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


def load_remote_catalog(url):
    from urllib.parse import urlsplit
    from urllib.request import urlopen
    if urlsplit(url).scheme != "https":
        raise ValueError("HTTPS required")
    with urlopen(url, timeout=30) as response:
        if urlsplit(response.geturl()).scheme != "https":
            raise ValueError("HTTPS required")
        raw = response.read(10_000_001)
    if len(raw) > 10_000_000:
        raise ValueError("Catalog exceeds size limit")
    data = json.loads(raw)
    if not isinstance(data, list) or any(not isinstance(e, dict) for e in data):
        raise ValueError("Invalid catalog structure")
    return data
