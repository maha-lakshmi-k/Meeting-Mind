import hashlib
import hmac
import os
import sqlite3
from contextlib import closing
from pathlib import Path

import streamlit as st

DB_PATH = Path(__file__).parent / "users.db"


def _connect():
    db = sqlite3.connect(DB_PATH)
    db.execute(
        "CREATE TABLE IF NOT EXISTS users "
        "(username TEXT PRIMARY KEY, salt BLOB, password_hash BLOB)"
    )
    return db


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


def _sign_up(username, password):
    salt = os.urandom(16)
    try:
        with closing(_connect()) as db, db:
            db.execute(
                "INSERT INTO users VALUES (?, ?, ?)",
                (username, salt, _hash(password, salt)),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def _sign_in(username, password):
    with closing(_connect()) as db:
        row = db.execute(
            "SELECT salt, password_hash FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    return bool(row) and hmac.compare_digest(_hash(password, row[0]), row[1])


LOGIN_CSS = """
<style>
[data-testid="stSidebar"] { display: none; }
[data-testid="stMainBlockContainer"] { max-width: 940px !important; }
.st-key-auth_shell {
    background: #FFFFFF; border-radius: 24px; overflow: hidden;
    box-shadow: 0 24px 60px rgba(23, 55, 43, 0.16);
}
.st-key-auth_shell [data-testid="stHorizontalBlock"] { gap: 0; align-items: stretch; }
.st-key-auth_side {
    position: relative; overflow: hidden; min-height: 540px; height: 100%;
    justify-content: center; text-align: center; padding: 40px 48px 40px 32px;
    background: linear-gradient(160deg, #17372B, #2E6B4B);
    border-radius: 0 45% 45% 0 / 0 50% 50% 0;
}
/* speech-bubble shapes */
.st-key-auth_side::before, .st-key-auth_side::after {
    content: ""; position: absolute; background: rgba(214, 233, 173, 0.13);
    border-radius: 50% 50% 50% 6px;
}
.st-key-auth_side::before { width: 190px; height: 170px; top: -50px; left: -40px; }
.st-key-auth_side::after { width: 130px; height: 115px; bottom: 30px; left: 24px; }
.side { position: relative; z-index: 1; }
.side .logo {
    width: 68px; height: 60px; margin: 0 auto 12px; display: grid; place-items: center;
    background: #FFFFFF; color: #17372B; font-weight: 700; font-size: 22px;
    border-radius: 50% 50% 50% 8px;
}
.side .name { color: #D6E9AD; font-weight: 600; }
.side .title { color: #FFFFFF; font-size: 30px; font-weight: 700; margin: 28px 0 8px; }
.side .text { color: #E1EBDF; }
.st-key-auth_side button {
    position: relative; z-index: 1; background: transparent !important;
    border: 1px solid #FFFFFF !important; border-radius: 99px !important;
}
.st-key-auth_side button p { color: #FFFFFF !important; }
.st-key-auth_main { padding: 110px 44px 40px; }
.welcome { text-align: center; color: #24563E; font-size: 34px; font-weight: 700; }
.hint { text-align: center; color: #53635A; margin-bottom: 12px; }
.st-key-auth_main [data-testid="stForm"] { border: none; padding: 0; }
.st-key-auth_main [data-baseweb="input"],
.st-key-auth_main [data-baseweb="base-input"] {
    background: #E4EFDF !important; border-color: transparent; border-radius: 99px;
}
.st-key-auth_main input { background: transparent !important; padding-left: 18px; }
.st-key-auth_main [data-testid="stFormSubmitButton"] { display: flex; justify-content: center; width: 100%; }
.st-key-auth_main [data-testid="stFormSubmitButton"] button {
    background: #24563E !important; border: none !important;
    border-radius: 99px !important; min-width: 180px;
}
.st-key-auth_main [data-testid="stFormSubmitButton"] button p { color: #FFFFFF !important; }
@media (max-width: 640px) {
    .st-key-auth_side { min-height: 0; padding: 32px 24px 48px; border-radius: 0 0 50% 50% / 0 0 18% 18%; }
    .st-key-auth_main { padding: 24px; }
}
.stApp { background: linear-gradient(135deg, #F7F6F0, #E5EDE1); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMain"] { justify-content: center; align-items: center; }
[data-testid="stMainBlockContainer"] {
    min-height: 100vh; display: flex; flex-direction: column;
    justify-content: center; margin: auto; padding: 24px !important;
}
[data-testid="stMainBlockContainer"] > div { flex: 0 0 auto; }
.st-key-auth_shell { position: relative; z-index: 1; }
.bubbles { position: fixed; inset: 0; overflow: hidden; pointer-events: none; z-index: 0; }
.bubbles i {
    position: absolute; bottom: -160px; background: rgba(36, 86, 62, 0.14);
    border-radius: 50% 50% 50% 8px; animation: rise 18s linear infinite;
}
.bubbles i:nth-child(1) { left: 5%;  width: 90px;  height: 80px; }
.bubbles i:nth-child(2) { left: 18%; width: 45px;  height: 40px; animation-duration: 14s; animation-delay: -6s; }
.bubbles i:nth-child(3) { left: 38%; width: 60px;  height: 52px; animation-duration: 22s; animation-delay: -12s; }
.bubbles i:nth-child(4) { left: 62%; width: 35px;  height: 32px; animation-duration: 16s; animation-delay: -3s; }
.bubbles i:nth-child(5) { left: 78%; width: 110px; height: 96px; animation-duration: 24s; animation-delay: -9s; }
.bubbles i:nth-child(6) { left: 91%; width: 55px;  height: 48px; animation-duration: 15s; animation-delay: -11s; }
@keyframes rise { to { transform: translateY(-120vh) rotate(25deg); } }
@media (prefers-reduced-motion: reduce) { .bubbles { display: none; } }
</style>
"""


def _switch_mode():
    s = st.session_state
    s.auth_mode = "Sign Up" if s.auth_mode == "Sign In" else "Sign In"


def require_login():
    if st.session_state.get("user"):
        if st.sidebar.button("Logout"):
            st.session_state.clear()
            st.rerun()
        return

    st.session_state.setdefault("auth_mode", "Sign In")
    mode = st.session_state.auth_mode
    signing_in = mode == "Sign In"

    st.markdown(LOGIN_CSS + '<div class="bubbles">' + "<i></i>" * 6 + "</div>",
                unsafe_allow_html=True)
    title = "Welcome Back!" if signing_in else "Hello!"
    text = ("Your decisions and action items are waiting."
            if signing_in else "Already have an account? Sign in to continue.")

    with st.container(key="auth_shell"):
        side, main = st.columns(2)

        with side, st.container(key="auth_side"):
            st.markdown(
                f'<div class="side"><div class="logo">MM</div><div class="name">Meeting Mind</div>'
                f'<div class="title">{title}</div><p class="text">{text}</p></div>',
                unsafe_allow_html=True,
            )
            st.button("Create account" if signing_in else "Sign in",
                      on_click=_switch_mode, use_container_width=True)

        with main, st.container(key="auth_main"):
            st.markdown(
                f'<div class="welcome">{"Welcome" if signing_in else "Create account"}</div>'
                f'<div class="hint">{"Sign in to continue" if signing_in else "Password needs 8+ characters"}</div>',
                unsafe_allow_html=True,
            )
            with st.form("auth"):
                username = st.text_input("Username", placeholder="Username",
                                         label_visibility="collapsed").strip().lower()
                password = st.text_input("Password", type="password", placeholder="Password",
                                         label_visibility="collapsed")
                submitted = st.form_submit_button("Log in" if signing_in else "Sign up")

            if submitted:
                if not username or len(password) < 8:
                    st.error("Enter a username and a password of 8+ characters.")
                elif not signing_in:
                    if _sign_up(username, password):
                        st.success("Account created. Now sign in.")
                    else:
                        st.error("Username already exists.")
                elif _sign_in(username, password):
                    st.session_state.user = username
                    st.rerun()
                else:
                    st.error("Wrong username or password.")

    st.stop()