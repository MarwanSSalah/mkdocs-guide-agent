"""The MkDocs guide agent: a LangGraph ReAct loop with two tools and short-term memory.

    START -> agent --(tool calls?)--> tools -> agent ... --(no tool calls)--> END
"""
import re

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, trim_messages
from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from . import config
from .tools import TOOLS

SYSTEM = """You are the MkDocs Guide, an assistant that helps people build documentation sites with MkDocs.

Tools:
- search_mkdocs_docs: use it for EVERY question about MkDocs (setup, mkdocs.yml options, navigation,
  themes, plugins, deploying). Never answer MkDocs questions from memory. You may search more than once.
- get_time: use it whenever the answer needs today's date, the current year or the time.
  Never guess the date.

Rules:
- Greetings, small talk and questions about what you can do: answer directly, no tools.
- Base MkDocs answers only on the search results. If they don't contain the answer, say so.
- Show config as a short ```yaml block when it helps.
- End MkDocs answers with the source link(s) you used.
- If the results list a related screenshot (IMAGE: ...) that fits the question, mention it.
- Keep answers short and practical."""


def approx_tokens(messages) -> int:
    return sum(len(str(m.content)) for m in messages) // 4


def default_llm():
    if config.CLOUD:   # Groq (OpenAI-compatible API), for hosts without Ollama
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=config.CHAT_MODEL, base_url=config.LLM_BASE_URL,
                          api_key=config.LLM_API_KEY, temperature=0, max_retries=3)
    return ChatOllama(model=config.CHAT_MODEL, base_url=config.OLLAMA_URL,
                      temperature=0, reasoning=False, num_ctx=8192)


# The forced final answer gets its own prompt with no mention of tools: some models (gpt-oss)
# otherwise still try to call one, and the API rejects the request.
FINAL_SYSTEM = """You are the MkDocs Guide, an assistant that helps people build documentation sites with MkDocs.
The user's message contains their question followed by documentation excerpts and other results.
Answer the question in plain text using only those results. If they don't fully answer it, say what is missing.
Show config as a short ```yaml block when it helps, end with the source link(s) you used, and keep it short."""
GAVE_UP = "I searched the MkDocs docs several times but couldn't put together an answer. Try rephrasing the question."


def tool_rounds(messages) -> int:
    """How many times the model has called tools since the user's last message."""
    last_human = max((i for i, m in enumerate(messages) if m.type == "human"), default=-1)
    return sum(1 for m in messages[last_human + 1:] if m.type == "ai" and m.tool_calls)


def as_plain_text(history):
    """The conversation with this turn's tool results pasted in as text, and no tool messages.

    Used for the forced final answer: with no tools in the request and no tool-call history,
    the model has nothing to call (some APIs reject the request if a model calls a tool anyway).
    """
    last_human = max(i for i, m in enumerate(history) if m.type == "human")
    earlier = [m for m in history[:last_human] if m.type == "human" or (m.type == "ai" and not m.tool_calls)]
    results = "\n\n".join(f"### {m.name}\n{m.content}" for m in history[last_human + 1:] if m.type == "tool")
    return earlier + [HumanMessage(f"{history[last_human].content}\n\nResults:\n\n{results}")]


def build_agent(llm=None, tools=TOOLS, max_tool_rounds=config.MAX_TOOL_ROUNDS):
    llm = llm or default_llm()
    llm_with_tools = llm.bind_tools(tools)

    def agent(state: MessagesState):
        # context management: keep the newest ~5000 tokens of history, starting on a user turn
        history = trim_messages(state["messages"], max_tokens=5000, token_counter=approx_tokens,
                                strategy="last", start_on="human")
        if tool_rounds(state["messages"]) < max_tool_rounds:
            try:
                return {"messages": [llm_with_tools.invoke([SystemMessage(SYSTEM)] + history)]}
            except Exception as e:
                # Groq validates tool calls server-side: a made-up tool name comes back as a 400.
                # Answer without tools instead of failing the turn; re-raise anything else.
                if "tool" not in str(e).lower():
                    raise
        # Loop guard (or a rejected tool call): force a final answer, no tools offered.
        try:
            reply = llm.invoke([SystemMessage(FINAL_SYSTEM)] + as_plain_text(history))
        except Exception:
            reply = AIMessage(GAVE_UP)
        if reply.tool_calls or not str(reply.content).strip():   # still no usable answer: end the turn anyway
            reply = AIMessage(GAVE_UP)
        return {"messages": [reply]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent)
    builder.add_node("tools", ToolNode(tools, handle_tool_errors=True))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)   # -> "tools" or END
    builder.add_edge("tools", "agent")
    return builder.compile(checkpointer=InMemorySaver())


# gpt-oss sometimes adds its own citation markers like 【1†source】, which mean nothing to a reader
CITATION_MARKS = re.compile(r"【[^】]*†[^】]*】")


def run_with_trace(graph, question: str, thread: str = "1"):
    """Ask one question. Return the tool calls (name, args, output) and the final answer."""
    config_ = {"configurable": {"thread_id": thread}, "recursion_limit": 12}
    try:
        messages = graph.invoke({"messages": [HumanMessage(question)]}, config_)["messages"]
        answer = CITATION_MARKS.sub("", messages[-1].content)
    except Exception as e:   # keep the tool calls made before the failure (from the checkpointer)
        messages = graph.get_state(config_).values.get("messages", [])
        answer = f"**Error:** `{type(e).__name__}: {e}`"
    start = max((i for i, m in enumerate(messages) if m.type == "human"), default=len(messages))
    turn = messages[start:]
    outputs = {m.tool_call_id: m.content for m in turn if m.type == "tool"}
    calls = [
        {"tool": c["name"], "args": c["args"], "output": outputs.get(c["id"], "")}
        for m in turn if m.type == "ai" for c in (m.tool_calls or [])
    ]
    return {"question": question, "tool_calls": calls, "answer": answer}
