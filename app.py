import os
import re
import json
import uuid
from pathlib import Path
from datetime import datetime
from io import BytesIO

import streamlit as st
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# =========================================================
# 1. CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="SourceMind AI",
    page_icon="✳️",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

DB_FILE = DATA_DIR / "notebooks.json"


# =========================================================
# 2. STYLING
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #10131c;
    color: #f4f5fa;
}

section[data-testid="stSidebar"] {
    background: #171b28;
    border-right: 1px solid #30394d;
}

.block-container {
    max-width: 1550px;
    padding-top: 1.8rem;
}

h1, h2, h3 {
    color: #f4f5fa;
}

div[data-testid="stChatMessage"] {
    background: #1b2030;
    border: 1px solid #30394d;
    border-radius: 13px;
    padding: 13px;
}

div.stButton > button {
    border-radius: 9px;
    border: 1px solid #343c50;
    min-height: 38px;
}

div.stButton > button:hover {
    border-color: #a78bfa;
    color: #c4b5fd;
}

div[data-testid="stFileUploader"] {
    background: #1b2030;
    border-radius: 10px;
    padding: 8px;
}

.source-card {
    background: #1b2030;
    border: 1px solid #30394d;
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 10px;
}

.metric-card {
    background: #1b2030;
    border: 1px solid #30394d;
    border-radius: 12px;
    padding: 15px;
}

.small-text {
    color: #a4adc0;
    font-size: 12px;
}

.stTabs [data-baseweb="tab"] {
    font-weight: 600;
}

hr {
    border-color: #30394d;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. DATABASE
# =========================================================

def create_notebook(title="My Research Notebook"):
    return {
        "id": str(uuid.uuid4())[:8],
        "title": title,
        "sources": [],
        "notes": [],
        "chat": [],
        "created": datetime.now().isoformat()
    }


def load_database():

    if DB_FILE.exists():

        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                database = json.load(f)

            if "notebooks" in database and database["notebooks"]:
                return database

        except (json.JSONDecodeError, OSError):
            pass

    return {
        "notebooks": [create_notebook()]
    }


def save_database():

    temp_file = DB_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(
            st.session_state.database,
            f,
            indent=2,
            ensure_ascii=False
        )

    temp_file.replace(DB_FILE)


if "database" not in st.session_state:
    st.session_state.database = load_database()

if "current_id" not in st.session_state:
    st.session_state.current_id = (
        st.session_state.database["notebooks"][0]["id"]
    )

if "provider" not in st.session_state:
    st.session_state.provider = "Gemini"

if "manual_api_key" not in st.session_state:
    st.session_state.manual_api_key = ""

if "studio_output" not in st.session_state:
    st.session_state.studio_output = None

if "last_answer" not in st.session_state:
    st.session_state.last_answer = ""


def get_notebook():

    for notebook in st.session_state.database["notebooks"]:

        if notebook["id"] == st.session_state.current_id:
            return notebook

    notebook = st.session_state.database["notebooks"][0]
    st.session_state.current_id = notebook["id"]

    return notebook


# =========================================================
# 4. API CONFIGURATION
# =========================================================

def get_secret(name):

    try:
        return st.secrets.get(name, os.getenv(name, ""))
    except Exception:
        return os.getenv(name, "")


def get_api_key():

    manual = st.session_state.manual_api_key.strip()

    if manual:
        return manual

    if st.session_state.provider == "Gemini":
        return get_secret("GEMINI_API_KEY")

    return get_secret("GROQ_API_KEY")


def generate_ai(prompt, system_prompt=None):

    key = get_api_key()

    if not key:
        raise ValueError(
            "API key not configured. Add your key in "
            "Streamlit secrets or the sidebar."
        )

    if st.session_state.provider == "Gemini":

        from google import genai

        client = genai.Client(api_key=key)

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=(
                (system_prompt or "You are SourceMind AI.")
                + "\n\n"
                + prompt
            )
        )

        return response.text or "No response generated."

    else:

        from groq import Groq

        client = Groq(api_key=key)

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt or "You are SourceMind AI."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_tokens=3500
        )

        return response.choices[0].message.content


# =========================================================
# 5. DOCUMENT
