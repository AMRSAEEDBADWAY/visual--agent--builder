import json
import uuid
from typing import List, Dict, Any, Optional
from core.database import save_node, save_edge, get_nodes, get_edges


class FlowBuilder:
    """
    بيبني ويدير الـ Flow — يحوّل بيانات الرسمة لـ nodes/edges والعكس.
    بيتكامل مع قاعدة البيانات الموجودة عن طريق دوال database.py
    """

    def __init__(self, project_id: Optional[str] = None):
        # معرّف المشروع اللي الـ Flow بتاعه (اختياري لو للاختبار بس)
        self.project_id = project_id

        # قائمة الصناديق (Agents) في الذاكرة
        self.nodes: List[Dict[str, Any]] = []

        # قائمة الأسهم (Connections) في الذاكرة
        self.edges: List[Dict[str, Any]] = []

        # لو عندنا project_id، حمّل البيانات من قاعدة البيانات
        if project_id:
            self._load_from_db()

    # ──────────────────────────────────────────────
    # تحميل البيانات من قاعدة البيانات
    # ──────────────────────────────────────────────

    def _load_from_db(self):
        """بيحمّل الـ nodes والـ edges من قاعدة البيانات للذاكرة"""
        # اجيب كل الصناديق من قاعدة البيانات وحوّلهم لـ dicts
        raw_nodes = get_nodes(self.project_id)
        self.nodes = [dict(n) for n in raw_nodes]

        # اجيب كل الأسهم وحوّلهم لـ dicts
        raw_edges = get_edges(self.project_id)
        self.edges = [dict(e) for e in raw_edges]

    # ──────────────────────────────────────────────
    # إضافة ومسح الصناديق (Nodes)
    # ──────────────────────────────────────────────

    def add_node(self, name: str, node_type: str = "agent",
                 x: float = 0.0, y: float = 0.0,
                 instructions: str = "") -> Dict[str, Any]:
        """
        بيضيف صندوق (Agent) جديد — في الذاكرة وفي قاعدة البيانات
        مثال: add_node("باحث", "agent", x=100, y=150)
        """
        # عمل ID فريد للصندوق الجديد
        node_id = str(uuid.uuid4())

        # تجهيز بيانات الصندوق كـ dict
        node = {
            "id": node_id,
            "project_id": self.project_id or "",
            "name": name,
            "type": node_type,
            "x_position": x,
            "y_position": y,
            "data_json": json.dumps({"instructions": instructions}, ensure_ascii=False)
        }

        # أضفه في الذاكرة
        self.nodes.append(node)

        # أضفه في قاعدة البيانات لو عندنا project_id
        if self.project_id:
            save_node(
                node_id=node_id,
                project_id=self.project_id,
                name=name,
                node_type=node_type,
                x=x,
                y=y,
                data_json=node["data_json"]
            )

        return node

    def remove_node(self, node_id: str):
        """
        بيمسح صندوق وكل الأسهم المرتبطة بيه تلقائياً
        (مسح الـ edge معاه عشان متفضلش "معلّقة في الهوا")
        """
        # امسح الصندوق من الذاكرة
        self.nodes = [n for n in self.nodes if n["id"] != node_id]

        # امسح كل سهم جاي منه أو رايح إليه
        self.edges = [
            e for e in self.edges
            if e["source_node_id"] != node_id and e["target_node_id"] != node_id
        ]

        # ملاحظة: الـ DB بيمسحهم تلقائياً عن طريق ON DELETE CASCADE في الـ schema

    def update_node_instructions(self, node_id: str, instructions: str):
        """بيعدّل تعليمات صندوق موجود"""
        for node in self.nodes:
            if node["id"] == node_id:
                # حدّث الـ data_json بالتعليمات الجديدة
                node["data_json"] = json.dumps(
                    {"instructions": instructions}, ensure_ascii=False
                )
                # احفظ في قاعدة البيانات
                if self.project_id:
                    save_node(
                        node_id=node_id,
                        project_id=self.project_id,
                        name=node["name"],
                        node_type=node["type"],
                        x=node["x_position"],
                        y=node["y_position"],
                        data_json=node["data_json"]
                    )
                break

    # ──────────────────────────────────────────────
    # إضافة ومسح الأسهم (Edges)
    # ──────────────────────────────────────────────

    def add_edge(self, source_id: str, target_id: str) -> Dict[str, Any]:
        """
        بيرسم سهم من صندوق لصندوق تاني — بعد التحقق إنهم موجودين
        لو أي منهم مش موجود بيرمي ValueError
        """
        # نتحقق إن الصندوقين موجودين قبل الربط
        node_ids = {n["id"] for n in self.nodes}
        if source_id not in node_ids:
            raise ValueError(f"❌ الصندوق المصدر غير موجود: {source_id}")
        if target_id not in node_ids:
            raise ValueError(f"❌ الصندوق الهدف غير موجود: {target_id}")

        # لا تضيف سهم مكرر لنفس الربط
        for e in self.edges:
            if e["source_node_id"] == source_id and e["target_node_id"] == target_id:
                raise ValueError("❌ الربط موجود مسبقاً!")

        edge_id = str(uuid.uuid4())
        edge = {
            "id": edge_id,
            "project_id": self.project_id or "",
            "source_node_id": source_id,
            "target_node_id": target_id
        }

        # أضف السهم في الذاكرة
        self.edges.append(edge)

        # احفظ في قاعدة البيانات
        if self.project_id:
            save_edge(
                edge_id=edge_id,
                project_id=self.project_id,
                source=source_id,
                target=target_id
            )

        return edge

    # ──────────────────────────────────────────────
    # تحويل البيانات (للعرض البصري)
    # ──────────────────────────────────────────────

    def nodes_to_visual(self) -> List[Dict[str, Any]]:
        """
        بيحوّل بيانات الـ nodes لشكل مناسب للعرض البصري على الكانفاس
        بيرجع: [{"id": "...", "name": "باحث", "left": 100, "top": 150, ...}]
        """
        visual = []
        for n in self.nodes:
            # فكّ تشفير التعليمات من الـ JSON
            try:
                data = json.loads(n.get("data_json", "{}"))
            except Exception:
                data = {}

            visual.append({
                "id": n["id"],
                "name": n["name"],
                "type": n["type"],
                "left": n["x_position"],   # موقع الصندوق أفقياً
                "top": n["y_position"],    # موقع الصندوق رأسياً
                "instructions": data.get("instructions", "")
            })
        return visual

    def visual_to_nodes(self, canvas_data: Dict) -> List[Dict[str, Any]]:
        """
        بيحوّل بيانات الكانفاس (من streamlit_drawable_canvas) لـ nodes
        canvas_data: البيانات اللي بترجعها st_canvas
        بيرجع: [{"id": ..., "name": ..., "x": ..., "y": ...}]
        """
        result = []
        if not canvas_data or "objects" not in canvas_data:
            return result

        for obj in canvas_data["objects"]:
            # كل مستطيل على الكانفاس = صندوق (node)
            result.append({
                "id": obj.get("id", str(uuid.uuid4())),
                "name": obj.get("text", "Agent"),
                "x": obj.get("left", 0),
                "y": obj.get("top", 0),
                "width": obj.get("width", 120),
                "height": obj.get("height", 60),
            })
        return result

    # ──────────────────────────────────────────────
    # التحقق من صحة الـ Flow
    # ──────────────────────────────────────────────

    def validate_flow(self) -> Dict[str, Any]:
        """
        بيفحص إن الـ Flow سليم قبل التشغيل
        بيرجع: {"valid": True/False, "errors": [...]}
        """
        errors = []

        # لازم يكون فيه nodes أصلاً
        if not self.nodes:
            errors.append("❌ الـ Flow فارغ — أضف Agents أولاً!")

        # كل edge لازم يربط nodes موجودة (الـ DB بيتحقق بـ FK، بس نتحقق في الذاكرة كمان)
        node_ids = {n["id"] for n in self.nodes}
        for edge in self.edges:
            if edge["source_node_id"] not in node_ids:
                errors.append(f"❌ سهم بييجي من node غير موجود: {edge['source_node_id']}")
            if edge["target_node_id"] not in node_ids:
                errors.append(f"❌ سهم بيروح لـ node غير موجود: {edge['target_node_id']}")

        # تحقق إن ما فيش node بدون ربط (warning مش error)
        warnings = []
        connected_ids = set()
        for e in self.edges:
            connected_ids.add(e["source_node_id"])
            connected_ids.add(e["target_node_id"])
        for n in self.nodes:
            if n["id"] not in connected_ids and len(self.nodes) > 1:
                warnings.append(f"⚠️ الـ Agent '{n['name']}' غير مرتبط بأي سهم")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }

    # ──────────────────────────────────────────────
    # دوال مساعدة
    # ──────────────────────────────────────────────

    def get_node_by_id(self, node_id: str) -> Optional[Dict[str, Any]]:
        """بيجيب صندوق بالـ ID بتاعه"""
        return next((n for n in self.nodes if n["id"] == node_id), None)

    def get_node_instructions(self, node_id: str) -> str:
        """بيجيب تعليمات صندوق معين"""
        node = self.get_node_by_id(node_id)
        if not node:
            return ""
        try:
            data = json.loads(node.get("data_json", "{}"))
            return data.get("instructions", "")
        except Exception:
            return ""

    def summary(self) -> str:
        """ملخص سريع للـ Flow"""
        return f"Flow: {len(self.nodes)} agents - {len(self.edges)} edges"
