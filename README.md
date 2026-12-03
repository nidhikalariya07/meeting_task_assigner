# meeting_task_assigner

# Meeting Task Assigner

Turns a meeting recording into a list of action items and assigns each one to a team member. Upload a meeting audio file and a team list. The app transcribes the audio, finds the tasks mentioned, and works out who should do each task, how urgent it is, and when it's due.

## Features

- **Speech-to-text** with OpenAI Whisper (`base` model).
- **Task detection** with spaCy. Any sentence containing a task verb (fix, update, design, write, create, optimize, improve, develop, implement, build, tackle, test) is treated as a task.
- **Assignment:** If a team member's name appears in the task, that person gets it. Otherwise, the task goes to the member whose skills best match its words. Ties and tasks with no matching skills are marked `Unassigned`.
- **Typo-tolerant name matching:** A misheard name such as "Sarkshi" still matches "Sakshi".
- **Priority:** `Critical`, `High`, or `Medium`, based on keywords in the task.
- **Deadline detection:** Recognizes phrases such as "today", "tomorrow", weekday names, "next week", "end of this week", and "3 days".

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/) and Uvicorn for the backend API
- [Streamlit](https://streamlit.io/) for the web interface
- [OpenAI Whisper](https://github.com/openai/whisper) for transcription
- [spaCy](https://spacy.io/) (`en_core_web_sm`) for language processing

## Project Structure

```
meeting_task_assignment/
├── app.py              # FastAPI backend with the /process-meeting endpoint
├── extract_task.py     # Task detection, assignment, priority, and deadline logic
├── speech_to_text.py   # Whisper transcription
├── frontend.py         # Streamlit user interface
└── requirements.txt    # Python dependencies
```

## Prerequisites

- Python 3.10 or newer
- [FFmpeg](https://ffmpeg.org/download.html), which Whisper needs to read audio files. Make sure `ffmpeg` runs from your terminal.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/nidhikalariya07/meeting_task_assigner.git
   cd meeting_task_assigner
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv myenv

   # Windows
   myenv\Scripts\activate

   # macOS / Linux
   source myenv/bin/activate
   ```

3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Download the spaCy English model. Skip this step if `requirements.txt` already installs it.
   ```bash
   python -m spacy download en_core_web_sm
   ```

The first time you transcribe audio, Whisper downloads the `base` model (about 140 MB).

## Running the App

Start the backend from the project folder:

```bash
uvicorn app:app --reload
```

The API runs at `http://127.0.0.1:8000`. Interactive API docs are at `http://127.0.0.1:8000/docs`.

In a second terminal, start the frontend:

```bash
streamlit run frontend.py
```

Open the URL Streamlit prints, usually `http://localhost:8501`. The frontend expects the backend at `http://127.0.0.1:8000`. If you change the address, update it in `frontend.py`.

## Usage

1. Enter your team as JSON. Each member needs a `name`, and can also have a `role` and a list of `skills`:
   ```json
   [
     {"name": "Sakshi", "role": "frontend developer", "skills": ["design", "frontend"]},
     {"name": "Rahul", "role": "backend developer", "skills": ["backend", "api"]}
   ]
   ```
2. Upload a `.wav`, `.mp3`, or `.m4a` meeting recording.
3. Click **Assign tasks**. A table shows each task, its assignee, priority, and deadline.

