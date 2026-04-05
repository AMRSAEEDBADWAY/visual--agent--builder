"""
📖 صفحة المساعدة — Visual Agent Builder
المطوّر: محمد
الدور: Documentation & Help Page (~120 سطر)
"""

import streamlit as st
import pandas as pd

# ===== Custom CSS للصفحة =====
st.markdown("""
<style>
    /* بطاقة الخطوات */
    .step-card {
        background: rgba(108, 92, 231, 0.08);
        border: 1px solid rgba(108, 92, 231, 0.25);
        border-radius: 14px;
        padding: 16px 20px;
        margin: 8px 0;
        transition: all 0.25s ease;
        display: flex;
        align-items: flex-start;
        gap: 14px;
        direction: rtl;
    }
    .step-card:hover {
        background: rgba(108, 92, 231, 0.15);
        border-color: rgba(108, 92, 231, 0.5);
        transform: translateX(-4px);
    }
    .step-num {
        background: linear-gradient(135deg, #6C5CE7, #a29bfe);
        color: white;
        width: 36px;
        height: 36px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 1rem;
        flex-shrink: 0;
    }
    .step-content h4 {
        color: #a29bfe;
        margin: 0 0 4px 0;
        font-size: 0.95rem;
    }
    .step-content p {
        color: #dcdde1;
        margin: 0;
        font-size: 0.88rem;
        line-height: 1.6;
    }

    /* بطاقات الصفحات */
    .page-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 16px;
        margin-bottom: 12px;
        transition: all 0.25s ease;
    }
    .page-card:hover {
        border-color: rgba(108, 92, 231, 0.4);
        background: rgba(108, 92, 231, 0.06);
        transform: translateY(-2px);
    }
    .page-card .pc-title {
        font-size: 1rem;
        font-weight: 700;
        color: #a29bfe;
        margin-bottom: 6px;
    }
    .page-card .pc-desc {
        font-size: 0.85rem;
        color: #888ea8;
        line-height: 1.5;
    }

    /* بانر العنوان */
    .help-hero {
        background: linear-gradient(135deg, rgba(108,92,231,0.2), rgba(162,155,254,0.1));
        border: 1px solid rgba(108,92,231,0.3);
        border-radius: 20px;
        padding: 32px;
        text-align: center;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
    }
    .help-hero::before {
        content: '';
        position: absolute;
        top: -40px; right: -40px;
        width: 160px; height: 160px;
        background: radial-gradient(circle, rgba(108,92,231,0.2), transparent 70%);
        border-radius: 50%;
    }
    .help-hero h1 {
        font-size: 2.2rem;
        font-weight: 900;
        background: linear-gradient(135deg, #a29bfe, #6C5CE7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
    }
    .help-hero p {
        color: #888ea8;
        font-size: 1rem;
        margin: 0;
    }

    /* نصيحة ذهبية */
    .golden-tip {
        background: linear-gradient(135deg, rgba(253,203,110,0.08), rgba(253,203,110,0.03));
        border: 1px solid rgba(253,203,110,0.25);
        border-radius: 16px;
        padding: 20px 24px;
        margin-top: 16px;
        direction: rtl;
    }
    .golden-tip h4 { color: #fdcb6e; margin: 0 0 8px 0; }
    .golden-tip p  { color: #dcdde1; font-size: 0.9rem; margin: 0; line-height: 1.7; }
</style>
""", unsafe_allow_html=True)


# ===== بانر العنوان =====
st.markdown("""
<div class="help-hero">
    <h1>📖 مركز المساعدة</h1>
    <p>كل اللي تحتاج تعرفه عن Visual Agent Builder في مكان واحد</p>
</div>
""", unsafe_allow_html=True)


# ===== قسم 1: إيه هي المنصة؟ =====
st.markdown("## 🤖 إيه هي Visual Agent Builder؟")
col_desc, col_stats = st.columns([2, 1])

with col_desc:
    st.markdown("""
    **Visual Agent Builder** هي منصة ذكاء اصطناعي بتخليك تبني **فريق كامل من الروبوتات الذكية**
    من غير ما تكتب كود!

    تخيّل إنك بتشتغل على سبورة — بترسم مربعات (كل مربع = روبوت AI) وبتربطهم بأسهم (الترتيب).
    النظام بيحوّل الرسمة دي لروبوتات حقيقية تشتغل وتتكلم مع بعض! 🎯

    **المنصة مبنية بـ:**
    - 🐍 **Python + Streamlit** — الواجهة
    - 🤖 **Google Gemini API** — الذكاء الاصطناعي
    - 🗄️ **SQLite** — قاعدة البيانات
    - 🧠 **scikit-learn** — التعلم الآلي
    """)

with col_stats:
    st.markdown("""
    <div style="background:rgba(108,92,231,0.08);border:1px solid rgba(108,92,231,0.2);
    border-radius:14px;padding:20px;text-align:center;">
        <div style="font-size:2rem;font-weight:900;color:#a29bfe;">13</div>
        <div style="color:#888ea8;font-size:0.8rem;margin-bottom:12px;">عضو في الفريق</div>
        <div style="font-size:2rem;font-weight:900;color:#a29bfe;">~27</div>
        <div style="color:#888ea8;font-size:0.8rem;margin-bottom:12px;">ملف برمجي</div>
        <div style="font-size:2rem;font-weight:900;color:#a29bfe;">7K+</div>
        <div style="color:#888ea8;font-size:0.8rem;">سطر كود</div>
    </div>
    """, unsafe_allow_html=True)

st.divider()


# ===== قسم 2: خطوات الاستخدام =====
st.markdown("## 🚀 إزاي تستخدم المنصة؟")

steps = [
    ("1", "سجّل دخول 🔒",
     "افتح المنصة وسجّل حسابك أو ادخل بحسابك القديم من صفحة تسجيل الدخول"),
    ("2", "اعمل مشروع جديد 📂",
     "من لوحة التحكم، اضغط «إنشاء مشروع جديد» وادخل اسم ووصف للمشروع"),
    ("3", "أضف Agents للرسمة 🤖",
     "في محرر الشبكة، اضغط «أضف Agent» وعيّن له اسم وتعليمات ووظيفة واضحة"),
    ("4", "اربط الـ Agents بأسهم 🔗",
     "ارسم أسهم بين الـ Agents عشان تحدد الترتيب — مين يشتغل الأول ويمرر النتيجة"),
    ("5", "شغّل الـ Flow وتفرج! ▶️",
     "اكتب رسالة وابعتها — شوف الروبوتات تشتغل مع بعض وتبني التقرير خطوة بخطوة"),
]

for num, title, desc in steps:
    st.markdown(f"""
    <div class="step-card">
        <div class="step-num">{num}</div>
        <div class="step-content">
            <h4>{title}</h4>
            <p>{desc}</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.divider()


# ===== قسم 3: شرح الصفحات =====
st.markdown("## 📑 الصفحات في المنصة")

pages_info = [
    ("📊 لوحة التحكم", "شوف كل مشاريعك، أنشئ جديد، احذف قديم، وادخل للمحرر"),
    ("⚙️ محرر الشبكة", "ارسم فريق الروبوتات بصرياً — اسحب وأفلت وشغّل من نفس المكان"),
    ("🧠 تدريب النماذج", "ارفع ملف CSV وجرّب تدريب نموذج ML بدون ما تكتب سطر كود"),
    ("🤖 عرض الروبوتات", "شوف الـ 3 Agents (مخطط + باحث + كاتب) يشتغلوا مع بعض Live"),
    ("🧪 اختبار الروبوتات", "اختبر أي Agent وشوف تقييم تلقائي لجودة إجاباته بالدرجات"),
]

page_cols = st.columns(2)
for i, (title, desc) in enumerate(pages_info):
    with page_cols[i % 2]:
        st.markdown(f"""
        <div class="page-card">
            <div class="pc-title">{title}</div>
            <div class="pc-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

st.divider()


# ===== قسم 4: FAQ =====
st.markdown("## ❓ أسئلة شائعة (FAQ)")

with st.expander("🤖 إيه هو الـ Agent؟"):
    st.markdown("""
    الـ **Agent** (الروبوت الذكي) هو برنامج بيستخدم الذكاء الاصطناعي عشان يؤدي مهمة محددة.

    **أمثلة من المنصة:**
    - 📋 **Planner Agent** — بيخطط خطوات حل أي مشكلة ويعمل قائمة استعلامات بحث
    - 🔍 **Researcher Agent** — بيبحث على Google فعلياً ويجيب معلومات حقيقية بمصادرها
    - ✍️ **Writer Agent** — بيحوّل نتائج البحث لتقرير احترافي منظّم

    كل Agent له **اسم** + **تعليمات** (instruction) بتحدد وظيفته بدقة.
    """)

with st.expander("🔗 إيه الفرق بين الـ Flow والـ Pipeline؟"):
    st.markdown("""
    - **Flow** → الرسمة البصرية في محرر الشبكة — صناديق وأسهم بتحدد مين يشتغل مع مين
    - **Pipeline** → الـ 3 Agents في صفحة Demo اللي بتشتغل تسلسلياً واحد ورا التاني

    الاتنين مبنيين على نفس الفكرة: **بيانات بتتنقل من Agent لـ Agent تلقائياً**.
    """)

with st.expander("🛠️ إزاي أضيف أداة (Tool) للـ Agent؟"):
    st.markdown("""
    في صفحة **محرر الشبكة**:
    1. اضغط على الـ Agent في الرسمة
    2. في القائمة الجانبية ابحث عن قسم **«الأدوات»**
    3. اختار من الأدوات المتاحة:

    | الأداة | الوصف |
    |--------|-------|
    | 🔍 Google Search | بحث حقيقي على الإنترنت |
    | 🧮 Calculator | عمليات حسابية دقيقة |
    | ⏰ Current Time | يجيب الوقت والتاريخ الحالي |
    | 💾 Save Artifact | يحفظ نتيجة في ملف |
    """)

with st.expander("💾 بياناتي بتتحفظ فين؟"):
    st.markdown("""
    كل بياناتك محفوظة في **قاعدة بيانات SQLite محلية** على جهازك — ما بترفعش لأي سيرفر خارجي.

    **اللي بيتحفظ:**
    - ✅ بيانات حسابك (اسم مستخدم + كلمة مرور مشفّرة بـ SHA-256)
    - ✅ مشاريعك وكل الـ Agents والأسهم
    - ✅ تاريخ محادثاتك مع الـ AI
    - ✅ نسخ احتياطية من مشاريعك (Version History)
    """)

with st.expander("🔑 إزاي أضبط الـ Gemini API Key؟"):
    st.markdown("""
    **طريقة 1 — ملف `.env`** (الأسرع):
    ```
    GEMINI_API_KEY=AIza...your_key_here
    ```

    **طريقة 2 — من داخل المنصة:**
    اتجه لصفحة الإعدادات → أدخل الـ Key → اضغط حفظ

    💡 احصل على API Key مجاناً من [Google AI Studio](https://aistudio.google.com)
    """)

with st.expander("🔄 إيه الفرق بين Sequential وParallel؟"):
    st.markdown("""
    | النوع | الوصف | امتى تستخدمه؟ |
    |-------|-------|--------------|
    | **Sequential** (تسلسلي) | الـ Agents بيشتغلوا واحد ورا التاني | لما كل Agent محتاج نتيجة اللي قبله |
    | **Parallel** (متوازي) | كلهم بيشتغلوا في نفس الوقت | لما الـ Agents مستقلين عن بعض |
    | **Loop** (تكرار) | نفس الـ Agent بيتكرر لحد ما يحقق الهدف | لمهام التحسين والمراجعة |
    """)

with st.expander("🐛 الـ Flow مش بيشتغل — إيه أعمل؟"):
    st.markdown("""
    **جرّب الخطوات دي بالترتيب:**

    1. ✅ تأكد إن الـ **API Key** صح في الإعدادات
    2. ✅ تأكد إن كل **Agent عنده تعليمات** (instruction) مش فاضية
    3. ✅ تأكد إن **الأسهم مرسومة صح** وربطت الـ Agents
    4. ✅ اعمل **Ctrl+R** لإعادة تحميل الصفحة
    5. ✅ شوف رسالة الخطأ الحمراء في أسفل الصفحة — بتتفاصيل المشكلة
    """)

with st.expander("📦 إزاي أصدّر مشروعي؟"):
    st.markdown("""
    من لوحة التحكم أو الإعدادات:

    - **📄 تصدير JSON** → ملف بيانات تقدر تشاركه أو تستعيده لاحقاً
    - **🐍 تصدير Python** → كود Python حقيقي تقدر تشغّله برّا المنصة
    - **📋 نسخ Prompt** → نسخ الـ instructions عشان تستخدمها في أي AI تاني
    """)

st.divider()


# ===== قسم 5: نصائح =====
st.markdown("## 💡 نصائح للاستخدام الأمثل")

tip1, tip2, tip3 = st.columns(3)
with tip1:
    st.warning("**🚀 ابدأ بسيط**\n\nابدأ بـ Agent واحد وشوف كيف يشتغل. بعدين أضف تاني وربطهم.")
with tip2:
    st.info("**📝 Instructions أوضح = نتائج أحسن**\n\nكلما كانت تعليمات الـ Agent أكثر تفصيلاً، كانت إجاباته أدق.")
with tip3:
    st.success("**💾 احفظ شغلك**\n\nاستخدم Version History عشان تعمل نسخة احتياطية قبل أي تغيير كبير.")

st.markdown("""
<div class="golden-tip">
    <h4>🎯 النصيحة الذهبية</h4>
    <p>
    صفحة <strong>«عرض الروبوتات»</strong> هي أحسن مكان تبدأ منه!
    شوف الـ 3 Agents — Planner + Researcher + Writer — يشتغلوا مع بعض على سؤال واحد.
    ده هيوضحلك فكرة المنصة كلها في دقيقتين 🌟
    </p>
</div>
""", unsafe_allow_html=True)

st.divider()


# ===== قسم 6: فريق التطوير =====
st.markdown("## 👥 فريق التطوير")
st.markdown("**Visual Agent Builder** — مشروع تخرج قسم الذكاء الاصطناعي | **13 مطوّر**")

team_df = pd.DataFrame({
    "الاسم":     ["👑 القائد", "💪 ادهم", "⚡ عبد الرحمن", "⚡ بافلي",
                  "⚡ ساميه", "⚡ شهد", "⚡ اهله", "🟢 زياد",
                  "🟢 رفيق", "🟢 ابانوب", "🟢 رنا", "🟢 محمد"],
    "الدور":     ["Execution Engine + ML", "Database + Auth + Memory",
                  "Flow Editor + Vision Agent", "Project Management",
                  "AI Agents Pipeline", "Tools + Evaluator",
                  "Agent Library", "Config + Export + Settings",
                  "Smart Generator + README", "Chat + API Server",
                  "Monitoring Dashboard", "Documentation + Help Page"],
    "الملفات":   ["agent_engine.py, ml_tools.py", "database.py, auth.py, memory_manager.py",
                  "flow_builder.py, 2_flow_editor.py", "project_manager.py, 1_dashboard.py",
                  "planner/researcher/writer_agent.py", "builtin_tools.py, evaluator.py",
                  "agent_library.py, agent_templates.py", "config.py, export_manager.py",
                  "0_generator.py, README.md", "4_chat.py, api_server.py",
                  "5_monitoring.py, analytics.py", "7_help.py, README_AR.md"],
})
st.dataframe(team_df, use_container_width=True, hide_index=True)

st.divider()


# ===== قسم 7: المتطلبات التقنية =====
st.markdown("## ⚙️ متطلبات التشغيل")

req_col1, req_col2 = st.columns(2)
with req_col1:
    st.markdown("""
    **📋 المتطلبات:**
    - Python 3.10+
    - اتصال بالإنترنت (Gemini API)
    - Google Gemini API Key

    **📦 المكتبات الأساسية:**
    ```
    streamlit
    google-adk
    google-generativeai
    scikit-learn
    pandas  /  plotly
    pydantic
    ```
    """)

with req_col2:
    st.markdown("""
    **🖥️ كيف تشغّل المنصة:**
    ```bash
    # 1. ثبّت المكتبات
    pip install -r requirements.txt

    # 2. شغّل
    streamlit run app.py
    ```
    **على Windows:**
    اضغط دبل كليك على `Start.bat` ✅
    """)

# ===== Footer =====
st.markdown("""
<div style="text-align:center; color:#444f6e; font-size:0.82rem; padding:24px 0 8px;">
    📖 صفحة المساعدة — تطوير: <strong style="color:#6C5CE7;">محمد</strong>
    &nbsp;|&nbsp; Visual Agent Builder © 2026
</div>
""", unsafe_allow_html=True)
