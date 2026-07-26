"""
main.py — CLI entry point for job-market-warehouse.

Usage:
    python -m app.main                         # load all JSON in data/raw/
    python -m app.main --file path/to/f.json   # load a specific file
    python -m app.main --init-db               # initialize schema only
"""

import argparse
import logging
from pathlib import Path

from app.utils.db import get_connection, init_db
from app.loader.loader import JobLoader

log = logging.getLogger(__name__)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Load job JSON files into PostgreSQL",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--file", "-f",
        type=str,
        default=None,
        help="Path to a specific JSON file. Loads all data/raw/*.json if omitted.",
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data/raw",
        help="Directory containing JSON files to load",
    )
    parser.add_argument(
        "--init-db",
        action="store_true",
        help="Initialize database schema then exit",
    )
    return parser.parse_args(argv)


def run(args: argparse.Namespace) -> None:
    """
    Orchestrate the loading pipeline.
    Safe to call from Airflow — no dependency on sys.argv.
    """
    if args.init_db:
        log.info("Initializing database schema...")
        conn = get_connection()
        init_db(conn)
        conn.close()
        log.info("Done")
        return

    loader = JobLoader()
    try:
        if args.file:
            filepath = Path(args.file)
            if not filepath.exists():
                log.error("File not found : %s", filepath)
                return
            stats = loader.load_file(filepath)
        else:
            stats = loader.load_directory(Path(args.data_dir))

        print(f"\n{'─' * 40}")
        print(f"  Inserted : {stats['inserted']}")
        print(f"  Skipped  : {stats['skipped']}")
        print(f"  Errors   : {stats['errors']}")
        print(f"{'─' * 40}\n")

    finally:
        loader.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
    run(parse_args())