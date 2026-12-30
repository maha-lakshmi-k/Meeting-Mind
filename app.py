import streamlit as st
import json
import os
import tempfile
import io
import html

from pathlib import Path
from extract import extract_meeting_info


# =========================
# PAGE CONFIGURATION
# =========================

st.set_page_config(
    page_title="Meeting Mind",
    page_icon="M",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================
# PROFESSIONAL UI DESIGN
# =========================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* MAIN BACKGROUND */

.stApp {
    background: #F5F3ED;
}

[data-testid="stMainBlockContainer"] {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(
        165deg, #101A40, #172F76
    );
    border-right: 1px solid #344D94;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label {
    color: #F5F0E5 !important;
}

/* SIDEBAR BUTTONS */

[data-testid="stSidebar"] .stButton button {
    background: #233B80 !important;
    border: 1px solid #40579B !important;
    border-radius: 10px;
    min-height: 44px;
    transition: all 0.25s ease;
}

[data-testid="stSidebar"] .stButton button p,
[data-testid="stSidebar"] .stButton button span {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: #3654A5 !important;
    transform: translateX(3px);
}

/* ACTIVE NAVIGATION */

[data-testid="stSidebar"] .stButton button[kind="primary"] {
    background: #F1E8D5 !important;
    border: 1px solid #F1E8D5 !important;
}

[data-testid="stSidebar"] .stButton button[kind="primary"] p,
[data-testid="stSidebar"] .stButton button[kind="primary"] span {
    color: #172D68 !important;
    -webkit-text-fill-color: #172D68 !important;
}

/* MAIN WORKSPACE TEXT */

[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3 {
    color: #172D68 !important;
}

[data-testid="stMain"] p,
[data-testid="stMain"] label,
[data-testid="stMain"] label p {
    color: #26385C !important;
    -webkit-text-fill-color: #26385C !important;
}

/* INPUT FIELDS */

[data-testid="stTextArea"] textarea,
[data-testid="stTextInput"] input {
    background: #FFFFFF !important;
    color: #18284B !important;
    -webkit-text-fill-color: #18284B !important;
    border-radius: 12px !important;
}

textarea::placeholder,
input::placeholder {
    color: #78849A !important;
    -webkit-text-fill-color: #78849A !important;
}

/* RADIO OPTIONS */

[data-testid="stRadio"] label p {
    color: #172D68 !important;
    -webkit-text-fill-color: #172D68 !important;
    font-weight: 600 !important;
}

/* MAIN BUTTONS */

[data-testid="stMain"] .stButton button,
[data-testid="stMain"] .stDownloadButton button {
    border-radius: 12px;
    min-height: 46px;
    transition: all 0.25s ease;
}

[data-testid="stMain"] .stButton button[kind="primary"] {
    background: #2546A5 !important;
    border: none !important;
}

[data-testid="stMain"] .stButton button[kind="primary"] p {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

[data-testid="stMain"] .stButton button[kind="secondary"] {
    background: #FFFFFF !important;
    border: 1px solid #D0D7E7 !important;
}

[data-testid="stMain"] .stButton button[kind="secondary"] p {
    color: #203B82 !important;
    -webkit-text-fill-color: #203B82 !important;
}

.stButton button:hover,
.stDownloadButton button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px #233B8025;
}

/* HERO SECTION */

.hero {
    background: linear-gradient(
        120deg, #101D50, #2446A3, #4265C0
    );
    padding: 36px;
    border-radius: 24px;
    position: relative;
    overflow: hidden;
    margin-bottom: 24px;
    animation: fadeUp 0.5s ease;
}

.hero h1 {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    font-size: 44px;
    margin: 8px 0;
}

.hero p {
    color: #E2E8FF !important;
    -webkit-text-fill-color: #E2E8FF !important;
    font-size: 16px;
}

.hero::after {
    content: "";
    position: absolute;
    width: 220px;
    height: 220px;
    right: -40px;
    top: -80px;
    border-radius: 50%;
    border: 1px solid #FFFFFF40;
    box-shadow:
        0 0 0 25px #FFFFFF10,
        0 0 0 50px #FFFFFF08;
    pointer-events: none;
}

.eyebrow {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 3px;
    color: #E9DAB9;
}

/* RESULT PANELS */

.result-panel {
    background: #FFFFFF;
    border: 1px solid #DCE2EE;
    border-radius: 22px;
    padding: 30px;
    margin-top: 16px;
    box-shadow: 0 10px 35px #172D6812;
    animation: zoomIn 0.4s ease-out;
}

.result-panel h2 {
    margin: 10px 0 18px;
    color: #172D68 !important;
}

.result-panel p {
    font-size: 16px;
    line-height: 1.8;
    color: #34425E !important;
    white-space: pre-wrap;
}

.section-label {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #6075A5;
}

/* METRIC CARDS */

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #DCE2EE;
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 4px 15px #172D680A;
}

[data-testid="stMetricLabel"] p {
    color: #34425E !important;
    -webkit-text-fill-color: #34425E !important;
    font-size: 15px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #2546A5 !important;
    font-weight: 700 !important;
}

/* ANIMATIONS */

@keyframes zoomIn {
    from {
        opacity: 0;
        transform: scale(0.96) translateY(10px);
    }
    to {
        opacity: 1;
        transform: scale(1) translateY(0);
    }
}

@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(12px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@media (prefers-reduced-motion: reduce) {
    * {
        animation: none !important;
        transition: none !important;
    }
}
/* Report headings */
[data-testid="stMain"] h3 {
    color: #2546A5 !important;
    -webkit-text-fill-color: #2546A5 !important;
    font-weight: 700 !important;
}

/* Report download buttons */
[data-testid="stDownloadButton"] button {
    background: #2546A5 !important;
    border: 1px solid #2546A5 !important;
    border-radius: 12px !important;
}

[data-testid="stDownloadButton"] button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

[data-testid="stDownloadButton"] button:hover {
    background: #172D68 !important;
}

/* Team Work panel spacing */
.result-panel {
    padding: 22px 26px !important;
    margin-top: 10px !important;
}

/* Member name */
.result-panel h2 {
    font-size: 28px !important;
    margin: 4px 0 8px !important;
    line-height: 1.3 !important;
}

/* Work details */
.result-panel p {
    font-size: 18px !important;
    line-height: 1.5 !important;
    margin: 0 !important;
    color: #26385C !important;
}

/* Section label */
.result-panel .section-label {
    font-size: 12px !important;
    margin-bottom: 4px !important;
}
</style>
""", unsafe_allow_html=True)


# =========================
# SESSION STATE
# =========================

defaults = {
    "members": [],
    "result": None,
    "transcript": "",
    "page": "Meeting Input",
    "revision": 0,
    "completed": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

s = st.session_state


# =========================
# HELPER FUNCTIONS
# =========================

def safe_text(value):
    if isinstance(value, (dict, list)):
        value = json.dumps(
            value,
            indent=2,
            ensure_ascii=False
        )

    return html.escape(str(value))


def show_panel(title, content):

    st.markdown(
        f"""
        <div class="result-panel">
            <div class="section-label">
                MEETING INTELLIGENCE
            </div>
            <h2>{safe_text(title)}</h2>
            <p>{safe_text(content)}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def navigate(page):
    s.page = page
    st.rerun()


# =========================
# SIDEBAR
# =========================

with st.sidebar:

    st.markdown("## Meeting Mind")
    st.caption("AI WORKSPACE")

    st.divider()

    st.markdown("### Workspace")

    pages = [
        "Meeting Input",
        "Summary",
        "Action Items",
        "Team Work",
        "Feedback",
        "Decisions",
        "Questions",
        "Recommendations",
        "Reports"
    ]

    for page in pages:

        disabled = (
            page != "Meeting Input"
            and s.result is None
        )

        if st.button(
            page,
            key=f"nav_{page}",
            use_container_width=True,
            type=(
                "primary"
                if s.page == page
                else "secondary"
            ),
            disabled=disabled
        ):
            navigate(page)

    st.divider()

    st.markdown("### Team Settings")

    with st.form("add_member", clear_on_submit=True):

        member_name = st.text_input(
            "Member name",
            placeholder="Enter name"
        )

        add_member = st.form_submit_button(
            "Add Member",
            use_container_width=True
        )

    if add_member and member_name.strip():

        name = member_name.strip()

        existing = [
            item.casefold()
            for item in s.members
        ]

        if name.casefold() not in existing:
            s.members.append(name)
        else:
            st.warning("Member already exists.")

    for i, name in enumerate(s.members.copy()):

        col1, col2 = st.columns([4, 1])

        col1.write(name)

        if col2.button(
            "×",
            key=f"remove_{i}",
            help="Remove member"
        ):
            s.members.remove(name)
            st.rerun()

    st.caption(
        "Members can also be detected from the transcript."
    )


# =========================
# WHISPER TRANSCRIPTION
# =========================

@st.cache_resource
def load_whisper():

    import whisper

    return whisper.load_model("base")


def transcribe_audio(audio):

    suffix = Path(audio.name).suffix or ".wav"

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=suffix
    ) as temp_file:

        temp_file.write(audio.getvalue())
        audio_path = temp_file.name

    try:

        model = load_whisper()

        result = model.transcribe(
            audio_path,
            fp16=False
        )

        return result["text"]

    finally:

        if os.path.exists(audio_path):
            os.remove(audio_path)


# =========================
# MEETING INPUT PAGE
# =========================

if s.page == "Meeting Input":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">
            AI MEETING WORKSPACE
        </div>
        <h1>Meeting Mind</h1>
        <p>
            Transform meeting conversations into
            actionable tasks, decisions and insights.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):

        st.subheader("Meeting Input")

        st.caption(
            "Choose how you want to provide your meeting."
        )

        mode = st.radio(
            "Input Method",
            [
                "Paste Text",
                "Upload Audio",
                "Live Mic"
            ],
            horizontal=True
        )

        audio = None

        if mode == "Upload Audio":

            audio = st.file_uploader(
                "Upload Meeting Audio",
                type=[
                    "wav",
                    "mp3",
                    "m4a",
                    "ogg",
                    "webm"
                ]
            )

        elif mode == "Live Mic":

            audio = st.audio_input(
                "Record Meeting"
            )

        if audio is not None:

            if st.button("Transcribe Audio"):

                try:

                    with st.spinner(
                        "Converting audio into text..."
                    ):

                        s.transcript = transcribe_audio(
                            audio
                        )

                    s["editor"] = s.transcript

                    st.success(
                        "Transcription completed."
                    )

                except Exception as e:

                    st.error(
                        f"Transcription failed: {e}"
                    )

        transcript = st.text_area(
            "Meeting Transcript",
            value=s.transcript,
            height=220,
            placeholder=(
                "Paste your meeting conversation here..."
            ),
            key="editor"
        )

        s.transcript = transcript

        if st.button(
            "Analyze Meeting",
            type="primary",
            use_container_width=True
        ):

            if not transcript.strip():

                st.warning(
                    "Please enter a meeting transcript."
                )

            else:

                try:

                    with st.spinner(
                        "Analyzing meeting..."
                    ):

                        result = extract_meeting_info(
                            transcript,
                            s.members
                        )

                    if not isinstance(result, dict):
                        raise ValueError(
                            "Invalid analysis response."
                        )

                    s.result = result
                    s.revision += 1
                    s.completed = {}
                    s.page = "Summary"

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"Analysis failed: {e}"
                    )


# =========================
# RESULTS WORKSPACE
# =========================

elif s.result is not None:

    d = s.result

    tasks = d.get("action_items") or []
    decisions = d.get("decisions") or []
    questions = d.get("questions") or []

    st.markdown(
        f"""
        <div class="hero">
            <div class="eyebrow">
                MEETING RESULTS
            </div>
            <h1>{safe_text(s.page)}</h1>
            <p>
                AI-generated meeting intelligence
                and team insights.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # =====================
    # OVERVIEW METRICS
    # =====================

    c1, c2, c3, c4 = st.columns(4)

    high_priority = sum(
        1 for task in tasks
        if isinstance(task, dict)
        and str(
            task.get("priority", "")
        ).lower() == "high"
    )

    c1.metric("Total Tasks", len(tasks))
    c2.metric("High Priority", high_priority)
    c3.metric("Decisions", len(decisions))
    c4.metric("Questions", len(questions))

    st.divider()

    # =====================
    # SUMMARY PAGE
    # =====================

    if s.page == "Summary":

        show_panel(
            "Meeting Summary",
            d.get(
                "summary",
                "No summary available."
            )
        )

    # =====================
    # ACTION ITEMS PAGE
    # =====================

    elif s.page == "Action Items":

        st.subheader("Task Management")

        completed_count = 0

        for i, task in enumerate(tasks):

            if not isinstance(task, dict):
                continue

            with st.container(border=True):

                st.markdown(
                    f"### {task.get('task', 'Task')}"
                )

                c1, c2, c3 = st.columns(3)

                c1.write(
                    "**Owner**"
                )

                c1.write(
                    task.get("owner", "Unassigned")
                )

                c2.write(
                    "**Deadline**"
                )

                c2.write(
                    task.get("deadline", "Not specified")
                )

                c3.write(
                    "**Priority**"
                )

                priority = str(
                    task.get("priority", "Medium")
                )

                c3.write(priority)

                reason = task.get("priority_reason")

                if reason:
                    st.caption(reason)

                checked = st.checkbox(
                    "Mark as completed",
                    key=f"task_{s.revision}_{i}"
                )

                s.completed[i] = checked

                if checked:
                    completed_count += 1

        if tasks:

            progress = completed_count / len(tasks)

            st.progress(progress)

            st.caption(
                f"{completed_count} of "
                f"{len(tasks)} tasks completed"
            )

        else:
            st.info("No action items found.")

    # =====================
    # TEAM WORK PAGE
    # =====================

    elif s.page == "Team Work":

        st.subheader("Team Work Overview")

        work = d.get("member_work") or {}

        if isinstance(work, dict):

            for name, items in work.items():

                with st.container(border=True):

                    st.markdown(f"### {name}")
                    st.divider()

                    if isinstance(items, list):

                          for item in items:

                            if isinstance(item, dict):

                                st.markdown(
                                    f"**{item.get('detail', 'Task')}**"
                            )

                                st.caption(
                                    f"Deadline: {item.get('deadline', 'Not specified')}"
                                )

                            else:
                                st.write(str(item))

                    else:
                        st.write(str(items))

        else:
            st.info("No team work available.")
    
    # =====================
    # FEEDBACK PAGE
    # =====================

    elif s.page == "Feedback":

        feedback = (
            d.get("member_feedback") or {}
        )

        if isinstance(feedback, dict):

            for name, message in feedback.items():

                show_panel(name, message)

        else:

            show_panel("Team Feedback", feedback)

        if not feedback:
            st.info("No feedback available.")

    # =====================
    # OTHER RESULT PAGES
    # =====================

    elif s.page in [
        "Decisions",
        "Questions",
        "Recommendations"
    ]:

        items = d.get(s.page.lower()) or []

        if not items:

            st.info(
                f"No {s.page.lower()} found."
            )

        elif isinstance(items, list):

            for i, item in enumerate(items):

                show_panel(
                    f"{s.page} {i + 1}",
                    item
                )

        else:

            show_panel(s.page, items)

    # =====================
    # REPORTS PAGE
    # =====================

    elif s.page == "Reports":

        st.subheader("Export Meeting Report")

        st.write(
            "Download the complete meeting analysis."
        )

        report = dict(d)

        report["task_completion"] = {
            "completed": sum(
                bool(v)
                for v in s.completed.values()
            ),
            "total": len(tasks)
        }

        with st.container(border=True):

            st.markdown("### JSON Report")

            st.download_button(
                label="Download JSON",
                data=json.dumps(
                    report,
                    indent=2,
                    ensure_ascii=False
                ),
                file_name="meeting_report.json",
                mime="application/json",
                use_container_width=True
            )

        with st.container(border=True):

            st.markdown("### Word Report")

            try:

                from docx import Document

                document = Document()

                document.add_heading(
                    "Meeting Mind Report",
                    0
                )

                for key, value in report.items():

                    document.add_heading(
                        key.replace("_", " ").title(),
                        level=1
                    )

                    if isinstance(value, list):

                        for item in value:

                            if isinstance(item, dict):

                                for k, v in item.items():

                                    document.add_paragraph(
                                        f"{k}: {v}"
                                    )

                                document.add_paragraph()

                            else:

                                document.add_paragraph(
                                    str(item)
                                )

                    elif isinstance(value, dict):

                        for name, item in value.items():

                            document.add_paragraph(
                                f"{name}: {item}"
                            )

                    else:

                        document.add_paragraph(
                            str(value)
                        )

                buffer = io.BytesIO()

                document.save(buffer)

                st.download_button(
                    label="Download Word Report",
                    data=buffer.getvalue(),
                    file_name="meeting_report.docx",
                    mime=(
                        "application/vnd.openxmlformats-"
                        "officedocument.wordprocessingml.document"
                    ),
                    use_container_width=True
                )

            except ImportError:

                st.warning(
                    "Install python-docx to enable Word export."
                )