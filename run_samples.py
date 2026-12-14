"""Run the sample questions. Writes the evidence for deliverables 5, 6 and 7:

    outputs/retrieval.md   what the vector DB returns for each question   (deliverable 5)
    outputs/graph_langgraph.png  picture of the agent graph      (deliverable 6)
    outputs/traces.md      tools called, arguments, final answer          (deliverable 7)
"""
import json

from guide_agent import config
from guide_agent.agent import build_agent, run_with_trace
from guide_agent.tools import format_results

SAMPLES = [
    ("Docs only", "How do I add a page to the navigation?"),
    ("Docs only", "How do I deploy my docs to GitHub Pages?"),
    ("Docs + screenshot", "How do I let users switch between light and dark mode in the mkdocs theme?"),
    ("Time only", "What's today's date?"),
    ("Time only", "What time is it in Cairo right now?"),
    ("Both tools", "Give me the `copyright` line for my mkdocs.yml with the current year."),
    ("No tool", "Hi, what can you help me with?"),
    ("Not in the docs", "How do I make MkDocs send me an email after every build?"),
]

OUT = config.ROOT / "outputs"


# Tool outputs contain ``` code blocks of their own, so the reports fence them with ~~~~ instead.
def short(text: str, n: int = 600) -> str:
    return text if len(text) <= n else text[:n] + f"\n... ({len(text) - n} more chars)"


def main():
    OUT.mkdir(exist_ok=True)

    # 5. retrieval
    lines = ["# Sample questions and retrieved context\n",
             f"Top {config.TOP_K} chunks from Chroma (cosine similarity, higher is better) for each question, as asked.\n"]
    for need, q in SAMPLES:
        print("retrieve:", q)
        lines += [f"## {q}\n", f"*Needs: {need}*\n", "~~~~text", format_results(q), "~~~~\n"]
    (OUT / "retrieval.md").write_text("\n".join(lines), encoding="utf-8")

    # 6. graph
    graph = build_agent()
    (OUT / "graph_langgraph.mmd").write_text(graph.get_graph().draw_mermaid(), encoding="utf-8")
    try:
        (OUT / "graph_langgraph.png").write_bytes(graph.get_graph().draw_mermaid_png())
    except Exception as e:   # needs internet (mermaid.ink)
        print("graph.png skipped:", e)

    # 7. traces
    lines = ["# Agent traces\n", f"Model: `{config.CHAT_MODEL}`, embeddings: `{config.EMBED_MODEL}`\n",
             "| # | Needs | Question | Tools called |", "|---|---|---|---|"]
    traces = []
    for i, (need, q) in enumerate(SAMPLES, 1):
        print("agent:", q)
        try:
            t = run_with_trace(graph, q, thread=f"sample-{i}")
        except Exception as e:   # one failure (API limit, network...) shouldn't lose the other traces
            print("  failed:", e)
            t = {"question": q, "tool_calls": [], "answer": f"**Error:** `{type(e).__name__}: {e}`"}
        traces.append(t)
        called = ", ".join(f"`{c['tool']}({json.dumps(c['args'])})`" for c in t["tool_calls"]) or "none"
        lines.append(f"| {i} | {need} | {q} | {called} |")
    lines.append("")
    for i, ((need, q), t) in enumerate(zip(SAMPLES, traces), 1):
        lines += [f"## {i}. {q}\n", f"*Needs: {need}*\n"]
        for c in t["tool_calls"]:
            lines += [f"**Tool:** `{c['tool']}`  **Args:** `{json.dumps(c['args'])}`\n",
                      "<details><summary>Tool output</summary>\n", "~~~~text", short(c["output"]), "~~~~", "</details>\n"]
        if not t["tool_calls"]:
            lines.append("**Tools:** none\n")
        lines += ["**Final answer:**\n", t["answer"], ""]
    (OUT / "traces.md").write_text("\n".join(lines), encoding="utf-8")
    (OUT / "traces.json").write_text(json.dumps(traces, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Wrote outputs/retrieval.md, outputs/traces.md, outputs/graph_langgraph.mmd")


if __name__ == "__main__":
    main()
