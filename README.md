# ✳️ SourceMind AI

### Your Personal AI-Powered Research Assistant

SourceMind AI is an AI-powered research and learning platform inspired by Google NotebookLM. It allows users to upload documents, ask questions, explore research materials, and generate educational content using artificial intelligence.

## 🚀 Features

- 📚 **Document Upload:** Upload PDF, DOCX, TXT, Markdown and CSV files.
- 🌐 **Website Import:** Import content directly from webpages.
- 🤖 **AI Chat:** Ask questions about your uploaded documents.
- 🔍 **RAG-Based Retrieval:** Retrieve relevant information from your sources.
- 📖 **Source Citations:** Reference document names and page numbers.
- 📝 **Smart Notes:** Create, save and manage research notes.
- 🎧 **Audio Overview:** Generate podcast-style scripts.
- 🎬 **Video Overview:** Create video narration scripts.
- 🧠 **Mind Maps:** Organize concepts and research ideas.
- 🗂️ **Flashcards:** Generate study flashcards.
- ✍️ **Quizzes:** Create multiple-choice quizzes.
- 📑 **Research Reports:** Generate structured reports.
- 📊 **Slide Decks:** Generate presentation outlines.
- 🔄 **AI Provider Switching:** Choose between Gemini and Groq.

## 🛠️ Technologies Used

- Python
- Streamlit
- Google Gemini API
- Groq API
- Scikit-learn
- PyPDF
- Python-docx
- BeautifulSoup
- Requests

## 📁 Project Structure

```text
sourcemind-ai/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── .streamlit/
│   └── secrets.toml
│
└── data/
    └── notebooks.json
```

## 🔑 API Configuration

SourceMind AI supports two AI providers.

### Gemini API

Get your API key:

https://aistudio.google.com/apikey

### Groq API

Get your API key:

https://console.groq.com/keys

Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
GROQ_API_KEY = "YOUR_GROQ_API_KEY"
```

Never upload your API keys to a public GitHub repository.

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/sourcemind-ai.git
```

Enter the project folder:

```bash
cd sourcemind-ai
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

Open:

http://localhost:8501

## ☁️ Deployment

You can deploy SourceMind AI using Streamlit Community Cloud.

1. Push your project to GitHub.
2. Visit https://share.streamlit.io/
3. Connect your GitHub account.
4. Select your SourceMind AI repository.
5. Set the main file to `app.py`.
6. Add your API keys in the deployment secrets settings.
7. Click Deploy.

## ⚠️ Current Limitations

This initial version uses TF-IDF retrieval rather than a dedicated semantic vector database.

- Scanned PDFs require OCR support.
- Audio and video features currently generate scripts rather than actual media.
- Website extraction supports basic publicly accessible webpages.
- Local JSON storage is suitable for a prototype, not multi-user production.
- Source citations reference imported document pages, but answers should be verified against the original material.

## 🔮 Future Improvements

- Semantic search with vector embeddings.
- ChromaDB integration.
- YouTube transcript importing.
- OCR for scanned documents.
- Real audio generation.
- Video generation.
- User authentication.
- Cloud database and persistent storage.
- Advanced source-grounded citations.
- Export to PDF and PowerPoint.

## 🤝 Contributing

Contributions, ideas and suggestions are welcome!

1. Fork this repository.
2. Create a feature branch.
3. Make your changes.
4. Submit a pull request.

## 📄 License

This project is available under the MIT License.

## ❤️ Acknowledgements

Inspired by Google NotebookLM.

Built with Python, Streamlit, Gemini and Groq.

**SourceMind AI — Research Smarter. Learn Faster.**
2. requirements.txt
Python dependencies

text

streamlit
google-genai
groq
pypdf
python-docx
beautifulsoup4
requests
scikit-learn
numpy
3. Recommended additional file: .gitignore

text

.streamlit/secrets.toml
data/
__pycache__/
.venv/
venv/
.env
*.pyc
4. Your GitHub repository should look like this
sourcemind-ai

Ready for GitHub
app.py

Main application

README.md

Project documentation

requirements.txt

Python dependencies

.gitignore

Files to exclude

.streamlit/secrets.toml

Private API configuration

Important: Add secrets.toml through your hosting platform's secret settings rather than committing it to GitHub.
