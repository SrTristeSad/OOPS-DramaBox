CREATE TABLE IF NOT EXISTS import_failures (
    source TEXT NOT NULL,
    external_id TEXT NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 1,
    error_type TEXT NOT NULL,
    last_failed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (source, external_id)
);
