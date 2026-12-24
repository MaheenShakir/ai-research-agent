import os
from datetime import date

# Turn off CrewAI's tracing and telemetry (must be set before importing crewai)
os.environ["CREWAI_TRACING_ENABLED"] = "false"
os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"

import streamlit as st
from crewai import LLM, Agent, Crew, Process, Task
from crewai.tools import tool
from ddgs import DDGS

MODEL = "groq/openai/gpt-oss-120b"  # "groq/" tells CrewAI to use Groq


def get_api_key():
    """Read the Groq key from Streamlit secrets."""
    try:
        return st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        return None


def run_research(topic, api_key):
    """Run the agent. Returns the report and the links it found."""
    sources = {}  # url -> title, filled in by the search tool

    @tool("web_search", max_usage_count=3)
    def web_search(query: str) -> str:
        """Search the web with DuckDuckGo. Input is a short search query."""
        try:
            results = DDGS().text(query, max_results=4)
        except Exception as error:
            return f"Search failed: {error}. Try a different query."

        lines = []
        for item in results:
            sources[item["href"]] = item["title"]
            # Keep snippets short to stay within Groq's free token limit
            lines.append(f"{item['title']}\n{item['href']}\n{item['body'][:250]}")
        return "\n\n".join(lines) or "No results found."

    llm = LLM(
        model=MODEL,
        api_key=api_key,
        temperature=0.3,
        max_tokens=3000,
        reasoning_effort="low",
        num_retries=3,  # retry if Groq says "too many requests"
    )

    researcher = Agent(
        role="AI Research Analyst",
        goal="Write accurate, easy to read research reports on {topic}",
        backstory=(
            "You are a careful researcher. You search the web before writing, "
            "and you never invent facts or links."
        ),
        tools=[web_search],
        llm=llm,
        max_iter=6,
        allow_delegation=False,
        verbose=True,  # shows the agent's steps in the Streamlit Cloud logs
    )

    research_task = Task(
        description=(
            "Today's date is {today}. Research this topic: {topic}\n"
            "Use the web_search tool 2 or 3 times with different short queries. "
            "Then write the report using only what you found. "
            "If the search results do not cover something, say so."
        ),
        expected_output=(
            "A Markdown report of about 500-700 words with these headings: "
            "Title, Summary, Key Findings, Challenges, Future Outlook, Conclusion. "
            "Do not add a list of sources; the app shows it separately."
        ),
        agent=researcher,
    )

    crew = Crew(
        agents=[researcher],
        tasks=[research_task],
        process=Process.sequential,
    )
    result = crew.kickoff(
        inputs={"topic": topic, "today": date.today().isoformat()}
    )
    return result.raw, sources


# ---------- Streamlit page ----------
st.set_page_config(page_title="AI Research Agent", page_icon="🔎")
st.title("🔎 AI Research Agent")
st.write("Type a topic and the agent will search the web and write a report.")

api_key = get_api_key()
if not api_key:
    st.error("GROQ_API_KEY is missing. Add it in your app's Settings → Secrets.")
    st.stop()

with st.form("research_form"):
    topic = st.text_input("Research topic", placeholder="e.g. AI in healthcare")
    submitted = st.form_submit_button("Generate report")

if submitted:
    if not topic.strip():
        st.warning("Please type a topic first.")
    else:
        st.session_state.pop("report", None)
        try:
            with st.spinner("Researching... this can take a minute or two."):
                report, sources = run_research(topic.strip(), api_key)
            if not sources:
                st.error("The web search returned nothing. Please try again shortly.")
            else:
                st.session_state["report"] = report
                st.session_state["sources"] = sources
        except Exception as error:
            if "rate" in str(error).lower() and "limit" in str(error).lower():
                st.error("Groq's free limit was reached. Wait a minute and try again.")
            else:
                st.error(f"Something went wrong: {error}")

# Shown from session_state so the report stays after clicking Download
if "report" in st.session_state:
    links = "\n".join(
        f"- [{title}]({url})" for url, title in st.session_state["sources"].items()
    )
    full_report = f"{st.session_state['report']}\n\n## Sources searched\n{links}\n"
    st.markdown(full_report)
    st.download_button(
        "Download report", full_report, file_name="report.md", mime="text/markdown"
    )
