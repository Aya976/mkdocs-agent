import os
from pathlib import Path

DOCS_DIR = Path(os.getenv("MKDOCS_DOCS", "mkdocs/docs/user-guide"))
EMBED_MODEL = "gemini-embedding-001"      # stable GA text embedding model
EMBED_DIMS = 768                          # Matryoshka: 768 is plenty for ~80 chunks (default is 3072)
CHAT_MODEL = os.getenv("CHAT_MODEL", "gemini-3.5-flash-lite")   # check AI Studio for the current free Flash model
INDEX_PATH = Path("index.json")
