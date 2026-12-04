import sys
from index import load_index

sys.stdout.reconfigure(encoding="utf-8")

K = 3  

QUESTIONS = [
    "How do I add a page to the navigation?",                                   
    "What's today's date?",                                                     
    "Give me the `copyright` line for my mkdocs.yml with the current year.",   
    "Hi, what can you help me with?",                                           
    "How do I deploy my site to GitHub Pages?",
    "How do I change the theme to readthedocs?",
]


def search(store, question, k=K):
    return store.similarity_search_with_score(question, k=k)   # (Document, cosine score)


if __name__ == "__main__":
    store = load_index()
    lines = [f"# Retrieval results (top {K}, cosine similarity)\n"]
    for q in QUESTIONS:
        lines.append(f"## Q: {q}\n")
        for rank, (doc, score) in enumerate(search(store, q), 1):
            lines.append(f"**{rank}. {doc.metadata['section']}**  (`{doc.metadata['source']}`, score {score:.3f})\n")
            lines.append("```text\n" + doc.page_content[:700] + ("\n..." if len(doc.page_content) > 700 else "") + "\n```\n")
    out = "\n".join(lines)
    open("retrieval_results.md", "w", encoding="utf-8").write(out)

    for q in QUESTIONS:
        print("\nQ:", q)
        for doc, score in search(store, q):
            print(f"   {score:.3f}  {doc.metadata['section']}")
    print("\nfull context saved to retrieval_results.md")
