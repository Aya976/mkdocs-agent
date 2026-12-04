"""Step 7: run the sample questions through the agent and save the traces (deliverable 7)."""
import sys
import time

from agent import build_agent, ask

sys.stdout.reconfigure(encoding="utf-8")

QUESTIONS = [
    ("Docs only",  "How do I add a page to the navigation?"),
    ("Time only",  "What's today's date?"),
    ("Both tools", "Give me the `copyright` line for my mkdocs.yml with the current year."),
    ("No tool",    "Hi, what can you help me with?"),
    ("Docs only",  "How do I deploy my site to GitHub Pages?"),
    ("Docs only",  "How do I change the theme to readthedocs?"),
]

if __name__ == "__main__":
    agent = build_agent()
    out = ["# Agent traces\n"]
    for i, (kind, q) in enumerate(QUESTIONS, 1):
        print(f"[{i}/{len(QUESTIONS)}] {q}")
        out.append(f"## {i}. {q}\n\n*Expected: {kind}*\n")
        try:
            answer, trace = ask(agent, q, thread=f"trace-{i}")      # fresh thread per question
        except Exception as e:                                       # e.g. free-tier rate limit
            answer, trace = f"ERROR: {type(e).__name__}: {e}", []
        calls = [t for t in trace if t.startswith("TOOL CALL")]
        out.append("**Tools called:** " + (", ".join(c.split("  ", 1)[1] for c in calls) if calls else "none") + "\n")
        out.append("```text\n" + ("\n".join(trace) if trace else "(no tools called)") + "\n```\n")
        out.append("**Final answer:**\n\n" + answer + "\n")
        print("   tools:", [c.split("  ", 1)[1] for c in calls] or "none")
        time.sleep(3)                                                # stay under free-tier rate limits
    open("traces.md", "w", encoding="utf-8").write("\n".join(out))
    print("\nsaved traces.md")
