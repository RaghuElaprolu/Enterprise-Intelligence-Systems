from pathlib import Path
import sqlite3
import pytest
from sap_agent.db import seed_database
from sap_agent.sql_safety import validate_readonly_sql, execute_readonly_sql

@pytest.fixture
def db(tmp_path):
    path=tmp_path/"demo.db"
    seed_database(path)
    return path

def test_select_is_allowed(db):
    valid, _ = validate_readonly_sql("SELECT NAME1 FROM KNA1", db)
    assert valid

def test_delete_is_rejected(db):
    valid, msg = validate_readonly_sql("DELETE FROM KNA1", db)
    assert not valid
    assert "Only SELECT" in msg

def test_multiple_statements_are_rejected(db):
    valid, _ = validate_readonly_sql("SELECT * FROM KNA1; DROP TABLE KNA1", db)
    assert not valid

def test_unknown_column_is_rejected(db):
    valid, msg = validate_readonly_sql("SELECT UNKNOWN_COL FROM KNA1", db)
    assert not valid
    assert "validation failed" in msg

def test_query_executes_read_only(db):
    rows=execute_readonly_sql("SELECT COUNT(*) AS N FROM KNA1", db)
    assert rows == [{"N":3}]

def test_insert_cannot_execute(db):
    with pytest.raises(ValueError):
        execute_readonly_sql("INSERT INTO KNA1 VALUES ('X','Y','Z')", db)
