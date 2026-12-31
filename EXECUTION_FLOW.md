# Application Execution Flowchart

This document provides standalone flowcharts illustrating the exact runtime execution order and file-by-file call sequence across the **LangGraph Agentic AI** project, including **Basic Chatbot**, **Chatbot With Web**, and **AI News**.

---

## 1. End-to-End File Execution Flowchart

```mermaid
flowchart TD
    START(["User runs: streamlit run app.py"]) --> APP["app.py<br/>Calls load_langgraph_agenticai_app()"]
    APP --> MAIN_START["src/langgraphagenticai/main.py<br/>load_langgraph_agenticai_app()"]

    MAIN_START --> LOADUI_INIT["src/langgraphagenticai/ui/streamlitui/loadui.py<br/>LoadStreamlitUI()"]
    LOADUI_INIT --> UICONFIG["src/langgraphagenticai/ui/uiconfigfile.py<br/>Config()"]
    UICONFIG --> INI["src/langgraphagenticai/ui/uiconfigfile.ini<br/>Reads PAGE_TITLE, LLM_OPTIONS, USECASE_OPTIONS, GROQ_MODEL_OPTIONS"]
    INI --> LOADUI_RENDER["src/langgraphagenticai/ui/streamlitui/loadui.py<br/>load_streamlit_ui(): resets IsFetchButtonClicked=False, timeframe=''<br/>sets TAVILY_API_KEY in os.environ (Web / AI News)<br/>renders AI News timeframe & Fetch button (if AI News)"]

    LOADUI_RENDER --> CHECK_UI{"user_input<br/>valid?"}
    CHECK_UI -- "No" --> ERR_UI["main.py: st.error() & return"]
    CHECK_UI -- "Yes" --> CHECK_FETCH{"IsFetchButtonClicked<br/>== True?"}

    CHECK_FETCH -- "Yes (AI News)" --> TIMEFRAME["main.py: user_message = st.session_state.timeframe"]
    CHECK_FETCH -- "No" --> CHAT_INPUT["main.py: user_message = st.chat_input('Enter your message:')"]

    TIMEFRAME --> CHECK_MSG{"user_message<br/>non-empty?"}
    CHAT_INPUT --> CHECK_MSG
    CHECK_MSG -- "No" --> WAIT(["Wait for user prompt or Fetch button click"])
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

    BRANCH -- "AI News" --> NEWS_NODE["src/langgraphagenticai/nodes/ai_news_node.py<br/>AINewsNode(self.llm): fetch_news -> summarize_news -> save_result"]
    NEWS_NODE --> COMPILE_NEWS["graph_builder.py: compile()<br/>fetch_news -> summarize_news -> save_result -> END"]

    COMPILE --> DISPLAY["src/langgraphagenticai/ui/streamlitui/display_result.py<br/>DisplayResultStreamlit(usecase, graph, user_message).display_result_on_ui()"]
    COMPILE_WEB --> DISPLAY
    COMPILE_NEWS --> DISPLAY

    DISPLAY --> OUT_BRANCH{"Execution mode"}
    OUT_BRANCH -- "Basic Chatbot" --> STREAM["graph.stream() -> render user & assistant chat messages"]
    OUT_BRANCH -- "Chatbot With Web" --> INVOKE_WEB["graph.invoke() -> render HumanMessage, ToolMessage, AIMessage"]
    OUT_BRANCH -- "AI News" --> INVOKE_NEWS["graph.invoke({'messages': frequency}) -> writes ./AINews/{freq}_summary.md -> st.markdown()"]
    STREAM --> END_FLOW(["Output displayed in Streamlit UI"])
    INVOKE_WEB --> END_FLOW
    INVOKE_NEWS --> END_FLOW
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
    participant AINEWS as ai_news_node.py
    participant DISPLAY as display_result.py

    User->>APP: streamlit run app.py
    APP->>MAIN: load_langgraph_agenticai_app()
    MAIN->>LOADUI: LoadStreamlitUI()
    LOADUI->>UICONFIG: Config()
    UICONFIG->>INI: read("./src/langgraphagenticai/ui/uiconfigfile.ini")
    INI-->>UICONFIG: raw config values
    UICONFIG-->>LOADUI: title, LLM, model, usecase options
    MAIN->>LOADUI: load_streamlit_ui()
    LOADUI-->>MAIN: user_input dict (sets TAVILY_API_KEY, timeframe, IsFetchButtonClicked)
    User->>MAIN: submits st.chat_input() OR clicks Fetch Latest AI News
    MAIN->>GROQ: GroqLLM(user_controls_input=user_input).get_llm_model()
    GROQ-->>MAIN: ChatGroq model
    MAIN->>BUILDER: GraphBuilder(model).setup_graph(usecase)
    BUILDER->>STATE: StateGraph(State)
    alt Basic Chatbot
        BUILDER->>BASIC: BasicChatbotNode(llm).process
    else Chatbot With Web
        BUILDER->>SEARCH: get_tools() & create_tool_node(tools)
        BUILDER->>TOOLNODE: ChatbotWithToolNode(llm).create_chatbot(tools)
    else AI News
        BUILDER->>AINEWS: AINewsNode(llm) (fetch_news, summarize_news, save_result)
    end
    BUILDER-->>MAIN: compiled graph
    MAIN->>DISPLAY: DisplayResultStreamlit(usecase, graph, user_message).display_result_on_ui()
    opt AI News execution
        DISPLAY->>AINEWS: graph.invoke({"messages": frequency})
        AINEWS-->>DISPLAY: writes ./AINews/{frequency}_summary.md
    end
    DISPLAY-->>User: renders chat messages or Markdown news summary in Streamlit UI
```
