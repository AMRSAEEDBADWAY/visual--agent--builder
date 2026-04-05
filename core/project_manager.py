from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
from core.database import (
    create_project,
    get_projects_by_user,
    get_project,
    delete_project,
    save_node,
    get_nodes,
    delete_node,
    save_edge,
    get_edges,
    delete_edge
)
import uuid
import json

class Node(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    project_id: str
    name: str
    type: str  # 'agent', 'tool', 'input', 'output'
    x_position: float
    y_position: float
    data_json: str = "{}"

class Edge(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    project_id: str
    source_node_id: str
    target_node_id: str
    source_handle: str = ""
    target_handle: str = ""

class Project(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    name: str
    description: str = ""
    nodes: List[Node] = Field(default_factory=list)
    edges: List[Edge] = Field(default_factory=list)

class ProjectManager:
    """إدارة عمليات المشاريع والعناصر الداخلية لها."""

    @staticmethod
    def create_new_project(user_id: str, name: str, description: str = "") -> Project:
        project_id = str(uuid.uuid4())
        create_project(project_id, user_id, name, description)
        return Project(id=project_id, user_id=user_id, name=name, description=description)

    @staticmethod
    def list_user_projects(user_id: str) -> List[Dict[str, Any]]:
        # نرجع قائمة بدلاً من pydantic model لتسهيل العرض في Streamlit
        records = get_projects_by_user(user_id)
        return [dict(r) for r in records]

    @staticmethod
    def load_project_data(project_id: str) -> Dict[str, Any]:
        """تحميل المشروع كاملا (البيانات الأساسية + الصناديق + الروابط)"""
        p_row = get_project(project_id)
        if not p_row:
            return None
        
        nodes = [dict(n) for n in get_nodes(project_id)]
        edges = [dict(e) for e in get_edges(project_id)]
        
        return {
            "project": dict(p_row),
            "nodes": nodes,
            "edges": edges
        }

    @staticmethod
    def delete_project_data(project_id: str) -> bool:
        try:
            delete_project(project_id)
            return True
        except Exception:
            return False

    @staticmethod
    def update_flow(project_id: str, nodes: List[Dict[str, Any]], edges: List[Dict[str, Any]]):
        """تحديث الرسم البياني (Nodes & Edges) بالكامل للمشروع"""
        # في نظام أعمق، ينبغي أولًا حذف القديم ثم حفظ الجديد أو عمل Merge.
        # حالياً نحفظ أو نعدل من خلال الدالة save_node التي تعمل ON CONFLICT
        for n in nodes:
            save_node(
                node_id=n.get('id', str(uuid.uuid4())),
                project_id=project_id,
                name=n.get('name', 'Unnamed Node'),
                node_type=n.get('type', 'agent'),
                x=n.get('x_position', 0.0),
                y=n.get('y_position', 0.0),
                data_json=n.get('data_json', '{}')
            )
        
        for e in edges:
            save_edge(
                edge_id=e.get('id', str(uuid.uuid4())),
                project_id=project_id,
                source=e['source_node_id'],
                target=e['target_node_id'],
                source_handle=e.get('source_handle', ''),
                target_handle=e.get('target_handle', '')
            )

    @staticmethod
    def add_agent(project_id: str, agent_data: Dict[str, Any]) -> str:
        """يضيف Agent جديد للمشروع."""
        node_id = agent_data.get('id', str(uuid.uuid4()))
        save_node(
            node_id=node_id,
            project_id=project_id,
            name=agent_data.get('name', 'New Agent'),
            node_type='agent',
            x=agent_data.get('x_position', 0.0),
            y=agent_data.get('y_position', 0.0),
            data_json=agent_data.get('data_json', '{}')
        )
        return node_id

    @staticmethod
    def remove_agent(project_id: str, agent_id: str) -> bool:
        """يحذف Agent من المشروع."""
        try:
            delete_node(agent_id)
            return True
        except Exception:
            return False

    @staticmethod
    def add_edge(project_id: str, edge_data: Dict[str, Any]) -> str:
        """يضيف رابط جديد (Edge) للمشروع."""
        edge_id = edge_data.get('id', str(uuid.uuid4()))
        save_edge(
            edge_id=edge_id,
            project_id=project_id,
            source=edge_data['source_node_id'],
            target=edge_data['target_node_id'],
            source_handle=edge_data.get('source_handle', ''),
            target_handle=edge_data.get('target_handle', '')
        )
        return edge_id

    @staticmethod
    def remove_edge(project_id: str, edge_id: str) -> bool:
        """يحذف رابط (Edge) من المشروع."""
        try:
            delete_edge(edge_id)
            return True
        except Exception:
            return False

