"""Opt-in, persistent long-term memory for Nayan AI.

Memories are scoped to a browser-session owner ID and remain disabled until
the user explicitly enables them. SQLite is part of Python's standard library.
"""
from __future__ import annotations

import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_DB_PATH = Path(".chatbot_data") / "memories.sqlite3"
_TOKEN_RE = re.compile(r"[a-zA-Z0-9_]{2,}")


class MemoryStoreError(Exception):
    """Raised when memory data is invalid or cannot be stored."""


class MemoryStore:
    def __init__(self, db_path=None):
        configured = db_path or os.getenv("NAYAN_MEMORY_DB")
        self.db_path = Path(configured).expanduser() if configured else DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.db_path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self):
        try:
            with self._connect() as connection:
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS memory_settings (
                        owner_id TEXT PRIMARY KEY,
                        enabled INTEGER NOT NULL DEFAULT 0 CHECK (enabled IN (0, 1)),
                        updated_at TEXT NOT NULL
                    )
                """)
                connection.execute("""
                    CREATE TABLE IF NOT EXISTS memories (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        owner_id TEXT NOT NULL,
                        content TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL,
                        FOREIGN KEY(owner_id) REFERENCES memory_settings(owner_id)
                            ON DELETE CASCADE
                    )
                """)
                connection.execute(
                    "CREATE INDEX IF NOT EXISTS idx_memories_owner ON memories(owner_id, id)"
                )
        except sqlite3.Error as error:
            raise MemoryStoreError(f"Could not initialize memory storage: {error}") from error

    @staticmethod
    def _validate_owner(owner_id):
        if not isinstance(owner_id, str) or not owner_id.strip() or len(owner_id) > 200:
            raise MemoryStoreError("Invalid memory owner.")
        return owner_id

    @staticmethod
    def _validate_content(content):
        if not isinstance(content, str) or not content.strip():
            raise MemoryStoreError("Memory content cannot be empty.")
        value = content.strip()
        if len(value) > 2000:
            raise MemoryStoreError("A memory must be 2,000 characters or fewer.")
        return value

    def _ensure_settings(self, connection, owner_id):
        now = datetime.now(timezone.utc).isoformat()
        connection.execute(
            "INSERT OR IGNORE INTO memory_settings(owner_id, enabled, updated_at) VALUES (?, 0, ?)",
            (owner_id, now),
        )

    def is_enabled(self, owner_id):
        owner_id = self._validate_owner(owner_id)
        try:
            with self._connect() as connection:
                row = connection.execute(
                    "SELECT enabled FROM memory_settings WHERE owner_id = ?", (owner_id,)
                ).fetchone()
                return bool(row["enabled"]) if row else False
        except sqlite3.Error as error:
            raise MemoryStoreError(f"Could not read memory settings: {error}") from error

    def set_enabled(self, owner_id, enabled):
        owner_id = self._validate_owner(owner_id)
        if not isinstance(enabled, bool):
            raise MemoryStoreError("Memory enabled must be true or false.")
        now = datetime.now(timezone.utc).isoformat()
        try:
            with self._connect() as connection:
                connection.execute(
                    """INSERT INTO memory_settings(owner_id, enabled, updated_at)
                       VALUES (?, ?, ?)
                       ON CONFLICT(owner_id) DO UPDATE SET
                         enabled = excluded.enabled, updated_at = excluded.updated_at""",
                    (owner_id, int(enabled), now),
                )
            return enabled
        except sqlite3.Error as error:
            raise MemoryStoreError(f"Could not update memory settings: {error}") from error

    def list_memories(self, owner_id):
        owner_id = self._validate_owner(owner_id)
        try:
            with self._connect() as connection:
                rows = connection.execute(
                    """SELECT id, content, created_at, updated_at FROM memories
                       WHERE owner_id = ? ORDER BY id DESC""",
                    (owner_id,),
                ).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as error:
            raise MemoryStoreError(f"Could not list memories: {error}") from error

    def add_memory(self, owner_id, content):
        owner_id = self._validate_owner(owner_id)
        content = self._validate_content(content)
        now = datetime.now(timezone.utc).isoformat()
        try:
            with self._connect() as connection:
                self._ensure_settings(connection, owner_id)
                cursor = connection.execute(
                    "INSERT INTO memories(owner_id, content, created_at, updated_at) VALUES (?, ?, ?, ?)",
                    (owner_id, content, now, now),
                )
                return {"id": cursor.lastrowid, "content": content, "created_at": now, "updated_at": now}
        except sqlite3.Error as error:
            raise MemoryStoreError(f"Could not save memory: {error}") from error

    def update_memory(self, owner_id, memory_id, content):
        owner_id = self._validate_owner(owner_id)
        content = self._validate_content(content)
        if not isinstance(memory_id, int) or isinstance(memory_id, bool) or memory_id < 1:
            raise MemoryStoreError("Invalid memory ID.")
        now = datetime.now(timezone.utc).isoformat()
        try:
            with self._connect() as connection:
                cursor = connection.execute(
                    "UPDATE memories SET content = ?, updated_at = ? WHERE id = ? AND owner_id = ?",
                    (content, now, memory_id, owner_id),
                )
                if cursor.rowcount == 0:
                    return None
            return {"id": memory_id, "content": content, "updated_at": now}
        except sqlite3.Error as error:
            raise MemoryStoreError(f"Could not update memory: {error}") from error

    def delete_memory(self, owner_id, memory_id):
        owner_id = self._validate_owner(owner_id)
        if not isinstance(memory_id, int) or isinstance(memory_id, bool) or memory_id < 1:
            raise MemoryStoreError("Invalid memory ID.")
        try:
            with self._connect() as connection:
                cursor = connection.execute(
                    "DELETE FROM memories WHERE id = ? AND owner_id = ?",
                    (memory_id, owner_id),
                )
                return cursor.rowcount > 0
        except sqlite3.Error as error:
            raise MemoryStoreError(f"Could not delete memory: {error}") from error

    def retrieve_relevant(self, owner_id, query, limit=5):
        """Return a small relevance-ranked memory set using local token overlap."""
        owner_id = self._validate_owner(owner_id)
        if not self.is_enabled(owner_id):
            return []
        query_tokens = set(_TOKEN_RE.findall(str(query).lower()))
        if not query_tokens:
            return []
        memories = self.list_memories(owner_id)
        ranked = []
        for memory in memories:
            tokens = set(_TOKEN_RE.findall(memory["content"].lower()))
            overlap = len(query_tokens & tokens)
            if overlap:
                ranked.append((overlap, memory["id"], memory["content"]))
        ranked.sort(key=lambda item: (item[0], item[1]), reverse=True)
        return [content for _, _, content in ranked[:max(1, min(int(limit), 10))]]

    def clear_memories(self, owner_id):
        owner_id = self._validate_owner(owner_id)
        try:
            with self._connect() as connection:
                connection.execute("DELETE FROM memories WHERE owner_id = ?", (owner_id,))
        except sqlite3.Error as error:
            raise MemoryStoreError(f"Could not clear memories: {error}") from error
