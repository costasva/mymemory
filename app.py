"""MyMemory — Streamlit entry point, authentication, and page navigation."""

import streamlit as st

from auth import require_login

st.set_page_config(page_title="MyMemory", page_icon="🧠")

# Gate the whole app: shows a login screen and stops here until authenticated.
authenticator = require_login()

with st.sidebar:
    st.caption(f"Signed in as {st.session_state.get('name')}")
    authenticator.logout("Log out", location="sidebar")

add_note = st.Page("add_note.py", title="Add Note", icon="🧠", default=True)
view_notes = st.Page("view_notes.py", title="View Notes", icon="📒")

st.navigation([add_note, view_notes]).run()
