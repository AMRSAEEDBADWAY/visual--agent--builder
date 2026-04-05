import sqlite3
import os
from contextlib import contextmanager

# تحديد مسار قاعدة البيانات
USER_BASE_DIR = os.path.expanduser("~")
APP_DATA_DIR = os.path.join(USER_BASE_DIR, ".visual_agent_builder")
os.makedirs(APP_DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(APP_DATA_DIR, "vab_system.db")

@contextmanager
def get_db_connection():
    """يدير الاتصال بقاعدة البيانات بشكل آمن ويغلقها تلقائياً."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    finally:
        conn.commit()
        conn.close()

def init_db():
    """إنشاء جميع الجداول الأساسية للنظام"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # 1. Users Table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            session_token TEXT,
            security_question TEXT,
            security_answer_hash TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')

        # migration: add security columns if they don't exist (for existing DBs)
        for col, definition in [
            ("security_question", "TEXT"),
            ("security_answer_hash", "TEXT"),
        ]:
            try:
                cursor.execute(f"ALTER TABLE users ADD COLUMN {col} {definition}")
            except Exception:
                pass  # العمود موجود مسبقاً

        # 2. Projects Table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        ''')

        # 3. Nodes Table (Agents / Tools)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS nodes (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            x_position REAL NOT NULL,
            y_position REAL NOT NULL,
            data_json TEXT,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        )
        ''')

        # 4. Edges Table (Connections)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS edges (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            source_node_id TEXT NOT NULL,
            target_node_id TEXT NOT NULL,
            source_handle TEXT,
            target_handle TEXT,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
            FOREIGN KEY (source_node_id) REFERENCES nodes(id) ON DELETE CASCADE,
            FOREIGN KEY (target_node_id) REFERENCES nodes(id) ON DELETE CASCADE
        )
        ''')

        # 5. Chat History Table (Memory)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            role TEXT NOT NULL, -- 'user' or 'agent' (تم حل المشكلة القديمة هنا)
            message TEXT NOT NULL,
            agent_id TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        )
        ''')

        # 6. Activity Logs (Audit)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            action TEXT NOT NULL,
            details TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # 7. Project Versions (History)
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS project_versions (
            id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL,
            description TEXT,
            data_json TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        )
        ''')
        
    print(f"DONE: Database initialized successfully: {DB_PATH}")

# ================================
# User Operations
# ================================
def create_user(user_id: str, username: str, email: str, password_hash: str,
                security_question: str = "", security_answer_hash: str = ""):
    with get_db_connection() as conn:
        conn.execute(
            """INSERT INTO users (id, username, email, password_hash, security_question, security_answer_hash)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, username, email, password_hash, security_question, security_answer_hash)
        )
        return user_id

def get_user_by_username(username: str):
    with get_db_connection() as conn:
        return conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()

def update_password(username: str, new_password_hash: str):
    with get_db_connection() as conn:
        conn.execute("UPDATE users SET password_hash = ? WHERE username = ?", (new_password_hash, username))

def update_session_token(user_id: str, token: str):
    with get_db_connection() as conn:
        conn.execute("UPDATE users SET session_token = ? WHERE id = ?", (token, user_id))

def get_user_by_session_token(token: str):
    if not token:
        return None
    with get_db_connection() as conn:
        return conn.execute("SELECT * FROM users WHERE session_token = ?", (token,)).fetchone()

def set_security_question(username: str, question: str, answer_hash: str):
    with get_db_connection() as conn:
        conn.execute(
            "UPDATE users SET security_question = ?, security_answer_hash = ? WHERE username = ?",
            (question, answer_hash, username)
        )

def get_security_question(username: str):
    """يعيد (security_question, security_answer_hash) للمستخدم أو (None, None)."""
    with get_db_connection() as conn:
        row = conn.execute(
            "SELECT security_question, security_answer_hash FROM users WHERE username = ?",
            (username,)
        ).fetchone()
    if row:
        return row["security_question"], row["security_answer_hash"]
    return None, None


# ================================
# Project Operations
# ================================
def create_project(project_id: str, user_id: str, name: str, description: str = ""):
    with get_db_connection() as conn:
        conn.execute(
            "INSERT INTO projects (id, user_id, name, description) VALUES (?, ?, ?, ?)",
            (project_id, user_id, name, description)
        )
        return project_id

def get_projects_by_user(user_id: str):
    with get_db_connection() as conn:
        return conn.execute("SELECT * FROM projects WHERE user_id = ? ORDER BY updated_at DESC", (user_id,)).fetchall()

def get_project(project_id: str):
    with get_db_connection() as conn:
        return conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()

def delete_project(project_id: str):
    with get_db_connection() as conn:
        conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))

# ================================
# Node & Edge Operations
# ================================
def save_node(node_id: str, project_id: str, name: str, node_type: str, x: float, y: float, data_json: str):
    with get_db_connection() as conn:
        conn.execute(
            """INSERT INTO nodes (id, project_id, name, type, x_position, y_position, data_json) 
               VALUES (?, ?, ?, ?, ?, ?, ?) 
               ON CONFLICT(id) DO UPDATE SET 
               name=excluded.name, type=excluded.type, x_position=excluded.x_position, 
               y_position=excluded.y_position, data_json=excluded.data_json""",
            (node_id, project_id, name, node_type, x, y, data_json)
        )

def get_nodes(project_id: str):
    with get_db_connection() as conn:
        return conn.execute("SELECT * FROM nodes WHERE project_id = ?", (project_id,)).fetchall()

def delete_node(node_id: str):
    with get_db_connection() as conn:
        conn.execute("DELETE FROM nodes WHERE id = ?", (node_id,))

def save_edge(edge_id: str, project_id: str, source: str, target: str, source_handle: str = "", target_handle: str = ""):
    with get_db_connection() as conn:
        conn.execute(
            """INSERT INTO edges (id, project_id, source_node_id, target_node_id, source_handle, target_handle) 
               VALUES (?, ?, ?, ?, ?, ?)
               ON CONFLICT(id) DO NOTHING""",
            (edge_id, project_id, source, target, source_handle, target_handle)
        )

def get_edges(project_id: str):
    with get_db_connection() as conn:
        return conn.execute("SELECT * FROM edges WHERE project_id = ?", (project_id,)).fetchall()

def delete_edge(edge_id: str):
    with get_db_connection() as conn:
        conn.execute("DELETE FROM edges WHERE id = ?", (edge_id,))

# ================================
# Chat History Operations (ابانوب)
# ================================

def save_chat_message(message_id: str, project_id: str, role: str, message: str, agent_id: str = None):
    """حفظ رسالة واحدة في سجل المحادثات."""
    with get_db_connection() as conn:
        conn.execute(
            """INSERT INTO chat_history (id, project_id, role, message, agent_id)
               VALUES (?, ?, ?, ?, ?)""",
            (message_id, project_id, role, message, agent_id)
        )

def get_chat_history(project_id: str, limit: int = 50):
    """جلب آخر رسائل المحادثة لمشروع معين (مرتبة من الأقدم للأحدث)."""
    with get_db_connection() as conn:
        return conn.execute(
            "SELECT * FROM chat_history WHERE project_id = ? ORDER BY timestamp ASC LIMIT ?",
            (project_id, limit)
        ).fetchall()

def clear_chat_history(project_id: str):
    """مسح كل رسائل المحادثة لمشروع معين."""
    with get_db_connection() as conn:
        conn.execute("DELETE FROM chat_history WHERE project_id = ?", (project_id,))

# ================================
# Version Control Operations
# ================================
def save_project_version(version_id: str, project_id: str, description: str, project_data_json: str):
    with get_db_connection() as conn:
        conn.execute(
            """INSERT INTO project_versions (id, project_id, description, data_json) 
               VALUES (?, ?, ?, ?)""",
            (version_id, project_id, description, project_data_json)
        )

def get_project_versions(project_id: str):
    with get_db_connection() as conn:
        return conn.execute("SELECT id, description, timestamp FROM project_versions WHERE project_id = ? ORDER BY timestamp DESC", (project_id,)).fetchall()

def get_project_version_data(version_id: str):
    with get_db_connection() as conn:
        return conn.execute("SELECT data_json FROM project_versions WHERE id = ?", (version_id,)).fetchone()

# تهيئة قاعدة البيانات تلقائياً عند استدعاء هذا الملف
try:
    init_db()
except Exception as e:
    print(f"Error initializing DB: {e}")

if __name__ == "__main__":
    pass
