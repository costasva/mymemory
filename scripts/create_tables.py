"""Create the database tables required by MyMemory.

Run once from the repo root (or whenever you need to ensure the schema exists):

    uv run python scripts/create_tables.py
"""

import os
import sys

# Allow importing db.py from the repo root when run as scripts/create_tables.py.
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

from db import TABLE_NAME, get_connection  # noqa: E402

CREATE_TABLE_SQL = f"""
CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
    id          BIGSERIAL PRIMARY KEY,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    body        TEXT NOT NULL,
    keywords    TEXT[] NOT NULL DEFAULT '{{}}'
);
"""

CREATE_INDEX_SQL = f"""
CREATE INDEX IF NOT EXISTS {TABLE_NAME}_created_at_idx
    ON {TABLE_NAME} (created_at DESC);
"""


def main() -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_TABLE_SQL)
            cur.execute(CREATE_INDEX_SQL)
        conn.commit()
    print(f"Table '{TABLE_NAME}' is ready.")


if __name__ == "__main__":
    main()
