
import os
import json
import uuid
from pathlib import Path
from datetime import datetime

import streamlit as st

# =========================================================
# 1. CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="SourceMind AI",
    page_icon="✳️",
    layout="wide",
    initial_sidebar_state="expanded"
)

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

.source-card, .metric-card {
    background: #1b2030;
    border: 1px solid #30394d;
    border-radius: 12px;
    padding: 15px;
    margin-bottom: 10px;
}

.small-text {
    color: #a4adc0;
    font-size: 12px;
}

hr {
    border-color: #30394d;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. DATABASE
# =========================================================

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

DB_FILE = DATA_DIR / "notebooks.json"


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

            if database.get("notebooks"):
                return database

        except (json.JSONDecodeError, OSError):
            pass

    return {"notebooks": [create_notebook()]}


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
            "API key not configured. Add your key in the sidebar "
            "or Streamlit secrets."
        )

    if st.session_state.provider == "Gemini":
        from google import genai

        client = genai.Client(api_key=key)

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=(
                (system_prompt or "You are SourceMind AI.")
                + "\n\n" + prompt
            )
        )

        return response.text or "No response generated."

    from groq import Groq

    client = Groq(api_key=key)

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": system_prompt or "You are SourceMind AI."
            },
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=3500
    )

    return response.choices[0].message.content or "No response."


# =========================================================
# 5. DOCUMENT PROCESSING
# =========================================================

def extract_text(uploaded_file):

    filename = uploaded_file.name.lower()

    if filename.endswith(".txt"):
        return uploaded_file.getvalue().decode(
            "utf-8", errors="ignore"
        )

    elif filename.endswith(".pdf"):
        from pypdf import PdfReader
        import io

        reader = PdfReader(io.BytesIO(uploaded_file.getvalue()))

        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif filename.endswith(".docx"):
        from docx import Document
        import io

        document = Document(
            io.BytesIO(uploaded_file.getvalue())
        )

        return "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    return ""


# =========================================================
# 6. MAIN HEADER
# =========================================================

st.title("✳️ SourceMind AI")

st.markdown(
    "Your intelligent research and knowledge workspace."
)

st.divider()

notebook = get_notebook()

# =========================================================
# 7. SIDEBAR
# =========================================================

with st.sidebar:

    st.title("✳️ SourceMind AI")
    st.caption("Research Workspace")

    st.divider()

    st.subheader("AI Configuration")

    st.session_state.provider = st.selectbox(
        "Choose AI Provider",
        ["Gemini", "Groq"]
    )

    st.text_input(
        "Manual API Key",
        type="password",
        key="manual_api_key",
        placeholder="Enter API key"
    )

    st.divider()

    st.subheader("Your Notebooks")

    for nb in st.session_state.database["notebooks"]:

        if st.button(
            "📚 " + nb["title"],
            key="select_" + nb["id"],
            use_container_width=True
        ):
            st.session_state.current_id = nb["id"]
            st.rerun()

    new_title = st.text_input(
        "New Notebook",
        placeholder="Notebook name"
    )

    if st.button("＋ Create Notebook", use_container_width=True):

        new_notebook = create_notebook(
            new_title.strip() or "New Notebook"
        )

        st.session_state.database["notebooks"].append(
            new_notebook
        )

        st.session_state.current_id = new_notebook["id"]

        save_database()
        st.rerun()

    st.divider()

    st.caption("SourceMind AI | Research Assistant")


# =========================================================
# 8. NOTEBOOK DASHBOARD
# =========================================================

notebook = get_notebook()

st.header(notebook["title"])

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("Total Sources", len(notebook["sources"]))

with c2:
    st.metric("Research Notes", len(notebook["notes"]))

with c3:
    st.metric("Chat Messages", len(notebook["chat"]))

st.divider()

# =========================================================
# 9. MAIN TABS
# =========================================================

tab1, tab2, tab3 = st.tabs([
    "💬 AI Assistant",
    "📂 Sources",
    "📝 Research Notes"
])

# =========================================================
# 10. AI ASSISTANT
# =========================================================

with tab1:

    st.subheader("Ask SourceMind AI")

    for message in notebook["chat"]:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input(
        "Ask anything about your research..."
    )

    if prompt:

        notebook["chat"].append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        # Include uploaded source content in the AI context
        source_context = "\n\n".join(
            source.get("content", "")
            for source in notebook["sources"]
        )

        full_prompt = f"""
Research sources:

{source_context[:30000]}

User question:

{prompt}

Answer based on the available research sources.
If the sources do not contain the answer, say so clearly.
"""

        with st.chat_message("assistant"):

            try:

                with st.spinner("SourceMind AI is thinking..."):

                    answer = generate_ai(full_prompt)

                st.markdown(answer)

                notebook["chat"].append({
                    "role": "assistant",
                    "content": answer
                })

                save_database()

            except Exception as e:

                st.error(f"AI Error: {e}")

# =========================================================
# 11. SOURCES
# =========================================================

with tab2:

    st.subheader("Research Library")

    uploaded_files = st.file_uploader(
        "Upload PDF, DOCX or TXT documents",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

    if uploaded_files:

        for uploaded_file in uploaded_files:

            existing = any(
                source["name"] == uploaded_file.name
                for source in notebook["sources"]
            )

            if not existing:

                try:
                    with st.spinner(
                        f"Processing {uploaded_file.name}..."
                    ):

                        content = extract_text(uploaded_file)

                    notebook["sources"].append({
                        "id": str(uuid.uuid4())[:8],
                        "name": uploaded_file.name,
                        "content": content,
                        "created": datetime.now().isoformat()
                    })

                    save_database()

                    st.success(
                        f"Added {uploaded_file.name}"
                    )

                except Exception as e:
                    st.error(str(e))

    st.divider()

    for source in notebook["sources"]:

        with st.container(border=True):

            st.markdown("📄 **" + source["name"] + "**")

            st.caption(
                f"{len(source.get('content', ''))} characters"
            )

            with st.expander("Preview document"):
                st.write(source.get("content", "")[:5000])

            if st.button(
                "Delete Source",
                key="delete_" + source["id"]
            ):

                notebook["sources"] = [
                    s for s in notebook["sources"]
                    if s["id"] != source["id"]
                ]

                save_database()
                st.rerun()

# =========================================================
# 12. RESEARCH NOTES
# =========================================================

with tab3:

    st.subheader("Research Notes")

    note_text = st.text_area(
        "Write a new research note",
        height=160,
        placeholder="Start writing your research..."
    )

    if st.button("💾 Save Note"):

        if note_text.strip():

            notebook["notes"].append({
                "id": str(uuid.uuid4())[:8],
                "content": note_text,
                "created": datetime.now().isoformat()
            })

            save_database()

            st.success("Note saved!")
            st.rerun()

    st.divider()

    for note in reversed(notebook["notes"]):

        with st.container(border=True):

            st.markdown(note["content"])

            st.caption(note.get("created", ""))

            if st.button(
                "Delete Note",
                key="delete_note_" + note["id"]
            ):

                notebook["notes"] = [
                    n for n in notebook["notes"]
                    if n["id"] != note["id"]
                ]

                save_database()
                st.rerun()


# =========================================================
# 13. FOOTER
# =========================================================

st.divider()

st.markdown(
    "<center style='color:#929bb0'>"
    "✳️ SourceMind AI | Intelligent Research Workspace"
    "</center>",
    unsafe_allow_html=True
)

# =========================================================
# 14. FINAL UI VISIBILITY FIX
# Paste this entire section at the VERY END of app.py
# =========================================================

st.markdown("""
<style>

/* MAIN APPLICATION */
.stApp,
[data-testid="stAppViewContainer"] {
    background-color: #10131c !important;
    color: #f4f5fa !important;
}

/* ALL MAIN TEXT */
.stApp p,
.stApp span,
.stApp label,
.stApp li,
.stApp strong,
.stApp small,
.stApp div {
    color: inherit;
}

/* HEADINGS */
.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp h5 {
    color: #ffffff !important;
    font-weight: 700 !important;
}

/* NORMAL TEXT */
.stMarkdown p,
.stMarkdown li,
.stMarkdown strong {
    color: #e5e7eb !important;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background-color: #171b28 !important;
}

section[data-testid="stSidebar"] * {
    color: #f4f5fa !important;
}

/* SIDEBAR INPUTS */
section[data-testid="stSidebar"] input {
    color: #171b28 !important;
    background-color: #ffffff !important;
}

/* METRICS */
[data-testid="stMetric"] {
    background-color: #1b2030 !important;
    padding: 15px !important;
    border: 1px solid #30394d !important;
    border-radius: 12px !important;
}

[data-testid="stMetricLabel"] {
    color: #c4cce0 !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    background-color: #171b28 !important;
}

.stTabs [data-baseweb="tab"] {
    color: #e5e7eb !important;
}

.stTabs [aria-selected="true"] {
    color: #a78bfa !important;
}

/* BUTTONS */
.stButton button {
    background-color: #252c40 !important;
    color: #ffffff !important;
    border: 1px solid #46516b !important;
    border-radius: 9px !important;
}

.stButton button:hover {
    background-color: #37304f !important;
    color: #c4b5fd !important;
    border-color: #a78bfa !important;
}

/* TEXT INPUTS */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background-color: #ffffff !important;
    color: #171b28 !important;
    border-radius: 8px !important;
}

/* PLACEHOLDERS */
input::placeholder,
textarea::placeholder {
    color: #777777 !important;
}

/* CHAT */
[data-testid="stChatMessage"] {
    background-color: #1b2030 !important;
    border: 1px solid #39435b !important;
    border-radius: 12px !important;
}

[data-testid="stChatMessage"] p {
    color: #ffffff !important;
}

/* CHAT INPUT */
[data-testid="stChatInput"] textarea {
    background-color: #ffffff !important;
    color: #171b28 !important;
}

/* FILE UPLOADER */
[data-testid="stFileUploader"] {
    background-color: #1b2030 !important;
    border: 1px solid #39435b !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploader"] * {
    color: #ffffff !important;
}

/* CAPTIONS */
[data-testid="stCaptionContainer"] {
    color: #b7c0d5 !important;
}

/* EXPANDERS */
[data-testid="stExpander"] {
    background-color: #1b2030 !important;
    border: 1px solid #39435b !important;
    border-radius: 10px !important;
}

[data-testid="stExpander"] summary {
    color: #ffffff !important;
}

/* DIVIDERS */
hr {
    border-color: #39435b !important;
}

/* ALERTS */
.stAlert p {
    color: #ffffff !important;
}

/* FOOTER */
footer {
    visibility: hidden;
}

/* REMOVE UNNECESSARY TOP SPACE */
.block-container {
    padding-top: 2rem !important;
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# END OF VISIBILITY FIX
# =========================================================


# Save database
save_database()
