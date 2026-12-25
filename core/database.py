"""PostgreSQL library index."""
import psycopg

def register(dsn, source, external_id, media):
    with psycopg.connect(dsn) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO episodes (source, external_id, relative_path, size_bytes, sha256)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (source, external_id) DO NOTHING""",
                (source, external_id, media["relative_path"], media["size_bytes"], media["sha256"]),
            )
            return cur.rowcount == 1
