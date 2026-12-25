import argparse
import json
import shutil
from pathlib import Path
from providers.manifest import load_catalog, load_remote_catalog

def plan(entries, free_bytes, reserve_bytes):
    remaining = max(0, free_bytes - reserve_bytes)
    selected = []
    seen = set()
    for entry in entries:
        if entry.get("language") != "pt-BR":
            continue
        if entry.get("free") is not True or entry.get("download_authorized") is not True:
            continue
        key = entry.get("id")
        size = entry.get("size_bytes")
        if not isinstance(key, str) or not key:
            continue
        key = (entry.get("source", ""), key)
        if key in seen:
            continue
        if type(size) is not int or size <= 0 or size > remaining:
            continue
        selected.append(entry)
        seen.add(key)
        remaining -= size
    return selected

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.json")
    parser.add_argument("--catalog", default="catalog.json")
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    entries = load_remote_catalog(config['catalog_url']) if config.get('catalog_url') else load_catalog(args.catalog)
    library = Path(config["library"])
    library.mkdir(parents=True, exist_ok=True)
    reserve = config["reserve_bytes"]
    if type(reserve) is not int or reserve < 0:
        raise ValueError("Reserva de disco invalida")
    free = shutil.disk_usage(library).free
    print(json.dumps({"free_bytes": free, "planned": plan(entries, free, reserve)}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
