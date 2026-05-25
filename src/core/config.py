from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

DATA_DIR = BASE_DIR / "data"

DOCUMENTS_DIR = DATA_DIR / "documents"

CHROMADB_DIR = DATA_DIR / "chromadb"

REGISTRY_FILE = DATA_DIR / "registry" / "indexed_files.txt"

COLLECTION_NAME = "engineering_knowledge"

EMBEDDING_MODEL = "text-embedding-3-small"

CHAT_MODEL = "gpt-4o-mini"

CHUNK_SIZE = 1500

CHUNK_OVERLAP = 200