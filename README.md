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
- **Login** — a username/password login screen guards the app. A signed cookie
  keeps you logged in across refreshes and after closing/reopening the tab
  (for `AUTH_COOKIE_EXPIRY_DAYS` days). Single dev user; credentials come from
  `.env` / Streamlit secrets, not a database.

## Setup

Dependencies are managed with [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

Configuration lives in `.env` locally (and in Streamlit secrets when deployed):

```
SUPABASE_DB_HOST=...
SUPABASE_DB_PORT=5432
SUPABASE_DB_NAME=postgres
SUPABASE_DB_USER=...
SUPABASE_DB_PASSWORD=...

# Authentication (single dev user)
AUTH_USERNAME=...
AUTH_PASSWORD=...
AUTH_NAME=...                 # display name (optional)
AUTH_COOKIE_NAME=mymemory_auth
AUTH_COOKIE_KEY=...           # long random string used to sign the cookie
AUTH_COOKIE_EXPIRY_DAYS=30
```

> On Streamlit Community Cloud, add these same keys in **Settings → Secrets**
> (TOML format). Keep `AUTH_COOKIE_KEY` stable — changing it invalidates all
> existing login cookies.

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
| `app.py` | Entry point — login gate + page navigation |
| `add_note.py` | Page — save a note |
| `view_notes.py` | Page — view / search notes |
| `auth.py` | Login / session-cookie handling |
| `db.py` | Shared DB connection + keyword helpers |
| `scripts/create_tables.py` | Creates the `notes` table |
| `scripts/backup_db.py` | Backs up the database to local JSON |
