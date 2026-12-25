"""Catalog hierarchy; original metadata is retained without age filtering."""
from psycopg.types.json import Jsonb

def register_series(conn, entry):
    series_id = entry.get("series_id")
    if not isinstance(series_id, str) or not series_id:
        return None
    title = entry.get("series_title")
    if not isinstance(title, str) or not title.strip():
        title = series_id
    metadata = entry.get("series_metadata", {})
    if not isinstance(metadata, dict):
        metadata = {}
    conn.execute(
        """INSERT INTO series (source, external_id, title, synopsis, language, metadata)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (source, external_id) DO UPDATE SET
        title=EXCLUDED.title, synopsis=EXCLUDED.synopsis,
        language=EXCLUDED.language, metadata=EXCLUDED.metadata""",
        (entry["source"], series_id, title, entry.get("synopsis"), entry.get("language"), Jsonb(metadata)),
    )
    return series_id

def ordinal(value):
    return value if type(value) is int and 0 <= value <= 2147483647 else None
