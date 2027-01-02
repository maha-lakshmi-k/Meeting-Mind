"""Supabase (PostgreSQL) if DATABASE_URL is in Streamlit secrets, else local SQLite."""
import sqlite3
from pathlib import Path

import streamlit as st

try:
    URL = st.secrets["DATABASE_URL"]
except Exception:
    URL = None

if URL:
    import psycopg2

    IntegrityError = psycopg2.IntegrityError
else:
    IntegrityError = sqlite3.IntegrityError


class _Postgres:
    """One shared connection with the same execute() style as sqlite3."""

    def __init__(self):
        self._open()

    def _open(self):
        self.conn = psycopg2.connect(URL)
        self.conn.autocommit = True

    def execute(self, sql, params=None):
        sql = sql.replace("?", "%s")
        try:
            cursor = self.conn.cursor()
            cursor.execute(sql, params)
        except (psycopg2.OperationalError, psycopg2.InterfaceError):
            self._open()  # the idle connection was dropped: reconnect once
            cursor = self.conn.cursor()
            cursor.execute(sql, params)
        return cursor

    def close(self):
        pass  # kept open for the next click

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


@st.cache_resource
def _shared():
    return _Postgres()


@st.cache_resource
def _setup(table, columns):
    """Runs once per table while the app is running."""
    columns = columns.replace("BLOB", "BYTEA").replace(
        "INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
    db = _shared()
    db.execute(f"CREATE TABLE IF NOT EXISTS {table} ({columns})")
    # Blocks access through Supabase's public API; the app's own login still works.
    db.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")


def connect(table, columns):
    """Open a connection and make sure the table exists."""
    if URL:
        _setup(table, columns)
        return _shared()
    db = sqlite3.connect(Path(__file__).parent / "users.db")
    db.execute(f"CREATE TABLE IF NOT EXISTS {table} ({columns})")
    return db