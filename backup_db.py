"""Back up the MyMemory database to a local JSON file.

Run:

    uv run python backup_db.py

Writes a timestamped file into the ./backups directory.
"""

import json
import os
from datetime import datetime, timezone

from db import TABLE_NAME, get_connection

BACKUP_DIR = "backups"


def main() -> None:
    os.makedirs(BACKUP_DIR, exist_ok=True)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT id, created_at, body, keywords FROM {TABLE_NAME} "
                "ORDER BY id"
            )
            rows = cur.fetchall()

    records = [
        {
            "id": row[0],
            "created_at": row[1].isoformat() if row[1] else None,
            "body": row[2],
            "keywords": row[3],
        }
        for row in rows
    ]

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    path = os.path.join(BACKUP_DIR, f"{TABLE_NAME}_backup_{stamp}.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(records, fh, indent=2, ensure_ascii=False)

    print(f"Backed up {len(records)} record(s) to {path}")


if __name__ == "__main__":
    main()
