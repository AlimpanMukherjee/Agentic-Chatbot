# Application Execution Flowchart

This document provides standalone flowcharts illustrating the exact runtime execution order and file-by-file call sequence across the **LangGraph Agentic AI** project.

---

## 1. End-to-End File Execution Flowchart

```mermaid
flowchart TD
    START(["User runs: streamlit run app.py"]) --> APP["app.py<br/>Calls load_langgraph_agenticai_app()"]
    APP --> MAIN_START["src/langgraphagenticai/main.py<br/>load_langgraph_agenticai_app()"]

    MAIN_START --> LOADUI_INIT["src/langgraphagenticai/ui/streamlitui/loadui.py<br/>LoadStreamlitUI()"]
    LOADUI_INIT --> UICONFIG["src/langgraphagenticai/ui/uiconfigfile.py<br/>Config()"]
    UICONFIG --> INI["src/langgraphagenticai/ui/uiconfigfile.ini<br/>Reads PAGE_TITLE, LLM_OPTIONS, USECASE_OPTIONS, GROQ_MODEL_OPTIONS"]
    INI --> LOADUI_RENDER["src/langgraphagenticai/ui/streamlitui/loadui.py<br/>ui.load_streamlit_ui() -> returns user_input dict<br/>(sets os.environ['TAVILY_API_KEY'] if Chatbot With Web)"]

    LOADUI_RENDER --> CHECK_UI{"user_input<br/>valid?"}
    CHECK_UI -- "No" --> ERR_UI["main.py: st.error() & return"]
    CHECK_UI -- "Yes" --> CHAT_INPUT["main.py: st.chat_input('Enter your message:')"]

    CHAT_INPUT --> CHECK_MSG{"user_message<br/>submitted?"}
    CHECK_MSG -- "No" --> WAIT(["Wait for user prompt"])
    CHECK_MSG -- "Yes" --> GROQ["src/langgraphagenticai/LLMS/groqllm.py<br/>GroqLLM(user_controls_input=user_input).get_llm_model()"]

    GROQ --> CHECK_MODEL{"model<br/>initialized?"}
    CHECK_MODEL -- "No" --> ERR_MODEL["main.py: st.error() & return"]
    CHECK_MODEL -- "Yes" --> CHECK_USECASE{"selected_usecase<br/>present?"}
    CHECK_USECASE -- "No" --> ERR_UC["main.py: st.error() & return"]

    CHECK_USECASE -- "Yes" --> GB["src/langgraphagenticai/graph/graph_builder.py<br/>GraphBuilder(model).setup_graph(usecase)"]
    GB --> STATE["src/langgraphagenticai/state/state.py<br/>StateGraph(State)"]

    STATE --> BRANCH{"usecase == ?"}
    BRANCH -- "Basic Chatbot" --> BASIC_NODE["src/langgraphagenticai/nodes/basic_chatbot_node.py<br/>BasicChatbotNode(self.llm).process"]
    BASIC_NODE --> COMPILE["graph_builder.py: compile()<br/>START -> chatbot -> END"]

    BRANCH -- "Chatbot With Web" --> TOOLS["src/langgraphagenticai/tools/search_tool.py<br/>get_tools() & create_tool_node(tools)"]
    TOOLS --> TOOL_CHAT["src/langgraphagenticai/nodes/chatbot_with_Tool_node.py<br/>ChatbotWithToolNode(llm).create_chatbot(tools)"]
    TOOL_CHAT --> COMPILE_WEB["graph_builder.py: compile()<br/>START -> chatbot <-> tools (tools_condition)"]

    COMPILE --> DISPLAY["src/langgraphagenticai/ui/streamlitui/display_result.py<br/>DisplayResultStreamlit(usecase, graph, user_message).display_result_on_ui()"]
    COMPILE_WEB --> DISPLAY

    DISPLAY --> OUT_BRANCH{"Execution mode"}
    OUT_BRANCH -- "Basic Chatbot" --> STREAM["graph.stream() -> render user & assistant chat messages"]
    OUT_BRANCH -- "Chatbot With Web" --> INVOKE["graph.invoke() -> render HumanMessage, ToolMessage, AIMessage"]
    STREAM --> END_FLOW(["Response displayed in Streamlit UI"])
    INVOKE --> END_FLOW
```

---

## 2. Chronological File-to-File Call Sequence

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
