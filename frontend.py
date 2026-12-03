import requests
import streamlit as st

st.title("Meeting Task Assigner")

team = st.text_area(
    "Team (JSON)",
    '[{"name": "Sakshi","role":"frontend developer" ,"skills":["design","frontend"]}, {"name": "Rahul","role":"backend developer", "skills": ["backend", "api"]}]',
)
audio = st.file_uploader("Meeting audio", type=["wav", "mp3", "m4a"])

if st.button("Assign tasks"):
    if audio is None:
        st.warning("Upload an audio file first.")
    else:
        with st.spinner("Processing... this can take a minute."):
            res = requests.post(
                "http://127.0.0.1:8000/process-meeting",
                files={"audio": (audio.name, audio.getvalue())},
                data={"employees": team},
                timeout=600,
            )
        if res.ok:
            st.table(res.json()["assignments"])
        else:
            st.error(res.text)