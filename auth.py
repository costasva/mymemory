"""Authentication for MyMemory.

Single-user login for development: credentials come from the environment
(.env) or Streamlit secrets, not a database. A signed cookie keeps the session
open across page refreshes and after the tab is closed and reopened.
"""

import streamlit as st
import streamlit_authenticator as stauth

from db import get_setting


def _build_authenticator() -> stauth.Authenticate:
    username = get_setting("AUTH_USERNAME")
    password = get_setting("AUTH_PASSWORD")
    name = get_setting("AUTH_NAME", username)

    credentials = {
        "usernames": {
            username: {
                "name": name,
                # Plaintext here; Authenticate(auto_hash=True) bcrypt-hashes it.
                "password": password,
            }
        }
    }

    return stauth.Authenticate(
        credentials,
        get_setting("AUTH_COOKIE_NAME", "mymemory_auth"),
        get_setting("AUTH_COOKIE_KEY"),
        float(get_setting("AUTH_COOKIE_EXPIRY_DAYS", "30")),
    )


def require_login() -> stauth.Authenticate:
    """Render the login form and stop the app unless the user is authenticated.

    Returns the authenticator so the caller can render a logout button.
    The cookie set by streamlit-authenticator restores the session on refresh
    or when the tab is reopened, until it expires.
    """
    authenticator = _build_authenticator()
    authenticator.login(location="main")

    status = st.session_state.get("authentication_status")
    if status is False:
        st.error("Username or password is incorrect.")
        st.stop()
    elif status is None:
        st.info("Please log in to continue.")
        st.stop()

    return authenticator
