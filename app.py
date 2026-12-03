from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from pathlib import Path
import json
import shutil
import uuid

from speech_to_text import transcribe_audio
from extract_task import extract_tasks, assign_task, get_priority, extract_deadline

app = FastAPI()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get('/')
def home():
    return {'message':'meeting audio task assignment'}


@app.post("/process-meeting")
def process_meeting(
    audio: UploadFile = File(...),
    employees: str = Form(...)
):
    suffix = Path(audio.filename).suffix.lower()
    if suffix not in [".wav", ".mp3", ".m4a"]:
        raise HTTPException(400, "Invalid audio format")

    try:
        employee_list = json.loads(employees)
    except json.JSONDecodeError:
        raise HTTPException(400, "Invalid employee JSON")

    if not isinstance(employee_list, list) or not employee_list:
        raise HTTPException(400, "Invalid employee JSON")

    audio_path = UPLOAD_DIR / f"{uuid.uuid4().hex}{suffix}"

    try:
        with open(audio_path, "wb") as file:
            shutil.copyfileobj(audio.file, file)

        transcript = transcribe_audio(str(audio_path))
        if not transcript.strip():
            raise HTTPException(422, "No speech found")

        tasks = extract_tasks(transcript)
        assignments = [
            {
                "task": text,
                "assignee": assign_task(text, employee_list),
                "priority": get_priority(text),
                "deadline": extract_deadline(text),
            }
            for text in tasks
        ]
    finally:
        if audio_path.exists():
            audio_path.unlink()

    return {"assignments": assignments}