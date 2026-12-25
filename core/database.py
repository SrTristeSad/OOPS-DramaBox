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


def record_failure(dsn, source, external_id, error):
    with psycopg.connect(dsn) as conn:
        conn.execute(
            """INSERT INTO import_failures (source, external_id, error_type)
            VALUES (%s, %s, %s)
            ON CONFLICT (source, external_id) DO UPDATE SET
            attempts=import_failures.attempts+1,
            error_type=EXCLUDED.error_type, last_failed_at=now()""",
            (source, external_id, type(error).__name__),
        )

def clear_failure(dsn, source, external_id):
    with psycopg.connect(dsn) as conn:
        conn.execute("DELETE FROM import_failures WHERE source=%s AND external_id=%s",
                     (source, external_id))
