import streamlit as st
import json
from core.project_manager import ProjectManager
from core.agent_engine import AgentEngine
from core import database as db
import uuid

# ─── الأنماط البصرية ───────────────────────────────────────────
st.markdown("""
<style>
/* بطاقة الـ Agent */
.agent-card {
    background: linear-gradient(135deg, rgba(108,92,231,0.15), rgba(108,92,231,0.05));
    border: 1px solid rgba(108,92,231,0.4);
    border-left: 4px solid #6C5CE7;
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.agent-name { font-weight: bold; font-size: 15px; }
.agent-type { font-size: 11px; color: #888; margin-top: 2px; }

/* سلك الربط (Edge) */
.wire-row {
    display: flex;
    align-items: center;
    gap: 6px;
    background: rgba(255,255,255,0.04);
    border: 1px dashed rgba(255,255,255,0.15);
    border-radius: 10px;
    padding: 8px 14px;
    margin-bottom: 8px;
    font-size: 13px;
}
.wire-dot {
    width: 10px; height: 10px;
    background: #6C5CE7;
    border-radius: 50%;
    flex-shrink: 0;
}
.wire-line {
    flex: 1;
    height: 2px;
    background: repeating-linear-gradient(90deg, #6C5CE7 0, #6C5CE7 8px, transparent 8px, transparent 14px);
}
.wire-arrow { color: #6C5CE7; font-size: 18px; }

/* زرار الحذف */
div[data-testid="stButton"] button[kind="secondary"] {
    background: rgba(255,70,70,0.1) !important;
    border: 1px solid rgba(255,70,70,0.3) !important;
    color: #ff6b6b !important;
    border-radius: 8px;
    font-size: 12px;
    padding: 2px 10px;
}
div[data-testid="stButton"] button[kind="secondary"]:hover {
    background: rgba(255,70,70,0.25) !important;
}

/* قسم العنوان */
.section-title {
    font-size: 16px;
    font-weight: bold;
    margin-bottom: 12px;
    padding-bottom: 6px;
    border-bottom: 1px solid rgba(255,255,255,0.08);
}
</style>
""", unsafe_allow_html=True)


# ─── اختيار المشروع ────────────────────────────────────────────
projects = ProjectManager.list_user_projects(st.session_state['user_id'])

with st.sidebar:
    st.markdown("### 📁 اختيار المشروع")
    if not projects:
        st.info("لا توجد مشاريع. أنشئ مشروعاً من لوحة التحكم.")
        if st.button("➕ إنشاء مشروع"):
            st.switch_page("views/1_dashboard.py")
    else:
        project_options = {p['id']: p['name'] for p in projects}
        list_ids = list(project_options.keys())
        current_p_id = st.session_state.get('current_project_id')
        try:
            default_index = list_ids.index(current_p_id) if current_p_id in list_ids else 0
        except Exception:
            default_index = 0

        selected_p_id = st.selectbox(
            "المشروع الحالي:",
            options=list_ids,
            index=default_index,
            format_func=lambda x: project_options[x],
            key="project_switcher_sidebar"
        )
        if selected_p_id != current_p_id:
            st.session_state['current_project_id'] = selected_p_id
            st.rerun()


# ─── الشاشة الرئيسية ────────────────────────────────────────────
if 'current_project_id' not in st.session_state or not st.session_state['current_project_id']:
    st.markdown("""
        <div style="text-align:center; padding:60px;">
            <div style="font-size:60px;">🛠️</div>
            <h2>محرر الشبكة</h2>
            <p style="color:#888;">اختر مشروعاً من القائمة الجانبية للبدء.</p>
        </div>
    """, unsafe_allow_html=True)
else:
    project_id = st.session_state['current_project_id']
    project_data = ProjectManager.load_project_data(project_id)

    st.markdown(f"<h2>🛠️ محرر الشبكة — {project_data['project']['name']}</h2>", unsafe_allow_html=True)
    if st.button("⬅️ عودة للوحة التحكم"):
        st.switch_page("views/1_dashboard.py")

    st.markdown("---")

    nodes = project_data.get('nodes', [])
    edges = project_data.get('edges', [])
    node_dict = {n['id']: n['name'] for n in nodes}

    # ═══════════════════════════════════════════════
    # العمود الرئيسي: Agents + Edges + تشغيل
    # ═══════════════════════════════════════════════
    col_left, col_right = st.columns([3, 2], gap="large")

    # ── العمود الأيسر: Agents ──────────────────────
    with col_left:

        # ---- قائمة الـ Agents ----
        st.markdown('<div class="section-title">🤖 الوكلاء (Agents)</div>', unsafe_allow_html=True)

        if not nodes:
            st.info("لا يوجد وكلاء بعد — أضف واحداً من الأسفل.")
        else:
            for n in nodes:
                c1, c2 = st.columns([5, 1])
                with c1:
                    st.markdown(f"""
                    <div class="agent-card">
                        <div>
                            <div class="agent-name">🤖 {n['name']}</div>
                            <div class="agent-type">النوع: {n['type']}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with c2:
                    # زرار حذف الـ Agent
                    if st.button("🗑️", key=f"del_node_{n['id']}", help="حذف هذا الوكيل", type="secondary"):
                        with db.get_db_connection() as conn:
                            conn.execute("DELETE FROM nodes WHERE id = ?", (n['id'],))
                        st.success(f"تم حذف '{n['name']}'")
                        st.rerun()

        st.markdown("---")

        # ---- إضافة Agent جديد ----
        with st.expander("➕ إضافة وكيل جديد", expanded=False):
            with st.form("add_node_form"):
                n_name = st.text_input("اسم الوكيل*", placeholder="مثال: باحث")
                n_type = st.selectbox("النوع", ["agent", "tool", "input", "output"])
                n_instr = st.text_area("التعليمات", placeholder="ماذا يفعل هذا الوكيل؟", height=80)
                if st.form_submit_button("✅ إضافة", use_container_width=True):
                    if n_name.strip():
                        data_json = json.dumps({"instructions": n_instr}, ensure_ascii=False)
                        ProjectManager.update_flow(
                            project_id,
                            [{"name": n_name, "type": n_type, "x_position": 0,
                              "y_position": 0, "data_json": data_json}],
                            []
                        )
                        st.success(f"✅ تمت إضافة '{n_name}'")
                        st.rerun()
                    else:
                        st.error("اسم الوكيل مطلوب!")

        st.markdown("<br>", unsafe_allow_html=True)

        # ---- مسارات العمل (Edges / الأسلاك) ----
        st.markdown('<div class="section-title">🔗 مسارات العمل (الأسلاك)</div>', unsafe_allow_html=True)

        if not edges:
            st.info("لا توجد روابط بعد — اربط وكيلين من الأسفل.")
        else:
            for e in edges:
                src = node_dict.get(e['source_node_id'], '؟')
                tgt = node_dict.get(e['target_node_id'], '؟')
                c1, c2 = st.columns([6, 1])
                with c1:
                    # رسم السلك بصرياً
                    st.markdown(f"""
                    <div class="wire-row">
                        <div class="wire-dot"></div>
                        <span style="font-weight:bold">{src}</span>
                        <div class="wire-line"></div>
                        <span class="wire-arrow">➤</span>
                        <span style="font-weight:bold">{tgt}</span>
                        <div class="wire-dot"></div>
                    </div>
                    """, unsafe_allow_html=True)
                with c2:
                    # زرار حذف الـ Edge
                    if st.button("✂️", key=f"del_edge_{e['id']}", help="قطع هذا الربط", type="secondary"):
                        with db.get_db_connection() as conn:
                            conn.execute("DELETE FROM edges WHERE id = ?", (e['id'],))
                        st.success("تم قطع الربط")
                        st.rerun()

        st.markdown("---")

        # ---- إضافة ربط جديد ----
        if len(nodes) >= 2:
            with st.expander("🔌 ربط وكيلين ببعض", expanded=False):
                with st.form("add_edge_form"):
                    src_id = st.selectbox("المصدر (من)", options=[n['id'] for n in nodes],
                                          format_func=lambda x: node_dict.get(x, x))
                    tgt_id = st.selectbox("الهدف (إلى)", options=[n['id'] for n in nodes],
                                          format_func=lambda x: node_dict.get(x, x))
                    if st.form_submit_button("🔌 ربط", use_container_width=True):
                        if src_id == tgt_id:
                            st.error("لا يمكن ربط الوكيل بنفسه!")
                        else:
                            # تحقق من عدم وجود الربط مسبقاً
                            already = any(
                                e['source_node_id'] == src_id and e['target_node_id'] == tgt_id
                                for e in edges
                            )
                            if already:
                                st.warning("هذا الربط موجود مسبقاً!")
                            else:
                                ProjectManager.update_flow(
                                    project_id, [],
                                    [{"source_node_id": src_id, "target_node_id": tgt_id}]
                                )
                                st.success("✅ تم الربط!")
                                st.rerun()
        else:
            st.info("تحتاج وكيلين على الأقل لعمل ربط.")

    # ── العمود الأيمن: تشغيل النظام ────────────────
    with col_right:
        st.markdown('<div class="section-title">⚡ تجربة وتشغيل</div>', unsafe_allow_html=True)

        # عرض مخطط الـ Flow الحالي نصياً
        if nodes:
            st.markdown("**مخطط الـ Flow الحالي:**")
            if edges:
                # ابني سلسلة الـ flow
                flow_lines = []
                for e in edges:
                    s = node_dict.get(e['source_node_id'], '؟')
                    t = node_dict.get(e['target_node_id'], '؟')
                    flow_lines.append(f"  {s}  ──►  {t}")
                st.code("\n".join(flow_lines), language=None)
            else:
                for n in nodes:
                    st.markdown(f"- 🤖 {n['name']} *(غير مرتبط)*")

        st.markdown("---")

        initial_input = st.text_area(
            "المدخل الأولي:",
            placeholder="مثال: ابحث عن أحدث تطورات الذكاء الاصطناعي",
            height=120
        )

        if st.button("▶️ تشغيل النظام", type="primary", use_container_width=True):
            if not initial_input.strip():
                st.error("الرجاء إدخال نص للبدء!")
            elif not nodes:
                st.error("أضف وكلاء أولاً!")
            elif not edges:
                st.warning("لا توجد روابط — هل تريد تشغيل الوكلاء بشكل منفصل؟")
            else:
                with st.spinner("🚀 جاري تشغيل الوكلاء..."):
                    try:
                        import asyncio
                        engine = AgentEngine(project_id)
                        results_data = asyncio.run(engine.run(initial_input, mode="sequential"))

                        if results_data["status"] in ("success", "partial"):
                            st.success("✅ اكتمل التشغيل!")
                            for res in results_data.get("results", []):
                                agent_name = res.get("agent_name", "مجهول")
                                output = res.get("output", "")
                                error = res.get("error", "")
                                if error:
                                    st.error(f"**{agent_name}:** ❌ {error}")
                                else:
                                    with st.expander(f"🤖 {agent_name}", expanded=True):
                                        st.write(output)
                        else:
                            st.error("❌ فشل التشغيل.")
                    except Exception as e:
                        st.error(f"❌ خطأ: {str(e)}")
