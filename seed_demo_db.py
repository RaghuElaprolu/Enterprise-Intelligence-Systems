from sap_agent.db import seed_database
from sap_agent.config import DB_PATH
DB_PATH.parent.mkdir(parents=True,exist_ok=True)
seed_database(DB_PATH)
print(f"Seeded demo database: {DB_PATH}")
