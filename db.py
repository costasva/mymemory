"""Shared database utilities for MyMemory.

Reads Supabase Postgres connection settings from, in order of precedence:
  1. environment variables (loaded from a local .env via python-dotenv)
  2. Streamlit secrets (st.secrets) when running on Streamlit Cloud

This lets the same code run locally and on Streamlit Community Cloud.
"""

import os

import psycopg2
from dotenv import load_dotenv

load_dotenv()

TABLE_NAME = "notes"


def get_setting(name: str, default: str | None = None) -> str:
    """Look up a config value from env vars first, then Streamlit secrets."""
    if name in os.environ:
        return os.environ[name]

    # Import lazily so the CLI scripts (create_tables/backup_db) don't depend
    # on Streamlit, and so this works outside a Streamlit runtime.
    try:
        import streamlit as st

        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass

    if default is not None:
        return default
    raise KeyError(f"Missing required setting: {name}")


def get_connection():
    """Open a new psycopg2 connection to the Supabase Postgres database."""
    return psycopg2.connect(
        host=get_setting("SUPABASE_DB_HOST"),
        port=get_setting("SUPABASE_DB_PORT", "5432"),
        dbname=get_setting("SUPABASE_DB_NAME"),
        user=get_setting("SUPABASE_DB_USER"),
        password=get_setting("SUPABASE_DB_PASSWORD"),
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
