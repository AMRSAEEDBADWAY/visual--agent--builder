# ==========================================================================
# 📁 الملف: views/4_chat.py
# 👤 المسؤول: ابانوب
# 📝 الوصف: صفحة الشات — واجهة محادثة مع فريق الروبوتات (AI Agents)
# ==========================================================================
#
# 🎯 المرحلة 1 ✅: واجهة شات أساسية + Streaming
# 🎯 المرحلة 2 ✅: ربط الشات بالمشروع + تشغيل Agents حقيقيين
# 🎯 المرحلة 3 🔄: حفظ Chat History في قاعدة البيانات
#
# ╔══════════════════════════════════════════════════════════════════╗
# ║  تشبيه المرحلة 3:                                               ║
# ║  session_state = ورقة ملاحظات (بتضيع لو قفلت المتصفح).          ║
# ║  قاعدة البيانات = ملف محفوظ على الكمبيوتر (بيفضل للأبد!).        ║
# ║                                                                  ║
# ║  يعني: دلوقتي لو قفلت المتصفح وفتحته تاني،                      ║
# ║        المحادثات القديمة هتكون موجودة! 💾                        ║
# ╚══════════════════════════════════════════════════════════════════╝
#
# ⚠️ أخطاء شائعة في المرحلة 3:
#   1. حفظ في DB بدون UUID فريد → رسائل بتتكرر أو بتتعارض
#   2. عدم تحميل الرسائل القديمة عند فتح الصفحة → المحادثات بتضيع
#   3. حفظ في DB وفي session_state في نفس الوقت بشكل غلط → تكرار
# ==========================================================================

import streamlit as st
import time
import asyncio
import uuid  # 🆕 لتوليد IDs فريدة لكل رسالة

# ─────────────────────────────────────────────────
# استيراد المكتبات
# ─────────────────────────────────────────────────
from core.project_manager import ProjectManager
from core.agent_engine import AgentEngine

# 🆕 المرحلة 3: استيراد دوال قاعدة البيانات للمحادثات
# save_chat_message — حفظ رسالة واحدة
# get_chat_history — جلب كل الرسائل القديمة
# clear_chat_history — مسح كل الرسائل
from core.database import save_chat_message, get_chat_history, clear_chat_history

# ─────────────────────────────────────────────────
# 1️⃣ إعداد الصفحة
# ─────────────────────────────────────────────────
st.title("💬 محادثة مع فريق الروبوتات")
st.caption("🤖 تحدث مع فريق الـ AI Agents الخاص بمشروعك")

# ─────────────────────────────────────────────────
# 2️⃣ اختيار المشروع (نفس المرحلة 2)
# ─────────────────────────────────────────────────
user_id = st.session_state.get("user_id", None)

if not user_id:
    st.warning("⚠️ يجب تسجيل الدخول أولاً!")
    st.stop()

projects = ProjectManager.list_user_projects(user_id)

if not projects:
    st.info("📂 لا توجد مشاريع. أنشئ مشروعاً من لوحة التحكم أولاً!")
    st.stop()

project_names = {p["name"]: p["id"] for p in projects}

with st.sidebar:
    st.markdown("### 🎯 اختر المشروع")
    selected_project_name = st.selectbox(
        "المشروع:",
        options=list(project_names.keys()),
        key="chat_project_selector"
    )
    selected_project_id = project_names[selected_project_name]
    st.caption(f"🆔 ID: `{selected_project_id[:8]}...`")

# ─────────────────────────────────────────────────
# 3️⃣ مسح الشات لما المشروع يتغير (نفس المرحلة 2)
# ─────────────────────────────────────────────────
if "current_chat_project" not in st.session_state:
    st.session_state.current_chat_project = selected_project_id

if st.session_state.current_chat_project != selected_project_id:
    st.session_state.chat_messages = []
    st.session_state.current_chat_project = selected_project_id

# ─────────────────────────────────────────────────
# 🆕 4️⃣ تحميل الرسائل القديمة من قاعدة البيانات
# ─────────────────────────────────────────────────
# 🔑 المفهوم الجديد: عند فتح الصفحة لأول مرة (أو بعد rerun)
#    بنحمّل الرسائل القديمة من قاعدة البيانات لو session_state فاضية.
#
# ليه مش بنحمّل كل مرة؟
# لأن أثناء المحادثة الحالية، session_state فيها أحدث الرسائل.
# بنحمّل من الـ DB بس لما session_state تكون فاضية
# (يعني أول مرة نفتح الصفحة أو بعد ما نغيّر المشروع).
#
# 📌 مثال: زي ما واتساب بيحمّل الرسائل القديمة من السيرفر
#          أول ما تفتح الشات، بعد كده بيشتغل من الذاكرة.

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

# لو الذاكرة فاضية — نحمّل من قاعدة البيانات
if len(st.session_state.chat_messages) == 0:
    # 🔑 get_chat_history بترجع list من sqlite3.Row objects
    # كل row فيها: id, project_id, role, message, agent_id, timestamp
    old_messages = get_chat_history(selected_project_id)
    
    for msg in old_messages:
        # بنحوّل من sqlite3.Row لـ dict عشان session_state
        # role = "user" أو "agent" في الـ DB
        # لكن st.chat_message محتاج "assistant" مش "agent"
        role = "assistant" if msg["role"] == "agent" else msg["role"]
        
        st.session_state.chat_messages.append({
            "role": role,
            "content": msg["message"]
        })

# ─────────────────────────────────────────────────
# 5️⃣ عرض الرسائل (نفس المرحلة 1)
# ─────────────────────────────────────────────────
for msg in st.session_state.chat_messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ─────────────────────────────────────────────────
# 6️⃣ استقبال رسالة جديدة + تشغيل Agents + حفظ في DB
# ─────────────────────────────────────────────────
user_input = st.chat_input("✍️ اكتب رسالتك هنا...")

if user_input:
    # ── حفظ + عرض رسالة المستخدم ──
    st.session_state.chat_messages.append({
        "role": "user",
        "content": user_input
    })
    
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # ─────────────────────────────────────────────
    # 🆕 حفظ رسالة المستخدم في قاعدة البيانات
    # ─────────────────────────────────────────────
    # 🔑 uuid.uuid4() — بيولّد ID فريد لكل رسالة
    # ليه فريد؟ عشان لو اتنين بعتوا نفس الرسالة، كل واحدة يكون لها ID مختلف.
    #
    # 📌 مثال: UUID = رقم هوية. كل شخص له رقم مختلف حتى لو نفس الاسم.
    
    save_chat_message(
        message_id=str(uuid.uuid4()),   # ID فريد للرسالة
        project_id=selected_project_id,  # أي مشروع
        role="user",                     # مين بعتها
        message=user_input               # النص
    )
    
    # ── تشغيل AgentEngine (نفس المرحلة 2) ──
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        message_placeholder.markdown("🤔 جاري التفكير...")
        
        try:
            engine = AgentEngine(project_id=selected_project_id)
            engine.load_flow_from_db()
            agents = engine.build_all_agents()
            
            if not agents:
                full_response = "⚠️ هذا المشروع لا يحتوي على أي Agents بعد. أضف روبوتات من محرر الشبكة أولاً!"
                message_placeholder.markdown(full_response)
            else:
                result = asyncio.run(engine.run_sequential(user_input))
                
                agent_response = result.get("final_output", "لم يتم الحصول على رد.")
                exec_time = result.get("execution_time", 0)
                agents_count = result.get("agents_count", 0)
                
                # ── Streaming ──
                full_response = ""
                for char in agent_response:
                    full_response += char
                    message_placeholder.markdown(full_response + "▌")
                    time.sleep(0.02)
                
                final_text = full_response + f"\n\n---\n⏱️ الوقت: {exec_time}s | 🤖 عدد الروبوتات: {agents_count}"
                message_placeholder.markdown(final_text)
                full_response = final_text
        
        except Exception as e:
            full_response = f"❌ حدث خطأ: {str(e)}"
            message_placeholder.markdown(full_response)
    
    # ── حفظ رد الروبوت في session_state ──
    st.session_state.chat_messages.append({
        "role": "assistant",
        "content": full_response
    })
    
    # ─────────────────────────────────────────────
    # 🆕 حفظ رد الروبوت في قاعدة البيانات
    # ─────────────────────────────────────────────
    # بنحفظ الرد بـ role = "agent" (مش "assistant")
    # لأن في الـ DB بنفرق بين user و agent
    # بس في Streamlit بنستخدم "assistant" للعرض
    
    save_chat_message(
        message_id=str(uuid.uuid4()),
        project_id=selected_project_id,
        role="agent",          # 🔑 في الـ DB: "agent" (مش "assistant")
        message=full_response
    )

# ─────────────────────────────────────────────────
# 7️⃣ الـ Sidebar — إعدادات الشات
# ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown("---")
    st.markdown("### ⚙️ إعدادات الشات")
    
    if st.button("🗑️ مسح المحادثة", use_container_width=True):
        # 🆕 نمسح من قاعدة البيانات + من session_state
        clear_chat_history(selected_project_id)  # مسح من الـ DB
        st.session_state.chat_messages = []       # مسح من الذاكرة
        st.rerun()
    
    msg_count = len(st.session_state.chat_messages)
    st.caption(f"📊 عدد الرسائل: {msg_count}")
    st.caption(f"📂 المشروع: {selected_project_name}")


# ==========================================================================
# 📝 ملخص المرحلة 3:
# ==========================================================================
#
# ✅ اتعلمنا:
#   1. save_chat_message — حفظ كل رسالة في الـ DB بـ UUID فريد
#   2. get_chat_history — تحميل الرسائل القديمة لما نفتح الصفحة
#   3. clear_chat_history — مسح المحادثة من الـ DB مش بس من الذاكرة
#   4. الفرق بين "agent" (في DB) و "assistant" (في Streamlit)
#   5. التحميل الذكي: من DB لما session فاضية، من session أثناء المحادثة
#
# 🔜 المرحلة 4: FastAPI server مع POST /api/chat + GET /api/projects
#
# 🧪 اختبار:
#   1. اكتب رسائل في الشات
#   2. أقفل المتصفح وافتحه تاني
#   3. شوف المحادثات القديمة بتتحمّل! 💾
# ==========================================================================
