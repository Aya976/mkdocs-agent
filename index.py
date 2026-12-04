"""Embed the cleaned chunks and store them in an InMemoryVectorStore (deliverables 3 and 4)."""
import sys, time
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from cleaning import load_clean_chunks
import config


def get_embeddings():
    # Documents and queries use different task types: the model optimises each side for retrieval.
    doc = GoogleGenerativeAIEmbeddings(model=config.EMBED_MODEL, task_type="RETRIEVAL_DOCUMENT",
                                       output_dimensionality=config.EMBED_DIMS)
    query = GoogleGenerativeAIEmbeddings(model=config.EMBED_MODEL, task_type="RETRIEVAL_QUERY",
                                         output_dimensionality=config.EMBED_DIMS)
    return doc, query


class QueryEmbeddings:
    """The vector store embeds queries with this and documents with `doc`."""
    def __init__(self, doc, query): self.doc, self.query = doc, query
    def embed_documents(self, texts): return self.doc.embed_documents(texts)
    def embed_query(self, text): return self.query.embed_query(text)


def build_index(embeddings=None, batch=20):
    chunks = load_clean_chunks(config.DOCS_DIR)
    emb = embeddings or QueryEmbeddings(*get_embeddings())
    store = InMemoryVectorStore(emb)             # similarity = cosine
    for i in range(0, len(chunks), batch):       # small batches + pause: stay under free-tier rate limits
        store.add_documents(chunks[i:i + batch])
        print(f"embedded {min(i + batch, len(chunks))}/{len(chunks)}")
        time.sleep(1)
    store.dump(str(config.INDEX_PATH))           # cache vectors so we embed only once
    return store


def load_index():
    return InMemoryVectorStore.load(str(config.INDEX_PATH), QueryEmbeddings(*get_embeddings()))


if __name__ == "__main__":
    store = build_index()
    print("saved", config.INDEX_PATH, "-", len(store.store), "vectors,", config.EMBED_DIMS, "dims")
