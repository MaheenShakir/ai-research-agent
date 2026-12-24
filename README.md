# 🔎 AI Research Agent

A single-agent app that searches the web and writes a research report on any topic.

## Screenshot
![App screenshot](screenshot.png)

## Tech stack
- CrewAI (agent)
- Groq `openai/gpt-oss-120b` (LLM)
- DuckDuckGo search via `ddgs` (free, no key)
- Streamlit (web app)

## Deploy on Streamlit Community Cloud
1. Create a free API key at https://console.groq.com/keys
2. Go to https://share.streamlit.io and create an app from this repository.
3. Set the main file to `app.py` and Python to 3.12 (Advanced settings).
4. Add this in Secrets: `GROQ_API_KEY = "your-key"`

## Note
AI can make mistakes. Check important facts against the sources.
