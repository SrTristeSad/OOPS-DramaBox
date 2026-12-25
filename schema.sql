CREATE TABLE IF NOT EXISTS episodes (
    source TEXT NOT NULL,
    external_id TEXT NOT NULL,
    relative_path TEXT NOT NULL UNIQUE,
    size_bytes BIGINT NOT NULL CHECK (size_bytes > 0),
    sha256 TEXT NOT NULL,
    imported_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (source, external_id)
);
