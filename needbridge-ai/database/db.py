"""SQLite: users and their private analysis history."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).with_name("needbridge.db")

def run(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.row_factory = sqlite3.Row
        return [dict(r) for r in con.execute(sql, args).fetchall()]

def init():
    run("""CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, email TEXT UNIQUE, password TEXT)""")
    run("""CREATE TABLE IF NOT EXISTS analyses(id INTEGER PRIMARY KEY, user_id INTEGER,
        text TEXT, result TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)""")

def add(uid, text, result):
    run("INSERT INTO analyses(user_id,text,result) VALUES(?,?,?)", (uid, text, json.dumps(result)))

def history(uid):
    rows = run("SELECT * FROM analyses WHERE user_id=? ORDER BY id DESC", (uid,))
    return [{**json.loads(r["result"]), "text": r["text"], "created": r["created"]} for r in rows]

def clear(uid):
    run("DELETE FROM analyses WHERE user_id=?", (uid,))
