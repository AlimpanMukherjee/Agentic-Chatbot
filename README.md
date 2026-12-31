# LangGraph Agentic AI Chatbot

An interactive, stateful Agentic AI web application built with **Streamlit**, **LangGraph**, **LangChain**, **Groq**, and **Tavily Search**. The application provides a configurable chat interface where users can select an LLM provider, choose a model, switch between a standard conversational chatbot and a web-search-enabled agentic workflow, and inspect tool-augmented responses in real time.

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
This project implements a modular **LangGraph-based Agentic AI application** wrapped in a **Streamlit** web UI. It allows users to converse with Groq-hosted Large Language Models (LLMs) either directly (`Basic Chatbot`) or with autonomous web search capabilities (`Chatbot With Web`) powered by Tavily.

### The Problem It Solves
Standalone LLM chat interfaces lack modularity when switching between plain conversational workflows and tool-augmented agentic loops, and often couple UI logic tightly with graph orchestration. This codebase separates **UI configuration**, **Streamlit rendering**, **LLM initialization**, **graph state**, **node logic**, **external tools**, and **graph compilation** into distinct Python packages.

### Primary Objectives
- Provide a clean, extensible architecture for building stateful LangGraph workflows.
- Decouple UI dropdown options and page metadata from application code via an `.ini` configuration file.
- Support both direct LLM invocation and conditional tool-calling loops (`chatbot` $\leftrightarrow$ `tools`).

### Major Functionalities
- **Dynamic Sidebar Configuration:** Loads page title, LLM options, model options, and use cases from `uiconfigfile.ini`, and captures `GROQ_API_KEY` and `TAVILY_API_KEY` securely via password inputs.
- **Basic Chatbot:** Streams responses from a single-node LangGraph (`START` $\rightarrow$ `chatbot` $\rightarrow$ `END`) using `ChatGroq`.
- **Chatbot With Web:** Compiles a tool-calling LangGraph (`START` $\rightarrow$ `chatbot` $\leftrightarrow$ `tools`, ending via `tools_condition`) that binds `TavilySearchResults` to `ChatGroq` and displays human, tool, and AI messages in the Streamlit chat UI.

### Technologies and Frameworks Used
- **UI Framework:** Streamlit
- **Agent Orchestration:** LangGraph (`StateGraph`, `ToolNode`, `tools_condition`)
- **LLM & Tool Abstractions:** LangChain (`langchain_core`, `langchain_community`, `langchain_groq`)
- **Web Search API:** Tavily (`tavily-python` via `TavilySearchResults`)
- **Configuration:** Python standard library `configparser`

### High-Level Architecture Summary
1. `app.py` serves as the entry point and calls `load_langgraph_agenticai_app()` in `src/langgraphagenticai/main.py`.
2. `LoadStreamlitUI` renders the sidebar using options read by `Config` from `uiconfigfile.ini` and collects user selections and API keys.
3. When the user submits a chat prompt, `GroqLLM` instantiates `ChatGroq`, and `GraphBuilder` constructs and compiles the `StateGraph` corresponding to the selected use case (`Basic Chatbot` or `Chatbot With Web`).
4. `DisplayResultStreamlit` runs the compiled graph (`.stream()` or `.invoke()`) and renders the conversation in Streamlit chat containers.

---

## 2. Complete Project Directory Structure

```text
AgenticAiProject/
│
├── .gitignore
├── app.py
├── README.md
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
| `README.md` | File | Documentation | Project architecture and developer documentation. |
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
| `src/langgraphagenticai/ui/streamlitui/loadui.py` | File | Essential | Defines `LoadStreamlitUI` to render sidebar widgets and collect user controls/keys. Imported by `main.py`. |
| `src/langgraphagenticai/ui/streamlitui/display_result.py` | File | Essential | Defines `DisplayResultStreamlit` to execute the compiled graph and render messages in Streamlit. Imported by `main.py`. |

---

## 3. File-by-File Functional Explanation

### 3.1 `app.py`
- **Location:** `app.py` (project root)
- **Primary Responsibility:** Application entry point invoked by Streamlit (`streamlit run app.py`).
- **Classes:** None.
- **Functions:** None (executes `load_langgraph_agenticai_app()` under `if __name__ == "__main__":`).
- **Inputs Accepted:** None directly.
- **Outputs / Return Values:** None.
- **External Libraries Used:** None.
- **Internal Dependencies:** Imports `load_langgraph_agenticai_app` from `src.langgraphagenticai.main`.
- **Depended On By:** Executed directly by the Streamlit script runner.
- **Execution Stage:** Stage 1 (Startup).

### 3.2 `src/langgraphagenticai/main.py`
- **Location:** `src/langgraphagenticai/main.py`
- **Primary Responsibility:** Central application controller that coordinates UI loading, LLM configuration, graph construction, and result rendering.
- **Classes:** None.
- **Functions:**
  - `load_langgraph_agenticai_app()`:
    1. Instantiates `LoadStreamlitUI()` and calls `ui.load_streamlit_ui()` to obtain `user_input`.
    2. Validates that `user_input` is non-empty; otherwise displays `st.error(...)` and returns.
    3. Captures chat prompt via `st.chat_input("Enter your message:")`.
    4. When `user_message` is submitted:
       - Instantiates `GroqLLM(user_controls_input=user_input)` and calls `get_llm_model()`.
       - Extracts `selected_usecase` from `user_input`.
       - Instantiates `GraphBuilder(model)` and calls `graph_builder.setup_graph(usecase)`.
       - Prints `user_message` to stdout and calls `DisplayResultStreamlit(usecase, graph, user_message).display_result_on_ui()`.
- **Inputs Accepted:** Interactive Streamlit inputs (`user_input` dictionary from sidebar and `user_message` string from `st.chat_input`).
- **Outputs / Return Values:** Returns `None`; renders errors or chat outputs to the Streamlit UI.
- **External Libraries Used:** `streamlit` (`st`).
- **Internal Dependencies:**
  - `src.langgraphagenticai.ui.streamlitui.loadui.LoadStreamlitUI`
  - `src.langgraphagenticai.LLMS.groqllm.GroqLLM`
  - `src.langgraphagenticai.graph.graph_builder.GraphBuilder`
  - `src.langgraphagenticai.ui.streamlitui.display_result.DisplayResultStreamlit`
- **Depended On By:** `app.py`.
- **Execution Stage:** Stage 2 (Orchestration across the entire request lifecycle).

### 3.3 `src/langgraphagenticai/ui/uiconfigfile.ini`
- **Location:** `src/langgraphagenticai/ui/uiconfigfile.ini`
- **Primary Responsibility:** Static INI configuration file defining UI metadata and selectable dropdown options.
- **Sections & Keys (`[DEFAULT]`):**
  - `PAGE_TITLE`: `"LangGraph: Build Stateful Agentic AI graph"`
  - `LLM_OPTIONS`: `"Groq"`
  - `USECASE_OPTIONS`: `"Basic Chatbot, Chatbot With Web"`
  - `GROQ_MODEL_OPTIONS`: `"openai/gpt-oss-120b, openai/gpt-oss-20b, qwen/qwen3.8-27b"`
- **Depended On By:** `src/langgraphagenticai/ui/uiconfigfile.py`.
- **Execution Stage:** Stage 3 (UI Initialization).

### 3.4 `src/langgraphagenticai/ui/uiconfigfile.py`
- **Location:** `src/langgraphagenticai/ui/uiconfigfile.py`
- **Primary Responsibility:** Reads and parses `uiconfigfile.ini` into Python strings and lists for the UI.
- **Important Classes:**
  - `Config`: Wraps `configparser.ConfigParser`.
- **Important Methods:**
  - `__init__(self, config_file="./src/langgraphagenticai/ui/uiconfigfile.ini")`: Initializes `self.config = ConfigParser()` and reads the INI file.
  - `get_llm_options(self)` $\rightarrow$ `list[str]`: Splits `LLM_OPTIONS` by `", "`.
  - `get_usecase_options(self)` $\rightarrow$ `list[str]`: Splits `USECASE_OPTIONS` by `", "`.
  - `get_groq_model_options(self)` $\rightarrow$ `list[str]`: Splits `GROQ_MODEL_OPTIONS` by `", "`.
  - `get_page_title(self)` $\rightarrow$ `str`: Returns `PAGE_TITLE`.
- **Inputs Accepted:** Optional `config_file` path string.
- **Outputs / Return Values:** Lists of strings (options) and page title string.
- **External Libraries Used:** `configparser.ConfigParser` (Python standard library).
- **Internal Dependencies:** Reads `./src/langgraphagenticai/ui/uiconfigfile.ini`.
- **Depended On By:** `src/langgraphagenticai/ui/streamlitui/loadui.py`.
- **Execution Stage:** Stage 3 (UI Initialization).

### 3.5 `src/langgraphagenticai/ui/streamlitui/loadui.py`
- **Location:** `src/langgraphagenticai/ui/streamlitui/loadui.py`
- **Primary Responsibility:** Renders the Streamlit page header and sidebar controls, and collects user selections and API keys.
- **Important Classes:**
  - `LoadStreamlitUI`: Manages `self.config = Config()` and `self.user_controls = {}`.
- **Important Methods:**
  - `__init__(self)`: Instantiates `Config()` and initializes `self.user_controls`.
  - `load_streamlit_ui(self)` $\rightarrow$ `dict`:
    - Sets page config (`layout="wide"`) and header using `self.config.get_page_title()`.
    - Renders sidebar `Select LLM` selectbox (`selected_llm`).
    - When `selected_llm == 'Groq'`: renders `Select Model` (`selected_groq_model`) and `API Key` password input (`GROQ_API_KEY`), storing the key in both `self.user_controls["GROQ_API_KEY"]` and `st.session_state["GROQ_API_KEY"]`, with a warning if empty.
    - Renders `Select Usecases` (`selected_usecase`).
    - When `selected_usecase == "Chatbot With Web"`: renders `TAVILY_API_KEY` password input and assigns it to `os.environ["TAVILY_API_KEY"]`, `st.session_state["TAVILY_API_KEY"]`, and `self.user_controls["TAVILY_API_KEY"]`, with a warning if empty.
- **Inputs Accepted:** User interactions in Streamlit sidebar widgets.
- **Outputs / Return Values:** `self.user_controls` (`dict` containing `selected_llm`, `selected_groq_model`, `GROQ_API_KEY`, `selected_usecase`, and optionally `TAVILY_API_KEY`).
- **External Libraries Used:** `streamlit`, `os`.
- **Internal Dependencies:** `src.langgraphagenticai.ui.uiconfigfile.Config`.
- **Depended On By:** `src/langgraphagenticai/main.py`.
- **Execution Stage:** Stage 3 (UI Rendering & Input Collection).

### 3.6 `src/langgraphagenticai/LLMS/groqllm.py`
- **Location:** `src/langgraphagenticai/LLMS/groqllm.py`
- **Primary Responsibility:** Configures and returns a `ChatGroq` LLM client instance.
- **Important Classes:**
  - `GroqLLM`: Encapsulates Groq model configuration.
- **Important Methods:**
  - `__init__(self, user_controls_input)`: Stores `self.user_controls_input`.
  - `get_llm_model(self)` $\rightarrow$ `ChatGroq`:
    - Reads `GROQ_API_KEY` and `selected_groq_model` from `self.user_controls_input`.
    - Checks if `groq_api_key == ''` and `os.environ.get("GROQ_API_KEY", '') == ''`; if both are empty, calls `st.error("Please enter the GROQ API KEY")`.
    - Instantiates `ChatGroq(api_key=groq_api_key, model=selected_groq_model)`.
    - Wraps initialization in `try/except`, raising `ValueError` on failure.
- **Inputs Accepted:** `user_controls_input` (`dict` from `LoadStreamlitUI`).
- **Outputs / Return Values:** `ChatGroq` instance.
- **External Libraries Used:** `os`, `streamlit`, `langchain_groq.ChatGroq`.
- **Internal Dependencies:** None.
- **Depended On By:** `src/langgraphagenticai/main.py`.
- **Execution Stage:** Stage 4 (LLM Initialization, triggered after `user_message` is submitted).

### 3.7 `src/langgraphagenticai/state/state.py`
- **Location:** `src/langgraphagenticai/state/state.py`
- **Primary Responsibility:** Defines the shared state schema passed between all nodes in the LangGraph `StateGraph`.
- **Important Classes:**
  - `State(TypedDict)`: Contains a single field `messages: Annotated[list, add_messages]`. The `add_messages` reducer appends new messages to the conversation list rather than overwriting them.
- **External Libraries Used:** `typing_extensions.TypedDict`, `typing.Annotated`, `langgraph.graph.message.add_messages` (also contains an unused `from email import message` import).
- **Internal Dependencies:** None.
- **Depended On By:** `graph_builder.py`, `basic_chatbot_node.py`, `chatbot_with_Tool_node.py`.
- **Execution Stage:** Stage 5 (Graph Compilation & Execution).

### 3.8 `src/langgraphagenticai/tools/search_tool.py`
- **Location:** `src/langgraphagenticai/tools/search_tool.py`
- **Primary Responsibility:** Defines the web search tools and builds the LangGraph `ToolNode`.
- **Important Functions:**
  - `get_tools()` $\rightarrow$ `list`: Returns `[TavilySearchResults(max_results=2)]`.
  - `create_tool_node(tools)` $\rightarrow$ `ToolNode`: Wraps the provided tool list in `langgraph.prebuilt.ToolNode(tools=tools)`.
- **Inputs Accepted:** `tools` (`list` of LangChain tools) for `create_tool_node`.
- **Outputs / Return Values:** List of tool objects (`get_tools`) and a `ToolNode` runnable (`create_tool_node`).
- **External Libraries Used:** `langchain_community.tools.tavily_search.TavilySearchResults`, `langgraph.prebuilt.ToolNode`.
- **Internal Dependencies:** None (relies at runtime on `os.environ["TAVILY_API_KEY"]` set in `loadui.py`).
- **Depended On By:** `src/langgraphagenticai/graph/graph_builder.py`.
- **Execution Stage:** Stage 5 (Graph Compilation for `Chatbot With Web`) and Stage 6 (Tool Execution).

### 3.9 `src/langgraphagenticai/nodes/basic_chatbot_node.py`
- **Location:** `src/langgraphagenticai/nodes/basic_chatbot_node.py`
- **Primary Responsibility:** Implements the chatbot node for the `Basic Chatbot` use case.
- **Important Classes:**
  - `BasicChatbotNode`: Holds `self.llm = model`.
- **Important Methods:**
  - `__init__(self, model)`: Stores the LLM instance.
  - `process(self, state: State) -> dict`: Invokes `self.llm.invoke(state['messages'])` and returns `{"messages": ...}`.
- **Inputs Accepted:** `model` (`ChatGroq`) at init; `state: State` during graph execution.
- **Outputs / Return Values:** `dict` with key `"messages"` containing the LLM response message.
- **External Libraries Used:** None directly.
- **Internal Dependencies:** `src.langgraphagenticai.state.state.State`.
- **Depended On By:** `src/langgraphagenticai/graph/graph_builder.py`.
- **Execution Stage:** Stage 5 (Graph Compilation) and Stage 6 (Graph Execution).

### 3.10 `src/langgraphagenticai/nodes/chatbot_with_Tool_node.py`
- **Location:** `src/langgraphagenticai/nodes/chatbot_with_Tool_node.py`
- **Primary Responsibility:** Implements the tool-aware chatbot node for the `Chatbot With Web` use case.
- **Important Classes:**
  - `ChatbotWithToolNode`: Holds `self.llm = model`. (Contains a commented-out prototype `process` method.)
- **Important Methods:**
  - `__init__(self, model)`: Stores `self.llm`.
  - `create_chatbot(self, tools)` $\rightarrow$ `Callable[[State], dict]`: Calls `self.llm.bind_tools(tools)` to bind tool schemas to the LLM, then defines and returns the `chatbot_node(state: State)` closure which returns `{"messages": [llm_with_tools.invoke(state["messages"])]}`.
- **Inputs Accepted:** `model` (`ChatGroq`) and `tools` (`list` of tools).
- **Outputs / Return Values:** `chatbot_node` callable returning `{"messages": [AIMessage]}`.
- **External Libraries Used:** None directly.
- **Internal Dependencies:** `src.langgraphagenticai.state.state.State`.
- **Depended On By:** `src/langgraphagenticai/graph/graph_builder.py`.
- **Execution Stage:** Stage 5 (Graph Compilation) and Stage 6 (Graph Execution).

### 3.11 `src/langgraphagenticai/graph/graph_builder.py`
- **Location:** `src/langgraphagenticai/graph/graph_builder.py`
- **Primary Responsibility:** Builds and compiles the LangGraph `StateGraph` based on the selected use case.
- **Important Classes:**
  - `GraphBuilder`: Manages `self.llm` and `self.graph_builder = StateGraph(State)`.
- **Important Methods:**
  - `__init__(self, model)`: Initializes `self.llm` and `StateGraph(State)`.
  - `basic_chatbot_build_graph(self)`: Adds node `"chatbot"` (`BasicChatbotNode(self.llm).process`) and edges `START` $\rightarrow$ `"chatbot"` $\rightarrow$ `END`.
  - `chatbot_with_tools_build_graph(self)`: Fetches tools via `get_tools()`, creates `tool_node` via `create_tool_node(tools)`, creates `chatbot_node` via `ChatbotWithToolNode(llm).create_chatbot(tools)`, adds `"chatbot"` and `"tools"` nodes, and connects `START` $\rightarrow$ `"chatbot"`, conditional edge `"chatbot"` via `tools_condition` (routes to `"tools"` if tool calls exist, else `END`), and `"tools"` $\rightarrow$ `"chatbot"`.
  - `setup_graph(self, usecase: str)`: Calls `basic_chatbot_build_graph()` if `usecase == "Basic Chatbot"`, or `chatbot_with_tools_build_graph()` if `usecase == "Chatbot With Web"`, and returns `self.graph_builder.compile()`.
- **Inputs Accepted:** `model` (`ChatGroq`) and `usecase` (`str`).
- **Outputs / Return Values:** Compiled LangGraph `CompiledStateGraph`.
- **External Libraries Used:** `langgraph.graph` (`StateGraph`, `START`, `END`), `langgraph.prebuilt` (`tools_condition`, `ToolNode`).
- **Internal Dependencies:**
  - `src.langgraphagenticai.state.state.State`
  - `src.langgraphagenticai.nodes.basic_chatbot_node.BasicChatbotNode`
  - `src.langgraphagenticai.nodes.chatbot_with_Tool_node.ChatbotWithToolNode`
  - `src.langgraphagenticai.tools.search_tool` (`get_tools`, `create_tool_node`)
- **Depended On By:** `src/langgraphagenticai/main.py`.
- **Execution Stage:** Stage 5 (Graph Setup & Compilation).

### 3.12 `src/langgraphagenticai/ui/streamlitui/display_result.py`
- **Location:** `src/langgraphagenticai/ui/streamlitui/display_result.py`
- **Primary Responsibility:** Executes the compiled LangGraph workflow with the user's message and renders the resulting messages in the Streamlit chat UI.
- **Important Classes:**
  - `DisplayResultStreamlit`: Stores `self.usecase`, `self.graph`, and `self.user_message`.
- **Important Methods:**
  - `__init__(self, usecase, graph, user_message)`: Stores parameters.
  - `display_result_on_ui(self)`:
    - Prints `user_message` to stdout.
    - If `usecase == "Basic Chatbot"`: Calls `graph.stream({'messages': ("user", user_message)})`, iterates over streamed events, and renders `user_message` in `st.chat_message("user")` and `value["messages"].content` in `st.chat_message("assistant")`.
    - If `usecase == "Chatbot With Web"`: Calls `graph.invoke({"messages": [user_message]})`, iterates over `res['messages']`, and renders:
      - `HumanMessage` in `st.chat_message("user")`
      - `ToolMessage` in `st.chat_message("ai")` wrapped with `"Tool Call Start"` / `"Tool Call End"`
      - `AIMessage` (with non-empty `content`) in `st.chat_message("assistant")`
- **Inputs Accepted:** `usecase` (`str`), `graph` (compiled LangGraph), `user_message` (`str`).
- **Outputs / Return Values:** None; renders Streamlit chat components and prints debug output to console.
- **External Libraries Used:** `streamlit`, `langchain_core.messages` (`HumanMessage`, `AIMessage`, `ToolMessage`), `json` (imported but unused).
- **Internal Dependencies:** None (receives compiled graph object from `main.py`).
- **Depended On By:** `src/langgraphagenticai/main.py`.
- **Execution Stage:** Stage 6 & 7 (Graph Execution & UI Output Rendering).

---

## 4. Inter-File Dependencies and Relationships

### Direct vs. Indirect Dependencies
- **Direct Imports:** `app.py` $\rightarrow$ `main.py` $\rightarrow$ `{loadui.py, groqllm.py, graph_builder.py, display_result.py}`. `graph_builder.py` directly imports `state.py`, `basic_chatbot_node.py`, `chatbot_with_Tool_node.py`, and `search_tool.py`.
- **Indirect / Runtime Dependencies:**
  - `loadui.py` writes `os.environ["TAVILY_API_KEY"]`, which `TavilySearchResults` (instantiated in `search_tool.py`) reads implicitly from the process environment at runtime.
  - `uiconfigfile.py` opens `./src/langgraphagenticai/ui/uiconfigfile.ini` using a relative path, which assumes the application is launched from the project root (`AgenticAiProject/`).
  - `groqllm.py` falls back to `os.environ.get("GROQ_API_KEY", '')` when checking if an API key is missing.

### Core vs. Supporting Modules
- **Core Modules:** `main.py`, `graph_builder.py`, `state.py`, `basic_chatbot_node.py`, `chatbot_with_Tool_node.py`, `groqllm.py`, `search_tool.py`
- **Supporting / UI / Config Modules:** `app.py`, `uiconfigfile.ini`, `uiconfigfile.py`, `loadui.py`, `display_result.py`

### Dependency Matrix

| Source File | Depends On | Reason |
|---|---|---|
| `app.py` | `src/langgraphagenticai/main.py` | Invokes `load_langgraph_agenticai_app()` entry function |
| `src/langgraphagenticai/main.py` | `src/langgraphagenticai/ui/streamlitui/loadui.py` | Loads Streamlit UI and collects `user_input` dict |
| `src/langgraphagenticai/main.py` | `src/langgraphagenticai/LLMS/groqllm.py` | Initializes `ChatGroq` LLM instance |
| `src/langgraphagenticai/main.py` | `src/langgraphagenticai/graph/graph_builder.py` | Builds and compiles the selected LangGraph workflow |
| `src/langgraphagenticai/main.py` | `src/langgraphagenticai/ui/streamlitui/display_result.py` | Executes the compiled graph and renders chat messages |
| `src/langgraphagenticai/ui/streamlitui/loadui.py` | `src/langgraphagenticai/ui/uiconfigfile.py` | Reads page title, LLM options, models, and use cases |
| `src/langgraphagenticai/ui/uiconfigfile.py` | `src/langgraphagenticai/ui/uiconfigfile.ini` | Parses INI configuration values |
| `src/langgraphagenticai/graph/graph_builder.py` | `src/langgraphagenticai/state/state.py` | Supplies `State` schema to `StateGraph(State)` |
| `src/langgraphagenticai/graph/graph_builder.py` | `src/langgraphagenticai/nodes/basic_chatbot_node.py` | Provides `"chatbot"` node for `Basic Chatbot` |
| `src/langgraphagenticai/graph/graph_builder.py` | `src/langgraphagenticai/nodes/chatbot_with_Tool_node.py` | Provides tool-bound `"chatbot"` node for `Chatbot With Web` |
| `src/langgraphagenticai/graph/graph_builder.py` | `src/langgraphagenticai/tools/search_tool.py` | Supplies `get_tools()` and `create_tool_node()` |
| `src/langgraphagenticai/nodes/basic_chatbot_node.py` | `src/langgraphagenticai/state/state.py` | Type-hints `state: State` |
| `src/langgraphagenticai/nodes/chatbot_with_Tool_node.py` | `src/langgraphagenticai/state/state.py` | Type-hints `state: State` |
| `src/langgraphagenticai/tools/search_tool.py` | `loadui.py` (runtime env) | Consumes `TAVILY_API_KEY` set in `os.environ` by `loadui.py` |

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
    BUILDER --> SEARCHTOOL["tools/search_tool.py"]

    BASICNODE --> STATE
    TOOLNODE --> STATE
    LOADUI -. "sets TAVILY_API_KEY in os.environ" .-> SEARCHTOOL
```

---

## 5. Complete Application Execution Flow

1. **Startup:** The developer runs `streamlit run app.py`. `app.py` imports and executes `load_langgraph_agenticai_app()` from `src/langgraphagenticai/main.py`.
2. **UI & Config Loading:** `main.py` instantiates `LoadStreamlitUI()`, which creates `Config()`. `Config.__init__` reads `./src/langgraphagenticai/ui/uiconfigfile.ini`.
3. **Sidebar Rendering & Input Capture:** `ui.load_streamlit_ui()` sets the Streamlit page title/header, renders dropdowns (`Select LLM`, `Select Model`, `Select Usecases`), renders password inputs for `GROQ_API_KEY` (and `TAVILY_API_KEY` if `"Chatbot With Web"` is selected, writing it to `os.environ["TAVILY_API_KEY"]`), and returns the `user_input` dictionary.
4. **Prompt Gate:** `main.py` validates `user_input` and calls `st.chat_input("Enter your message:")`. Until the user submits a message, execution stops here on each Streamlit rerun.
5. **LLM Initialization:** Once `user_message` is submitted, `main.py` instantiates `GroqLLM(user_controls_input=user_input)` and calls `get_llm_model()`, returning a `ChatGroq` instance.
6. **Graph Construction:** `main.py` reads `usecase = user_input.get("selected_usecase")`, instantiates `GraphBuilder(model)`, and calls `graph_builder.setup_graph(usecase)`:
   - For `"Basic Chatbot"`: Adds `BasicChatbotNode(self.llm).process` as `"chatbot"`, with `START` $\rightarrow$ `"chatbot"` $\rightarrow$ `END`.
   - For `"Chatbot With Web"`: Calls `get_tools()` (`[TavilySearchResults(max_results=2)]`), creates `ToolNode`, binds tools to the LLM via `ChatbotWithToolNode(llm).create_chatbot(tools)`, adds `"chatbot"` and `"tools"`, and wires `START` $\rightarrow$ `"chatbot"`, conditional `tools_condition` (`"chatbot"` $\rightarrow$ `"tools"` or `END`), and `"tools"` $\rightarrow$ `"chatbot"`.
   - Calls `self.graph_builder.compile()` and returns the compiled graph.
7. **Execution & Output Delivery:** `DisplayResultStreamlit(usecase, graph, user_message).display_result_on_ui()` runs:
   - `"Basic Chatbot"` uses `graph.stream({'messages': ("user", user_message)})` and renders `user` and `assistant` chat bubbles.
   - `"Chatbot With Web"` uses `graph.invoke({"messages": [user_message]})` and iterates over all returned messages (`HumanMessage`, `ToolMessage`, `AIMessage`) to render the full tool-assisted trace in the UI.

### Execution Pipeline Flowchart

```mermaid
flowchart TD
    S["Start: streamlit run app.py"] --> A["app.py calls load_langgraph_agenticai_app()"]
    A --> B["LoadStreamlitUI() -> Config() reads uiconfigfile.ini"]
    B --> C["Render Sidebar: LLM, Model, API Keys, Usecase"]
    C --> D{"user_input valid?"}
    D -- No --> E["st.error & return"]
    D -- Yes --> F["st.chat_input('Enter your message:')"]
    F --> G{"user_message submitted?"}
    G -- No --> H["Wait for user prompt"]
    G -- Yes --> I["GroqLLM(user_input).get_llm_model() -> ChatGroq"]
    I --> J{"model initialized?"}
    J -- No --> K["st.error & return"]
    J -- Yes --> L["GraphBuilder(model).setup_graph(usecase)"]
    L --> M{"usecase?"}
    M -- "Basic Chatbot" --> N["Build: START -> chatbot -> END"]
    M -- "Chatbot With Web" --> O["Build: START -> chatbot <-> tools (tools_condition)"]
    N --> P["Compile StateGraph"]
    O --> P
    P --> Q{"DisplayResultStreamlit execution"}
    Q -- "Basic Chatbot" --> R["graph.stream() -> render user & assistant"]
    Q -- "Chatbot With Web" --> T["graph.invoke() -> render Human, Tool, AI messages"]
```

### File-by-File Call Sequence

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant APP as app.py
    participant MAIN as main.py
    participant LOADUI as loadui.py
    participant UICONFIG as uiconfigfile.py
    participant INI as uiconfigfile.ini
    participant GROQ as groqllm.py
    participant BUILDER as graph_builder.py
    participant STATE as state.py
    participant BASIC as basic_chatbot_node.py
    participant TOOLNODE as chatbot_with_Tool_node.py
    participant SEARCH as search_tool.py
    participant DISPLAY as display_result.py

    User->>APP: streamlit run app.py
    APP->>MAIN: load_langgraph_agenticai_app()
    MAIN->>LOADUI: LoadStreamlitUI()
    LOADUI->>UICONFIG: Config()
    UICONFIG->>INI: read("./src/langgraphagenticai/ui/uiconfigfile.ini")
    INI-->>UICONFIG: raw config values
    UICONFIG-->>LOADUI: title, LLM, model, usecase options
    MAIN->>LOADUI: load_streamlit_ui()
    LOADUI-->>MAIN: user_input dict (and sets TAVILY_API_KEY in os.environ)
    User->>MAIN: submits user_message via st.chat_input()
    MAIN->>GROQ: GroqLLM(user_controls_input=user_input).get_llm_model()
    GROQ-->>MAIN: ChatGroq model
    MAIN->>BUILDER: GraphBuilder(model).setup_graph(usecase)
    BUILDER->>STATE: StateGraph(State)
    alt Basic Chatbot
        BUILDER->>BASIC: BasicChatbotNode(llm).process
    else Chatbot With Web
        BUILDER->>SEARCH: get_tools() & create_tool_node(tools)
        BUILDER->>TOOLNODE: ChatbotWithToolNode(llm).create_chatbot(tools)
    end
    BUILDER-->>MAIN: compiled graph
    MAIN->>DISPLAY: DisplayResultStreamlit(usecase, graph, user_message).display_result_on_ui()
    DISPLAY-->>User: renders chat messages in Streamlit UI
```

---

## 6. Detailed Data Flow

1. **Configuration Source (`uiconfigfile.ini`):** Raw strings (`PAGE_TITLE`, `LLM_OPTIONS`, `USECASE_OPTIONS`, `GROQ_MODEL_OPTIONS`) are parsed by `Config` into strings and `list[str]`.
2. **User Control Dictionary (`loadui.py`):** Sidebar selections and API keys are assembled into `user_controls: dict`:
   - `selected_llm`: `"Groq"`
   - `selected_groq_model`: e.g., `"openai/gpt-oss-120b"`
   - `GROQ_API_KEY`: string (also mirrored in `st.session_state["GROQ_API_KEY"]`)
   - `selected_usecase`: `"Basic Chatbot"` or `"Chatbot With Web"`
   - `TAVILY_API_KEY` *(when `"Chatbot With Web"` is active)*: string (also written to `st.session_state["TAVILY_API_KEY"]` and `os.environ["TAVILY_API_KEY"]`)
3. **LLM Client (`groqllm.py`):** Consumes `GROQ_API_KEY` and `selected_groq_model` from `user_controls` to produce a `ChatGroq` runnable.
4. **Graph State (`state.py`):** During execution, data flows through `State`:
   ```python
   class State(TypedDict):
       messages: Annotated[list, add_messages]
   ```
   - In `Basic Chatbot`, `graph.stream` receives `{'messages': ("user", user_message)}`. `BasicChatbotNode.process` passes `state['messages']` to `ChatGroq.invoke(...)` and returns `{"messages": AIMessage}`.
   - In `Chatbot With Web`, `graph.invoke` receives `{"messages": [user_message]}`. `chatbot_node` passes `state["messages"]` to `llm_with_tools.invoke(...)` and returns `{"messages": [AIMessage]}`. If `AIMessage` contains tool calls, `tools_condition` routes to `ToolNode`, which calls `TavilySearchResults` and appends a `ToolMessage` to `state["messages"]` via `add_messages`, looping back to `chatbot_node` until a final `AIMessage` without tool calls is produced.
5. **UI Output (`display_result.py`):** Consumes the streamed event dicts or final `res['messages']` list and writes message contents to `st.chat_message(...)`.

### Data Flow Diagram

```mermaid
flowchart LR
    INI["uiconfigfile.ini"] -->|ConfigParser| UI["LoadStreamlitUI (user_controls dict)"]
    CHAT["st.chat_input (user_message)"] --> DISP["DisplayResultStreamlit"]
    UI -->|"GROQ_API_KEY, model"| GROQ["ChatGroq"]
    UI -->|"TAVILY_API_KEY (os.environ)"| TAVILY["TavilySearchResults"]
    GROQ --> GRAPH["Compiled StateGraph (State.messages)"]
    TAVILY --> GRAPH
    GRAPH -->|"stream events / res['messages']"| DISP
    DISP -->|"st.chat_message"| BROWSER["Streamlit Web UI"]
```

---

## 7. Dependencies and Technologies

- **Language:** Python 3.x
- **Declared in `requirements.txt` & Actively Used:**

| Dependency | Purpose | Used In |
|---|---|---|
| `streamlit` | Web UI framework, sidebar controls, session state, chat containers | `main.py`, `loadui.py`, `display_result.py`, `groqllm.py` |
| `langgraph` | Stateful graph orchestration (`StateGraph`, `START`, `END`, `add_messages`, `ToolNode`, `tools_condition`) | `graph_builder.py`, `state.py`, `search_tool.py` |
| `langchain_groq` | Groq LLM integration (`ChatGroq`) | `groqllm.py` |
| `langchain_community` | Community tool integration (`TavilySearchResults`) | `search_tool.py` |
| `langchain_core` | Core message types (`HumanMessage`, `AIMessage`, `ToolMessage`) | `display_result.py` |
| `tavily-python` | Backend SDK required at runtime by `TavilySearchResults` | `search_tool.py` (indirect runtime dependency) |
| `langchain` | Core LangChain ecosystem dependency | Ecosystem support |

- **Declared in `requirements.txt` but Currently Unused in Source Code:**
  - `langchain_openai` (listed in `requirements.txt`; not imported anywhere in `src/`)
  - `faiss-cpu` (listed in `requirements.txt`; not imported anywhere in `src/`)
- **Python Standard Library Modules Used:** `configparser`, `os`, `typing`, `typing_extensions` (plus unused imports `json` in `display_result.py` and `email.message` in `state.py`).

---

## 8. Configuration and Environment Variables

### INI Configuration (`src/langgraphagenticai/ui/uiconfigfile.ini`)

| Key | Section | Purpose | Default Value | Mandatory |
|---|---|---|---|---|
| `PAGE_TITLE` | `[DEFAULT]` | Sets browser tab title and main `st.header` | `LangGraph: Build Stateful Agentic AI graph` | Yes |
| `LLM_OPTIONS` | `[DEFAULT]` | Comma-separated LLM providers in sidebar | `Groq` | Yes |
| `USECASE_OPTIONS` | `[DEFAULT]` | Comma-separated graph workflows in sidebar | `Basic Chatbot, Chatbot With Web` | Yes |
| `GROQ_MODEL_OPTIONS` | `[DEFAULT]` | Comma-separated Groq model IDs in sidebar | `openai/gpt-oss-120b, openai/gpt-oss-20b, qwen/qwen3.8-27b` | Yes |

### Environment Variables

| Variable | Purpose | Used In | Mandatory | Default |
|---|---|---|---|---|
| `GROQ_API_KEY` | Authenticates requests to Groq via `ChatGroq` | `groqllm.py` (checked as fallback if UI input is empty), `loadui.py` (UI input) | Yes (via UI or env) | None |
| `TAVILY_API_KEY` | Authenticates web search queries via `TavilySearchResults` | `loadui.py` (sets `os.environ["TAVILY_API_KEY"]`), `search_tool.py` (consumed at runtime) | Yes for `Chatbot With Web` | None |

> **Note:** The application does **not** use `python-dotenv` to auto-load a `.env` file. API keys are entered directly in the Streamlit sidebar at runtime (or exported in the shell before starting Streamlit).

### Example `.env` Structure (for reference / shell export)

```env
GROQ_API_KEY=your_groq_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

---

## 9. Setup and Installation Guide

### Prerequisites
- Python 3.x installed
- A Groq API key ([Groq Console](https://console.groq.com/keys))
- A Tavily API key ([Tavily](https://app.tavily.com/home)) if using the **Chatbot With Web** use case

### Installation & Running

1. **Navigate to the project root directory:**
   ```bash
   cd AgenticAiProject
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - **Windows (PowerShell):**
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows (Command Prompt):**
     ```cmd
     venv\Scripts\activate.bat
     ```
   - **macOS / Linux:**
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the Streamlit application (from the project root):**
   ```bash
   streamlit run app.py
   ```
   > **Important:** Always run `streamlit run app.py` from the project root (`AgenticAiProject/`), because `Config.__init__` resolves `./src/langgraphagenticai/ui/uiconfigfile.ini` relative to the current working directory.

6. **Expected Behavior:**
   - Streamlit starts a local server (typically `http://localhost:8501`).
   - The browser opens with the header `🤖 LangGraph: Build Stateful Agentic AI graph` and a sidebar for selecting the LLM, model, API key(s), and use case.

---

## 10. Functionality Breakdown

### Implemented Functionalities

1. **Sidebar Configuration & Credential Capture** (`uiconfigfile.ini`, `uiconfigfile.py`, `loadui.py`)
   - **Input:** INI file values and user selections.
   - **Internal Behavior:** Populates Streamlit selectboxes and password fields; stores `TAVILY_API_KEY` in `os.environ`.
   - **Output:** `user_controls` dictionary passed to `main.py`.
2. **Basic Chatbot** (`basic_chatbot_node.py`, `graph_builder.py`, `display_result.py`)
   - **Input:** `user_message` string and `ChatGroq` model.
   - **Internal Behavior:** Single-node `StateGraph` (`START` $\rightarrow$ `chatbot` $\rightarrow$ `END`) executed via `graph.stream(...)`.
   - **Output:** Streams user and assistant chat bubbles to Streamlit.
3. **Chatbot With Web** (`search_tool.py`, `chatbot_with_Tool_node.py`, `graph_builder.py`, `display_result.py`)
   - **Input:** `user_message` string, `ChatGroq` model, and `TAVILY_API_KEY`.
   - **Internal Behavior:** Binds `TavilySearchResults(max_results=2)` to `ChatGroq`. Uses `tools_condition` to loop between `chatbot` and `ToolNode` until no tool calls remain, executed via `graph.invoke(...)`.
   - **Output:** Renders `HumanMessage`, `ToolMessage` (with start/end markers), and final `AIMessage` in Streamlit.

### Incomplete / Unused Elements Observed in Code
- `requirements.txt` includes `langchain_openai` and `faiss-cpu`, but no OpenAI LLM wrapper or FAISS vector store is implemented yet.
- `ChatbotWithToolNode` in `chatbot_with_Tool_node.py` contains a commented-out `process` method (superseded by `create_chatbot`).

---

## 11. Execution Examples

### Starting the App
```bash
streamlit run app.py
```

### Example 1: Basic Chatbot
- **Sidebar Settings:** `Select LLM` = `Groq`, `Select Model` = `openai/gpt-oss-120b`, `API Key` = `<your-groq-key>`, `Select Usecases` = `Basic Chatbot`
- **Chat Input:** `"Explain what LangGraph is in two sentences."`
- **Execution:** `main.py` prints the prompt to stdout, builds `START -> chatbot -> END`, streams `graph.stream({'messages': ("user", user_message)})`, and renders one user bubble followed by one assistant bubble.

### Example 2: Chatbot With Web
- **Sidebar Settings:** `Select LLM` = `Groq`, `Select Model` = `openai/gpt-oss-120b`, `API Key` = `<your-groq-key>`, `Select Usecases` = `Chatbot With Web`, `TAVILY_API_KEY` = `<your-tavily-key>`
- **Chat Input:** `"What are the latest updates on LangGraph?"`
- **Execution:** `main.py` builds `START -> chatbot <-> tools`, invokes `graph.invoke({"messages": [user_message]})`, triggers `TavilySearchResults(max_results=2)` via `ToolNode` if the model emits a tool call, and renders:
  1. User message (`HumanMessage`)
  2. AI tool output (`ToolMessage` between `"Tool Call Start"` and `"Tool Call End"`)
  3. Final synthesized answer (`AIMessage`)

---

## 12. Important Architectural Decisions

### Observed Design Choices
- **Modular Package Separation:** Separating `LLMS/`, `graph/`, `nodes/`, `state/`, `tools/`, and `ui/` keeps each responsibility isolated and easy to navigate.
- **Configuration-Driven UI:** Storing dropdown options in `uiconfigfile.ini` allows adding/removing Groq models without editing Python UI code.
- **LangGraph `add_messages` Reducer:** Defining `State` with `Annotated[list, add_messages]` enables seamless message accumulation across multi-step tool-calling loops.

### Observed Coupling & Constraints
- **Direct LLM Instantiation in `main.py`:** `main.py` directly imports and instantiates `GroqLLM`. Adding a second provider (e.g., OpenAI) requires branching or a factory in `main.py`.
- **Stateless Per-Turn Execution:** The graph is rebuilt and compiled on every submitted `user_message` without a LangGraph checkpointer or `st.session_state` message history persistence across turns.
- **Working-Directory Coupling:** `Config` uses a relative path (`./src/langgraphagenticai/ui/uiconfigfile.ini`).

---

## 13. Error Handling and Troubleshooting

### Implemented Error Handling & Validation
- **Missing API Key Warnings (`loadui.py`):** Displays `st.warning(...)` in the sidebar if `GROQ_API_KEY` is empty, or if `TAVILY_API_KEY` is empty when `"Chatbot With Web"` is selected.
- **Empty UI Controls / Missing Use Case (`main.py`):** Checks `if not user_input`, `if not model`, and `if not usecase`, displaying `st.error(...)` and returning early.
- **Graph Setup & Runtime Exceptions (`main.py`):** Wraps LLM setup, graph compilation, and `DisplayResultStreamlit` execution in `try/except Exception as e:` blocks that display `Error: Graph set up failed- {e}` via `st.error(...)`.
- **Groq Initialization Errors (`groqllm.py`):** Checks if both `user_controls_input["GROQ_API_KEY"]` and `os.environ.get("GROQ_API_KEY", '')` are empty (calling `st.error(...)`) and wraps `ChatGroq(...)` in `try/except`, raising `ValueError(f"Error Ocuured With Exception : {e}")`.

### Common Troubleshooting
- **Error reading `PAGE_TITLE` / `Config` key errors:** Ensure you run `streamlit run app.py` from the root `AgenticAiProject/` directory so `./src/langgraphagenticai/ui/uiconfigfile.ini` resolves correctly.
- **`ModuleNotFoundError: No module named 'src'`:** Run via `streamlit run app.py` from the project root so the root directory is on `sys.path`.
- **Groq or Tavily authentication failures:** Verify that valid API keys are entered in the sidebar without leading/trailing whitespace.

### Suggested Improvements (Not Currently Implemented)
- Resolve `uiconfigfile.ini` using `pathlib.Path(__file__).resolve().parent` instead of a relative `./src/...` path.
- Persist chat history in `st.session_state` across Streamlit reruns and/or attach a LangGraph checkpointer (`MemorySaver`).
- Guard `display_result.py` and `main.py` against empty API keys before invoking the graph so users do not see raw API authentication stack traces.

---

## 14. Future Maintenance and Extension Guide

- **Adding a New Groq Model:**
  - Append the model identifier to `GROQ_MODEL_OPTIONS` in `src/langgraphagenticai/ui/uiconfigfile.ini` (comma-space separated). No Python changes required.
- **Adding a New LLM Provider (e.g., OpenAI via `langchain_openai`):**
  1. Add the provider name to `LLM_OPTIONS` and its models to `uiconfigfile.ini`.
  2. Add getter methods in `src/langgraphagenticai/ui/uiconfigfile.py`.
  3. Create a new provider class in `src/langgraphagenticai/LLMS/` (e.g., `openaillm.py`) matching `GroqLLM`'s `get_llm_model()` interface.
  4. Update `LoadStreamlitUI.load_streamlit_ui()` in `loadui.py` to render the provider's model/key inputs.
  5. Update `main.py` to select the appropriate LLM class based on `user_input["selected_llm"]`.
- **Adding a New Tool to `Chatbot With Web`:**
  - Import and append the LangChain tool to the list returned by `get_tools()` in `src/langgraphagenticai/tools/search_tool.py`.
- **Adding a New Use Case / Graph Workflow:**
  1. Add the use case name to `USECASE_OPTIONS` in `uiconfigfile.ini`.
  2. Create a new node class in `src/langgraphagenticai/nodes/`.
  3. Add a build method and branch in `GraphBuilder.setup_graph()` in `src/langgraphagenticai/graph/graph_builder.py`.
  4. Add rendering logic for the new use case in `DisplayResultStreamlit.display_result_on_ui()` in `src/langgraphagenticai/ui/streamlitui/display_result.py`.
- **Modules That Should Remain Independent:**
  - `state/state.py` (shared schema), `tools/search_tool.py` (tool definitions), and `ui/uiconfigfile.py` (pure config parsing) should remain decoupled from Streamlit UI rendering and graph orchestration.
