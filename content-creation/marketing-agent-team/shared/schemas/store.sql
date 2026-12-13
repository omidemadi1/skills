-- Content store for one project. One database per project.

CREATE TABLE IF NOT EXISTS ideas (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at   TEXT NOT NULL DEFAULT (datetime('now')),
    slot_network TEXT,
    slot_at      TEXT,
    pillar_id    TEXT,
    content_type TEXT,
    route        TEXT,
    angle        TEXT,
    thesis       TEXT NOT NULL,
    hook         TEXT,
    source_trend TEXT,
    status       TEXT NOT NULL DEFAULT 'idea'
                 CHECK (status IN ('idea','scripted','rejected','rendered','scheduled','published','analyzed'))
);

CREATE TABLE IF NOT EXISTS posts (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    idea_id          INTEGER NOT NULL REFERENCES ideas(id),
    network          TEXT NOT NULL,
    scheduled_at     TEXT,
    published_at     TEXT,
    platform_post_id TEXT
);

CREATE TABLE IF NOT EXISTS tracking_links (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id    INTEGER NOT NULL REFERENCES posts(id),
    url        TEXT NOT NULL,
    promo_code TEXT
);

CREATE TABLE IF NOT EXISTS metrics (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id        INTEGER NOT NULL REFERENCES posts(id),
    pulled_at      TEXT NOT NULL DEFAULT (datetime('now')),
    views          INTEGER,
    avg_watch_pct  REAL,
    shares         INTEGER,
    saves          INTEGER,
    follows        INTEGER,
    link_clicks    INTEGER,
    trial_starts   INTEGER,
    purchases      INTEGER,
    refunds        INTEGER
);

CREATE TABLE IF NOT EXISTS baselines (
    account     TEXT PRIMARY KEY,
    median_views REAL,
    samples     INTEGER,
    reliable    INTEGER NOT NULL DEFAULT 0,
    updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS techniques (
    id              TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    evidence_count  INTEGER NOT NULL DEFAULT 0,
    confidence      TEXT NOT NULL DEFAULT 'low' CHECK (confidence IN ('low','medium','high'))
);

CREATE TABLE IF NOT EXISTS hooks (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    text              TEXT NOT NULL,
    language          TEXT NOT NULL,
    technique_id      TEXT REFERENCES techniques(id),
    performance_score REAL
);

CREATE TABLE IF NOT EXISTS lessons (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id    INTEGER REFERENCES posts(id),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    text       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at  TEXT NOT NULL DEFAULT (datetime('now')),
    agent       TEXT NOT NULL,
    action      TEXT NOT NULL,
    reason      TEXT NOT NULL,
    materials   TEXT NOT NULL,
    deadline    TEXT,
    status      TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','done','cancelled')),
    completed_at TEXT
);
