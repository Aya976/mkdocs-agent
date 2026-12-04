# MkDocs Guide Agent

A LangGraph agent that answers questions about [MkDocs](https://github.com/mkdocs/mkdocs). It has two tools:

- `search_mkdocs_docs(query)`: RAG over the MkDocs user guides (`docs/user-guide/*.md`)
- `get_time(timezone)`: the current date and time

Everything uses the free Gemini API: `gemini-embedding-001` for embeddings and `gemini-3.5-flash-lite` for chat.

## Setup and run

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
export MKDOCS_DOCS="mkdocs/mkdocs-master/docs/user-guide"    # Windows PowerShell: $env:MKDOCS_DOCS="mkdocs/mkdocs-master/docs/user-guide"
export GOOGLE_API_KEY="your-ai-studio-key"                   # Windows PowerShell: $env:GOOGLE_API_KEY="..."

python index.py        # embed the chunks and save index.json (run once)
python retrieve.py     # deliverable 5 -> retrieval_results.md
python agent.py        # draws the graph (agent_graph.png) and runs a smoke test
python traces.py       # deliverable 7 -> traces.md
streamlit run app.py   # bonus 2: chat app in the browser
```

The MkDocs docs are included in this repo, so there is nothing extra to download. On Windows set `PYTHONUTF8=1`.
The chat model can be changed with the `CHAT_MODEL` environment variable.

## Files

| File | Role |
|---|---|
| `chunking.py` | loads and chunks the user guides |
| `cleaning.py` | cleans each chunk before embedding |
| `config.py` | model names, dimensions, paths |
| `index.py` | embeds chunks and builds the vector store |
| `retrieve.py` | runs sample questions against the vector store |
| `agent.py` | the LangGraph agent and its two tools |
| `traces.py` | runs sample questions through the agent |
| `app.py` | bonus: Streamlit chat app |

## 1. Chunking method

**Heading-based chunking at `##` and `###`, with a breadcrumb prefix and a size cap.**

- The docs are organised by headings, and each heading covers one topic (one config option, one deployment method), so a chunk equals a topic.
- A plain `##` split (as in the course notebook) is not enough here: `configuration.md` is 43 KB, with 9 `##` sections but 32 `###` subsections, so one `##` chunk could reach about 13 KB. That exceeds the embedding model's 2048-token input limit and is too vague to retrieve well.
- Every chunk starts with a breadcrumb such as `[Configuration > Documentation layout > nav]`, so the topic is part of the embedded text even when the body is short.
- The splitter ignores headings inside code fences (YAML `# comments`), including fences nested in blockquotes.
- Sections that are only a heading (for example a `##` immediately followed by a `###`) are skipped, since the child chunks already carry that heading in their breadcrumb.
- A 3000-character cap (about 750 tokens) splits any oversized section at blank lines outside code fences.
- Result: **80 chunks**, median about 800 characters, none above 3000.

## 2. Chunk cleaning

All rules apply to prose only. **Code fences are copied verbatim**, because the YAML and Jinja examples are what users ask about.

| Rule | Why |
|---|---|
| `[text](url)` and `[text][ref]` become `text`; `[ref]: url` lines are deleted | URLs and reference labels are noise for embeddings; the source file stays in metadata |
| HTML tags and comments are stripped, inner text kept | the theme page has a Bootstrap carousel `<div>` block with no meaning for search |
| `![alt](path)` becomes `alt` | keeps the description, drops the path |
| `> NOTE:` keeps the label, loses the `>` marker; `!!!` admonitions would become `NOTE: title` | the label signals importance |
| `---` rules and `**bold**` markers removed, whitespace normalised | formatting only |
| `README.md` (an index of links) and `cli.md` (an empty `::: mkdocs-click` directive) are dropped | no content to retrieve |

## 3. Embedding model

`gemini-embedding-001` via `langchain-google-genai`, free tier, 768 dimensions (the model supports shrinking its default 3072 dimensions; 768 is plenty for 80 chunks). Documents are embedded with task type `RETRIEVAL_DOCUMENT` and queries with `RETRIEVAL_QUERY`, so each side is optimised for retrieval.

## 4. Vector DB

LangChain `InMemoryVectorStore`, **cosine similarity**. Vectors are saved to `index.json` so embedding runs once.

## 5. Sample questions and retrieved context

Top 3 chunks per question, with cosine scores. The returned text of each chunk (first 700 characters) is in [`retrieval_results.md`](retrieval_results.md).

| Question | Top results (score) |
|---|---|
| How do I add a page to the navigation? | Writing your docs > File layout > Configure Pages and Navigation (0.727); Configuration > Documentation layout > nav (0.692); Configuration > Configuration Inheritance (0.668) |
| What's today's date? | Meta-Data (0.543); Installation > Requirements (0.542); Configuration (0.535) |
| Give me the `copyright` line for my mkdocs.yml with the current year. | Configuration > Project information > copyright (0.725); Meta-Data (0.676); Installing MkDocs (0.667) |
| Hi, what can you help me with? | Configuration (0.617); Deploying your docs (0.605); Writing your docs (0.597) |
| How do I deploy my site to GitHub Pages? | GitHub Pages > Project Pages (0.754); Organization and User Pages (0.727); GitHub Pages (0.727) |
| How do I change the theme to readthedocs? | Choosing your Theme > readthedocs (0.786); Choosing your Theme (0.773); Choosing your Theme > mkdocs (0.719) |

Docs questions retrieve the right sections (0.69 to 0.79). Questions that do not need the docs ("today's date", "hi") score lower (about 0.54 to 0.62) and return unrelated chunks, because a vector search always returns something. This is why the agent, not the retriever, decides when to search.

## 6. The agent

A ReAct-style LangGraph graph: an `agent` node (Gemini with both tools bound) loops with a `tools` node until the model answers without a tool call. An in-memory checkpointer keeps conversation state per thread. Tool errors are returned to the model instead of crashing the run.

![agent graph](agent_graph.png)

The system prompt tells the model to look up every MkDocs question (never answer from memory), to call `get_time` for anything date-related, to call both tools when a request needs both, and to answer greetings directly.

## 7. Agent traces

Full traces (tool calls, arguments, tool results, final answers) are in [`traces.md`](traces.md).

| Question | Needs | Tools the agent called |
|---|---|---|
| How do I add a page to the navigation? | docs | `search_mkdocs_docs(query='navigation')` |
| What's today's date? | time | `get_time(timezone='local')` |
| Give me the `copyright` line for my mkdocs.yml with the current year. | both | `search_mkdocs_docs(query='copyright')`, `get_time(timezone='local')` |
| Hi, what can you help me with? | none | none |
| How do I deploy my site to GitHub Pages? | docs | `search_mkdocs_docs(query='deploy github pages')` |
| How do I change the theme to readthedocs? | docs | `search_mkdocs_docs(query='readthedocs theme')` |

**Prompt iteration.** With my first system prompt, the copyright question called only `get_time` and wrote the config line without checking the docs. I rewrote the prompt to forbid answering MkDocs questions from memory and to describe the "both tools" case explicitly. After that change, the agent called both tools.

## Bonus 2: Streamlit app

```bash
streamlit run app.py
```

A chat UI around the same agent. Each conversation has its own thread id, so the agent remembers earlier turns; "New conversation" starts a fresh one. Under every answer, a "Tools used" panel shows which tools the agent called, with their arguments and results. The sidebar has the sample questions as buttons.
