# 🔎 AI Research Agent

An AI-powered app that searches the web and writes a research report on any topic in minutes.

**🚀 Live App:** [Click here](https://your-app-link.streamlit.app)

## Screenshot
![App screenshot](screenshot.png)

## Features
- Single AI agent built with CrewAI
- Free web search using DuckDuckGo
- Structured report with summary, key findings and future outlook
- Shows the sources it searched
- Download the report as a Markdown file

## How It Works
1. You enter a research topic.
2. The agent searches the web.
3. The language model reads the search results.
4. It writes a report that you can read and download.

## Tech Stack
| Tool | Purpose |
|---|---|
| CrewAI | AI agent framework |
| Groq (`openai/gpt-oss-120b`) | Language model |
| DuckDuckGo (`ddgs`) | Web search |
| Streamlit | Web interface |

## Project Structure
```
ai-research-agent/
├── app.py
├── requirements.txt
├── README.md
└── screenshot.png
```

## Deploy on Streamlit Cloud
1. Get a free API key from [Groq Console](https://console.groq.com/keys).
2. Create a new app on [Streamlit Cloud](https://share.streamlit.io) from this repository.
3. Set the main file to `app.py` and Python to 3.12.
4. Add `GROQ_API_KEY = "your-key"` in Secrets.


