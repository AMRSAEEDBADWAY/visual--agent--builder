import json
import uuid
from typing import Dict, Any, List
from core.project_manager import ProjectManager

TEMPLATES = {
    "Research Team": {
        "name": "فريق بحث متكامل",
        "description": "فريق بحث يقوم بتخطيط موضوع، البحث في الإنترنت، وكتابة ملخص.",
        "nodes": [
            {"name": "المخطط (Planner)", "type": "agent", "x_position": 100, "y_position": 100, "data_json": json.dumps({"instruction": "أنت مخطط أبحاث. قم بوضع خطة من 3 نقاط.", "tools": []})},
            {"name": "الباحث (Researcher)", "type": "agent", "x_position": 400, "y_position": 100, "data_json": json.dumps({"instruction": "ابحث في الإنترنت عن المعلومات المذكورة في الخطة.", "tools": ["google_search"]})},
            {"name": "الكاتب (Writer)", "type": "agent", "x_position": 700, "y_position": 100, "data_json": json.dumps({"instruction": "قم بكتابة ملخص احترافي بناءً على نتائج البحث.", "tools": []})}
        ],
        "edges": [
            {"from_index": 0, "to_index": 1},
            {"from_index": 1, "to_index": 2}
        ]
    },
    "Business Team": {
        "name": "فريق تحليل الأعمال",
        "description": "فريق يقوم بتحليل السوق وتقديم استشارات مالية.",
        "nodes": [
            {"name": "محلل سوق (Market Analyst)", "type": "agent", "x_position": 100, "y_position": 100, "data_json": json.dumps({"instruction": "حلل السوق المستهدف.", "tools": ["google_search"]})},
            {"name": "محلل مالي (Financial Analyst)", "type": "agent", "x_position": 400, "y_position": 100, "data_json": json.dumps({"instruction": "قدم نصائح مالية مفصلة.", "tools": ["calculator"]})}
        ],
        "edges": [
            {"from_index": 0, "to_index": 1}
        ]
    }
}

class TemplateManager:
    @staticmethod
    def get_templates() -> Dict[str, Any]:
        return TEMPLATES

    @staticmethod
    def apply_template(user_id: str, template_name: str) -> str:
        """يُنشئ مشروعاً جديداً وينسخ القالب المختار إلى المشروع ويرجع معرف المشروع."""
        template = TEMPLATES.get(template_name)
        if not template:
            raise ValueError("القالب غير موجود.")

        # إنشاء المشروع
        project = ProjectManager.create_new_project(
            user_id=user_id,
            name=f"مشروع قالب {template['name']}",
            description=template['description']
        )
        project_id = project.id

        # إنشاء وحفظ الصناديق (Nodes)
        node_ids = []
        for n in template["nodes"]:
            agent_data = {
                "id": str(uuid.uuid4()),
                "name": n["name"],
                "type": n["type"],
                "x_position": n["x_position"],
                "y_position": n["y_position"],
                "data_json": n["data_json"]
            }
            node_id = ProjectManager.add_agent(project_id, agent_data)
            node_ids.append(node_id)

        # إنشاء الأسهم (Edges)
        for e in template["edges"]:
            edge_data = {
                "id": str(uuid.uuid4()),
                "source_node_id": node_ids[e["from_index"]],
                "target_node_id": node_ids[e["to_index"]],
                "source_handle": "",
                "target_handle": ""
            }
            ProjectManager.add_edge(project_id, edge_data)

        return project_id
