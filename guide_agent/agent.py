"""The MkDocs guide agent: a LangGraph ReAct loop with two tools and short-term memory.

    START -> agent --(tool calls?)--> tools -> agent ... --(no tool calls)--> END
"""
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


FINAL_ANSWER = ("\n\nYou have already used the tools several times for this question. Do not call any "
                "more tools: answer now from the tool results above, and say what is missing if they "
                "don't fully answer the question.")


def tool_rounds(messages) -> int:
    """How many times the model has called tools since the user's last message."""
    last_human = max((i for i, m in enumerate(messages) if m.type == "human"), default=-1)
    return sum(1 for m in messages[last_human + 1:] if m.type == "ai" and m.tool_calls)


def build_agent(llm=None, tools=TOOLS, max_tool_rounds=config.MAX_TOOL_ROUNDS):
    llm = llm or default_llm()
    llm_with_tools = llm.bind_tools(tools)
    try:   # same tool schemas, but the API is told not to call any (OpenAI/Groq "tool_choice")
        llm_final = llm.bind_tools(tools, tool_choice="none")
    except Exception:
        llm_final = llm

    def agent(state: MessagesState):
        # context management: keep the newest ~5000 tokens of history, starting on a user turn
        history = trim_messages(state["messages"], max_tokens=5000, token_counter=approx_tokens,
                                strategy="last", start_on="human")
        if tool_rounds(state["messages"]) < max_tool_rounds:
            return {"messages": [llm_with_tools.invoke([SystemMessage(SYSTEM)] + history)]}
        # Loop guard: small or eager models can keep searching forever. Force a final answer.
        reply = llm_final.invoke([SystemMessage(SYSTEM + FINAL_ANSWER)] + history)
        if reply.tool_calls:   # the model ignored the instruction: drop the calls so the graph ends
            reply = AIMessage(reply.content or "I couldn't find a complete answer in the MkDocs docs.")
        return {"messages": [reply]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent)
    builder.add_node("tools", ToolNode(tools, handle_tool_errors=True))
    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)   # -> "tools" or END
    builder.add_edge("tools", "agent")
    return builder.compile(checkpointer=InMemorySaver())


def run_with_trace(graph, question: str, thread: str = "1"):
    """Ask one question. Return the tool calls (name, args, output) and the final answer."""
    config_ = {"configurable": {"thread_id": thread}, "recursion_limit": 12}
    messages = graph.invoke({"messages": [HumanMessage(question)]}, config_)["messages"]
    start = max(i for i, m in enumerate(messages) if m.type == "human")
    turn = messages[start:]
    outputs = {m.tool_call_id: m.content for m in turn if m.type == "tool"}
    calls = [
        {"tool": c["name"], "args": c["args"], "output": outputs.get(c["id"], "")}
        for m in turn if m.type == "ai" for c in (m.tool_calls or [])
    ]
    return {"question": question, "tool_calls": calls, "answer": messages[-1].content}
