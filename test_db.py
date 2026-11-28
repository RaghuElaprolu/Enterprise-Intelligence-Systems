import sqlite3
from sap_agent.db import seed_database

def test_seed_database_has_expected_tables(tmp_path):
    path=tmp_path/"db.sqlite"
    seed_database(path)
    conn=sqlite3.connect(path)
    try:
        names={r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert {"KNA1","VBAK","VBAP","MARA"} <= names
    finally:
        conn.close()
