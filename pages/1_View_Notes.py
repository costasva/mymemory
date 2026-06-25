"""MyMemory — view and search saved notes."""

import pandas as pd
import streamlit as st

from db import TABLE_NAME, get_connection

st.set_page_config(page_title="View Notes — MyMemory", page_icon="📒")

st.title("📒 View Notes")

RECENT_LIMIT = 10


def fetch_recent(limit: int = RECENT_LIMIT) -> list[tuple]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT created_at, body, keywords FROM {TABLE_NAME} "
                "ORDER BY created_at DESC LIMIT %s",
                (limit,),
            )
            return cur.fetchall()


def search(keyword: str, text: str) -> list[tuple]:
    """Return all notes matching the given keyword and/or body text.

    Both searches are case-insensitive. Filters are ANDed together; an empty
    filter is ignored.
    """
    clauses = []
    params: list = []

    if keyword.strip():
        clauses.append(
            "EXISTS (SELECT 1 FROM unnest(keywords) k WHERE k ILIKE %s)"
        )
        params.append(f"%{keyword.strip()}%")

    if text.strip():
        clauses.append("body ILIKE %s")
        params.append(f"%{text.strip()}%")

    where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
    sql = (
        f"SELECT created_at, body, keywords FROM {TABLE_NAME}"
        f"{where} ORDER BY created_at DESC"
    )

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()


def to_dataframe(rows: list[tuple]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Date": created_at.strftime("%Y-%m-%d %H:%M")
                if created_at
                else "",
                "Note": body,
                "Keywords": ", ".join(keywords) if keywords else "",
            }
            for created_at, body, keywords in rows
        ]
    )


with st.form("search_form"):
    col1, col2 = st.columns(2)
    keyword = col1.text_input("Search by keyword")
    text = col2.text_input("Search in note text")
    do_search = st.form_submit_button("Search", type="primary")

if do_search and (keyword.strip() or text.strip()):
    rows = search(keyword, text)
    st.caption(f"{len(rows)} matching note(s)")
else:
    rows = fetch_recent()
    st.caption(f"Showing the {RECENT_LIMIT} most recent notes")

if rows:
    st.dataframe(
        to_dataframe(rows),
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("No notes to show yet.")
