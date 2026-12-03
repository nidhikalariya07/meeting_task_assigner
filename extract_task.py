import difflib
import re
import spacy

nlp = spacy.load("en_core_web_sm")

TASK_VERBS = {
    "fix", "update", "design", "write", "create", "optimize",
    "improve", "develop", "implement", "build", "tackle","test"
}



def _lemmas(text):
    # "designs" -> "design", "fixed" -> "fix", "testing" -> "test"
    return {t.lemma_.lower() for t in nlp(text) if t.is_alpha}


def extract_tasks(transcript):
    doc = nlp(transcript)
    return [s.text.strip() for s in doc.sents if TASK_VERBS & _lemmas(s.text)]


def _name_in_text(text, employees):
    # Tolerates speech-to-text mistakes: "Sarkshi" still matches "Sakshi"
    names = {e["name"].lower(): e["name"] for e in employees}
    for word in re.findall(r"[a-z]+", text.lower()):
        match = difflib.get_close_matches(word, list(names), n=1, cutoff=0.8)
        if match:
            return names[match[0]]
    return None


def assign_task(task_text, employees):
    # 1. Someone named in the sentence gets the task
    named = _name_in_text(task_text, employees)
    if named:
        return named

    # 2. Otherwise, the person whose skills share the most lemmas with the task
    task_words = _lemmas(task_text)
    scores = {}
    for e in employees:
        skills = e["skills"] if isinstance(e["skills"], str) else " ".join(e["skills"])
        scores[e["name"]] = len(task_words & _lemmas(skills))

    best = max(scores.values())
    winners = [name for name, score in scores.items() if score == best]

    # No overlap, or a tie: don't guess
    if best == 0 or len(winners) > 1:
        return "Unassigned"
    return winners[0]


def get_priority(text):
    text = text.lower()
    if "critical" in text:
        return "Critical"
    if any(p in text for p in ("high priority", "urgent", "blocking")):
        return "High"
    return "Medium"


import re

DEADLINE_PATTERN = re.compile(
    r"\b(?:tomorrow(?:\s+(?:morning|afternoon|evening|night))?"
    r"|today(?:\s+(?:morning|afternoon|evening|night))?"
    r"|end\s+of\s+(?:this|the|next)\s+week"
    r"|(?:next\s+)?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
    r"|(?:this|next)\s+week"
    r"|\d+\s+(?:day|days|week|weeks))\b",
    re.IGNORECASE,
)


def extract_deadline(text: str) -> str | None:
    match = DEADLINE_PATTERN.search(text)
    return match.group(0).capitalize() if match else None