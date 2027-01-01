import html

import streamlit as st

COLORS = {"High": "#C2413B", "Medium": "#B7791F", "Low": "#2F855A"}


def _view_actions():
    st.session_state.page = "Action Items"


def show_dashboard():
    s = st.session_state
    d = s.get("result") or {}
    tasks = [t for t in d.get("action_items") or [] if isinstance(t, dict)]
    decisions = d.get("decisions") or []

    # Heading and summary first
    left, right = st.columns([3, 1])
    left.title("Overview")
    right.button("View action items", type="primary", use_container_width=True,
                 on_click=_view_actions)
    with st.container(border=True):
        st.subheader("Meeting summary")
        st.write(d.get("summary") or "No summary available.")

    # What was decided and who needs to act
    left, right = st.columns(2)
    with left, st.container(border=True):
        st.subheader("Decisions")
        for item in decisions:
            st.markdown(f"- {item}")
        if not decisions:
            st.caption("No decisions found.")
    with right, st.container(border=True):
        st.subheader("Who needs to act")
        for task in tasks:
            st.markdown(f"- **{task.get('owner', 'Unassigned')}**: {task.get('task', 'Task')} "
                        f"({task.get('deadline', 'Not specified')})")
        if not tasks:
            st.caption("No action items found.")

    # Charts lower down
    total = len(tasks)
    done = min(sum(bool(v) for v in s.get("completed", {}).values()), total)
    percent = done / total * 100 if total else 0
    st.html(f'<div class="card"><h3>Task completion</h3><p>{done} of {total} tasks completed</p>'
            f'<div class="track"><div style="width:{percent}%"></div></div></div>')

    rows = ""
    for level, color in COLORS.items():
        count = sum(str(t.get("priority", "")).strip().title() == level for t in tasks)
        width = count / total * 100 if total else 0
        rows += (f'<p>{html.escape(level)} priority: {count}</p>'
                 f'<div class="track"><div style="width:{width}%;background:{color}"></div></div>')
    st.html(f'<div class="card"><h3>Task priorities</h3>{rows}</div>')