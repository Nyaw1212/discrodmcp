"""Local read-only index of Discord messages."""
import os
import sqlite3
from pathlib import Path

DB_PATH = Path(os.getenv("DISCORD_DB_PATH", "discord.db"))

def connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS messages (
        id TEXT PRIMARY KEY,
        guild_id TEXT NOT NULL,
        guild_name TEXT NOT NULL,
        channel_id TEXT NOT NULL,
        channel_name TEXT NOT NULL,
        author_id TEXT NOT NULL,
        author_name TEXT NOT NULL,
        created_at TEXT NOT NULL,
        edited_at TEXT,
        content TEXT NOT NULL,
        jump_url TEXT NOT NULL,
        reply_to_id TEXT,
        attachments TEXT NOT NULL DEFAULT ''
    )""")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_channel ON messages(channel_id, created_at)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_author ON messages(author_name)")
    return conn

def upsert_messages(messages):
    with connection() as conn:
        conn.executemany("""INSERT INTO messages
        (id,guild_id,guild_name,channel_id,channel_name,author_id,author_name,created_at,edited_at,content,jump_url,reply_to_id,attachments)
        VALUES (:id,:guild_id,:guild_name,:channel_id,:channel_name,:author_id,:author_name,:created_at,:edited_at,:content,:jump_url,:reply_to_id,:attachments)
        ON CONFLICT(id) DO UPDATE SET edited_at=excluded.edited_at,
        content=excluded.content,attachments=excluded.attachments""", messages)

def search(query, limit=50, guild_id=None, author=None):
    tokens = [x for x in query.strip().split() if x]
    if not tokens:
        return []
    clauses = ["(" + " OR ".join(["LOWER(content) LIKE ?" for _ in tokens]) + ")"]
    params = ["%" + t.lower() + "%" for t in tokens]
    if guild_id:
        clauses.append("guild_id = ?")
        params.append(str(guild_id))
    if author:
        clauses.append("LOWER(author_name) LIKE ?")
        params.append("%" + author.lower() + "%")
    params.append(max(1, min(int(limit), 200)))
    sql = "SELECT * FROM messages WHERE " + " AND ".join(clauses) + " ORDER BY created_at DESC LIMIT ?"
    with connection() as conn:
        return [dict(r) for r in conn.execute(sql, params)]

def channels():
    with connection() as conn:
        return [dict(r) for r in conn.execute(
            """SELECT guild_id, guild_name, channel_id, channel_name, COUNT(*) AS message_count,
            MAX(created_at) AS latest_message FROM messages
            GROUP BY guild_id, guild_name, channel_id, channel_name ORDER BY guild_name,channel_name"""
        )]

def context(message_id, before=10, after=10):
    with connection() as conn:
        origin = conn.execute("SELECT channel_id, created_at FROM messages WHERE id=?", (str(message_id),)).fetchone()
        if not origin:
            return []
        previous = list(conn.execute(
            "SELECT * FROM messages WHERE channel_id=? AND created_at<? ORDER BY created_at DESC LIMIT ?",
            (origin["channel_id"], origin["created_at"], max(0,min(before,50)))))
        subsequent = list(conn.execute(
            "SELECT * FROM messages WHERE channel_id=? AND created_at>=? ORDER BY created_at ASC LIMIT ?",
            (origin["channel_id"], origin["created_at"], max(1,min(after+1,51)))))
        return [dict(r) for r in reversed(previous)] + [dict(r) for r in subsequent]

def stats():
    with connection() as conn:
        return dict(conn.execute(
            "SELECT COUNT(*) AS message_count, COUNT(DISTINCT channel_id) AS channel_count, MAX(created_at) AS newest_message FROM messages"
        ).fetchone())
