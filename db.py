"""Shared database utilities for MyMemory.

Loads Supabase Postgres connection settings from the environment (.env) and
exposes helpers to connect and to normalize keywords.
"""

import os

import psycopg2
from dotenv import load_dotenv

load_dotenv()

TABLE_NAME = "notes"


def get_connection():
    """Open a new psycopg2 connection to the Supabase Postgres database."""
    return psycopg2.connect(
        host=os.environ["SUPABASE_DB_HOST"],
        port=os.environ.get("SUPABASE_DB_PORT", "5432"),
        dbname=os.environ["SUPABASE_DB_NAME"],
        user=os.environ["SUPABASE_DB_USER"],
        password=os.environ["SUPABASE_DB_PASSWORD"],
    )


def clean_keyword(keyword: str) -> str:
    """Normalize a single keyword.

    - strip leading/trailing whitespace
    - collapse internal whitespace to a single space
    - capitalize the first letter (rest left as typed)
    """
    collapsed = " ".join(keyword.split())
    if not collapsed:
        return ""
    return collapsed[0].upper() + collapsed[1:]


def parse_keywords(raw: str) -> list[str]:
    """Turn a comma-separated string into a cleaned, de-duplicated keyword list."""
    seen: list[str] = []
    for part in raw.split(","):
        cleaned = clean_keyword(part)
        if cleaned and cleaned not in seen:
            seen.append(cleaned)
    return seen
