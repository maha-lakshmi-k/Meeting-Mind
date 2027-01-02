import html
import io
import json
import tempfile
from pathlib import Path

import streamlit as st

from auth import require_login
from dashboard import show_dashboard
from extract import extract_meeting_info
from history import render_history, save_completion, save_meeting


# ------------------------------------------------------------
# App setup
# ------------------------------------------------------------

st.set_page_config(page_title="Meeting Mind", layout="wide")

CSS_PATH = Path(__file__).resolve().parent / "frontend" / "styles.css"

if CSS_PATH.is_file():
    st.markdown(
        f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True,
    )

require_login()

s = st.session_state

for key, default in {
    "members": [],
    "result": None,
    "transcript": "",
    "page": "Meeting Input",
    "revision": 0,
    "completed": {},
}.items():
    if key not in s:
        s[key] = default


# ------------------------------------------------------------
# Shared helpers
# ------------------------------------------------------------

def navigate(page):
    s.page = page
    st.rerun()


def display_text(value):
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, indent=2)
    return "" if value is None else str(value)


def show_panel(title, content):
    title = html.escape(display_text(title))
    content = html.escape(display_text(content))

    st.markdown(
        f"""
        <div class="result-panel">
            <h3>{title}</h3>
            <p>{content}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------
# Sidebar
# ------------------------------------------------------------

def nav_button(page, label=None):
    if st.button(
        label or page,
        key=f"nav_{page}",
        type="primary" if s.page == page else "secondary",
        use_container_width=True,
    ):
        navigate(page)


def render_sidebar():
    with st.sidebar:
        st.markdown("## Meeting Mind")
        st.caption("MEETING WORKSPACE")

        nav_button("Meeting Input", "New meeting")

        if s.result is not None:
            st.divider()
            st.caption("MEETING RESULTS")

            for page, label in [
                ("Dashboard", "Overview"),
                ("Summary", "Summary"),
                ("Action Items", "Action items"),
                ("Decisions", "Decisions"),
                ("Reports", "Reports"),
            ]:
                nav_button(page, label)

            extra_pages = ("Team Work", "Feedback", "Questions", "Recommendations")
            with st.expander("More results", expanded=s.page in extra_pages):
                for page in extra_pages:
                    nav_button(page)

        st.divider()

        render_history()

        with st.expander("Team settings"):
            st.caption("Optionally add names to help identify task owners.")

            with st.form("add_member", clear_on_submit=True):
                name = st.text_input("Member name", placeholder="Enter a name")
                submitted = st.form_submit_button("Add member")

            if submitted:
                name = name.strip()
                existing = {member.casefold() for member in s.members}

                if not name:
                    st.info("Enter a name first.")
                elif name.casefold() in existing:
                    st.info("That member is already listed.")
                else:
                    s.members.append(name)

            for index, member in enumerate(s.members):
                name_col, remove_col = st.columns([4, 1])
                name_col.text(member)
                if remove_col.button(
                    "×",
                    key=f"remove_member_{index}",
                    help=f"Remove {member}",
                ):
                    s.members.remove(member)
                    st.rerun()


# ------------------------------------------------------------
# Audio transcription
# ------------------------------------------------------------

@st.cache_resource
def load_whisper():
    import whisper

    return whisper.load_model("base")


def transcribe_audio(audio):
    suffix = Path(audio.name).suffix or ".wav"
    audio_path = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
            audio_path = Path(temp.name)
            temp.write(audio.getvalue())

        result = load_whisper().transcribe(str(audio_path), fp16=False)
        return result.get("text", "").strip()
    finally:
        if audio_path is not None:
            audio_path.unlink(missing_ok=True)


def reset_audio_review():
    s.pop("audio_review_mode", None)


# ------------------------------------------------------------
# New meeting
# ------------------------------------------------------------

def render_meeting_input():
    st.markdown(
        """
        <div class="mm-intro">
            <div class="mm-kicker">MEETING MIND / WORKSPACE</div>
            <h1>New meeting</h1>
            <p>Turn a meeting transcript or recording into a summary,
            decisions, and action items.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True, key="meeting_input_card"):
        st.subheader("Add meeting content")

        mode = st.radio(
            "Input method",
            ("Paste transcript", "Upload audio", "Record audio"),
            horizontal=True,
            key="meeting_input_mode",
            on_change=reset_audio_review,
        )

        audio = None

        if mode == "Upload audio":
            audio = st.file_uploader(
                "Meeting audio",
               type=["wav", "mp3", "m4a", "ogg", "webm", "mp4", "mov", "mkv"],
                key="meeting_upload",
                on_change=reset_audio_review,
            )
        elif mode == "Record audio":
            audio = st.audio_input(
                "Meeting recording",
                key="meeting_recording",
                on_change=reset_audio_review,
            )

        if mode != "Paste transcript":
            if audio is None:
                st.caption("Add a recording to continue.")
                return

            if s.get("audio_review_mode") != mode:
                if not st.button("Transcribe audio", type="primary"):
                    return

                try:
                    with st.spinner("Transcribing the recording…"):
                        draft = transcribe_audio(audio)
                except Exception:
                    st.error(
                        "The recording couldn’t be transcribed. "
                        "Try another recording or paste a transcript."
                    )
                    return

                if not draft:
                    st.warning("No speech was detected in this recording.")
                    return

                s.transcript = draft
                s["editor"] = draft
                s.audio_review_mode = mode
                st.rerun()

            st.caption("Review the transcript and correct any names or dates.")

        if "editor" not in s:
            s["editor"] = s.transcript

        s.transcript = st.text_area(
            "Meeting transcript",
            key="editor",
            height=240,
            placeholder="Paste the meeting conversation here…",
        )
        transcript = s.transcript.strip()

        st.caption(
            "When you analyze, the transcript and any team names you "
            "entered are sent to Groq."
        )

        if not st.button(
            "Analyze meeting",
            type="primary",
            disabled=not transcript,
        ):
            return

        try:
            with st.spinner("Preparing your meeting brief…"):
                result = extract_meeting_info(transcript, list(s.members))
                if not isinstance(result, dict):
                    raise ValueError("Expected a meeting analysis object.")
        except Exception:
            st.error(
                "Analysis didn’t finish. Your transcript is still here, "
                "so you can try again."
            )
            return

        s.result = result
        s.revision += 1
        s.completed = {}
        reset_audio_review()
        save_meeting(result, transcript)
        navigate("Dashboard")


# ------------------------------------------------------------
# Results views
# ------------------------------------------------------------

def get_tasks(result):
    items = result.get("action_items")
    if not isinstance(items, list):
        return []

    # Keep the original indexes for completion tracking.
    return [
        (index, task)
        for index, task in enumerate(items)
        if isinstance(task, dict)
    ]


def save_task_completion(task_index, widget_key):
    s.completed[task_index] = bool(s[widget_key])
    save_completion()


def render_action_items(tasks):
    if not tasks:
        st.info("No action items were found in this meeting.")
        return

    completed_count = sum(
        bool(s.completed.get(index, False)) for index, _ in tasks
    )
    st.progress(
        completed_count / len(tasks),
        text=f"{completed_count} of {len(tasks)} tasks complete",
    )

    for index, task in tasks:
        with st.container(border=True):
            st.subheader(str(task.get("task") or "Untitled task"))

            owner_col, due_col, priority_col = st.columns(3)
            owner_col.caption("Owner")
            owner_col.text(str(task.get("owner") or "Unassigned"))
            due_col.caption("Due date")
            due_col.text(str(task.get("deadline") or "Not specified"))
            priority_col.caption("Priority")
            priority_col.text(str(task.get("priority") or "Unspecified"))

            if task.get("priority_reason"):
                st.caption(str(task["priority_reason"]))

            widget_key = f"task_{s.revision}_{index}"
            if widget_key not in s:
                s[widget_key] = bool(s.completed.get(index, False))

            st.checkbox(
                "Mark as completed",
                key=widget_key,
                on_change=save_task_completion,
                args=(index, widget_key),
            )


def render_team_work(work):
    if not isinstance(work, dict) or not work:
        st.info("No team work was identified in this meeting.")
        return

    for member, assignments in work.items():
        with st.container(border=True):
            st.subheader(str(member))

            if not isinstance(assignments, list):
                st.text(display_text(assignments))
            elif not assignments:
                st.caption("No assigned work.")
            else:
                for assignment in assignments:
                    if isinstance(assignment, dict):
                        st.text(str(assignment.get("detail") or "Task"))
                        deadline = assignment.get("deadline") or "Not specified"
                        st.caption(f"Deadline: {deadline}")
                    else:
                        st.text(display_text(assignment))


def render_feedback(feedback):
    if not feedback:
        st.info("No feedback is available for this meeting.")
    elif isinstance(feedback, dict):
        for member, message in feedback.items():
            show_panel(member, message)
    else:
        show_panel("Team feedback", feedback)


def render_result_list(page, items):
    singular = {
        "Decisions": "Decision",
        "Questions": "Question",
        "Recommendations": "Recommendation",
    }[page]

    if not items:
        st.info(f"No {page.lower()} were found in this meeting.")
    elif isinstance(items, list):
        for index, item in enumerate(items, start=1):
            show_panel(f"{singular} {index}", item)
    else:
        show_panel(page, items)


# ------------------------------------------------------------
# Report downloads
# ------------------------------------------------------------

def add_word_content(document, value):
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                add_word_content(document, item)
                document.add_paragraph()
            else:
                document.add_paragraph(display_text(item), style="List Bullet")
    elif isinstance(value, dict):
        for key, item in value.items():
            label = str(key).replace("_", " ").capitalize()
            if isinstance(item, (dict, list)):
                document.add_paragraph(label)
                add_word_content(document, item)
            else:
                document.add_paragraph(f"{label}: {display_text(item)}")
    else:
        document.add_paragraph(display_text(value))


def render_reports(result, tasks):
    st.write("Download the meeting analysis and current task completion totals.")

    report = {
        **result,
        "task_completion": {
            "completed": sum(bool(s.completed.get(i, False)) for i, _ in tasks),
            "total": len(tasks),
        },
    }

    json_col, word_col = st.columns(2)

    with json_col:
        with st.container(border=True):
            st.subheader("JSON report")
            st.caption("Structured data for spreadsheets and other systems.")
            st.download_button(
                "Download JSON",
                data=json.dumps(report, ensure_ascii=False, indent=2),
                file_name="meeting_report.json",
                mime="application/json",
                use_container_width=True,
            )

    with word_col:
        with st.container(border=True):
            st.subheader("Word report")
            st.caption("An editable document to review and share.")

            try:
                from docx import Document
            except ImportError:
                st.info("Install python-docx to enable Word downloads.")
                return

            document = Document()
            document.add_heading("Meeting Mind Report", level=0)

            for key, value in report.items():
                document.add_heading(key.replace("_", " ").title(), level=1)
                add_word_content(document, value)

            buffer = io.BytesIO()
            document.save(buffer)

            st.download_button(
                "Download Word report",
                data=buffer.getvalue(),
                file_name="meeting_report.docx",
                mime=(
                    "application/vnd.openxmlformats-officedocument"
                    ".wordprocessingml.document"
                ),
                use_container_width=True,
            )


# ------------------------------------------------------------
# Page routing
# ------------------------------------------------------------

def render_results():
    result = s.result
    page = s.page

    if page == "Dashboard":
        show_dashboard()
        return

    page_title = {
        "Action Items": "Action items",
        "Team Work": "Team work",
    }.get(page, page)

    st.title(page_title)

    if page == "Summary":
        show_panel("Meeting summary", result.get("summary") or "No summary available.")
    elif page == "Action Items":
        render_action_items(get_tasks(result))
    elif page == "Team Work":
        render_team_work(result.get("member_work"))
    elif page == "Feedback":
        render_feedback(result.get("member_feedback"))
    elif page in {"Decisions", "Questions", "Recommendations"}:
        render_result_list(page, result.get(page.lower()))
    elif page == "Reports":
        render_reports(result, get_tasks(result))
    else:
        navigate("Dashboard")


render_sidebar()

if s.page == "Meeting Input" or s.result is None:
    render_meeting_input()
else:
    render_results()
