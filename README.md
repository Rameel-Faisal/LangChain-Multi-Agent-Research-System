# LangChain Multi-Agent Research System

A multi-agent AI research assistant built with **Python, LangChain, Groq, Tavily, and Streamlit**. It searches the web for a given topic, extracts useful information from webpages, generates a structured research report, and evaluates the report with an AI critic.

The project demonstrates how specialized AI agents and chains can work together in a sequential research workflow.

## Features

- **Web research:** Search for relevant information using the Tavily API.
- **Search agent:** Finds useful web resources for a user-provided research topic.
- **Reader agent:** Selects a relevant URL and extracts readable webpage content.
- **Webpage extraction:** Uses Trafilatura, Readability, and BeautifulSoup as extraction strategies and fallbacks.
- **Report generation:** Produces a structured report with an introduction, key findings, conclusion, and source URLs.
- **AI review:** Evaluates the report and returns a score, strengths, improvement areas, and a verdict.
- **Streamlit interface:** Provides a browser-based interface to run the workflow and view its outputs.
- **Markdown export:** Allows the generated report to be downloaded as a Markdown file.

## Architecture

The application runs four stages in sequence:

```text
                    User enters a research topic
                                |
                                v
                      Streamlit interface
                            (app.py)
                                |
                                v
                       Research workflow
                         (pipeline)
                                |
                                v
                       1. Search Agent
                      Groq LLM + Tavily
                                |
                         Search results
                                |
                                v
                       2. Reader Agent
                    Groq LLM + scrape_url
                                |
                      Extracted web content
                                |
                                v
                        3. Writer Chain
                   Prompt -> LLM -> Parser
                                |
                        Research report
                                |
                                v
                        4. Critic Chain
                   Prompt -> LLM -> Parser
                                |
                                v
                 Final report and evaluation
```

### Component responsibilities

| Component | Responsibility |
|---|---|
| Search Agent | Searches the web for relevant information about the research topic. |
| Reader Agent | Uses the search output to identify a relevant URL and retrieve its content. |
| `web_search` tool | Provides web-search functionality through Tavily. |
| `scrape_url` tool | Fetches a webpage and attempts to extract its readable text. |
| Writer Chain | Combines the topic and gathered research to generate a structured report. |
| Critic Chain | Reviews the report and returns a score and written feedback. |
| Streamlit app | Collects the topic, runs the stages, displays results, and provides a report download. |

The Search and Reader components are agents that can use the tools made available to them. The Writer and Critic are chains: each follows a defined prompt-to-model workflow.

## Technology stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| LangChain | Agent, tool, prompt-template, and chain orchestration |
| Groq | LLM API provider |
| GPT-OSS-20B | Model configured for use through Groq |
| Tavily | Web search |
| Streamlit | Interactive web interface |
| Requests | Fetches webpage HTML |
| Trafilatura | Extracts main article content |
| Readability-lxml | Secondary article extraction |
| BeautifulSoup4 | Parses HTML and extracts text |
| python-dotenv | Loads environment variables from `.env` |

## Project structure

```text
LangChain-Multi-Agent-Research-System/
|
|-- app.py
|-- main.py
|-- requirements.txt
|-- README.md
|-- .gitignore
|-- .env.example
|
`-- src/
    |-- __init__.py
    |
    |-- agents/
    |   |-- __init__.py
    |   `-- agents.py
    |
    |-- tools/
    |   |-- __init__.py
    |   `-- tools.py
    |
    `-- pipelines/
        |-- __init__.py
        `-- pipelines.py
```

`app.py` contains the Streamlit interface. `main.py` is the command-line entry point. The `src` package contains the agents, tools, and pipeline implementation.

## Requirements

- Python 3.11 or newer
- A Groq API key
- A Tavily API key
- Git

## Installation

The following instructions use Windows PowerShell. The project uses Python's built-in `venv`; Conda is not required.

### 1. Clone the repository

```powershell
git clone https://github.com/Rameel-Faisal/LangChain-Multi-Agent-Research-System.git
cd LangChain-Multi-Agent-Research-System
```

### 2. Create and activate a virtual environment

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

When the environment is active, `(.venv)` should appear at the beginning of the terminal prompt.

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you are setting up the project manually, make sure `requirements.txt` includes the packages used by the current source code, including the Groq integration (`langchain-groq`), the Tavily integration, Streamlit, and the webpage-extraction libraries.

### 4. Configure API keys

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

The LLM is configured in `src/agents/agents.py`. The Groq setup used during development is:

```python
from langchain_groq import ChatGroq

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
)
```

Use a model identifier currently available to your Groq account. This project uses Groq for model access, so an `OPENAI_API_KEY` is not required for this configuration.

**Never commit your real `.env` file or expose API keys in source code.**

### 5. Run the Streamlit application

From the project root:

```powershell
streamlit run app.py
```

Open the local URL printed by Streamlit, usually:

```text
http://localhost:8501
```

Enter a research topic and start the research pipeline.

### 6. Run the command-line entry point

If `main.py` is configured to run the pipeline:

```powershell
python main.py
```

## How it works

1. **User input:** The user enters a research topic in the Streamlit interface.
2. **Search:** The Search Agent receives the topic and uses the Tavily search tool to find relevant web information.
3. **Read:** The Reader Agent receives the search results, selects a relevant URL, and uses the scraping tool to extract webpage content.
4. **Combine:** The application combines the search output and extracted content into research material.
5. **Write:** The Writer Chain receives the topic and research material and generates a structured report.
6. **Review:** The Critic Chain reviews the report and returns a score, strengths, areas to improve, and a one-line verdict.
7. **Display and export:** The Streamlit interface displays the results and provides a Markdown download of the report.

## Report format

The Writer Chain is instructed to produce:

- Introduction
- Key Findings (at least three explained points)
- Conclusion
- Sources (URLs found in the gathered research)

The Critic Chain is instructed to produce:

- Score out of 10
- Strengths
- Areas to Improve
- One-line verdict

## Security

- Keep API keys in `.env`, not in Python source files.
- Add `.env` to `.gitignore`.
- Commit an `.env.example` containing placeholder values only.
- If an API key has been committed or exposed, revoke it and create a replacement.
- GitHub Push Protection can block commits containing secrets. Removing `.env` from the working directory is not sufficient if the secret remains in an earlier commit; remove it from the affected Git history before pushing again.

A suitable `.gitignore` includes:

```gitignore
.env
.env.*
!.env.example
.venv/
venv/
__pycache__/
*.py[cod]
```

## Current limitations

- The Critic Chain evaluates the report, but the current workflow does not automatically send its feedback back to the Writer Chain for revision.
- Listing source URLs does not guarantee that every statement in the report has been independently verified against those sources.
- The Reader Agent's current workflow focuses on selecting a relevant URL from the search results; broader multi-source comparison can be added.
- The critic's score is an LLM-generated assessment, not an objective benchmark.

## Possible future improvements

- Add a writer–critic revision loop.
- Read and compare multiple sources for each topic.
- Improve citation and claim verification.
- Add retries, timeouts, and structured logging for more reliable execution.
- Add structured evaluation criteria for report quality.
- Add support for exporting reports in additional formats.

## Learning objectives

This project is also a practical way to explore AI engineering concepts:

- Python functions, modules, packages, imports, and virtual environments
- LangChain tools and the `@tool` decorator
- Agent tool-calling and message-based invocation
- Prompt templates and prompt variables
- LCEL chains using the pipe operator (`|`)
- Output parsing with `StrOutputParser`
- Pipeline orchestration and state management
- Streamlit session state and interface development

## License

No license is specified here. Add a `LICENSE` file if you want to publish the repository under a particular open-source license.

---

Built as a hands-on learning project with Python, LangChain, Groq, Tavily, and Streamlit.
