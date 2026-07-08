import os
import sqlite3
import uuid
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI
from langchain_community.chat_message_histories import ChatMessageHistory

load_dotenv()

st.set_page_config(page_title="Conversational Chatbot")

# ── Database setup ─────────────────────────────────────────────────────

DB_PATH = "chat_history.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    """)
    conn.commit()
    conn.close()


def get_all_sessions():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name, created_at FROM sessions ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    return rows


def get_session_name(session_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT name FROM sessions WHERE id = ?", (session_id,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else None


def create_session(session_id, name):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT OR IGNORE INTO sessions (id, name, created_at) VALUES (?, ?, ?)",
        (session_id, name, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def delete_session(session_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
    c.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    conn.commit()
    conn.close()


def load_messages(session_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT role, content FROM messages WHERE session_id = ? ORDER BY id",
        (session_id,),
    )
    rows = c.fetchall()
    conn.close()
    return [{"role": r[0], "content": r[1]} for r in rows]


def save_message(session_id, role, content):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO messages (session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
        (session_id, role, content, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


init_db()

# ── Session management ─────────────────────────────────────────────────

if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# ── LLM setup ──────────────────────────────────────────────────────────


def get_llm(temperature=0.7):
    return ChatOpenAI(
        model="openrouter/free",
        temperature=temperature,
        openai_api_base="https://openrouter.ai/api/v1",
        openai_api_key=os.getenv("OPENROUTER_API_KEY"),
    )


PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful, friendly, and knowledgeable AI assistant. "
               "You answer questions clearly and concisely. "
               "You maintain context throughout the conversation and refer back "
               "to previous messages when helpful."),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{input}"),
])

# In-memory store for LangChain session histories
if "store" not in st.session_state:
    st.session_state.store = {}


def get_session_history(session_id):
    if session_id not in st.session_state.store:
        history = ChatMessageHistory()
        # Load existing messages from DB into history
        for msg in load_messages(session_id):
            if msg["role"] == "user":
                history.add_user_message(msg["content"])
            else:
                history.add_ai_message(msg["content"])
        st.session_state.store[session_id] = history
    return st.session_state.store[session_id]


# ── UI ─────────────────────────────────────────────────────────────────

st.title("Conversational Chatbot")
st.caption("Built with OpenRouter, Google Gemma 4, LangChain, and Streamlit")

# Sidebar
with st.sidebar:
    st.header("Chat History")

    sessions = get_all_sessions()

    if sessions:
        for sid, name, _ in sessions:
            col1, col2 = st.columns([4, 1])
            with col1:
                if st.button(name, use_container_width=True, key=f"session_{sid}"):
                    st.session_state.current_session_id = sid
                    st.session_state.messages = load_messages(sid)
                    if sid in st.session_state.store:
                        del st.session_state.store[sid]
                    st.rerun()
            with col2:
                if st.button("x", key=f"del_{sid}", help="Delete this chat"):
                    delete_session(sid)
                    if st.session_state.current_session_id == sid:
                        st.session_state.current_session_id = None
                        st.session_state.messages = []
                    st.rerun()

    # New chat button
    if st.button("+ New Chat", use_container_width=True, type="primary"):
        st.session_state.current_session_id = None
        st.session_state.messages = []
        st.rerun()

    st.divider()

    temperature = st.slider("Creativity", 0.0, 1.0, 0.7, 0.1)

    st.divider()

    st.header("Example Prompts")
    for prompt in [
        "Explain quantum computing in simple terms",
        "Write a Python function to check if a string is a palindrome",
        "What are the best practices for REST API design?",
        "Tell me a fun fact about space",
        "Help me debug: my list index is out of range in Python",
    ]:
        if st.button(prompt, use_container_width=True, key=f"ex_{prompt[:20]}"):
            st.session_state.example_prompt = prompt
            st.rerun()

    st.markdown("Powered by OpenRouter, Google Gemma 4, LangChain, and Streamlit")

# Check for API key
if not os.getenv("OPENROUTER_API_KEY"):
    st.warning("OpenRouter API Key not found. Set OPENROUTER_API_KEY in your .env file.")
    st.stop()

# Render existing messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Handle example prompt click
example_prompt = st.session_state.pop("example_prompt", None)

user_input = st.chat_input("Type your message here...")

if example_prompt:
    user_input = example_prompt

if user_input:
    # Create new session if none active
    if st.session_state.current_session_id is None:
        st.session_state.current_session_id = str(uuid.uuid4())
        # Name the session from first ~50 chars of user's first message
        session_name = (user_input[:47] + "...") if len(user_input) > 50 else user_input
        create_session(st.session_state.current_session_id, session_name)

    session_id = st.session_state.current_session_id

    # Add user message to UI
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Save to DB
    save_message(session_id, "user", user_input)

    # Build LangChain chain with memory
    llm = get_llm(temperature=temperature)
    chain = RunnableWithMessageHistory(
        PROMPT | llm,
        get_session_history,
        input_messages_key="input",
        history_messages_key="history",
    )

    # Stream the response
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_response = ""

        try:
            for chunk in chain.stream(
                {"input": user_input},
                config={"configurable": {"session_id": session_id}},
            ):
                if chunk.content:
                    full_response += chunk.content
                    placeholder.markdown(full_response + "|")

            placeholder.markdown(full_response)

        except Exception as e:
            err = str(e)
            if "API_KEY" in err or "not found" in err.lower() or "401" in err:
                full_response = ("Invalid or missing API key. "
                                 "Make sure your OPENROUTER_API_KEY is correct. "
                                 "Get one from https://openrouter.ai/keys")
            elif "quota" in err.lower() or "rate" in err.lower():
                full_response = "Rate limit or quota exceeded. Please wait and try again."
            else:
                full_response = f"Error: {err}"
            placeholder.markdown(full_response)

    # Save assistant response
    st.session_state.messages.append({"role": "assistant", "content": full_response})
    save_message(session_id, "assistant", full_response)
    st.rerun()
