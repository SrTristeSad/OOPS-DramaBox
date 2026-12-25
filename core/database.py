"""PostgreSQL library index."""
import psycopg
from core.series import register_series, ordinal

def register(dsn, source, external_id, media, entry=None):
    with psycopg.connect(dsn) as conn:
        series_id = register_series(conn, entry) if entry else None
        entry = entry or {}
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO episodes (source, external_id, relative_path, size_bytes, sha256, series_id, season_number, episode_number)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (source, external_id) DO NOTHING""",
                (source, external_id, media["relative_path"], media["size_bytes"], media["sha256"], series_id, ordinal(entry.get("season_number")), ordinal(entry.get("episode_number"))),
            )
            return cur.rowcount == 1
