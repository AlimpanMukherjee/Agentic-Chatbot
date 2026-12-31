# LangGraph Agentic AI Chatbot

An interactive, stateful Agentic AI web application built with **Streamlit**, **LangGraph**, **LangChain**, **Groq**, and **Tavily**. The application provides a configurable interface where users can select an LLM provider, choose a model, and run three distinct LangGraph workflows: a standard conversational chatbot (`Basic Chatbot`), a web-search-enabled agentic loop (`Chatbot With Web`), and an automated AI news fetcher and summarizer (`AI News`).

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Complete Project Directory Structure](#2-complete-project-directory-structure)
3. [File-by-File Functional Explanation](#3-file-by-file-functional-explanation)
4. [Inter-File Dependencies and Relationships](#4-inter-file-dependencies-and-relationships)
5. [Complete Application Execution Flow](#5-complete-application-execution-flow)
6. [Detailed Data Flow](#6-detailed-data-flow)
7. [Dependencies and Technologies](#7-dependencies-and-technologies)
8. [Configuration and Environment Variables](#8-configuration-and-environment-variables)
9. [Setup and Installation Guide](#9-setup-and-installation-guide)
10. [Functionality Breakdown](#10-functionality-breakdown)
11. [Execution Examples](#11-execution-examples)
12. [Important Architectural Decisions](#12-important-architectural-decisions)
13. [Error Handling and Troubleshooting](#13-error-handling-and-troubleshooting)
14. [Future Maintenance and Extension Guide](#14-future-maintenance-and-extension-guide)

---

## 1. Project Overview

### What the Project Does
This project implements a modular **LangGraph-based Agentic AI application** wrapped in a **Streamlit** web UI. Users can converse with Groq-hosted Large Language Models (LLMs) directly, use autonomous web search in a tool-calling loop, or fetch and summarize recent AI news into saved Markdown reports.

### The Problem It Solves
Standalone LLM scripts lack a unified interface for switching between plain chat, tool-augmented agentic loops, and multi-step pipelines (fetch $\rightarrow$ summarize $\rightarrow$ save). This codebase separates **UI configuration**, **Streamlit rendering**, **LLM initialization**, **graph state**, **node logic**, **external tools**, and **graph compilation** into distinct Python packages.

### Primary Objectives
- Provide a clean, extensible architecture for building stateful LangGraph workflows.
- Decouple UI dropdown options and page metadata from application code via an `.ini` configuration file.
- Support single-node chat, conditional tool-calling loops (`chatbot` $\leftrightarrow$ `tools`), and sequential multi-node pipelines (`fetch_news` $\rightarrow$ `summarize_news` $\rightarrow$ `save_result`).

### Major Functionalities
- **Dynamic Sidebar Configuration:** Loads page title, LLM options, model options, and use cases from `uiconfigfile.ini`, and captures `GROQ_API_KEY` and `TAVILY_API_KEY` securely via password inputs.
- **Basic Chatbot:** Streams responses from a single-node LangGraph (`START` $\rightarrow$ `chatbot` $\rightarrow$ `END`) using `ChatGroq`.
- **Chatbot With Web:** Compiles a tool-calling LangGraph (`START` $\rightarrow$ `chatbot` $\leftrightarrow$ `tools`, ending via `tools_condition`) that binds `TavilySearchResults` to `ChatGroq` and displays human, tool, and AI messages in the Streamlit chat UI.
- **AI News:** Runs a 3-node sequential LangGraph (`fetch_news` $\rightarrow$ `summarize_news` $\rightarrow$ `save_result` $\rightarrow$ `END`) for a selected time frame (`Daily`, `Weekly`, `Monthly`), fetches AI news via `TavilyClient`, summarizes articles using `ChatGroq`, saves `./AINews/{frequency}_summary.md`, and renders the Markdown report in Streamlit.

### Technologies and Frameworks Used
- **UI Framework:** Streamlit
- **Agent Orchestration:** LangGraph (`StateGraph`, `ToolNode`, `tools_condition`)
- **LLM & Tool Abstractions:** LangChain (`langchain_core`, `langchain_community`, `langchain_groq`)
- **Web Search & News API:** Tavily (`tavily-python`: `TavilyClient` & `TavilySearchResults`)
- **Configuration:** Python standard library `configparser`

---

## 2. Complete Project Directory Structure

```text
AgenticAiProject/
│
├── .gitignore
├── .vscode/
│   └── settings.json
├── AINews/
│   ├── daily_summary.md
│   └── weekly_summary.md
├── EXECUTION_FLOW.md
├── README.md
├── app.py
├── pyrefly.toml
├── requirements.txt
│
└── src/
    ├── __init__.py
    └── langgraphagenticai/
        ├── __init__.py
        ├── main.py
        │
        ├── LLMS/
        │   ├── __init__.py
        │   └── groqllm.py
        │
        ├── graph/
        │   ├── __init__.py
        │   └── graph_builder.py
        │
        ├── nodes/
        │   ├── __init__.py
        │   ├── ai_news_node.py
        │   ├── basic_chatbot_node.py
        │   └── chatbot_with_Tool_node.py
        │
        ├── state/
        │   ├── __init__.py
        │   └── state.py
        │
        ├── tools/
        │   ├── __init__.py
        │   └── search_tool.py
        │
        └── ui/
            ├── __init__.py
            ├── uiconfigfile.ini
            ├── uiconfigfile.py
            └── streamlitui/
                ├── display_result.py
                └── loadui.py
```

### Directory and File Purpose Summary

| Path | Type | Essential / Optional | Purpose & Interactions |
|---|---|---|---|
| `app.py` | File | Essential | Root Streamlit entry point. Calls `load_langgraph_agenticai_app()` from `src/langgraphagenticai/main.py`. |
| `requirements.txt` | File | Essential | Lists Python package dependencies installed via `pip`. |
| `.gitignore` | File | Optional (Repo hygiene) | Ignores the local `venv/` directory from Git tracking. |
| `.vscode/settings.json` | File | Optional (IDE) | Sets `python.defaultInterpreterPath` to `${workspaceFolder}/venv/python.exe`. |
| `pyrefly.toml` | File | Optional (IDE/LSP) | Configures Pyrefly (`python-interpreter-path = "venv/python.exe"`). |
| `AINews/` | Folder | Runtime-generated | Stores generated AI News Markdown summaries (e.g., `daily_summary.md`, `weekly_summary.md`). Created automatically by `ai_news_node.py`. |
| `README.md` | File | Documentation | Comprehensive project architecture and developer documentation. |
| `EXECUTION_FLOW.md` | File | Documentation | Standalone Mermaid execution flowcharts and call sequence diagrams. |
| `src/` | Folder | Essential | Top-level source package container. |
| `src/__init__.py` | File | Essential | Marks `src` as a Python package. |
| `src/langgraphagenticai/` | Folder | Essential | Main application package containing all core modules. |
| `src/langgraphagenticai/__init__.py` | File | Essential | Marks `langgraphagenticai` as a Python package. |
| `src/langgraphagenticai/main.py` | File | Essential | Application orchestrator connecting UI input, LLM setup, graph compilation, and result display. |
| `src/langgraphagenticai/LLMS/` | Folder | Essential | Package for LLM provider wrappers. |
| `src/langgraphagenticai/LLMS/__init__.py` | File | Essential | Marks `LLMS` as a Python package. |
| `src/langgraphagenticai/LLMS/groqllm.py` | File | Essential | Initializes `ChatGroq` using UI-provided model name and API key. Imported by `main.py`. |
| `src/langgraphagenticai/graph/` | Folder | Essential | Package for LangGraph workflow construction. |
| `src/langgraphagenticai/graph/__init__.py` | File | Essential | Marks `graph` as a Python package. |
| `src/langgraphagenticai/graph/graph_builder.py` | File | Essential | Defines `GraphBuilder` to assemble and compile `StateGraph` instances for each use case. Imported by `main.py`. |
| `src/langgraphagenticai/nodes/` | Folder | Essential | Package for LangGraph node implementations. |
| `src/langgraphagenticai/nodes/__init__.py` | File | Essential | Marks `nodes` as a Python package. |
| `src/langgraphagenticai/nodes/basic_chatbot_node.py` | File | Essential | Defines `BasicChatbotNode` for plain LLM chat. Used by `graph_builder.py`. |
| `src/langgraphagenticai/nodes/chatbot_with_Tool_node.py` | File | Essential | Defines `ChatbotWithToolNode` for tool-bound LLM chat. Used by `graph_builder.py`. |
| `src/langgraphagenticai/nodes/ai_news_node.py` | File | Essential | Defines `AINewsNode` (`fetch_news`, `summarize_news`, `save_result`). Used by `graph_builder.py`. |
| `src/langgraphagenticai/state/` | Folder | Essential | Package for LangGraph state schemas. |
| `src/langgraphagenticai/state/__init__.py` | File | Essential | Marks `state` as a Python package. |
| `src/langgraphagenticai/state/state.py` | File | Essential | Defines the `State` `TypedDict` with `add_messages` reducer. Imported by `graph_builder.py`, `basic_chatbot_node.py`, and `chatbot_with_Tool_node.py`. |
| `src/langgraphagenticai/tools/` | Folder | Essential | Package for LangChain/LangGraph tools. |
| `src/langgraphagenticai/tools/__init__.py` | File | Essential | Marks `tools` as a Python package. |
| `src/langgraphagenticai/tools/search_tool.py` | File | Essential | Instantiates `TavilySearchResults` and wraps it in a LangGraph `ToolNode`. Imported by `graph_builder.py`. |
| `src/langgraphagenticai/ui/` | Folder | Essential | Package for UI configuration and Streamlit components. |
| `src/langgraphagenticai/ui/__init__.py` | File | Essential | Marks `ui` as a Python package. |
| `src/langgraphagenticai/ui/uiconfigfile.ini` | File | Essential | INI configuration storing page title, LLM options, use cases, and Groq model list. Read by `uiconfigfile.py`. |
| `src/langgraphagenticai/ui/uiconfigfile.py` | File | Essential | Defines `Config` to parse `uiconfigfile.ini`. Imported by `loadui.py`. |
| `src/langgraphagenticai/ui/streamlitui/` | Folder | Essential | Namespace package containing Streamlit UI rendering and result display classes. |
| `src/langgraphagenticai/ui/streamlitui/loadui.py` | File | Essential | Defines `LoadStreamlitUI` to render sidebar widgets, AI News controls, and collect user controls/keys. Imported by `main.py`. |
| `src/langgraphagenticai/ui/streamlitui/display_result.py` | File | Essential | Defines `DisplayResultStreamlit` to execute the compiled graph and render chat messages or AI News Markdown in Streamlit. Imported by `main.py`. |

---

## 3. File-by-File Functional Explanation

### 3.1 `app.py`
- **Location:** `app.py` (project root)
- **Primary Responsibility:** Application entry point invoked by Streamlit (`streamlit run app.py`).
- **Classes / Functions:** Calls `load_langgraph_agenticai_app()` under `if __name__ == "__main__":`.
- **Internal Dependencies:** Imports `load_langgraph_agenticai_app` from `src.langgraphagenticai.main`.
- **Execution Stage:** Stage 1 (Startup).

### 3.2 `src/langgraphagenticai/main.py`
- **Location:** `src/langgraphagenticai/main.py`
- **Primary Responsibility:** Central application controller that coordinates UI loading, input routing (chat prompt vs. AI News fetch button), LLM configuration, graph construction, and result rendering.
- **Functions:**
  - `load_langgraph_agenticai_app()`:
    1. Instantiates `LoadStreamlitUI()` and calls `ui.load_streamlit_ui()` to obtain `user_input`.
    2. Validates that `user_input` is non-empty; otherwise displays `st.error(...)` and returns.
    3. Checks `st.session_state.get("IsFetchButtonClicked", False)`:
       - If `True`: sets `user_message = st.session_state.timeframe` (`"Daily"`, `"Weekly"`, or `"Monthly"`).
       - Else: captures `user_message = st.chat_input("Enter your message:")`.
    4. When `user_message` is present:
       - Instantiates `GroqLLM(user_controls_input=user_input)` and calls `get_llm_model()`.
       - Extracts `selected_usecase` from `user_input`.
       - Instantiates `GraphBuilder(model)` and calls `graph_builder.setup_graph(usecase)`.
       - Prints `user_message` to stdout and calls `DisplayResultStreamlit(usecase, graph, user_message).display_result_on_ui()`.
- **External Libraries Used:** `streamlit` (`st`).
- **Internal Dependencies:** `LoadStreamlitUI`, `GroqLLM`, `GraphBuilder`, `DisplayResultStreamlit`.
- **Depended On By:** `app.py`.
- **Execution Stage:** Stage 2 (Orchestration).

### 3.3 `src/langgraphagenticai/ui/uiconfigfile.ini`
- **Location:** `src/langgraphagenticai/ui/uiconfigfile.ini`
- **Primary Responsibility:** Static INI configuration file defining UI metadata and selectable dropdown options.
- **Keys (`[DEFAULT]`):**
  - `PAGE_TITLE`: `"LangGraph: Build Stateful Agentic AI graph"`
  - `LLM_OPTIONS`: `"Groq"`
  - `USECASE_OPTIONS`: `"Basic Chatbot, Chatbot With Web, AI News"`
  - `GROQ_MODEL_OPTIONS`: `"openai/gpt-oss-120b, openai/gpt-oss-20b, qwen/qwen3.8-27b"`
- **Depended On By:** `src/langgraphagenticai/ui/uiconfigfile.py`.
- **Execution Stage:** Stage 3 (UI Initialization).

### 3.4 `src/langgraphagenticai/ui/uiconfigfile.py`
- **Location:** `src/langgraphagenticai/ui/uiconfigfile.py`
- **Primary Responsibility:** Reads and parses `uiconfigfile.ini` into Python strings and lists.
- **Classes:** `Config` (wraps `configparser.ConfigParser`).
- **Methods:** `__init__`, `get_llm_options()`, `get_usecase_options()`, `get_groq_model_options()`, `get_page_title()`.
- **External Libraries Used:** `configparser.ConfigParser` (standard library).
- **Depended On By:** `src/langgraphagenticai/ui/streamlitui/loadui.py`.
- **Execution Stage:** Stage 3 (UI Initialization).

### 3.5 `src/langgraphagenticai/ui/streamlitui/loadui.py`
- **Location:** `src/langgraphagenticai/ui/streamlitui/loadui.py`
- **Primary Responsibility:** Renders the Streamlit page header and sidebar controls, manages session state flags, and collects user selections and API keys.
- **Classes:** `LoadStreamlitUI` (manages `self.config = Config()` and `self.user_controls = {}`).
- **Methods:**
  - `load_streamlit_ui(self)` $\rightarrow$ `dict`:
    - Sets page config (`layout="wide"`), header, and initializes `st.session_state.timeframe = ''` and `st.session_state.IsFetchButtonClicked = False`.
    - Renders `Select LLM` and (when `Groq`) `Select Model` + `API Key` (`GROQ_API_KEY`).
    - Renders `Select Usecases`.
    - When `selected_usecase` is `"Chatbot With Web"` or `"AI News"`: renders `TAVILY_API_KEY` password input and stores it in `os.environ["TAVILY_API_KEY"]`, `st.session_state["TAVILY_API_KEY"]`, and `self.user_controls["TAVILY_API_KEY"]`.
    - When `selected_usecase == "AI News"`: renders `📰 AI News Explorer`, a `📅 Select Time Frame` selectbox (`["Daily", "Weekly", "Monthly"]`), and a `🔍 Fetch Latest AI News` button that sets `st.session_state.IsFetchButtonClicked = True` and `st.session_state.timeframe = time_frame`.
- **External Libraries Used:** `streamlit`, `os`.
- **Internal Dependencies:** `src.langgraphagenticai.ui.uiconfigfile.Config`.
- **Depended On By:** `src/langgraphagenticai/main.py`.
- **Execution Stage:** Stage 3 (UI Rendering & Input Collection).

### 3.6 `src/langgraphagenticai/LLMS/groqllm.py`
- **Location:** `src/langgraphagenticai/LLMS/groqllm.py`
- **Primary Responsibility:** Configures and returns a `ChatGroq` LLM client instance.
- **Classes:** `GroqLLM` (`__init__(self, user_controls_input)`, `get_llm_model(self)`).
- **External Libraries Used:** `os`, `streamlit`, `langchain_groq.ChatGroq`.
- **Depended On By:** `src/langgraphagenticai/main.py`.
- **Execution Stage:** Stage 4 (LLM Initialization).

### 3.7 `src/langgraphagenticai/state/state.py`
- **Location:** `src/langgraphagenticai/state/state.py`
- **Primary Responsibility:** Defines the shared `State(TypedDict)` schema with `messages: Annotated[list, add_messages]`.
- **External Libraries Used:** `typing_extensions.TypedDict`, `typing.Annotated`, `langgraph.graph.message.add_messages` (also contains an unused `from email import message` import).
- **Depended On By:** `graph_builder.py`, `basic_chatbot_node.py`, `chatbot_with_Tool_node.py`.
- **Execution Stage:** Stage 5 (Graph Compilation & Execution).

### 3.8 `src/langgraphagenticai/tools/search_tool.py`
- **Location:** `src/langgraphagenticai/tools/search_tool.py`
- **Primary Responsibility:** Instantiates `[TavilySearchResults(max_results=2)]` via `get_tools()` and wraps them in `ToolNode(tools=tools)` via `create_tool_node(tools)`.
- **External Libraries Used:** `langchain_community.tools.tavily_search.TavilySearchResults`, `langgraph.prebuilt.ToolNode`.
- **Depended On By:** `src/langgraphagenticai/graph/graph_builder.py`.
- **Execution Stage:** Stage 5 & 6 (`Chatbot With Web`).

### 3.9 `src/langgraphagenticai/nodes/basic_chatbot_node.py`
- **Location:** `src/langgraphagenticai/nodes/basic_chatbot_node.py`
- **Primary Responsibility:** Implements `BasicChatbotNode` with `process(self, state: State) -> dict` invoking `self.llm.invoke(state['messages'])`.
- **Internal Dependencies:** `src.langgraphagenticai.state.state.State`.
- **Depended On By:** `src/langgraphagenticai/graph/graph_builder.py`.
- **Execution Stage:** Stage 5 & 6 (`Basic Chatbot`).

### 3.10 `src/langgraphagenticai/nodes/chatbot_with_Tool_node.py`
- **Location:** `src/langgraphagenticai/nodes/chatbot_with_Tool_node.py`
- **Primary Responsibility:** Implements `ChatbotWithToolNode` with `create_chatbot(self, tools)` which binds tools via `self.llm.bind_tools(tools)` and returns a `chatbot_node(state: State)` closure.
- **Internal Dependencies:** `src.langgraphagenticai.state.state.State`.
- **Depended On By:** `src/langgraphagenticai/graph/graph_builder.py`.
- **Execution Stage:** Stage 5 & 6 (`Chatbot With Web`).

### 3.11 `src/langgraphagenticai/nodes/ai_news_node.py`
- **Location:** `src/langgraphagenticai/nodes/ai_news_node.py`
- **Primary Responsibility:** Implements the 3-step AI News pipeline inside `AINewsNode`.
- **Important Classes:**
  - `AINewsNode`: Holds `self.tavily = TavilyClient()`, `self.llm = llm`, and `self.state = {}`.
- **Important Methods:**
  - `fetch_news(self, state: dict) -> dict`:
    - Reads `frequency = state['messages'][0].content.lower()` (`daily`, `weekly`, `monthly`).
    - Maps frequency to `time_range` (`d`, `w`, `m`, `y`) and `days` (`1`, `7`, `30`, `366`).
    - Calls `self.tavily.search(query="Top Artificial Intelligence (AI) technology news India and globally", topic="news", ..., max_results=20)` and stores `results` in `state['news_data']` and `self.state['news_data']`.
  - `summarize_news(self, state: dict) -> dict`:
    - Formats `news_items` (`Content`, `URL`, `Date`) into a `ChatPromptTemplate` requesting IST-dated Markdown (`### [Date]` / `- [Summary](URL)`).
    - Invokes `self.llm.invoke(...)` and stores `response.content` in `state['summary']` and `self.state['summary']`.
  - `save_result(self, state) -> dict`:
    - Builds `filename = f"./AINews/{frequency}_summary.md"`, ensures the directory exists via `os.makedirs(os.path.dirname(filename), exist_ok=True)`, writes the Markdown file with `encoding='utf-8'`, and stores `self.state['filename']`.
- **External Libraries Used:** `os`, `tavily.TavilyClient`, `langchain_core.prompts.ChatPromptTemplate`.
- **Depended On By:** `src/langgraphagenticai/graph/graph_builder.py`.
- **Execution Stage:** Stage 5 & 6 (`AI News`).

### 3.12 `src/langgraphagenticai/graph/graph_builder.py`
- **Location:** `src/langgraphagenticai/graph/graph_builder.py`
- **Primary Responsibility:** Builds and compiles the `StateGraph` for `"Basic Chatbot"`, `"Chatbot With Web"`, and `"AI News"`.
- **Important Methods:**
  - `basic_chatbot_build_graph()`: `START` $\rightarrow$ `"chatbot"` $\rightarrow$ `END`.
  - `chatbot_with_tools_build_graph()`: `START` $\rightarrow$ `"chatbot"` $\leftrightarrow$ `"tools"` (via `tools_condition`).
  - `ai_news_builder_graph()`: Adds `"fetch_news"`, `"summarize_news"`, `"save_result"`, sets entry point `"fetch_news"`, and connects `"fetch_news"` $\rightarrow$ `"summarize_news"` $\rightarrow$ `"save_result"` $\rightarrow$ `END`.
  - `setup_graph(usecase: str)`: Dispatches to the matching builder method and returns `self.graph_builder.compile()`.
- **External Libraries Used:** `langgraph.graph` (`StateGraph`, `START`, `END`), `langgraph.prebuilt` (`tools_condition`, `ToolNode`).
- **Internal Dependencies:** `State`, `BasicChatbotNode`, `ChatbotWithToolNode`, `AINewsNode`, `get_tools`, `create_tool_node`.
- **Depended On By:** `src/langgraphagenticai/main.py`.
- **Execution Stage:** Stage 5 (Graph Setup & Compilation).

### 3.13 `src/langgraphagenticai/ui/streamlitui/display_result.py`
- **Location:** `src/langgraphagenticai/ui/streamlitui/display_result.py`
- **Primary Responsibility:** Executes the compiled LangGraph workflow and renders output in Streamlit.
- **Methods:**
  - `display_result_on_ui(self)`:
    - `"Basic Chatbot"`: Runs `graph.stream({'messages': ("user", user_message)})` and renders `user` and `assistant` chat bubbles.
    - `"Chatbot With Web"`: Runs `graph.invoke({"messages": [user_message]})` and renders `HumanMessage`, `ToolMessage` (wrapped in `"Tool Call Start"` / `"Tool Call End"`), and `AIMessage`.
    - `"AI News"`: Runs `graph.invoke({"messages": frequency})` inside `st.spinner("Fetching and summarizing news... ⏳")`, reads `./AINews/{frequency.lower()}_summary.md`, and renders it with `st.markdown(markdown_content, unsafe_allow_html=True)` (with `FileNotFoundError` and `Exception` handling).
- **External Libraries Used:** `streamlit`, `langchain_core.messages` (`HumanMessage`, `AIMessage`, `ToolMessage`), `json` (unused).
- **Depended On By:** `src/langgraphagenticai/main.py`.
- **Execution Stage:** Stage 6 & 7 (Execution & UI Output Rendering).

---

## 4. Inter-File Dependencies and Relationships

### Direct vs. Indirect Dependencies
- **Direct Imports:** `app.py` $\rightarrow$ `main.py` $\rightarrow$ `{loadui.py, groqllm.py, graph_builder.py, display_result.py}`. `graph_builder.py` directly imports `state.py`, `basic_chatbot_node.py`, `chatbot_with_Tool_node.py`, `ai_news_node.py`, and `search_tool.py`.
- **Indirect / Runtime Dependencies:**
  - `loadui.py` writes `os.environ["TAVILY_API_KEY"]`, which both `TavilySearchResults` (`search_tool.py`) and `TavilyClient` (`ai_news_node.py`) read implicitly from the environment at runtime.
  - `ai_news_node.py` writes `./AINews/{frequency}_summary.md`, which `display_result.py` reads from disk immediately after `graph.invoke(...)` completes.
  - `uiconfigfile.py` opens `./src/langgraphagenticai/ui/uiconfigfile.ini` relative to the working directory.

### Dependency Matrix

| Source File | Depends On | Reason |
|---|---|---|
| `app.py` | `src/langgraphagenticai/main.py` | Invokes `load_langgraph_agenticai_app()` |
| `src/langgraphagenticai/main.py` | `src/langgraphagenticai/ui/streamlitui/loadui.py` | Loads Streamlit UI and collects `user_input` |
| `src/langgraphagenticai/main.py` | `src/langgraphagenticai/LLMS/groqllm.py` | Initializes `ChatGroq` LLM instance |
| `src/langgraphagenticai/main.py` | `src/langgraphagenticai/graph/graph_builder.py` | Builds and compiles the selected LangGraph workflow |
| `src/langgraphagenticai/main.py` | `src/langgraphagenticai/ui/streamlitui/display_result.py` | Executes the compiled graph and renders output |
| `src/langgraphagenticai/ui/streamlitui/loadui.py` | `src/langgraphagenticai/ui/uiconfigfile.py` | Reads page title, LLM options, models, and use cases |
| `src/langgraphagenticai/ui/uiconfigfile.py` | `src/langgraphagenticai/ui/uiconfigfile.ini` | Parses INI configuration values |
| `src/langgraphagenticai/graph/graph_builder.py` | `src/langgraphagenticai/state/state.py` | Supplies `State` schema to `StateGraph(State)` |
| `src/langgraphagenticai/graph/graph_builder.py` | `src/langgraphagenticai/nodes/basic_chatbot_node.py` | Provides `"chatbot"` node for `Basic Chatbot` |
| `src/langgraphagenticai/graph/graph_builder.py` | `src/langgraphagenticai/nodes/chatbot_with_Tool_node.py` | Provides tool-bound `"chatbot"` node for `Chatbot With Web` |
| `src/langgraphagenticai/graph/graph_builder.py` | `src/langgraphagenticai/nodes/ai_news_node.py` | Provides `fetch_news`, `summarize_news`, `save_result` for `AI News` |
| `src/langgraphagenticai/graph/graph_builder.py` | `src/langgraphagenticai/tools/search_tool.py` | Supplies `get_tools()` and `create_tool_node()` |
| `src/langgraphagenticai/nodes/basic_chatbot_node.py` | `src/langgraphagenticai/state/state.py` | Type-hints `state: State` |
| `src/langgraphagenticai/nodes/chatbot_with_Tool_node.py` | `src/langgraphagenticai/state/state.py` | Type-hints `state: State` |
| `src/langgraphagenticai/nodes/ai_news_node.py` | `loadui.py` (runtime env) | Consumes `TAVILY_API_KEY` set in `os.environ` |
| `src/langgraphagenticai/ui/streamlitui/display_result.py` | `AINews/{freq}_summary.md` | Reads Markdown file written by `ai_news_node.py` |

### Module Dependency Graph

```mermaid
flowchart TD
    APP["app.py"] --> MAIN["main.py"]
    MAIN --> LOADUI["ui/streamlitui/loadui.py"]
    MAIN --> GROQ["LLMS/groqllm.py"]
    MAIN --> BUILDER["graph/graph_builder.py"]
    MAIN --> DISPLAY["ui/streamlitui/display_result.py"]

    LOADUI --> UICONFIG["ui/uiconfigfile.py"]
    UICONFIG --> INI["ui/uiconfigfile.ini"]

    BUILDER --> STATE["state/state.py"]
    BUILDER --> BASICNODE["nodes/basic_chatbot_node.py"]
    BUILDER --> TOOLNODE["nodes/chatbot_with_Tool_node.py"]
    BUILDER --> AINEWS["nodes/ai_news_node.py"]
    BUILDER --> SEARCHTOOL["tools/search_tool.py"]

    BASICNODE --> STATE
    TOOLNODE --> STATE
    LOADUI -. "sets TAVILY_API_KEY in os.environ" .-> SEARCHTOOL
    LOADUI -. "sets TAVILY_API_KEY in os.environ" .-> AINEWS
    AINEWS -. "writes ./AINews/{freq}_summary.md" .-> DISPLAY
```

---

## 5. Complete Application Execution Flow

> For a standalone, full-page diagram view, see [EXECUTION_FLOW.md](EXECUTION_FLOW.md).

1. **Startup:** `streamlit run app.py` executes `load_langgraph_agenticai_app()` in `main.py`.
2. **UI & Config Loading:** `LoadStreamlitUI()` initializes `Config()`, which reads `./src/langgraphagenticai/ui/uiconfigfile.ini`.
3. **Sidebar Rendering & Session State Reset:** `load_streamlit_ui()` resets `IsFetchButtonClicked = False` and `timeframe = ''`, renders LLM/model/usecase dropdowns and API key inputs, sets `os.environ["TAVILY_API_KEY"]` for `"Chatbot With Web"` and `"AI News"`, and renders the `AI News Explorer` timeframe selector + Fetch button when `"AI News"` is selected.
4. **Input Capture:** `main.py` checks `st.session_state.get("IsFetchButtonClicked", False)`. If `True`, `user_message` is set to `st.session_state.timeframe`; otherwise it reads `st.chat_input("Enter your message:")`.
5. **LLM & Graph Setup:** `GroqLLM(user_controls_input=user_input).get_llm_model()` initializes `ChatGroq`, and `GraphBuilder(model).setup_graph(usecase)` builds and compiles the matching `StateGraph`.
6. **Execution & Output Delivery:** `DisplayResultStreamlit(usecase, graph, user_message).display_result_on_ui()` runs `.stream()` (`Basic Chatbot`) or `.invoke()` (`Chatbot With Web` / `AI News`) and renders the results in Streamlit.

### Execution Pipeline Flowchart

```mermaid
flowchart TD
    S["Start: streamlit run app.py"] --> A["app.py calls load_langgraph_agenticai_app()"]
    A --> B["LoadStreamlitUI() -> Config() reads uiconfigfile.ini"]
    B --> C["Render Sidebar: LLM, Model, API Keys, Usecase, AI News Controls"]
    C --> D{"IsFetchButtonClicked?"}
    D -- Yes --> TF["user_message = st.session_state.timeframe"]
    D -- No --> F["user_message = st.chat_input('Enter your message:')"]
    TF --> G{"user_message present?"}
    F --> G
    G -- No --> H["Wait for user input"]
    G -- Yes --> I["GroqLLM(user_input).get_llm_model() -> ChatGroq"]
    I --> L["GraphBuilder(model).setup_graph(usecase)"]
    L --> M{"usecase?"}
    M -- "Basic Chatbot" --> N["START -> chatbot -> END"]
    M -- "Chatbot With Web" --> O["START -> chatbot <-> tools (tools_condition)"]
    M -- "AI News" --> AN["fetch_news -> summarize_news -> save_result -> END"]
    N --> P["Compile StateGraph"]
    O --> P
    AN --> P
    P --> Q{"DisplayResultStreamlit"}
    Q -- "Basic Chatbot" --> R["graph.stream() -> chat bubbles"]
    Q -- "Chatbot With Web" --> T["graph.invoke() -> Human, Tool, AI bubbles"]
    Q -- "AI News" --> U["graph.invoke() -> reads ./AINews/{freq}_summary.md -> st.markdown()"]
```

---

## 6. Detailed Data Flow

1. **Configuration (`uiconfigfile.ini`):** Parsed by `Config` into strings and `list[str]`.
2. **User Controls (`loadui.py`):** Assembled into `user_controls: dict` (`selected_llm`, `selected_groq_model`, `GROQ_API_KEY`, `selected_usecase`, and `TAVILY_API_KEY` when applicable), alongside `st.session_state.IsFetchButtonClicked` and `st.session_state.timeframe`.
3. **Graph State (`state.py`):**
   - `Basic Chatbot`: `{'messages': ("user", user_message)}` $\rightarrow$ `BasicChatbotNode.process` $\rightarrow$ `AIMessage`.
   - `Chatbot With Web`: `{"messages": [user_message]}` $\rightarrow$ `chatbot_node` $\leftrightarrow$ `ToolNode(TavilySearchResults)` $\rightarrow$ `[HumanMessage, AIMessage, ToolMessage, ..., AIMessage]`.
   - `AI News`: `{"messages": frequency}` $\rightarrow$ `fetch_news` (populates `news_data` via `TavilyClient`) $\rightarrow$ `summarize_news` (populates `summary` via `ChatGroq`) $\rightarrow$ `save_result` (writes `./AINews/{frequency}_summary.md`).
4. **UI Output (`display_result.py`):** Renders chat bubbles (`Basic Chatbot`, `Chatbot With Web`) or reads `./AINews/{frequency.lower()}_summary.md` and renders Markdown (`AI News`).

---

## 7. Dependencies and Technologies

- **Language:** Python 3.x (configured in local Conda `venv` with Python 3.13)
- **Declared in `requirements.txt` & Actively Used:**

| Dependency | Purpose | Used In |
|---|---|---|
| `streamlit` | Web UI framework, sidebar controls, session state, chat & markdown rendering | `main.py`, `loadui.py`, `display_result.py`, `groqllm.py` |
| `langgraph` | Stateful graph orchestration (`StateGraph`, `START`, `END`, `add_messages`, `ToolNode`, `tools_condition`) | `graph_builder.py`, `state.py`, `search_tool.py` |
| `langchain_groq` | Groq LLM integration (`ChatGroq`) | `groqllm.py` |
| `langchain_community` | Community tool integration (`TavilySearchResults`) | `search_tool.py` |
| `langchain_core` | Core message types and prompt templates (`HumanMessage`, `AIMessage`, `ToolMessage`, `ChatPromptTemplate`) | `display_result.py`, `ai_news_node.py` |
| `tavily-python` | Tavily Python SDK (`TavilyClient` & backend for `TavilySearchResults`) | `ai_news_node.py`, `search_tool.py` |
| `langchain` | Core LangChain ecosystem dependency | Ecosystem support |

- **Declared in `requirements.txt` but Currently Unused in Source Code:**
  - `langchain_openai` (not imported in `src/`)
  - `faiss-cpu` (not imported in `src/`)
- **Python Standard Library Modules Used:** `configparser`, `os`, `typing`, `typing_extensions` (plus unused imports `json` in `display_result.py` and `email.message` in `state.py`).

---

## 8. Configuration and Environment Variables

### INI Configuration (`src/langgraphagenticai/ui/uiconfigfile.ini`)

| Key | Section | Purpose | Default Value |
|---|---|---|---|
| `PAGE_TITLE` | `[DEFAULT]` | Page title & header | `LangGraph: Build Stateful Agentic AI graph` |
| `LLM_OPTIONS` | `[DEFAULT]` | Sidebar LLM options | `Groq` |
| `USECASE_OPTIONS` | `[DEFAULT]` | Sidebar use case options | `Basic Chatbot, Chatbot With Web, AI News` |
| `GROQ_MODEL_OPTIONS` | `[DEFAULT]` | Sidebar Groq model IDs | `openai/gpt-oss-120b, openai/gpt-oss-20b, qwen/qwen3.8-27b` |

### Environment Variables

| Variable | Purpose | Used In | Mandatory |
|---|---|---|---|
| `GROQ_API_KEY` | Authenticates Groq LLM requests | `groqllm.py`, `loadui.py` | Yes |
| `TAVILY_API_KEY` | Authenticates Tavily search/news requests | `loadui.py`, `search_tool.py`, `ai_news_node.py` | Yes for `Chatbot With Web` and `AI News` |

---

## 9. Setup and Installation Guide

1. **Navigate to the project root:**
   ```bash
   cd AgenticAiProject
   ```
2. **Create/activate the virtual environment:**
   - Using Conda `venv`:
     ```powershell
     conda activate .\venv
     ```
   - Or standard `venv`:
     ```bash
     python -m venv venv
     ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the application (from the project root):**
   ```bash
   streamlit run app.py
   ```
   *(Always run from the project root so `./src/langgraphagenticai/ui/uiconfigfile.ini` and `./AINews/` resolve properly.)*

---

## 10. Functionality Breakdown

### Implemented Functionalities
1. **Sidebar Configuration & Credential Capture** (`uiconfigfile.ini`, `uiconfigfile.py`, `loadui.py`)
2. **Basic Chatbot** (`basic_chatbot_node.py`, `graph_builder.py`, `display_result.py`)
3. **Chatbot With Web** (`search_tool.py`, `chatbot_with_Tool_node.py`, `graph_builder.py`, `display_result.py`)
4. **AI News** (`ai_news_node.py`, `graph_builder.py`, `display_result.py`, `loadui.py`):
   - Fetches top AI news (India & globally) for `Daily`, `Weekly`, or `Monthly` timeframes using `TavilyClient`.
   - Summarizes into date-sorted Markdown using `ChatGroq` and `ChatPromptTemplate`.
   - Saves output to `./AINews/{frequency}_summary.md` and displays it in Streamlit.

### Unused / Incomplete Elements Observed in Code
- `langchain_openai` and `faiss-cpu` are in `requirements.txt` but not yet wired into any module.
- `ChatbotWithToolNode` in `chatbot_with_Tool_node.py` retains a commented-out prototype `process` method.

---

## 11. Execution Examples

### Starting the App
```bash
streamlit run app.py
```

- **Basic Chatbot:** Select `Groq` $\rightarrow$ model $\rightarrow$ enter `GROQ_API_KEY` $\rightarrow$ `Basic Chatbot` $\rightarrow$ type a prompt in `st.chat_input`.
- **Chatbot With Web:** Select `Chatbot With Web` $\rightarrow$ enter `TAVILY_API_KEY` $\rightarrow$ ask a current-events question $\rightarrow$ displays `HumanMessage`, `ToolMessage`, and `AIMessage`.
- **AI News:** Select `AI News` $\rightarrow$ enter `TAVILY_API_KEY` $\rightarrow$ choose `Daily`, `Weekly`, or `Monthly` $\rightarrow$ click **🔍 Fetch Latest AI News** $\rightarrow$ generates `./AINews/{frequency}_summary.md` and renders the formatted Markdown summary.

---

## 12. Important Architectural Decisions

- **Modular Package Separation:** Isolates `LLMS/`, `graph/`, `nodes/`, `state/`, `tools/`, and `ui/`.
- **INI-Driven UI Config:** Decouples model/usecase lists from Python code.
- **Stateful Graph Pipelines:** Uses `StateGraph(State)` with `add_messages` across both cyclic (`Chatbot With Web`) and linear (`AI News`) workflows.
- **Observed Constraints:** `main.py` directly instantiates `GroqLLM`; graphs are compiled per request without cross-turn checkpointer persistence; `uiconfigfile.py` and `ai_news_node.py`/`display_result.py` rely on relative paths from the project root.

---

## 13. Error Handling and Troubleshooting

- **Missing API Key Warnings (`loadui.py`):** Shows `st.warning(...)` if `GROQ_API_KEY` or `TAVILY_API_KEY` is empty.
- **Session State Initialization (`loadui.py`, `main.py`):** Initializes `IsFetchButtonClicked = False` and `timeframe = ''` on every UI load and reads `st.session_state.get("IsFetchButtonClicked", False)` to avoid `AttributeError`.
- **AI News Directory & Encoding (`ai_news_node.py`):** Uses `os.makedirs(os.path.dirname(filename), exist_ok=True)` and `encoding='utf-8'` so `./AINews/` is created automatically and Unicode summaries write cleanly on Windows.
- **Missing News File (`display_result.py`):** Catches `FileNotFoundError` and `Exception` when reading `./AINews/{frequency.lower()}_summary.md`.
- **IDE Import Resolution (`pyrefly.toml`, `.vscode/settings.json`):** Configured to point to `venv/python.exe` so `tavily` and project packages resolve cleanly in the editor.

---

## 14. Future Maintenance and Extension Guide

- **Add a Groq Model:** Append to `GROQ_MODEL_OPTIONS` in `src/langgraphagenticai/ui/uiconfigfile.ini`.
- **Add a New LLM Provider:** Add to `LLM_OPTIONS` in `uiconfigfile.ini`, add a wrapper in `src/langgraphagenticai/LLMS/`, update `loadui.py` for its inputs, and route it in `main.py`.
- **Add a New Tool:** Append to `get_tools()` in `src/langgraphagenticai/tools/search_tool.py`.
- **Add a New Use Case:** Add to `USECASE_OPTIONS` in `uiconfigfile.ini`, create node(s) in `src/langgraphagenticai/nodes/`, add a builder method + branch in `GraphBuilder.setup_graph()`, and add a display branch in `DisplayResultStreamlit.display_result_on_ui()`.
