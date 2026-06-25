"""MyMemory — main page for quickly saving notes."""

import streamlit as st

from db import TABLE_NAME, get_connection, parse_keywords

st.set_page_config(page_title="MyMemory", page_icon="🧠")

st.title("🧠 MyMemory")
st.caption("Jot down a quick note so you don't forget.")


def save_note(body: str, keywords: list[str]) -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"INSERT INTO {TABLE_NAME} (body, keywords) VALUES (%s, %s)",
                (body, keywords),
            )
        conn.commit()


with st.form("note_form", clear_on_submit=True):
    body = st.text_area("Note", height=160, placeholder="What do you want to remember?")
    keywords_raw = st.text_input(
        "Keywords", placeholder="comma, separated, keywords"
    )
    submitted = st.form_submit_button("Save", type="primary")

if submitted:
    note = body.strip()
    if not note:
        st.warning("Please enter some note text before saving.")
    else:
        keywords = parse_keywords(keywords_raw)
        try:
            save_note(note, keywords)
        except Exception as exc:  # surface DB errors to the user
            st.error(f"Could not save note: {exc}")
        else:
            st.success("Note saved!")
            if keywords:
                st.caption("Keywords: " + ", ".join(keywords))
