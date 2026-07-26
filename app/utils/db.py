"""
db.py — PostgreSQL connection.

Connection parameters are read from environment variables.
Never hardcode credentials in the code.
"""

import os
import logging
import psycopg2

log = logging.getLogger(__name__)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "job_market"),
    "user": os.getenv("DB_USER", "jma_user"),
    "password": os.getenv("DB_PASSWORD", "jma_password"),
}


def get_connection():
    """
    Open and return a psycopg2 connection.
    Caller is responsible for closing it.
    """
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        log.debug(
            "Connected to PostgreSQL — %s:%s/%s",
            DB_CONFIG["host"],
            DB_CONFIG["port"],
            DB_CONFIG["dbname"],
        )
        return conn
    except psycopg2.OperationalError as exc:
        log.error("Failed to connect to PostgreSQL : %s", exc)
        raise


def init_db(conn) -> None:
    """
    Run 01_schema.sql against the connected database.
    Safe to run multiple times — uses IF NOT EXISTS.
    """
    sql_path = os.path.join(
        os.path.dirname(__file__), "..", "..", "sql", "01_schema.sql"
    )

    with conn.cursor() as cur:
        with open(sql_path, encoding="utf-8") as f:
            cur.execute(f.read())

    conn.commit()
    log.info("Database initialized")
