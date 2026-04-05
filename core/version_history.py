import json
import uuid
from typing import List, Dict, Any
from core.database import save_project_version, get_project_versions, get_project_version_data, delete_node, delete_edge
from core.project_manager import ProjectManager

class VersionHistory:
    """نظام التراجع وتاريخ النسخ للمشاريع (مثل Ctrl+Z)"""

    @staticmethod
    def save_version(project_id: str, description: str = "تعديل جديد") -> str:
        """يحفظ حالة المشروع الحالية بالكامل في قاعدة البيانات لاسترجاعها لاحقاً."""
        project_data = ProjectManager.load_project_data(project_id)
        if not project_data:
            return None
            
        version_id = str(uuid.uuid4())
        data_json = json.dumps(project_data) # Deep copy by serializing
        save_project_version(version_id, project_id, description, data_json)
        return version_id

    @staticmethod
    def get_versions(project_id: str) -> List[Dict[str, Any]]:
        """يجلب قائمة بكل النسخ المحفوظة للمشروع."""
        records = get_project_versions(project_id)
        return [dict(r) for r in records]

    @staticmethod
    def restore_version(project_id: str, version_id: str) -> bool:
        """يسترجع حالة للمشروع من تاريخ نسخه ويمسح الحالة الحالية للمشروع."""
        version_record = get_project_version_data(version_id)
        if not version_record:
            return False
            
        try:
            saved_data = json.loads(version_record["data_json"])
            
            # مسح العناصر الحالية للمشروع أولاً لتجنب التضارب
            current_data = ProjectManager.load_project_data(project_id)
            if current_data:
                for edge in current_data.get("edges", []):
                    delete_edge(edge["id"])
                for node in current_data.get("nodes", []):
                    delete_node(node["id"])

            # تحميل العناصر من النسخة المحفوظة وإعادة إدخالها
            ProjectManager.update_flow(project_id, saved_data.get("nodes", []), saved_data.get("edges", []))
            return True
        except Exception as e:
            print(f"Error restoring version: {e}")
            return False
