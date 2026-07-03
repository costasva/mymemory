# MyMemory

A simple Streamlit app for taking quick notes (with keywords) backed by a
Supabase Postgres database.

## Features

- **Save page** — a note text box, a comma-separated keywords box, and a Save button.
- **View Notes page** — shows the 10 most recent notes in a grid, with
  case-insensitive search by keyword and by note text.
- Keywords are normalized on save: trimmed, internal whitespace collapsed to a
  single space, first letter capitalized, duplicates removed.
- Every note is stored with its date/time.

## Setup

Dependencies are managed with [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

Database credentials live in `.env` (already populated from your Supabase info):

```
SUPABASE_DB_HOST=...
SUPABASE_DB_PORT=5432
SUPABASE_DB_NAME=postgres
SUPABASE_DB_USER=...
SUPABASE_DB_PASSWORD=...
```

## Create the database table

```bash
uv run python scripts/create_tables.py
```

## Run the app

```bash
uv run streamlit run app.py
```

## Back up the database

Writes a timestamped JSON file into `./backups`:

```bash
uv run python scripts/backup_db.py
```

## Files

| File | Purpose |
|------|---------|
| `app.py` | Main page — save a note |
| `pages/1_View_Notes.py` | View / search notes |
| `db.py` | Shared DB connection + keyword helpers |
| `scripts/create_tables.py` | Creates the `notes` table |
| `scripts/backup_db.py` | Backs up the database to local JSON |
