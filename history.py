import json
from contextlib import closing
from datetime import datetime, timedelta, timezone

import streamlit as st

from db import connect

IST = timezone(timedelta(hours=5, minutes=30))


def _connect():
    return connect(
        "meetings",
        "id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, created_at TEXT, "
        "transcript TEXT, result TEXT, completed TEXT",
    )


def save_meeting(result, transcript):
    with closing(_connect()) as db, db:
        cursor = db.execute(
            "INSERT INTO meetings (username, created_at, transcript, result, completed) "
            "VALUES (?, ?, ?, ?, '{}') RETURNING id",
            (
                st.session_state.user,
                datetime.now(IST).strftime("%d %b %Y, %H:%M"),
                transcript,
                json.dumps(result),
            ),
        )
        st.session_state.meeting_id = cursor.fetchone()[0]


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

    render_pending()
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


def _mark_done(places):
    with closing(_connect()) as db, db:
        for meeting_id, index in places:
            row = db.execute(
                "SELECT completed FROM meetings WHERE id = ? AND username = ?",
                (meeting_id, st.session_state.user),
            ).fetchone()
            if row:
                completed = json.loads(row[0])
                completed[str(index)] = True
                db.execute(
                    "UPDATE meetings SET completed = ? WHERE id = ?",
                    (json.dumps(completed), meeting_id),
                )


def render_pending():
    """Unfinished tasks from meetings older than the one on screen."""
    current = st.session_state.get("meeting_id") or float("inf")
    with closing(_connect()) as db:
        rows = db.execute(
            "SELECT id, created_at, result, completed FROM meetings "
            "WHERE username = ? ORDER BY id",
            (st.session_state.user,),
        ).fetchall()

    tasks = {}
    for meeting_id, created_at, result, completed in rows:
        if meeting_id >= current:
            continue
        done = json.loads(completed)
        for index, task in enumerate(json.loads(result).get("action_items") or []):
            if not isinstance(task, dict):
                continue
            key = (str(task.get("owner")).casefold(), str(task.get("task")).casefold())
            places = tasks.get(key, {}).get("places", []) + [(meeting_id, index)]
            tasks[key] = {"task": task, "date": created_at, "places": places,
                          "done": done.get(str(index), False)}

    pending = [t for t in tasks.values() if not t["done"]]
    with st.expander(f"Still pending ({len(pending)})"):
        if not pending:
            st.caption("No pending tasks from earlier meetings.")
        for item in pending:
            task = item["task"]
            meeting_id, index = item["places"][-1]
            st.checkbox(
                f"{task.get('owner', 'Unassigned')}: {task.get('task', 'Task')}",
                key=f"pending_{meeting_id}_{index}",
                help=f"From {item['date']}",
                on_change=_mark_done,
                args=(item["places"],),
            )