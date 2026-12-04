"""Step 6: the MkDocs guide agent (deliverable 6): LangGraph + Gemini, two tools."""
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition

import config
from index import load_index

if hasattr(sys.stdout, "reconfigure"):          # not present when a host like Streamlit replaces stdout
    sys.stdout.reconfigure(encoding="utf-8")

K = 3
_store = None


def _get_store():
    global _store
    if _store is None:
        _store = load_index()          # loads the saved vectors from index.json
    return _store


@tool
def search_mkdocs_docs(query: str) -> str:
    """Search the official MkDocs user guide (installation, writing docs, themes, mkdocs.yml
    configuration options, deploying). Use it for ANY question about how to use or configure MkDocs."""
    results = _get_store().similarity_search(query, k=K)
    return "\n\n---\n\n".join(
        f"Source: {d.metadata['source']} ({d.metadata['section']})\n{d.page_content}" for d in results
    )


@tool
def get_time(timezone: str = "local") -> str:
    """Get the current date and time. Use it whenever the answer depends on today's date, the current
    year or the current time. `timezone` is an IANA name like 'Africa/Cairo' or 'Europe/London', or 'local'."""
    try:
        now = datetime.now() if timezone == "local" else datetime.now(ZoneInfo(timezone))
    except Exception:
        return f"Unknown timezone '{timezone}'. Use an IANA name like 'Africa/Cairo', or 'local'."
    return now.strftime("%A %d %B %Y, %H:%M:%S")


SYSTEM = (
    "You are a friendly assistant that helps people use MkDocs, the static site generator for project "
    "documentation.\n"
    "Rules:\n"
    "1. NEVER answer MkDocs questions from memory. For anything about using or configuring MkDocs, "
    "including any mkdocs.yml setting or config line, you MUST call search_mkdocs_docs and answer only "
    "from what it returns. Mention the source file. If the docs don't cover it, say so.\n"
    "2. For anything that depends on the current date, year or time, you MUST call get_time. "
    "Never guess the date.\n"
    "3. Many requests need BOTH tools. Example: 'give me the copyright line with the current year' needs "
    "search_mkdocs_docs (to get the exact option syntax) AND get_time (to get the year). In that case "
    "call both tools in the same step, then combine the results.\n"
    "4. For greetings or questions about what you can do, answer directly without calling any tool."
)


def build_agent():
    tools = [search_mkdocs_docs, get_time]
    llm = ChatGoogleGenerativeAI(model=config.CHAT_MODEL, temperature=0).bind_tools(tools)

    def agent(state: MessagesState):
        return {"messages": [llm.invoke([SystemMessage(SYSTEM)] + state["messages"])]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent)
    builder.add_node("tools", ToolNode(tools, handle_tool_errors=True))   # tool errors go back to the LLM
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)               # tool call -> tools, else END
    builder.add_edge("tools", "agent")
    return builder.compile(checkpointer=InMemorySaver())


def text_of(message):
    """Message text, whether content is a plain string or a list of content blocks."""
    c = message.content
    if isinstance(c, str):
        return c
    return "".join(b if isinstance(b, str) else b.get("text", "") for b in c)


def ask(agent, question, thread="1"):
    """Run one question. Returns (final_answer, trace) where trace lists every step of this turn."""
    config_ = {"configurable": {"thread_id": thread}}
    messages = agent.invoke({"messages": [HumanMessage(question)]}, config_)["messages"]
    start = max(i for i, m in enumerate(messages) if m.type == "human")
    trace = []
    for m in messages[start + 1:]:
        if m.type == "ai" and m.tool_calls:
            for tc in m.tool_calls:
                trace.append(f"TOOL CALL  {tc['name']}({tc['args']})")
        elif m.type == "tool":
            out = text_of(m)
            trace.append(f"TOOL RESULT {m.name}: {out[:300]}{'...' if len(out) > 300 else ''}")
    return text_of(messages[-1]), trace


def save_graph(agent):
    """Save the graph picture (deliverable 6). mermaid.ink renders the PNG; the text version is the fallback."""
    mermaid = agent.get_graph().draw_mermaid()
    open("agent_graph.mmd", "w", encoding="utf-8").write(mermaid)
    try:
        open("agent_graph.png", "wb").write(agent.get_graph().draw_mermaid_png())
        print("graph saved to agent_graph.png (and agent_graph.mmd)")
    except Exception as e:
        print("could not render the PNG (", type(e).__name__, "). Mermaid text saved to agent_graph.mmd;")
        print("paste it into https://mermaid.live to get the picture.")


if __name__ == "__main__":
    agent = build_agent()
    save_graph(agent)
    answer, trace = ask(agent, "Hi, what can you help me with?", thread="smoke-test")
    print("\n".join(trace) or "(no tools called)")
    print("AI:", answer)
