"""MyMemory — Streamlit entry point and page navigation."""

import streamlit as st

st.set_page_config(page_title="MyMemory", page_icon="🧠")

add_note = st.Page("add_note.py", title="Add Note", icon="🧠", default=True)
view_notes = st.Page("view_notes.py", title="View Notes", icon="📒")

st.navigation([add_note, view_notes]).run()
