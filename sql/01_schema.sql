-- ─────────────────────────────────────────────────────────────
-- 01_schema.sql — Job Market Warehouse
-- 3 tables : companies, locations, jobs
-- ─────────────────────────────────────────────────────────────

-- ── companies ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS companies (
    id         SERIAL PRIMARY KEY,
    name       TEXT NOT NULL,
    slug       TEXT UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ── locations ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS locations (
    id         SERIAL PRIMARY KEY,
    raw        TEXT NOT NULL UNIQUE,
    city       TEXT,
    department TEXT,
    country    TEXT DEFAULT 'France',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ── jobs ──────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS jobs (
    id              SERIAL PRIMARY KEY,
    source          TEXT NOT NULL,
    url             TEXT NOT NULL UNIQUE,
    title           TEXT NOT NULL,
    title_clean     TEXT,
    company_id      INTEGER REFERENCES companies(id),
    location_id     INTEGER REFERENCES locations(id),
    contract_type   TEXT,
    raw_salary_text TEXT,
    scraped_at      TIMESTAMPTZ DEFAULT NOW(),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ── Index ─────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_jobs_source     ON jobs(source);
CREATE INDEX IF NOT EXISTS idx_jobs_company    ON jobs(company_id);
CREATE INDEX IF NOT EXISTS idx_jobs_location   ON jobs(location_id);
CREATE INDEX IF NOT EXISTS idx_jobs_contract   ON jobs(contract_type);
CREATE INDEX IF NOT EXISTS idx_jobs_scraped_at ON jobs(scraped_at);
