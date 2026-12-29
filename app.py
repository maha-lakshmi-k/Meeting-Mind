import streamlit as st
import tempfile
import os
import whisper

from extract import extract_meeting_info

st.set_page_config(
    page_title="Meeting Mind",
    page_icon="🧠",
    layout="wide"
)
import streamlit.components.v1 as components

st.markdown("""
<style>

/* ===== MAIN BACKGROUND ===== */
.stApp {
    background:
        radial-gradient(ellipse at 100% 0%,
            #B7C9FF 0%, transparent 38%),
        radial-gradient(ellipse at 0% 100%,
            #E8CFA0 0%, transparent 35%),
        linear-gradient(135deg,
            #FFF8ED, #E8EDFF, #F5E8D2);
    color: #142044 !important;
}

/* Decorative background pattern */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background:
        repeating-linear-gradient(
            125deg,
            transparent 0px,
            transparent 55px,
            rgba(35, 60, 150, 0.035) 56px,
            transparent 58px
        );
    z-index: 0;
}

/* ===== SIDEBAR ===== */
[data-testid="stSidebar"] {
    background: linear-gradient(
        165deg,
        #071438,
        #142B75,
        #254BC0
    ) !important;
    border-right: 3px solid #D4AF37;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* ===== GENERAL TEXT ===== */
[data-testid="stMain"] p,
[data-testid="stMain"] label,
[data-testid="stMain"] span {
    color: #142044;
}

/* ===== HEADINGS ===== */
h1, h2, h3 {
    color: #10265D !important;
    font-weight: 750 !important;
}

/* ===== BUTTONS ===== */
.stButton > button,
.stDownloadButton > button,
[data-testid="stFileUploader"] button {
    background: linear-gradient(
        135deg, #102A83, #304FFE
    ) !important;

    color: #FFFFFF !important;
    border: 2px solid #D4AF37 !important;
    border-radius: 12px !important;
    padding: 12px 25px !important;
    font-weight: 700 !important;
    box-shadow: 0 5px 15px rgba(16,42,131,0.25);
    transition: all 0.3s ease;
}

.stButton > button *,
.stDownloadButton > button *,
[data-testid="stFileUploader"] button * {
    color: #FFFFFF !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(
        135deg, #304FFE, #142B75
    ) !important;
    border-color: #FFD978 !important;
    transform: translateY(-3px);
    box-shadow: 0 0 22px rgba(212,175,55,0.65);
}

/* ===== INPUT BOXES ===== */
.stTextArea textarea,
.stTextInput input {
    background: #FFFFFF !important;
    color: #142044 !important;
    border: 2px solid #8294D6 !important;
    border-radius: 12px !important;
}

.stTextArea textarea:focus,
.stTextInput input:focus {
    border-color: #304FFE !important;
    box-shadow: 0 0 12px rgba(48,79,254,0.25);
}

/* ===== RADIO BUTTONS ===== */
[data-testid="stRadio"] label,
[data-testid="stRadio"] label * {
    color: #142044 !important;
    font-weight: 600 !important;
}

/* ===== TABS ===== */
.stTabs [data-baseweb="tab"] {
    background: #E0E6FF !important;
    border-radius: 10px !important;
    padding: 10px 18px !important;
    margin-right: 5px;
}

.stTabs [data-baseweb="tab"] * {
    color: #142044 !important;
    font-weight: 600 !important;
}

.stTabs [aria-selected="true"] {
    background: #183A9E !important;
    border-bottom: 3px solid #D4AF37 !important;
}

.stTabs [aria-selected="true"] * {
    color: #FFFFFF !important;
}

/* ===== METRIC CARDS ===== */
[data-testid="stMetric"] {
    background: #FFFFFF !important;
    border: 1px solid #C7B16A;
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 5px 18px rgba(20,40,90,0.12);
}

[data-testid="stMetric"] * {
    color: #142044 !important;
}

/* ===== UPLOAD SECTION ===== */
[data-testid="stFileUploader"] {
    background: #E3E9FF !important;
    padding: 16px;
    border-radius: 16px;
    border: 1px solid #A4B3E9;
}

/* ===== BORDERED CARDS ===== */
[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px !important;
}

/* ===== SUCCESS MESSAGE ===== */
[data-testid="stAlert"] {
    border-radius: 12px;
}

/* ===== DIVIDER ===== */
hr {
    border-color: #B99A43 !important;
}

</style>
""", unsafe_allow_html=True)
# Load Whisper model
@st.cache_resource
def load_model():
    return whisper.load_model("base")


# Audio transcription
def transcribe_audio(audio_file):

    model = load_model()

    with tempfile.NamedTemporaryFile(
        delete=False, suffix=".wav"
    ) as temp:
        temp.write(audio_file.getvalue())
        temp_path = temp.name

    try:
        result = model.transcribe(temp_path)
        return result["text"]

    finally:
        os.remove(temp_path)


# Session state
if "meeting_result" not in st.session_state:
    st.session_state.meeting_result = None

if "transcript" not in st.session_state:
    st.session_state.transcript = ""


# Dashboard title
st.title("🧠 Meeting Mind")
st.caption("AI Meeting Action Assistant")


# Sidebar
st.sidebar.header("👥 Team Settings")

if "team_members" not in st.session_state:
    st.session_state.team_members = []

with st.sidebar.form("add_member", clear_on_submit=True):

    member_name = st.text_input("Enter Member Name")

    add = st.form_submit_button("➕ Add Member")

    if add:
        name = member_name.strip().title()

        if name:
            if name.lower() not in [
                m.lower() for m in st.session_state.team_members
            ]:
                st.session_state.team_members.append(name)
            else:
                st.warning("Member already exists!")

st.sidebar.markdown("### Team Members")

for i, name in enumerate(st.session_state.team_members):

    col1, col2 = st.sidebar.columns([3, 2])

    col1.write(f"👤 {name}")

    if col2.button("Remove", key=f"delete_{i}"):
        st.session_state.team_members.remove(name)
        st.rerun()

members = st.session_state.team_members.copy()

# Input methods
mode = st.radio(
    "Select Meeting Input",
    ["Paste Text", "Upload Audio", "Live Mic"],
    horizontal=True
)

transcript = ""


# Paste text
if mode == "Paste Text":

    transcript = st.text_area(
        "Meeting Transcript",
        height=250,
        placeholder="Paste your meeting transcript here..."
    )


# Upload audio
elif mode == "Upload Audio":

    audio = st.file_uploader(
        "Upload Meeting Audio",
        type=["mp3", "wav", "m4a"]
    )

    if audio:

        st.audio(audio)

        if st.button("Transcribe Audio"):

            with st.spinner("Transcribing audio..."):
                st.session_state.transcript = (
                    transcribe_audio(audio)
                )

        transcript = st.text_area(
            "Transcribed Meeting",
            value=st.session_state.transcript,
            height=200
        )


# Live microphone
elif mode == "Live Mic":

    recording = st.audio_input("Record Meeting")

    if recording:

        if st.button("Transcribe Recording"):

            with st.spinner("Processing recording..."):
                st.session_state.transcript = (
                    transcribe_audio(recording)
                )

        transcript = st.text_area(
            "Recorded Transcript",
            value=st.session_state.transcript,
            height=200
        )


# Analyze meeting
if st.button("Analyze Meeting", type="primary"):

    if transcript.strip():

        try:
            with st.spinner("AI is analyzing the meeting..."):

                result = extract_meeting_info(
                    transcript, members
                )

                st.session_state.meeting_result = result

            st.success("Meeting analyzed successfully!")

        except Exception as e:
            st.error(f"Analysis failed: {e}")

    else:
        st.warning("Please provide a meeting transcript.")


# Display results
if st.session_state.meeting_result:

    data = st.session_state.meeting_result
    tasks = data.get("action_items", [])

    st.divider()

    # Dashboard metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tasks", len(tasks))

    col2.metric(
        "High Priority",
        sum(t.get("priority") == "High" for t in tasks)
    )

    col3.metric(
        "Decisions",
        len(data.get("decisions", []))
    )

    col4.metric(
        "Questions",
        len(data.get("questions", []))
    )

    tabs = st.tabs([
        "Summary",
        "Tasks",
        "Team Work",
        "Feedback",
        "Decisions",
        "Questions",
        "Recommendations",
        "Report"
    ])

    # Summary
    with tabs[0]:
        st.subheader("Meeting Summary")
        st.write(data.get("summary", ""))

    # Tasks
    with tabs[1]:
        st.subheader("Action Items")

        completed = 0

        for i, task in enumerate(tasks):

            priority = task.get("priority", "Medium")

            colors = {
                "High": "🔴",
                "Medium": "🟡",
                "Low": "🟢"
            }

            color = colors.get(priority, "🟡")

            with st.container(border=True):

                st.markdown(
                    f"### {color} {task.get('task', '')}"
                )

                st.write(f"**Owner:** {task.get('owner', '')}")

                st.write(f"**Deadline:** {task.get('deadline', '')}")

                st.write(f"**Priority:** {priority}")

                st.write(
                    f"**Reason:** {task.get('priority_reason', '')}"
                )

                if st.checkbox(
                    "Mark as completed",
                    key=f"task_{i}_{task.get('task', '')}"
                ):
                    completed += 1

        if tasks:
            progress = completed / len(tasks)

            st.progress(progress)

            st.write(
                f"Completed: {completed}/{len(tasks)}"
            )

    # Individual member work
    with tabs[2]:

        st.subheader("Team Member Work")

        for name, items in data.get("member_work", {}).items():

            with st.expander(name):

                for item in items:

                    st.write(
                        f"**Work:** {item.get('detail', '')}"
                    )

                    st.write(
                        f"**Deadline:** {item.get('deadline', '')}"
                    )

                    st.divider()

    # Individual feedback
    with tabs[3]:

        st.subheader("Individual Member Feedback")

        for name, feedback in data.get("member_feedback", {}).items():

            with st.container(border=True):

                st.markdown(f"### {name}")
                st.write(feedback)

    # Decisions
    with tabs[4]:

        st.subheader("Team Decisions")

        for decision in data.get("decisions", []):
            st.success(decision)

    # Pending questions
    with tabs[5]:

        st.subheader("Pending Questions")

        for question in data.get("questions", []):
            st.warning(question)

    # Recommendations
    with tabs[6]:

        st.subheader("AI Recommendations")

        for rec in data.get("recommendations", []):
            st.info(rec)

    # Download report
    with tabs[7]:

        st.subheader("Meeting Report")

        report = "# Meeting Report\n\n"

        report += "## Summary\n"
        report += data.get("summary", "") + "\n\n"

        report += "## Action Items\n"

        for i, task in enumerate(tasks):

            key = f"task_{i}_{task.get('task', '')}"

            status = (
                "Completed"
                if st.session_state.get(key, False)
                else "Pending"
            )

            report += (
                f"\n- Task: {task.get('task', '')}\n"
                f"  - Owner: {task.get('owner', '')}\n"
                f"  - Deadline: {task.get('deadline', '')}\n"
                f"  - Priority: {task.get('priority', '')}\n"
                f"  - Reason: {task.get('priority_reason', '')}\n"
                f"  - Status: {status}\n"
            )

        report += "\n## Individual Member Work\n"

        for name, items in data.get("member_work", {}).items():

            report += f"\n### {name}\n"

            for item in items:

                report += (
                    f"- Work: {item.get('detail', '')}\n"
                    f"- Deadline: {item.get('deadline', '')}\n"
                )

        report += "\n## Member Feedback\n"

        for name, msg in data.get("member_feedback", {}).items():
            report += f"- {name}: {msg}\n"

        report += "\n## Decisions\n"

        for item in data.get("decisions", []):
            report += f"- {item}\n"

        report += "\n## Pending Questions\n"

        for item in data.get("questions", []):
            report += f"- {item}\n"

        report += "\n## Recommendations\n"

        for item in data.get("recommendations", []):
            report += f"- {item}\n"

        st.markdown(report)

        st.download_button(
            "Download Report",
            data=report,
            file_name="meeting_report.md",
            mime="text/markdown"
        )