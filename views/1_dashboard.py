import streamlit as st
from streamlit_cookies_controller import CookieController
from core.project_manager import ProjectManager
import datetime

# Custom Styles for Dashboard (Extended from Global)
st.markdown("""
<style>
    .project-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 24px;
        border-radius: 20px;
        margin-bottom: 20px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    .project-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; width: 4px; height: 100%;
        background: linear-gradient(180deg, #6C5CE7, #a29bfe);
        opacity: 0;
        transition: opacity 0.3s;
    }
    .project-card:hover {
        transform: translateY(-5px);
        background: rgba(255, 255, 255, 0.06);
        border-color: rgba(108, 92, 231, 0.3);
        box-shadow: 0 12px 24px rgba(0, 0, 0, 0.4);
    }
    .project-card:hover::before {
        opacity: 1;
    }
    .project-time {
        font-size: 11px;
        color: #888ea8;
        margin-top: 12px;
        display: flex;
        align-items: center;
        gap: 5px;
    }
</style>
""", unsafe_allow_html=True)

# Header Section
header_col1, header_col2 = st.columns([3, 1])
with header_col1:
    st.markdown("<h2>لوحة التحكم والمشاريع 🚀</h2>", unsafe_allow_html=True)
with header_col2:
    if st.button("➕ إنشاء مشروع جديد", use_container_width=True):
        st.session_state['show_new_project'] = not st.session_state.get('show_new_project', False)

# New Project form
if st.session_state.get('show_new_project', False):
    st.markdown("---")
    with st.form("new_proj_form"):
        col1, col2 = st.columns(2)
        p_name = col1.text_input("اسم المشروع", placeholder="مثال: فريق البحث الذكي")
        p_desc = col2.text_input("وصف المشروع", placeholder="وصف قصير للمشروع...")
        
        sub = st.form_submit_button("إضافة 🚀", use_container_width=True)
        if sub:
            if p_name:
                new_proj = ProjectManager.create_new_project(st.session_state['user_id'], p_name, p_desc)
                st.success("تم إنشاء المشروع بنجاح!")
                st.session_state['show_new_project'] = False
                st.rerun()
            else:
                st.error("اسم المشروع مطلوب.")
    st.markdown("---")

# List Projects
st.markdown("<br><h3>مشاريعي النشطة 🗂️</h3>", unsafe_allow_html=True)
projects = ProjectManager.list_user_projects(st.session_state['user_id'])

if not projects:
    st.info("لم تقم بإنشاء أي مشروع بعد. أضف مشروعك الأول لتبدأ!")
else:
    # Layout projects in grid
    cols = st.columns(3)
    for i, proj in enumerate(projects):
        with cols[i % 3]:
            with st.container():
                st.markdown(f"""
                <div class="project-card">
                    <h4 style="margin:0;color:#00a8ff;">{proj['name']}</h4>
                    <p style="color:#dcdde1;font-size:14px;min-height:45px;">{proj['description'] or 'لا يوجد وصف'}</p>
                    <div class="project-time">🕒 آخر تحديث: {str(proj['updated_at'])[:16]}</div>
                </div>
                """, unsafe_allow_html=True)
                
                btn_col1, btn_col2 = st.columns(2)
                with btn_col1:
                    if st.button("✏️ محرر الشبكة", key=f"edit_{proj['id']}", use_container_width=True):
                        st.session_state['current_project_id'] = proj['id']
                        st.switch_page("views/2_flow_editor.py")
                with btn_col2:
                    if st.button("🗑️ حذف", key=f"del_{proj['id']}", type="primary", use_container_width=True):
                        ProjectManager.delete_project_data(proj['id'])
                        st.rerun()
