import os
from pathlib import Path

DOCS_DIR = Path(os.getenv("MKDOCS_DOCS", "mkdocs/docs/user-guide"))
EMBED_MODEL = "gemini-embedding-001"      
EMBED_DIMS = 768                          
CHAT_MODEL = os.getenv("CHAT_MODEL", "gemini-3.5-flash-lite")   
INDEX_PATH = Path("index.json")
