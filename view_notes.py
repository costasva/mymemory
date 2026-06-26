"""MyMemory — view and search saved notes."""

from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

from db import TABLE_NAME, get_connection

st.title("📒 View Notes")

RECENT_LIMIT = 10

if "searching" not in st.session_state:
    st.session_state.searching = False


def browser_tz() -> ZoneInfo | None:
    """Return the browser's timezone, if Streamlit reported one."""
    tz = getattr(st.context, "timezone", None)
    if not tz:
        return None
    try:
        return ZoneInfo(tz)
    except Exception:
        return None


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
    tz = browser_tz()

    def fmt(created_at):
        if not created_at:
            return ""
        # created_at is timezone-aware (UTC) from the timestamptz column;
        # convert to the browser's local timezone for display.
        local = created_at.astimezone(tz) if tz else created_at
        return local.strftime("%Y-%m-%d %H:%M")

    return pd.DataFrame(
        [
            {
                "Date": fmt(created_at),
                "Note": body,
                "Keywords": ", ".join(keywords) if keywords else "",
            }
            for created_at, body, keywords in rows
        ]
    )


def start_search() -> None:
    if st.session_state.txt.strip() or st.session_state.kw.strip():
        st.session_state.searching = True


def reset_search() -> None:
    st.session_state.txt = ""
    st.session_state.kw = ""
    st.session_state.searching = False


with st.form("search_form"):
    col1, col2 = st.columns(2)
    # Order matches the table below: note text, then keywords.
    text = col1.text_input("Search in note text", key="txt")
    keyword = col2.text_input("Search by keyword", key="kw")

    bcol1, bcol2 = st.columns(2)
    do_search = bcol1.form_submit_button(
        "Search", type="primary", on_click=start_search
    )
    bcol2.form_submit_button(
        "Reset",
        disabled=not st.session_state.searching,
        on_click=reset_search,
    )

if st.session_state.searching and (text.strip() or keyword.strip()):
    rows = search(keyword, text)
    st.caption(f"{len(rows)} matching note(s)")
else:
    rows = fetch_recent()
    st.caption(f"Showing the {RECENT_LIMIT} most recent notes")

if rows:
    # st.table renders a static HTML table whose cells wrap long text onto
    # multiple lines, unlike st.dataframe which truncates to a single line.
    st.table(to_dataframe(rows).style.hide(axis="index"))
else:
    st.info("No notes to show yet.")
