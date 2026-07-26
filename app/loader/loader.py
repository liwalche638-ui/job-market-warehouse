"""
loader.py — load JSON files into PostgreSQL.

For each job in the JSON :
  1. Get or create the company (by slug)
  2. Get or create the location (by raw string)
  3. Insert the job (skip if URL already exists)
"""

import json
import logging
from pathlib import Path

from app.utils.db import get_connection
from app.loader.normalizer import (
    clean_title,
    normalize_contract,
    parse_location,
    slugify,
)

log = logging.getLogger(__name__)

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "raw"


class JobLoader:
    """
    Load job JSON files into PostgreSQL.

    Usage:
        loader = JobLoader()
        loader.load_file(Path("data/raw/jobs_hellowork_20240115.json"))
        loader.load_directory()
    """

    def __init__(self):
        self.conn  = get_connection()
        self.stats = {"inserted": 0, "skipped": 0, "errors": 0}

    def close(self):
        if self.conn:
            self.conn.close()

    # ── Public ─────────────────────────────────────────────────

    def load_directory(self, directory: Path = DATA_DIR) -> dict:
        """Load all JSON files found in a directory."""
        files = sorted(directory.glob("*.json"))

        if not files:
            log.warning("No JSON files found in %s", directory)
            return self.stats

        log.info("Found %d file(s) in %s", len(files), directory)
        for f in files:
            self.load_file(f)

        return self.stats

    def load_file(self, filepath: Path) -> dict:
        """Load a single JSON file into PostgreSQL."""
        log.info("Loading %s", filepath.name)

        with open(filepath, encoding="utf-8") as f:
            jobs = json.load(f)

        if not isinstance(jobs, list):
            log.error("Expected a list, got %s — skipping", type(jobs))
            return self.stats

        log.info("  %d jobs to process", len(jobs))

        for job in jobs:
            try:
                self._load_job(job)
            except Exception as exc:
                log.error("Error on %s : %s", job.get("url", "?"), exc)
                self.conn.rollback()
                self.stats["errors"] += 1

        self.conn.commit()
        log.info(
            "  Done — inserted: %d | skipped: %d | errors: %d",
            self.stats["inserted"],
            self.stats["skipped"],
            self.stats["errors"],
        )
        return self.stats

    # ── Private ────────────────────────────────────────────────

    def _load_job(self, raw: dict) -> None:
        """
        Insert a single job.
        Skips silently if the URL already exists (deduplication).
        """
        url = raw.get("url")
        if not url:
            log.debug("Skipped — missing URL")
            self.stats["skipped"] += 1
            return

        company_id  = self._get_or_create_company(raw.get("company"))
        location_id = self._get_or_create_location(raw.get("location"))

        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO jobs (
                    source, url, title, title_clean,
                    company_id, location_id,
                    contract_type, raw_salary_text
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (url) DO NOTHING
                """,
                (
                    raw.get("source"),
                    url,
                    raw.get("title"),
                    clean_title(raw.get("title")),
                    company_id,
                    location_id,
                    normalize_contract(raw.get("contract_type")),
                    raw.get("raw_salary_text"),
                ),
            )
            if cur.rowcount == 1:
                self.stats["inserted"] += 1
            else:
                self.stats["skipped"] += 1

    def _get_or_create_company(self, name: str | None) -> int | None:
        """
        Return the company_id for the given name.
        Creates the company if it does not exist yet.
        """
        if not name:
            return None

        slug = slugify(name)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT id FROM companies WHERE slug = %s", (slug,)
            )
            row = cur.fetchone()
            if row:
                return row[0]

            cur.execute(
                "INSERT INTO companies (name, slug) VALUES (%s, %s) RETURNING id",
                (name.strip(), slug),
            )
            return cur.fetchone()[0]

    def _get_or_create_location(self, raw: str | None) -> int | None:
        """
        Return the location_id for the given raw string.
        Creates the location if it does not exist yet.
        """
        if not raw:
            return None

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT id FROM locations WHERE raw = %s", (raw,)
            )
            row = cur.fetchone()
            if row:
                return row[0]

            parsed = parse_location(raw)
            cur.execute(
                """
                INSERT INTO locations (raw, city, department)
                VALUES (%s, %s, %s)
                ON CONFLICT (raw) DO UPDATE SET raw = EXCLUDED.raw
                RETURNING id
                """,
                (raw, parsed["city"], parsed["department"]),
            )
            return cur.fetchone()[0]