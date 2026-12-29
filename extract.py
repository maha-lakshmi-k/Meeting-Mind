import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def extract_meeting_info(transcript, members=None):

    prompt = f"""
    You are an AI Meeting Assistant.

    Analyze the following meeting transcript.

    Team members: {members or "Auto-detect"}

    Extract:
    - Meeting summary
    - Action items
    - Task owners
    - Deadlines
    - Task priorities
    - Priority reasons
    - Decisions
    - Pending questions
    - Individual member work
    - Individual member feedback
    - AI recommendations

    Priority levels:
    - High: Urgent or critical tasks
    - Medium: Important but not urgent
    - Low: Tasks with no immediate urgency

    Return only valid JSON in this format:

    {{
        "summary": "",
        "action_items": [
            {{
                "task": "",
                "owner": "",
                "deadline": "",
                "priority": "",
                "priority_reason": ""
            }}
        ],
        "decisions": [],
        "questions": [],
        "member_work": {{
            "Member Name": [
                {{
                    "detail": "",
                    "deadline": "",
                    "is_task": true
                }}
            ]
        }},
        "member_feedback": {{
            "Member Name": ""
        }},
        "recommendations": []
    }}

    Rules:
    - Do not invent tasks, names or deadlines.
    - Use "Not specified" for missing information.
    - Assign priority based on meeting context.
    - Priority must be High, Medium or Low.
    - Provide constructive feedback for each member.
    - Do not assume performance without evidence.
    - Generate useful recommendations.
    - Return JSON only.

    Transcript:
    {transcript}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
        response_format={"type": "json_object"}
    )

    return json.loads(
        response.choices[0].message.content
    )