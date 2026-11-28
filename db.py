import sqlite3
from pathlib import Path

DDL = """
CREATE TABLE IF NOT EXISTS KNA1 (
  KUNNR TEXT PRIMARY KEY, NAME1 TEXT NOT NULL, LAND1 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS VBAK (
  VBELN TEXT PRIMARY KEY, KUNNR TEXT NOT NULL, AUART TEXT NOT NULL,
  VKORG TEXT NOT NULL, ERDAT TEXT NOT NULL,
  FOREIGN KEY(KUNNR) REFERENCES KNA1(KUNNR)
);
CREATE TABLE IF NOT EXISTS VBAP (
  VBELN TEXT NOT NULL, POSNR TEXT NOT NULL, MATNR TEXT NOT NULL,
  KWMENG REAL NOT NULL, NETWR REAL NOT NULL,
  PRIMARY KEY(VBELN, POSNR), FOREIGN KEY(VBELN) REFERENCES VBAK(VBELN)
);
CREATE TABLE IF NOT EXISTS MARA (
  MATNR TEXT PRIMARY KEY, MTART TEXT NOT NULL, MATKL TEXT NOT NULL
);
"""

def seed_database(path: str | Path):
    conn = sqlite3.connect(path)
    try:
        conn.executescript(DDL)
        conn.executemany("INSERT OR REPLACE INTO KNA1 VALUES (?,?,?)", [
            ("C100", "Acme Components", "US"),
            ("C200", "Bharat Industrial", "IN"),
            ("C300", "Northwind Parts", "US")
        ])
        conn.executemany("INSERT OR REPLACE INTO MARA VALUES (?,?,?)", [
            ("M10", "FERT", "PUMP"), ("M20", "HALB", "MOTOR")
        ])
        conn.executemany("INSERT OR REPLACE INTO VBAK VALUES (?,?,?,?,?)", [
            ("SO100", "C100", "OR", "1000", "2026-01-10"),
            ("SO101", "C100", "OR", "1000", "2026-01-12"),
            ("SO102", "C200", "OR", "2000", "2026-02-02"),
            ("SO103", "C300", "OR", "1000", "2026-02-15")
        ])
        conn.executemany("INSERT OR REPLACE INTO VBAP VALUES (?,?,?,?,?)", [
            ("SO100", "000010", "M10", 2, 1200.0),
            ("SO100", "000020", "M20", 1, 300.0),
            ("SO101", "000010", "M10", 3, 1800.0),
            ("SO102", "000010", "M20", 4, 1200.0),
            ("SO103", "000010", "M10", 1, 600.0)
        ])
        conn.commit()
    finally:
        conn.close()
