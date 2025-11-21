import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Any
import json

from config import DB_PATH, DAYS_LOOKBACK


class Database:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._get_conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS designs (
                    id INTEGER PRIMARY KEY,
                    image_hash TEXT UNIQUE,
                    filepath TEXT,
                    topic TEXT,
                    tags TEXT,
                    mode_used TEXT,
                    generation_date DATETIME,
                    cost_credits INTEGER,
                    total_sales INTEGER DEFAULT 0,
                    revenue DECIMAL DEFAULT 0,
                    status TEXT DEFAULT 'pending'
                );

                CREATE TABLE IF NOT EXISTS objects (
                    id INTEGER PRIMARY KEY,
                    design_id INTEGER,
                    object_path TEXT,
                    approved BOOLEAN DEFAULT 0,
                    FOREIGN KEY(design_id) REFERENCES designs(id)
                );

                CREATE TABLE IF NOT EXISTS generation_log (
                    id INTEGER PRIMARY KEY,
                    design_id INTEGER,
                    prompt TEXT,
                    parameters TEXT,
                    timestamp DATETIME,
                    FOREIGN KEY(design_id) REFERENCES designs(id)
                );

                CREATE INDEX IF NOT EXISTS idx_designs_hash ON designs(image_hash);
                CREATE INDEX IF NOT EXISTS idx_designs_date ON designs(generation_date);
                CREATE INDEX IF NOT EXISTS idx_designs_status ON designs(status);
            """)

    def get_recent_topics(self, days: int = DAYS_LOOKBACK) -> List[str]:
        cutoff = datetime.now() - timedelta(days=days)
        with self._get_conn() as conn:
            cursor = conn.execute(
                "SELECT DISTINCT topic FROM designs WHERE generation_date > ?",
                (cutoff,)
            )
            return [row["topic"] for row in cursor.fetchall()]

    def get_recent_hashes(self, days: int = DAYS_LOOKBACK) -> List[str]:
        cutoff = datetime.now() - timedelta(days=days)
        with self._get_conn() as conn:
            cursor = conn.execute(
                "SELECT image_hash FROM designs WHERE generation_date > ? AND image_hash IS NOT NULL",
                (cutoff,)
            )
            return [row["image_hash"] for row in cursor.fetchall()]

    def hash_exists(self, image_hash: str) -> bool:
        with self._get_conn() as conn:
            cursor = conn.execute(
                "SELECT 1 FROM designs WHERE image_hash = ?",
                (image_hash,)
            )
            return cursor.fetchone() is not None

    def insert_design(
        self,
        image_hash: str,
        filepath: str,
        topic: str,
        tags: List[str],
        mode_used: str,
        cost_credits: int,
        status: str = "pending",
        separate_objects: bool = False
    ) -> int:
        with self._get_conn() as conn:
            cursor = conn.execute(
                """INSERT INTO designs
                   (image_hash, filepath, topic, tags, mode_used, generation_date, cost_credits, status, separate_objects)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (image_hash, filepath, topic, json.dumps(tags), mode_used,
                 datetime.now(), cost_credits, status, separate_objects)
            )
            return cursor.lastrowid

    def insert_object(self, design_id: int, object_path: str, approved: bool = False) -> int:
        with self._get_conn() as conn:
            cursor = conn.execute(
                "INSERT INTO objects (design_id, object_path, approved) VALUES (?, ?, ?)",
                (design_id, object_path, approved)
            )
            return cursor.lastrowid

    def insert_generation_log(
        self,
        design_id: int,
        prompt: str,
        parameters: Dict[str, Any]
    ) -> int:
        with self._get_conn() as conn:
            cursor = conn.execute(
                "INSERT INTO generation_log (design_id, prompt, parameters, timestamp) VALUES (?, ?, ?, ?)",
                (design_id, prompt, json.dumps(parameters), datetime.now())
            )
            return cursor.lastrowid

    def update_design_status(self, design_id: int, status: str) -> None:
        with self._get_conn() as conn:
            conn.execute(
                "UPDATE designs SET status = ? WHERE id = ?",
                (status, design_id)
            )

    def update_sales(self, design_id: int, total_sales: int, revenue: float) -> None:
        with self._get_conn() as conn:
            conn.execute(
                "UPDATE designs SET total_sales = ?, revenue = ? WHERE id = ?",
                (total_sales, revenue, design_id)
            )

    def get_pending_designs(self) -> List[Dict[str, Any]]:
        with self._get_conn() as conn:
            cursor = conn.execute(
                "SELECT * FROM designs WHERE status = 'pending'"
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_approved_designs(self) -> List[Dict[str, Any]]:
        with self._get_conn() as conn:
            cursor = conn.execute(
                "SELECT * FROM designs WHERE status = 'approved'"
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_design_by_id(self, design_id: int) -> Optional[Dict[str, Any]]:
        with self._get_conn() as conn:
            cursor = conn.execute(
                "SELECT * FROM designs WHERE id = ?", (design_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_daily_cost(self) -> int:
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        with self._get_conn() as conn:
            cursor = conn.execute(
                "SELECT SUM(cost_credits) FROM designs WHERE generation_date >= ?",
                (today_start,)
            )
            result = cursor.fetchone()[0]
            return result if result else 0
