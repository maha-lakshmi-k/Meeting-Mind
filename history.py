import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

import streamlit as st

DB_PATH = Path(__file__).parent / "users.db"
IST = timezone(timedelta(hours=5, minutes=30))


def _connect():
    db = sqlite3.connect(DB_PATH)
    db.execute(
        "CREATE TABLE IF NOT EXISTS meetings ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, created_at TEXT, "
        "transcript TEXT, result TEXT, completed TEXT)"
    )
    return db


def save_meeting(result, transcript):
    with closing(_connect()) as db, db:
        cursor = db.execute(
            "INSERT INTO meetings (username, created_at, transcript, result, completed) "
            "VALUES (?, ?, ?, ?, '{}')",
            (
                st.session_state.user,
                datetime.now(IST).strftime("%d %b %Y, %H:%M"),
                transcript,
                json.dumps(result),
            ),
        )
    st.session_state.meeting_id = cursor.lastrowid


def save_completion():
    s = st.session_state
    with closing(_connect()) as db, db:
        db.execute(
            "UPDATE meetings SET completed = ? WHERE id = ? AND username = ?",
            (json.dumps(s.completed), s.get("meeting_id"), s.user),
        )


def _open(meeting_id):
    s = st.session_state
    with closing(_connect()) as db:
        row = db.execute(
            "SELECT result, completed FROM meetings WHERE id = ? AND username = ?",
            (meeting_id, s.user),
        ).fetchone()
    if row:
        s.result = json.loads(row[0])
        s.completed = {int(k): v for k, v in json.loads(row[1]).items()}
        s.meeting_id = meeting_id
        s.revision += 1
        s.page = "Dashboard"


def render_history():
    with closing(_connect()) as db:
        rows = db.execute(
            "SELECT id, created_at, result FROM meetings "
            "WHERE username = ? ORDER BY id DESC LIMIT 20",
            (st.session_state.user,),
        ).fetchall()

    with st.expander("Previous meetings"):
        if not rows:
            st.caption("No saved meetings yet.")
        for meeting_id, created_at, result in rows:
            summary = str(json.loads(result).get("summary") or "Meeting")
            st.button(
                f"{created_at} · {summary[:30]}",
                key=f"history_{meeting_id}",
                on_click=_open,
                args=(meeting_id,),
                use_container_width=True,
            )