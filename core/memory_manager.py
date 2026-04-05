import uuid
from typing import List, Dict, Any
from core.database import get_db_connection

class MemoryManager:
    """إدارة ذاكرة الروبوتات الطويلة المدى داخل محادثات المشروع."""

    @staticmethod
    def add_message(project_id: str, role: str, message: str, agent_id: str = None) -> str:
        """إضافة رسالة جديدة للذاكرة (المستخدم أو الذكاء الاصطناعي)."""
        msg_id = str(uuid.uuid4())
        with get_db_connection() as conn:
            conn.execute(
                """INSERT INTO chat_history (id, project_id, role, message, agent_id)
                   VALUES (?, ?, ?, ?, ?)""",
                (msg_id, project_id, role, message, agent_id)
            )
        return msg_id

    @staticmethod
    def get_project_history(project_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """استرجاع محادثات المشروع السابقة بناءً على الترتيب الزمني."""
        with get_db_connection() as conn:
            records = conn.execute(
                """SELECT role, message, agent_id, timestamp 
                   FROM chat_history 
                   WHERE project_id = ? 
                   ORDER BY timestamp ASC 
                   LIMIT ?""",
                (project_id, limit)
            ).fetchall()
        
        # تحويل السجلات إلى قاموس Python لسهولة الاستخدام
        return [dict(record) for record in records]

    @staticmethod
    def clear_project_history(project_id: str):
        """مسح جميع محادثات المشروع."""
        with get_db_connection() as conn:
            conn.execute("DELETE FROM chat_history WHERE project_id = ?", (project_id,))

    @staticmethod
    def format_history_for_llm(project_id: str, limit: int = 20) -> str:
        """تنسيق المحادثات السابقة كرسالة نصية لربطها بسياق نموذج Gemini."""
        history = MemoryManager.get_project_history(project_id, limit)
        if not history:
            return ""
        
        formatted = "سياق المحادثة السابقة:\n"
        for msg in history:
            role_display = "المستخدم" if msg['role'] == 'user' else "المساعد"
            if msg['agent_id']:
                role_display += f" (Agent: {msg['agent_id']})"
            formatted += f"- {role_display}: {msg['message']}\n"
        
        return formatted
