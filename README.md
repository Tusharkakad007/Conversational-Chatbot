# 💬 Conversational Chatbot

A multi-turn conversational chatbot powered by **Google Gemini 2.0 Flash** via **LangChain**, with a **Streamlit** frontend. Features session-based memory, prompt templating, and a sleek dark-themed UI.

## ✨ Features

- **Multi-turn conversations** — Remembers context across messages using session-based memory
- **Gemini 2.0 Flash** — Fast, capable LLM from Google
- **LangChain integration** — Prompt templating, streaming, and history management
- **Streamlit frontend** — Clean, responsive dark-mode chat interface
- **Session management** — Each conversation gets its own session history
- **Customizable** — Adjustable creativity (temperature) and example prompts
- **Secure** — API keys managed via `.env` or Streamlit secrets

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd conversational-chatbot
```

### 2. Set up a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API key

Copy the example environment file and add your Google API key:

```bash
copy .env.example .env     # On Windows
cp .env.example .env       # On macOS / Linux
```

Then edit `.env` and add your key:

```
GOOGLE_API_KEY=your_actual_api_key_here
```

> **Get a free API key:** [Google AI Studio](https://aistudio.google.com/app/apikey)

### 5. Run the app

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## ☁️ Deployment (Streamlit Community Cloud)

### 1. Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

### 2. Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub
2. Click **"New app"**
3. Select your repository, branch (`main`), and main file (`app.py`)
4. In **"Advanced settings"**, add your secret:
   - `GOOGLE_API_KEY` = your Google API key
5. Click **"Deploy"**

That's it! Your chatbot will be live at `https://<yourapp>.streamlit.app`.

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| [Google Gemini 2.0 Flash](https://ai.google.dev/) | LLM model |
| [LangChain](https://langchain.com) | LLM orchestration, prompt templating, memory |
| [Streamlit](https://streamlit.io) | Web frontend |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | Environment variable management |

## 📁 Project Structure

```
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── .env.example            # Example environment variables
├── .streamlit/
│   └── config.toml         # Streamlit theme & server config
└── README.md               # This file
```

## 🔗 Portfolio Integration

To add this to your portfolio:

```markdown
**[💬 Conversational Chatbot](https://<your-app>.streamlit.app)** — A multi-turn AI chatbot built with Google Gemini 2.0 Flash via LangChain and Streamlit. Features session-based conversation memory, prompt templating, and a polished dark-mode UI. Deployed on Streamlit Cloud.
```

## 📄 License

MIT
