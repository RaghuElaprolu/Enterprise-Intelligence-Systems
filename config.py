from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "sap_demo.db"
CHROMA_PATH = Path(os.getenv("CHROMA_PATH", ROOT / ".chroma"))
TRACE_FILE = Path(os.getenv("TRACE_FILE", ROOT / "artifacts" / "traces.jsonl"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
