# Meeting Mind – AI Meeting Action Assistant

## Project Overview

Meeting Mind is an AI-powered web application designed to simplify meeting management. It converts meeting conversations into structured summaries, actionable tasks, decisions, pending questions, and team-wise work insights.

The application reduces manual note-taking and helps teams organize meeting outcomes efficiently.

## Key Features

- **Multiple Input Modes:** Paste meeting text, upload audio files, or use microphone input.
- **Audio Transcription:** Convert meeting recordings into text using Whisper.
- **AI Meeting Summarization:** Generate concise summaries using Groq AI.
- **Action Item Extraction:** Identify tasks, assigned members, and deadlines.
- **Priority Detection:** Categorize tasks based on priority and provide reasoning.
- **Decision Extraction:** Identify important decisions made during meetings.
- **Pending Questions:** Extract unresolved questions from conversations.
- **Team-wise Work Analysis:** Organize tasks based on individual team members.
- **Individual Feedback:** Generate member-specific feedback and recommendations.
- **Interactive Dashboard:** Display structured meeting results in an organized interface.
- **Report Export:** Download meeting results in JSON and Word document formats.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web interface |
| Groq API | AI-powered meeting analysis |
| OpenAI Whisper | Audio transcription |
| FFmpeg | Audio processing |
| JSON | Structured data export |
| Word Document | Meeting report export |
| GitHub | Version control |
| Streamlit Cloud | Web application deployment |

## Project Workflow

1. User provides meeting text or audio.
2. Audio is converted into text using Whisper.
3. Groq AI analyzes the meeting conversation.
4. The system extracts summaries, tasks, deadlines, priorities, decisions, and questions.
5. Team-wise work details and feedback are generated.
6. Results are displayed on the dashboard.
7. Users can download reports in JSON or Word format.

## Project Structure

```text
Meeting-Mind/
├── app.py
├── extract.py
├── transcribe.py
├── evaluate.py
├── eval_results.json
├── requirements.txt
├── .gitignore
└── README.md
```

## Project Objective

To develop an intelligent meeting assistant that automates meeting analysis, improves task organization, reduces manual documentation, and enhances team productivity.

## Current Project Status

The application supports AI-powered meeting analysis, audio transcription, structured result visualization, and downloadable meeting reports. Live microphone functionality is currently under improvement.

## Future Enhancements

- Company-specific authentication
- Admin and employee accounts
- Cloud database integration
- Persistent meeting history
- Company dashboard
- Improved mobile responsiveness
