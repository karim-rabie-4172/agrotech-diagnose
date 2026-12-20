-- Agro Tech — Cloudflare D1 schema (free plan)
-- Run once: wrangler d1 execute agrotech-auth --remote --file=schema.sql
-- No plaintext passwords are stored: sign-in is Google OAuth, and session tokens are SHA-256 hashes.

CREATE TABLE IF NOT EXISTS users (
  id             TEXT PRIMARY KEY,
  email          TEXT NOT NULL UNIQUE,
  name           TEXT,
  picture        TEXT,
  google_sub     TEXT UNIQUE,
  password_hash  TEXT,                 -- reserved for an email+password option later (PBKDF2-SHA256)
  email_verified INTEGER NOT NULL DEFAULT 0,
  role           TEXT NOT NULL DEFAULT 'user',
  created_at     TEXT NOT NULL,
  last_login_at  TEXT
);

CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY,
  user_id    TEXT NOT NULL,
  created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  user_agent TEXT
);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);

CREATE TABLE IF NOT EXISTS subscriptions (
  id           TEXT PRIMARY KEY,
  user_id      TEXT NOT NULL,
  plan         TEXT NOT NULL,            -- monthly | yearly | ...
  status       TEXT NOT NULL DEFAULT 'pending',   -- pending | active | expired | canceled
  started_at   TEXT,
  expires_at   TEXT,
  provider     TEXT,                     -- paymob | fawry | manual ...
  provider_ref TEXT,
  created_at   TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_subs_user ON subscriptions(user_id);

-- Prices live here, not in code: an empty value means Karim has not set the price yet.
CREATE TABLE IF NOT EXISTS settings (
  key        TEXT PRIMARY KEY,
  value      TEXT,
  updated_at TEXT
);
INSERT OR IGNORE INTO settings (key, value, updated_at) VALUES ('price_egp_monthly', '', datetime('now'));
INSERT OR IGNORE INTO settings (key, value, updated_at) VALUES ('price_egp_yearly', '', datetime('now'));

CREATE TABLE IF NOT EXISTS audit_log (
  id     INTEGER PRIMARY KEY AUTOINCREMENT,
  ts     TEXT NOT NULL,
  actor  TEXT,
  action TEXT NOT NULL,
  meta   TEXT
);
