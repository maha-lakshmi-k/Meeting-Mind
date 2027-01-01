
import json
import os
from functools import lru_cache
 
from dotenv import load_dotenv
from groq import Groq
 
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
 
SYSTEM_PROMPT = """You are an AI Meeting Assistant. Analyze the transcript and return only JSON:
{"summary": "",
 "action_items": [{"task": "", "owner": "", "deadline": "", "priority": "", "priority_reason": ""}],
 "decisions": [],
 "questions": [],
 "member_work": {"Member Name": [{"detail": "", "deadline": "", "is_task": true}]},
 "member_feedback": {"Member Name": ""},
 "recommendations": []}
 
Priority rules (apply in order, use only the transcript):
1. High: said to be urgent, critical, ASAP or a blocker, or due today or tomorrow.
2. Low: said to be optional, later or no rush, or has no deadline.
3. Medium: every other task.
 
Other rules:
- Do not invent tasks, names or deadlines. Use "Not specified" if missing.
- priority_reason must name the rule that applied.
- Feedback must be constructive and based only on evidence in the transcript."""
 
 
@lru_cache(maxsize=32)
def _analyze(transcript: str, members: tuple) -> str:
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Team members: {', '.join(members) or 'Auto-detect'}\n\n"
                           f"Transcript:\n{transcript}",
            },
        ],
        temperature=0,
        seed=42,
        response_format={"type": "json_object"},
    )
    return response.choices[0].message.content
 
 
def extract_meeting_info(transcript, members=None):
    return json.loads(_analyze(transcript.strip(), tuple(members or ())))
 
