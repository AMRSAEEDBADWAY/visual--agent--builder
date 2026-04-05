# ═══════════════════════════════════════════════════════════════
# views/0_generator.py — المولّد الذكي (Smart Generator)
# ═══════════════════════════════════════════════════════════════
# المسؤول: رفيق
# الوظيفة: المستخدم يكتب وصف → Gemini يولّد JSON → نحوّله لمشروع حقيقي!
#
# المراحل داخل الملف:
#   المرحلة 1 (Prompt Engineering): GENERATOR_PROMPT + EXAMPLES
#   المرحلة 2 (generate_project): clean_gemini_response + generate_project
#   المرحلة 3 (Streamlit UI): الواجهة الكاملة
# ═══════════════════════════════════════════════════════════════

import streamlit as st
import google.generativeai as genai
import json
import os
import uuid
from core.project_manager import ProjectManager


# ╔═══════════════════════════════════════════════════════════════╗
# ║                 المرحلة 1: Prompt Engineering                 ║
# ╚═══════════════════════════════════════════════════════════════╝

# بنجيب الـ API Key من البيئة أو من session_state
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ─── الـ Prompt القوي ─────────────────────────────────────────
# ده قلب المولّد — التعليمات اللي بنبعتها لـ Gemini
# بنحدد: الدور + الخطوات + شكل JSON + ملاحظات
GENERATOR_PROMPT = """أنت مساعد ذكي متخصص في تصميم فرق AI Agents.

المستخدم هيوصفلك المشروع اللي عاوزه، وأنت مطلوب منك:
1. تحلل الوصف وتفهم إيه الـ Agents المطلوبين.
2. تحدد تعليمات كل Agent (instruction).
3. تحدد الأدوات (tools) اللي كل Agent ممكن يستخدمها.
4. تحدد ترتيب العمل بين الـ Agents (edges) — مين بيشتغل الأول ومين بعده.

مهم جدا: رد بـ JSON فقط — بدون أي نص إضافي قبله أو بعده. بدون ```json أو أي formatting.

الـ JSON لازم يكون بالشكل ده بالظبط:
{
  "project_name": "اسم المشروع",
  "agents": [
    {
      "name": "اسم الـ Agent",
      "instruction": "تعليمات الـ Agent — إيه اللي بيعمله بالظبط",
      "tools": ["أداة_1", "أداة_2"]
    }
  ],
  "edges": [
    {"from": 0, "to": 1}
  ]
}

ملاحظات:
- الأرقام في edges بتعبّر عن ترتيب الـ agents في القايمة (0 = أول agent, 1 = تاني agent, ...).
- لو الوصف ناقص، كمّل من عندك تفاصيل منطقية.
- عدد الـ agents يكون من 2 لـ 6 حسب تعقيد المشروع.
- رد بـ JSON فقط بدون أي كلام تاني."""

# ─── أمثلة جاهزة ─────────────────────────────────────────────
# أمثلة عشان المستخدم يجرّب بسرعة من غير ما يفكّر
EXAMPLES = [
    {
        "label": "🎯 فريق تسويق رقمي",
        "desc": "عاوز فريق تسويق رقمي يعمل بحث سوق وكتابة محتوى ونشر على السوشيال ميديا"
    },
    {
        "label": "📞 فريق خدمة عملاء",
        "desc": "عاوز فريق خدمة عملاء يستقبل الشكاوى ويحللها ويرد على العملاء"
    },
    {
        "label": "📊 فريق تحليل بيانات",
        "desc": "عاوز فريق يجمع بيانات من مصادر مختلفة ويحللها ويعمل تقارير"
    },
    {
        "label": "💻 فريق تطوير برمجيات",
        "desc": "عاوز فريق يصمم ويكتب كود ويعمل اختبارات ويعمل deploy"
    },
]


# ╔═══════════════════════════════════════════════════════════════╗
# ║           المرحلة 2: generate_project() + معالجة JSON         ║
# ╚═══════════════════════════════════════════════════════════════╝

# ─── دالة تنظيف رد Gemini ────────────────────────────────────
# أحياناً Gemini بيحط ```json ... ``` حوالين الـ JSON — لازم ننضّفه
def clean_gemini_response(raw_text):
    """تنظيف رد Gemini — شيل أي formatting زيادة عشان نقدر نعمل json.loads"""
    clean = raw_text.strip()

    # لو الرد مغلّف بـ ```json ... ``` أو ``` ... ```
    if clean.startswith("```"):
        lines = clean.split("\n")
        # شيل أول سطر (```json) وآخر سطر (```)
        if len(lines) >= 3:
            clean = "\n".join(lines[1:-1])
        else:
            # لو سطر واحد بس، شيل الـ ``` من الأول والآخر
            clean = clean.strip("`").strip()

    # لو فيه نص قبل الـ { — شيله
    first_brace = clean.find("{")
    if first_brace > 0:
        clean = clean[first_brace:]

    # لو فيه نص بعد آخر } — شيله
    last_brace = clean.rfind("}")
    if last_brace >= 0 and last_brace < len(clean) - 1:
        clean = clean[:last_brace + 1]

    return clean.strip()


# ─── دالة التوليد الرئيسية ────────────────────────────────────
# ده قلب الشغل — بتاخد الوصف وترجع مشروع كامل!
def generate_project(description, user_id, api_key):
    """
    المولّد الذكي — بياخد وصف ويولّد مشروع كامل!

    المدخلات:
        description: وصف المشروع (نص عربي أو إنجليزي)
        user_id: هوية المستخدم الحالي
        api_key: مفتاح Gemini API

    المخرجات:
        dict فيه:
        - success=True + project + generated_data + agent_ids (لو نجح)
        - error + تفاصيل الخطأ (لو فشل)
    """
    try:
        # ───── الخطوة 1: إعداد Gemini بالمفتاح ─────
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.0-flash")

        # ───── الخطوة 2: بعت الوصف مع الـ Prompt لـ Gemini ─────
        full_prompt = GENERATOR_PROMPT + f"\n\nوصف المشروع: {description}"
        response = model.generate_content(full_prompt)
        raw_text = response.text

        # ───── الخطوة 3: نظّف الرد وحوّله لـ JSON ─────
        clean_text = clean_gemini_response(raw_text)

        try:
            generated = json.loads(clean_text)
        except json.JSONDecodeError:
            # لو الـ JSON مش صحيح — نرجع الخطأ مع الرد الخام
            return {"error": "json_parse", "raw": raw_text}

        # ───── الخطوة 4: تحقق إن الـ JSON فيه المفاتيح المطلوبة ─────
        if "project_name" not in generated or "agents" not in generated:
            return {"error": "missing_keys", "raw": raw_text}

        if not generated["agents"]:
            return {"error": "no_agents", "raw": raw_text}

        # ───── الخطوة 5: لو مفيش edges → اعمل ترتيب تلقائي ─────
        # ترتيب تلقائي: 0→1→2→3→...
        if "edges" not in generated or not generated["edges"]:
            generated["edges"] = [
                {"from": i, "to": i + 1}
                for i in range(len(generated["agents"]) - 1)
            ]

        # ───── الخطوة 6: اعمل المشروع بـ ProjectManager ─────
        project = ProjectManager.create_new_project(
            user_id=user_id,
            name=generated["project_name"],
            description=description
        )

        # ───── الخطوة 7: أضف الـ Agents واحفظ الـ IDs ─────
        agent_ids = []  # قايمة هنحفظ فيها ID كل agent عشان نستخدمها في الـ edges
        for i, agent in enumerate(generated["agents"]):
            # بنحضّر البيانات بالشكل اللي ProjectManager عاوزه
            agent_data = {
                "name": agent.get("name", f"Agent {i}"),
                "x_position": 150.0 + (i * 250),  # نوزّعهم أفقياً عشان شكلهم يبقى حلو في المحرر
                "y_position": 300.0,
                "data_json": json.dumps({
                    "instruction": agent.get("instruction", ""),
                    "tools": agent.get("tools", [])
                }, ensure_ascii=False)  # ensure_ascii=False عشان العربي يفضل عربي!
            }
            node_id = ProjectManager.add_agent(project.id, agent_data)
            agent_ids.append(node_id)

        # ───── الخطوة 8: أضف الـ Edges — حوّل الأرقام لـ IDs حقيقية ─────
        # Gemini بيرجع أرقام (0, 1, 2) بس الداتابيز عاوزة IDs فعلية
        for edge in generated["edges"]:
            from_idx = edge.get("from", 0)
            to_idx = edge.get("to", 0)
            # تحقق إن الأرقام في النطاق الصحيح عشان ميقعش خطأ
            if from_idx < len(agent_ids) and to_idx < len(agent_ids):
                edge_data = {
                    "source_node_id": agent_ids[from_idx],
                    "target_node_id": agent_ids[to_idx]
                }
                ProjectManager.add_edge(project.id, edge_data)

        # ───── الخطوة 9: رجّع النتيجة ─────
        return {
            "success": True,
            "project": project,
            "generated_data": generated,
            "agent_ids": agent_ids
        }

    except Exception as e:
        # أي خطأ تاني (مشكلة في الاتصال، API Key غلط، إلخ)
        return {"error": "api_error", "message": str(e)}


# ╔═══════════════════════════════════════════════════════════════╗
# ║              المرحلة 3: واجهة Streamlit (UI)                  ║
# ╚═══════════════════════════════════════════════════════════════╝

# ─── الأنماط البصرية (CSS) ────────────────────────────────────
st.markdown("""
<style>
/* ─── عنوان الصفحة ─── */
.generator-header {
    text-align: center;
    padding: 30px 0 10px 0;
}
.generator-header h1 {
    font-size: 2.5rem;
    background: linear-gradient(135deg, #6C5CE7, #a29bfe, #fd79a8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 5px;
}
.generator-header p {
    color: #888;
    font-size: 1.1rem;
}

/* ─── بطاقة Agent في النتيجة ─── */
.result-agent {
    background: linear-gradient(135deg, rgba(108,92,231,0.12), rgba(108,92,231,0.04));
    border: 1px solid rgba(108,92,231,0.3);
    border-right: 4px solid #6C5CE7;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
}
.result-agent .agent-name {
    font-weight: bold;
    font-size: 16px;
    color: #a29bfe;
    margin-bottom: 6px;
}
.result-agent .agent-instruction {
    font-size: 13px;
    color: #ccc;
    margin-bottom: 8px;
    line-height: 1.6;
}
.result-agent .agent-tools {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
}
.result-agent .tool-badge {
    background: rgba(253, 121, 168, 0.15);
    border: 1px solid rgba(253, 121, 168, 0.3);
    color: #fd79a8;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 11px;
}

/* ─── سهم التدفق بين الـ Agents ─── */
.flow-arrow {
    text-align: center;
    color: #6C5CE7;
    font-size: 24px;
    padding: 4px 0;
    opacity: 0.7;
}

/* ─── بطاقة النجاح ─── */
.success-card {
    background: linear-gradient(135deg, rgba(0,206,201,0.1), rgba(0,206,201,0.03));
    border: 1px solid rgba(0,206,201,0.3);
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    margin: 20px 0;
}
.success-card .icon { font-size: 48px; margin-bottom: 10px; }
.success-card .title { font-size: 20px; font-weight: bold; color: #00cec9; }
.success-card .subtitle { color: #888; font-size: 14px; margin-top: 6px; }

/* ─── بطاقة Edge (ترتيب العمل) ─── */
.edge-card {
    background: rgba(255,255,255,0.04);
    border: 1px dashed rgba(108,92,231,0.3);
    border-radius: 10px;
    padding: 8px 16px;
    margin-bottom: 6px;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.edge-card .edge-arrow { color: #6C5CE7; font-weight: bold; }
</style>
""", unsafe_allow_html=True)


# ─── عنوان الصفحة ─────────────────────────────────────────────
st.markdown("""
<div class="generator-header">
    <h1>&#10024; Smart Generator</h1>
    <p>اكتب وصف مشروعك وسيبني نولّدلك فريق AI كامل!</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")


# ─── إدخال مفتاح API (لو مش موجود في البيئة) ───────────────
# بنخزّن المفتاح في session_state عشان المستخدم ميكتبوش كل مرة
api_key = GEMINI_API_KEY

if not api_key:
    with st.expander("&#128273; مفتاح Gemini API", expanded=not bool(st.session_state.get("gemini_api_key"))):
        st.markdown("احصل على مفتاح مجاني من [Google AI Studio](https://aistudio.google.com/apikey)")
        stored_key = st.session_state.get("gemini_api_key", "")
        input_key = st.text_input(
            "ادخل مفتاح Gemini API:",
            value=stored_key,
            type="password",
            placeholder="AIzaSy...",
        )
        if input_key:
            st.session_state["gemini_api_key"] = input_key
            api_key = input_key

    # لو المفتاح مخزّن في session_state من قبل
    if not api_key:
        api_key = st.session_state.get("gemini_api_key", "")


# ─── الأمثلة الجاهزة ─────────────────────────────────────────
st.markdown("### اختر مثال جاهز أو اكتب وصفك:")

# عرض الأمثلة كأزرار في صفين
cols = st.columns(2)
for i, example in enumerate(EXAMPLES):
    with cols[i % 2]:
        if st.button(
            example["label"],
            key=f"example_{i}",
            use_container_width=True,
            help=example["desc"]
        ):
            # لما المستخدم يضغط على مثال → نحط الوصف في مربع الإدخال
            st.session_state["generator_input"] = example["desc"]
            st.rerun()

st.markdown("")  # مسافة

# ─── مربع الإدخال ─────────────────────────────────────────────
user_description = st.text_area(
    "وصف المشروع:",
    value=st.session_state.get("generator_input", ""),
    placeholder="مثال: عاوز فريق تسويق رقمي يعمل بحث سوق وكتابة محتوى ونشر على السوشيال ميديا",
    height=100,
    key="desc_input"
)

# ─── زرار التوليد ─────────────────────────────────────────────
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    generate_clicked = st.button(
        "&#9889; ولّد المشروع",
        type="primary",
        use_container_width=True,
        disabled=not user_description.strip()
    )

st.markdown("")  # مسافة


# ─── عملية التوليد ────────────────────────────────────────────
if generate_clicked and user_description.strip():
    # تحقق من المتطلبات
    if not api_key:
        st.error("&#128274; ادخل مفتاح Gemini API الأول!")

    elif 'user_id' not in st.session_state:
        st.error("&#128274; لازم تسجّل دخول الأول!")

    else:
        # بنعرض spinner وإحنا بنولّد
        with st.spinner("&#129302; Gemini شغّال... بيولّد الفريق..."):
            result = generate_project(
                description=user_description.strip(),
                user_id=st.session_state["user_id"],
                api_key=api_key
            )

        # ═══════════════════════════════════════════════════════
        # عرض النتيجة
        # ═══════════════════════════════════════════════════════

        if result and result.get("success"):
            # ─── حالة النجاح ✅ ─────────────────────────────
            # حفظ النتيجة في session_state عشان تفضل ظاهرة
            st.session_state["last_generated"] = result
            generated_data = result["generated_data"]

            # بطاقة النجاح
            st.markdown(f"""
            <div class="success-card">
                <div class="icon">&#127881;</div>
                <div class="title">تم توليد المشروع بنجاح!</div>
                <div class="subtitle">{generated_data['project_name']} &mdash; {len(generated_data['agents'])} وكلاء</div>
            </div>
            """, unsafe_allow_html=True)

            # عرض الـ Agents ببطاقات منسقة
            st.markdown("### &#129302; الوكلاء اللي اتولّدوا:")
            for i, agent in enumerate(generated_data["agents"]):
                # تجهيز شارات الأدوات
                tools_html = ""
                for tool in agent.get("tools", []):
                    tools_html += f'<span class="tool-badge">{tool}</span>'
                if not tools_html:
                    tools_html = '<span style="color:#666;font-size:12px;">بدون أدوات</span>'

                st.markdown(f"""
                <div class="result-agent">
                    <div class="agent-name">&#129302; {agent['name']}</div>
                    <div class="agent-instruction">{agent.get('instruction', 'بدون تعليمات')}</div>
                    <div class="agent-tools">{tools_html}</div>
                </div>
                """, unsafe_allow_html=True)

                # سهم بين الـ agents (ماعدا الأخير)
                if i < len(generated_data["agents"]) - 1:
                    st.markdown('<div class="flow-arrow">&#11015;</div>', unsafe_allow_html=True)

            # عرض ترتيب العمل (Edges)
            st.markdown("### &#128279; ترتيب العمل:")
            for edge in generated_data.get("edges", []):
                from_idx = edge.get("from", 0)
                to_idx = edge.get("to", 0)
                from_name = generated_data["agents"][from_idx]["name"] if from_idx < len(generated_data["agents"]) else "?"
                to_name = generated_data["agents"][to_idx]["name"] if to_idx < len(generated_data["agents"]) else "?"
                st.markdown(f"""
                <div class="edge-card">
                    <span>{from_name}</span>
                    <span class="edge-arrow">&rarr;</span>
                    <span>{to_name}</span>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("---")

            # زرار فتح المشروع في المحرر
            if st.button("&#128194; افتح المشروع في المحرر", type="primary", use_container_width=True):
                st.session_state["current_project_id"] = result["project"].id
                st.switch_page("views/2_flow_editor.py")

        elif result and result.get("error") == "json_parse":
            # ─── خطأ: JSON مش صحيح ─────────────────────────
            st.error("&#10060; Gemini رجّع رد مش JSON صحيح. حاول تاني!")
            with st.expander("الرد الخام من Gemini (للمراجعة)"):
                st.code(result.get("raw", ""), language="json")

        elif result and result.get("error") == "missing_keys":
            # ─── خطأ: مفاتيح ناقصة ─────────────────────────
            st.error("&#10060; الرد من Gemini ناقص بيانات (project_name أو agents). حاول تاني بوصف أوضح!")
            with st.expander("الرد الخام من Gemini (للمراجعة)"):
                st.code(result.get("raw", ""), language="json")

        elif result and result.get("error") == "no_agents":
            # ─── خطأ: مفيش وكلاء ─────────────────────────
            st.error("&#10060; Gemini مرجعش أي وكلاء! حاول تكتب وصف أوضح.")

        elif result and result.get("error") == "api_error":
            # ─── خطأ: مشكلة في API ─────────────────────────
            st.error(f"&#10060; خطأ في الاتصال بـ Gemini: {result.get('message', 'خطأ غير معروف')}")
            st.info("&#128161; تأكد إن مفتاح API صحيح ومفعّل من aistudio.google.com/apikey")

        else:
            # ─── خطأ غير متوقع ─────────────────────────────
            st.error("&#10060; حصل خطأ غير متوقع. حاول تاني!")


# ─── عرض آخر مشروع اتولّد (لو موجود ومفيش توليد جديد) ────────
elif "last_generated" in st.session_state and not generate_clicked:
    result = st.session_state["last_generated"]
    generated_data = result.get("generated_data", {})

    if generated_data:
        st.markdown(f"### &#128196; آخر مشروع اتولّد: {generated_data.get('project_name', '')}")

        for i, agent in enumerate(generated_data.get("agents", [])):
            tools_html = ""
            for tool in agent.get("tools", []):
                tools_html += f'<span class="tool-badge">{tool}</span>'
            if not tools_html:
                tools_html = '<span style="color:#666;font-size:12px;">بدون أدوات</span>'

            st.markdown(f"""
            <div class="result-agent">
                <div class="agent-name">&#129302; {agent['name']}</div>
                <div class="agent-instruction">{agent.get('instruction', '')}</div>
                <div class="agent-tools">{tools_html}</div>
            </div>
            """, unsafe_allow_html=True)

            if i < len(generated_data.get("agents", [])) - 1:
                st.markdown('<div class="flow-arrow">&#11015;</div>', unsafe_allow_html=True)

        st.markdown("---")

        if st.button("&#128194; افتح في المحرر", type="primary", use_container_width=True):
            st.session_state["current_project_id"] = result["project"].id
            st.switch_page("views/2_flow_editor.py")
