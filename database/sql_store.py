# app/database/sql_store.py

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path
from app.config import settings
from loguru import logger


class MedicalDatabase:
    """SQLite database for task history, patient records, and analysis results."""

    def __init__(self):
        self.db_path = str(settings.DB_DIR / "medical_assistant.db")
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                task_type TEXT NOT NULL,
                file_name TEXT,
                file_type TEXT,
                user_query TEXT,
                agent_used TEXT,
                result TEXT,
                status TEXT DEFAULT 'completed',
                metadata TEXT
            );

            CREATE TABLE IF NOT EXISTS uploaded_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                filename TEXT NOT NULL,
                file_type TEXT,
                file_size INTEGER,
                file_path TEXT,
                extracted_text TEXT,
                analysis_summary TEXT,
                metadata TEXT
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                updated_at TEXT,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'pending',
                priority TEXT DEFAULT 'medium',
                agent_assigned TEXT,
                result TEXT,
                metadata TEXT
            );

            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                session_id TEXT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                metadata TEXT
            );
        """)

        conn.commit()
        conn.close()
        logger.info("Database initialized")

    def save_analysis(self, task_type: str, user_query: str,
                      agent_used: str, result: str,
                      file_name: str = None, file_type: str = None,
                      metadata: Dict = None) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO analysis_history
            (timestamp, task_type, file_name, file_type, user_query, agent_used, result, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            task_type, file_name, file_type,
            user_query, agent_used, result,
            json.dumps(metadata) if metadata else None
        ))
        conn.commit()
        analysis_id = cursor.lastrowid
        conn.close()
        return analysis_id

    def save_document(self, filename: str, file_type: str,
                      file_size: int, file_path: str,
                      extracted_text: str = None,
                      analysis_summary: str = None) -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO uploaded_documents
            (timestamp, filename, file_type, file_size, file_path, extracted_text, analysis_summary)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            filename, file_type, file_size, file_path,
            extracted_text, analysis_summary
        ))
        conn.commit()
        doc_id = cursor.lastrowid
        conn.close()
        return doc_id

    def create_task(self, title: str, description: str,
                    priority: str = "medium") -> int:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO tasks (created_at, title, description, priority)
            VALUES (?, ?, ?, ?)
        """, (datetime.now().isoformat(), title, description, priority))
        conn.commit()
        task_id = cursor.lastrowid
        conn.close()
        return task_id

    def update_task(self, task_id: int, status: str = None,
                    result: str = None, agent: str = None):
        conn = self._get_connection()
        cursor = conn.cursor()
        updates = ["updated_at = ?"]
        values = [datetime.now().isoformat()]

        if status:
            updates.append("status = ?")
            values.append(status)
        if result:
            updates.append("result = ?")
            values.append(result)
        if agent:
            updates.append("agent_assigned = ?")
            values.append(agent)

        values.append(task_id)
        cursor.execute(
            f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?", values
        )
        conn.commit()
        conn.close()

    def save_chat_message(self, session_id: str, role: str, content: str):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO chat_history (timestamp, session_id, role, content)
            VALUES (?, ?, ?, ?)
        """, (datetime.now().isoformat(), session_id, role, content))
        conn.commit()
        conn.close()

    def get_chat_history(self, session_id: str, limit: int = 50) -> List[Dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT role, content, timestamp FROM chat_history
            WHERE session_id = ? ORDER BY id DESC LIMIT ?
        """, (session_id, limit))
        rows = cursor.fetchall()
        conn.close()
        return [{"role": r[0], "content": r[1], "timestamp": r[2]}
                for r in reversed(rows)]

    def get_recent_analyses(self, limit: int = 20) -> List[Dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM analysis_history ORDER BY id DESC LIMIT ?
        """, (limit,))
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        conn.close()
        return [dict(zip(columns, row)) for row in rows]

    def get_tasks(self, status: str = None) -> List[Dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        if status:
            cursor.execute(
                "SELECT * FROM tasks WHERE status = ? ORDER BY id DESC", (status,))
        else:
            cursor.execute("SELECT * FROM tasks ORDER BY id DESC")
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        conn.close()
        return [dict(zip(columns, row)) for row in rows]


medical_db = MedicalDatabase()