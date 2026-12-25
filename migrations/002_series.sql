CREATE TABLE IF NOT EXISTS series (
    source TEXT NOT NULL,
    external_id TEXT NOT NULL,
    title TEXT NOT NULL,
    synopsis TEXT,
    language TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    PRIMARY KEY (source, external_id)
);
ALTER TABLE episodes DROP CONSTRAINT IF EXISTS episodes_relative_path_key;
ALTER TABLE episodes ADD COLUMN IF NOT EXISTS series_id TEXT;
ALTER TABLE episodes ADD COLUMN IF NOT EXISTS season_number INTEGER;
ALTER TABLE episodes ADD COLUMN IF NOT EXISTS episode_number INTEGER;
CREATE INDEX IF NOT EXISTS episodes_series_idx ON episodes (source, series_id, season_number, episode_number);
