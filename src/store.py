"""Local, single-user chat snapshots. No raw documents or audio."""

import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path


def database():
    path = Path(
        os.environ.get(
            "SHAFAN_CHAT_DB", Path.home() / ".shafan-chat" / "history.sqlite3"
        )
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=5)
    db.execute(
        "CREATE TABLE IF NOT EXISTS chats (id TEXT PRIMARY KEY, scope TEXT, title TEXT, body TEXT, updated INTEGER)"
    )
    return db


def save(cid, scope, turns):
    import time

    with closing(database()) as db, db:
        db.execute(
            "INSERT OR REPLACE INTO chats VALUES(?,?,?,?,?)",
            (
                cid,
                scope,
                turns[0]["question"][:48],
                json.dumps(turns, ensure_ascii=False),
                time.time_ns(),
            ),
        )


def recent(scope):
    with closing(database()) as db:
        return db.execute(
            "SELECT id,title FROM chats WHERE scope=? ORDER BY updated DESC", (scope,)
        ).fetchall()


def load(cid, scope):
    with closing(database()) as db:
        row = db.execute(
            "SELECT body FROM chats WHERE id=? AND scope=?", (cid, scope)
        ).fetchone()
        return json.loads(row[0]) if row else []


def remove(cid, scope):
    with closing(database()) as db, db:
        db.execute("DELETE FROM chats WHERE id=? AND scope=?", (cid, scope))
