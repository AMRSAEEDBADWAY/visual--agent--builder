import streamlit as st
import os
import time
from dotenv import load_dotenv
load_dotenv()  # Load .env file automatically

from core.database import init_db
from core.auth import verify_session
from streamlit_cookies_controller import CookieController

# 0. Global CSS & Theme Setup (Apply to all pages)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;700&display=swap');
    
    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Cairo', sans-serif;
        background: #0d0e15;
        color: white;
    }
    
    /* Header styling */
    h1, h2, h3, h4, .stMarkdown p {
        font-family: 'Cairo', sans-serif;
    }
    
    /* Streamlit Sidebar customization */
    [data-testid="stSidebar"] {
        background: rgba(22, 24, 36, 0.95);
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Global scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #0d0e15;
    }
    ::-webkit-scrollbar-thumb {
        background: #1e2030;
        border-radius: 10px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #6C5CE7;
    }
    
    /* Cards and Containers across pages */
    .st-emotion-cache-16idsys {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
</style>
""", unsafe_allow_html=True)


# 1. Initialize Database
try:
    init_db()
except Exception as e:
    st.error(f"Error initializing database: {e}")

# 2. Session & Cookie Management
if 'controller' not in st.session_state:
    st.session_state.controller = CookieController()

# Check for session persistence if not already logged in
if 'user_id' not in st.session_state:
    # Attempt to retrieve cookie
    session_token = st.session_state.controller.get('vab_session')
    
    # If cookie exists but session is not set, verify and set it
    if session_token:
        user = verify_session(session_token)
        if user:
            st.session_state['user_id'] = user['user_id']
            st.session_state['username'] = user['username']
            st.session_state['role'] = user['role']
            st.rerun() # Rerun to refresh navigation based on new state

# 3. Define Pages (Define all upfront to avoid Streamlit errors)
login_page    = st.Page("views/login.py",             title="تسجيل الدخول",          icon="🔒")
dashboard_page= st.Page("views/1_dashboard.py",        title="لوحة التحكم",           icon="📊", default=True)
generator_page= st.Page("views/0_generator.py",        title="المولد الذكي",           icon="✨")
editor_page   = st.Page("views/2_flow_editor.py",       title="محرر الشبكة",           icon="⚙️")
ml_training_page = st.Page("views/3_ml_training.py",   title="تدريب النماذج (ML)",    icon="🧠")
demo_page     = st.Page("pages/3_multi_agent_demo.py", title="عرض الروبوتات (Demo)",  icon="🤖")
tester_page   = st.Page("tools/agent_tester.py",        title="اختبار وتقييم الروبوتات",icon="🧪")
chat_page     = st.Page("views/4_chat.py",             title="محادثة الروبوتات",      icon="💬") # أبانوب
help_page     = st.Page("views/7_help.py",             title="مركز المساعدة",         icon="📖")  # محمد

# 4. Handle Navigation and Auth
if 'user_id' not in st.session_state:
    # If not logged in, only show the login page
    pg = st.navigation([login_page], position="hidden")
else:
    # If logged in, show the main functional pages
    pg = st.navigation({
        "المنصة":   [dashboard_page, generator_page, editor_page, ml_training_page, demo_page, tester_page, chat_page],
        "الدعم":    [help_page],
    })
    
    # Global Sidebar content for logged-in users
    with st.sidebar:
        st.markdown(f"### 👋 مرحباً، {st.session_state.get('username', 'User')}")
        st.markdown("---")
        if st.button("🚪 تسجيل الخروج", use_container_width=True):
            # Clear all session state
            for key in list(st.session_state.keys()):
                if key != 'controller':
                    del st.session_state[key]
            
            # Remove cookie
            try:
                st.session_state.controller.remove('vab_session')
            except:
                pass
            
            st.rerun()

# 5. Run the Navigation
pg.run()
