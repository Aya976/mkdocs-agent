"""Bonus 2: Streamlit chat app for the MkDocs guide agent.   Run:  streamlit run app.py"""
import uuid

import streamlit as st

from agent import build_agent, ask

st.set_page_config(page_title="MkDocs Guide Agent", page_icon="📚")
st.title("📚 MkDocs Guide Agent")
st.caption("Ask about MkDocs. The agent searches the official user guide and can tell the current date.")

EXAMPLES = [
    "How do I add a page to the navigation?",
    "What's today's date?",
    "Give me the `copyright` line for my mkdocs.yml with the current year.",
    "How do I deploy my site to GitHub Pages?",
]


@st.cache_resource(show_spinner="Loading the agent and vector index...")
def get_agent():
    return build_agent()          # one agent shared by all sessions; memory is separated by thread id


def new_conversation():
    st.session_state.thread = str(uuid.uuid4())
    st.session_state.history = []


def queue(question):
    st.session_state.pending = question


if "thread" not in st.session_state:
    new_conversation()

with st.sidebar:
    st.header("Try an example")
    for q in EXAMPLES:
        st.button(q, on_click=queue, args=(q,), use_container_width=True)
    st.divider()
    st.button("🗑️ New conversation", on_click=new_conversation, use_container_width=True)

# replay the conversation so far
for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("trace"):
            with st.expander("Tools used"):
                st.code("\n".join(msg["trace"]), language="text")

prompt = st.chat_input("Ask about MkDocs...") or st.session_state.pop("pending", None)

if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                answer, trace = ask(get_agent(), prompt, thread=st.session_state.thread)
            except Exception as e:                      # e.g. missing key or free-tier rate limit
                answer, trace = f"Something went wrong: `{type(e).__name__}`: {e}", []
        st.markdown(answer)
        if trace:
            with st.expander("Tools used"):
                st.code("\n".join(trace), language="text")
    st.session_state.history.append({"role": "assistant", "content": answer, "trace": trace})
