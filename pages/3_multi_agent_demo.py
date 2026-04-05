"""
Multi-Agent Pipeline Demo — صفحة العرض التفاعلي
تعرض التعاون بين 3 روبوتات ذكية (Planner → Researcher → Writer) لحل المشكلات.

المسؤول: سامية
الغرض: عرض حي (Live Demo) أمام لجنة المناقشة — 3 أعمدة تتحدث لحظياً
"""

import streamlit as st
import json
import time
from datetime import datetime

# استيراد فريق الروبوتات
from agents.planner_agent import PlannerAgent
from agents.researcher_agent import ResearcherAgent
from agents.writer_agent import WriterAgent

# ════════════════════════════════════════════════════════════════
# تنسيقات الصفحة (CSS)
# ════════════════════════════════════════════════════════════════

st.markdown("""
<style>
    /* بطاقات الـ Agents */
    .agent-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 16px;
        min-height: 200px;
        transition: all 0.3s ease;
    }
    .agent-card:hover {
        border-color: rgba(108, 92, 231, 0.3);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
    }
    
    /* شريط التقدم */
    .pipeline-progress {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 16px 0;
        margin-bottom: 20px;
    }
    .pipeline-step {
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 8px 16px;
        border-radius: 20px;
        font-size: 14px;
        font-weight: 600;
    }
    .step-waiting { background: rgba(255,255,255,0.05); color: #888; }
    .step-active { background: rgba(108,92,231,0.2); color: #a29bfe; border: 1px solid rgba(108,92,231,0.4); animation: pulse 1.5s infinite; }
    .step-done { background: rgba(0,200,83,0.15); color: #00c853; }
    .step-error { background: rgba(255,82,82,0.15); color: #ff5252; }
    .step-arrow { color: #555; font-size: 18px; }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.6; }
    }
    
    /* كروت الإحصائيات */
    .stat-card {
        background: linear-gradient(135deg, rgba(108,92,231,0.1), rgba(162,155,254,0.05));
        border: 1px solid rgba(108,92,231,0.2);
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }
    .stat-value {
        font-size: 28px;
        font-weight: 700;
        color: #a29bfe;
    }
    .stat-label {
        font-size: 12px;
        color: #888ea8;
        margin-top: 4px;
    }
    
    /* عنوان الصفحة */
    .demo-title {
        text-align: center;
        padding: 10px 0 20px;
    }
    .demo-title h2 {
        color: #fff;
        margin-bottom: 4px;
    }
    .demo-title p {
        color: #888ea8;
        font-size: 15px;
    }
    
    /* خلفية التقرير النهائي */
    .report-container {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(108, 92, 231, 0.15);
        border-radius: 16px;
        padding: 24px;
        margin-top: 16px;
    }
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# العنوان الرئيسي
# ════════════════════════════════════════════════════════════════

st.markdown("""
<div class="demo-title">
    <h2>🤖 Multi-Agent Pipeline Demo</h2>
    <p>عرض تفاعلي للتعاون بين 3 روبوتات ذكية: المخطط ← الباحث ← الكاتب</p>
</div>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# إدخال المستخدم
# ════════════════════════════════════════════════════════════════

with st.container():
    col_input, col_btn = st.columns([4, 1])
    
    with col_input:
        topic = st.text_input(
            "📝 أدخل موضوع البحث:",
            value="الذكاء الاصطناعي في الطب",
            placeholder="مثال: تأثير التكنولوجيا على التعليم...",
            label_visibility="visible"
        )
    
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)
        run_button = st.button("🚀 بدء خط الإنتاج", use_container_width=True, type="primary")


# ════════════════════════════════════════════════════════════════
# عرض أمثلة سريعة
# ════════════════════════════════════════════════════════════════

if not run_button:
    st.markdown("---")
    st.markdown("##### 💡 أمثلة سريعة — اضغط لتجربتها:")
    
    examples_col1, examples_col2, examples_col3, examples_col4 = st.columns(4)
    
    with examples_col1:
        if st.button("🏥 AI في الطب", use_container_width=True, key="ex1"):
            st.session_state["demo_topic"] = "الذكاء الاصطناعي في الطب"
            st.rerun()
    with examples_col2:
        if st.button("📚 مستقبل التعليم", use_container_width=True, key="ex2"):
            st.session_state["demo_topic"] = "مستقبل التعليم الرقمي"
            st.rerun()
    with examples_col3:
        if st.button("🌍 تغير المناخ", use_container_width=True, key="ex3"):
            st.session_state["demo_topic"] = "تأثير تغير المناخ على الأمن الغذائي"
            st.rerun()
    with examples_col4:
        if st.button("💼 ريادة الأعمال", use_container_width=True, key="ex4"):
            st.session_state["demo_topic"] = "ريادة الأعمال التقنية في العالم العربي"
            st.rerun()
    
    # عرض شرح الـ Pipeline
    st.markdown("---")
    st.markdown("### 🔄 كيف يعمل خط الإنتاج (Pipeline)?")
    
    info_col1, info_col2, info_col3 = st.columns(3)
    
    with info_col1:
        st.markdown("""
        <div class="agent-card">
            <h4>🧠 1. المخطط (Planner)</h4>
            <p style="color:#b0b5c1; font-size:14px;">
            يأخد الموضوع ويحلله ← يضع خطة بحث منظمة من 3-5 
            استعلامات بحث محددة مع شرح الهدف من كل واحد.
            </p>
            <p style="color:#6C5CE7; font-size:12px;">📤 المخرج: خطة بحث JSON</p>
        </div>
        """, unsafe_allow_html=True)
    
    with info_col2:
        st.markdown("""
        <div class="agent-card">
            <h4>🔍 2. الباحث (Researcher)</h4>
            <p style="color:#b0b5c1; font-size:14px;">
            يقرأ خطة المخطط ← يبحث فعلياً في Google عن كل 
            استعلام ← يجمع النتائج وينظمها بالمصادر.
            </p>
            <p style="color:#00b894; font-size:12px;">📤 المخرج: نتائج بحث منظمة</p>
        </div>
        """, unsafe_allow_html=True)
    
    with info_col3:
        st.markdown("""
        <div class="agent-card">
            <h4>✍️ 3. الكاتب (Writer)</h4>
            <p style="color:#b0b5c1; font-size:14px;">
            يستقبل نتائج البحث ← يحولها لتقرير احترافي 
            بتنسيق Markdown بعناوين وفقرات وخاتمة ومصادر.
            </p>
            <p style="color:#fdcb6e; font-size:12px;">📤 المخرج: تقرير Markdown</p>
        </div>
        """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════
# تشغيل الـ Pipeline
# ════════════════════════════════════════════════════════════════

if run_button and topic.strip():
    
    # ─── شريط التقدم ───
    progress_placeholder = st.empty()
    
    def update_progress(step: int, error: bool = False):
        """تحديث شريط التقدم البصري."""
        steps_data = [
            ("🧠 المخطط", "planner"),
            ("🔍 الباحث", "researcher"),
            ("✍️ الكاتب", "writer"),
        ]
        html_parts = []
        for i, (label, key) in enumerate(steps_data):
            if error and i == step:
                css_class = "step-error"
            elif i < step:
                css_class = "step-done"
            elif i == step:
                css_class = "step-active"
            else:
                css_class = "step-waiting"
            
            html_parts.append(f'<span class="pipeline-step {css_class}">{label}</span>')
            if i < len(steps_data) - 1:
                arrow_color = "#00c853" if i < step else "#555"
                html_parts.append(f'<span class="step-arrow" style="color:{arrow_color};">→</span>')
        
        progress_placeholder.markdown(
            f'<div class="pipeline-progress">{"".join(html_parts)}</div>',
            unsafe_allow_html=True
        )
    
    # ─── 3 أعمدة رئيسية ───
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 🧠 المخطط (Planner)")
        planner_status = st.empty()
        planner_output = st.empty()
        planner_time = st.empty()
    
    with col2:
        st.markdown("#### 🔍 الباحث (Researcher)")
        researcher_status = st.empty()
        researcher_output = st.empty()
        researcher_time = st.empty()
    
    with col3:
        st.markdown("#### ✍️ الكاتب (Writer)")
        writer_status = st.empty()
        writer_output = st.empty()
        writer_time = st.empty()

    # متغيرات التتبع
    total_start = time.time()
    pipeline_results = {}
    has_error = False

    # ═══════════════ الخطوة 1: المخطط ═══════════════
    update_progress(0)
    planner_status.info("⏳ جاري التخطيط...")
    researcher_status.markdown("_⏸ في انتظار الخطة..._")
    writer_status.markdown("_⏸ في انتظار البحث..._")
    
    step1_start = time.time()
    try:
        planner = PlannerAgent()
        plan_result = planner.plan(topic)
        step1_time = round(time.time() - step1_start, 2)
        
        # عرض النتيجة
        planner_status.success(f"✅ تم التخطيط بنجاح!")
        planner_time.caption(f"⏱ {step1_time} ثانية")
        
        # عرض الخطة
        queries = plan_result.get("queries", [])
        plan_display = f"**ملخص:** {plan_result.get('summary', 'لا يوجد')}\n\n"
        plan_display += f"**عدد الاستعلامات:** {len(queries)}\n\n"
        for i, q in enumerate(queries, 1):
            if isinstance(q, dict):
                plan_display += f"**{i}.** {q.get('query', '')}\n"
                plan_display += f"   - الهدف: {q.get('goal', '')}\n"
                plan_display += f"   - الأولوية: {q.get('priority', '')}\n\n"
            else:
                plan_display += f"**{i}.** {q}\n\n"
        
        planner_output.markdown(plan_display)
        pipeline_results["plan"] = plan_result
        
    except Exception as e:
        step1_time = round(time.time() - step1_start, 2)
        planner_status.error(f"❌ خطأ: {str(e)[:100]}")
        planner_time.caption(f"⏱ {step1_time} ثانية")
        has_error = True
        update_progress(0, error=True)
        plan_result = PlannerAgent._generate_fallback_plan(topic)
        pipeline_results["plan"] = plan_result
        planner_output.warning("تم استخدام خطة بديلة.")

    # ═══════════════ الخطوة 2: الباحث ═══════════════
    if not has_error:
        update_progress(1)
    researcher_status.info("⏳ جاري البحث...")
    
    step2_start = time.time()
    try:
        researcher = ResearcherAgent()
        research_result = researcher.research(plan_result)
        step2_time = round(time.time() - step2_start, 2)
        
        researcher_status.success("✅ تم البحث بنجاح!")
        researcher_time.caption(f"⏱ {step2_time} ثانية")
        
        # عرض النتائج
        results = research_result.get("results", [])
        research_display = f"**ملخص البحث:** {research_result.get('summary', 'لا يوجد')[:200]}\n\n"
        research_display += f"**عدد النتائج:** {len(results)} | **الجودة:** {research_result.get('research_quality', 'غير محدد')}\n\n"
        
        for i, r in enumerate(results, 1):
            if isinstance(r, dict):
                research_display += f"**نتيجة #{i}:** {r.get('query', '')}\n"
                findings = r.get('findings', '')[:200]
                research_display += f"> {findings}{'...' if len(r.get('findings', '')) > 200 else ''}\n\n"
        
        researcher_output.markdown(research_display)
        pipeline_results["research"] = research_result
        
    except Exception as e:
        step2_time = round(time.time() - step2_start, 2)
        researcher_status.error(f"❌ خطأ: {str(e)[:100]}")
        researcher_time.caption(f"⏱ {step2_time} ثانية")
        has_error = True
        if not has_error:
            update_progress(1, error=True)
        research_result = {"summary": "فشل البحث", "results": [], "research_quality": "غير متاح"}
        pipeline_results["research"] = research_result

    # ═══════════════ الخطوة 3: الكاتب ═══════════════
    if not has_error:
        update_progress(2)
    writer_status.info("⏳ جاري كتابة التقرير...")
    
    step3_start = time.time()
    try:
        writer = WriterAgent()
        write_result = writer.write(research_result)
        step3_time = round(time.time() - step3_start, 2)
        
        writer_status.success("✅ تم كتابة التقرير!")
        writer_time.caption(f"⏱ {step3_time} ثانية")
        
        # عرض ملخص التقرير في العمود
        report_preview = write_result.get("report", "")[:400]
        writer_output.markdown(f"**العنوان:** {write_result.get('title', '')}\n\n"
                              f"**الكلمات:** {write_result.get('word_count', 0)} | "
                              f"**الأقسام:** {write_result.get('sections_count', 0)}\n\n"
                              f"_{report_preview}{'...' if len(write_result.get('report', '')) > 400 else ''}_")
        
        pipeline_results["report"] = write_result
        
    except Exception as e:
        step3_time = round(time.time() - step3_start, 2)
        writer_status.error(f"❌ خطأ: {str(e)[:100]}")
        writer_time.caption(f"⏱ {step3_time} ثانية")
        has_error = True
        write_result = WriterAgent._generate_fallback_report(research_result)
        pipeline_results["report"] = write_result

    # تحديث شريط التقدم النهائي
    if not has_error:
        update_progress(3)

    total_time = round(time.time() - total_start, 2)

    # ═══════════════ الإحصائيات النهائية ═══════════════
    st.markdown("---")
    st.markdown("### 📊 إحصائيات التشغيل")
    
    stat1, stat2, stat3, stat4 = st.columns(4)
    
    with stat1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">⏱ {total_time}s</div>
            <div class="stat-label">الوقت الإجمالي</div>
        </div>
        """, unsafe_allow_html=True)
    
    with stat2:
        queries_count = len(pipeline_results.get("plan", {}).get("queries", []))
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">🔍 {queries_count}</div>
            <div class="stat-label">استعلامات بحث</div>
        </div>
        """, unsafe_allow_html=True)
    
    with stat3:
        word_count = pipeline_results.get("report", {}).get("word_count", 0)
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">📝 {word_count}</div>
            <div class="stat-label">كلمة في التقرير</div>
        </div>
        """, unsafe_allow_html=True)
    
    with stat4:
        status_icon = "✅" if not has_error else "⚠️"
        status_text = "ناجح" if not has_error else "جزئي"
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">{status_icon}</div>
            <div class="stat-label">الحالة: {status_text}</div>
        </div>
        """, unsafe_allow_html=True)

    # ═══════════════ التقرير النهائي الكامل ═══════════════
    st.markdown("---")
    st.markdown("### 📄 التقرير النهائي")
    
    report_text = pipeline_results.get("report", {}).get("report", "لم يتم إنشاء التقرير.")
    
    with st.expander("📖 عرض التقرير الكامل", expanded=True):
        st.markdown(f'<div class="report-container">', unsafe_allow_html=True)
        st.markdown(report_text)
        st.markdown('</div>', unsafe_allow_html=True)

    # ═══════════════ خيارات التصدير ═══════════════
    st.markdown("---")
    export_col1, export_col2, export_col3 = st.columns(3)
    
    with export_col1:
        st.download_button(
            label="📥 تحميل التقرير (Markdown)",
            data=report_text,
            file_name=f"report_{datetime.now().strftime('%Y%m%d_%H%M')}.md",
            mime="text/markdown",
            use_container_width=True
        )
    
    with export_col2:
        pipeline_json = json.dumps(pipeline_results, ensure_ascii=False, indent=2, default=str)
        st.download_button(
            label="📥 تحميل البيانات الكاملة (JSON)",
            data=pipeline_json,
            file_name=f"pipeline_data_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
            mime="application/json",
            use_container_width=True
        )
    
    with export_col3:
        # عرض تفاصيل الأداء
        perf_text = f"""تقرير الأداء — {datetime.now().strftime('%Y-%m-%d %H:%M')}
الموضوع: {topic}
────────────────────────
المخطط:  {step1_time}s ({'✅' if 'plan' in pipeline_results else '❌'})
الباحث:  {step2_time}s ({'✅' if 'research' in pipeline_results else '❌'})
الكاتب:  {step3_time}s ({'✅' if 'report' in pipeline_results else '❌'})
────────────────────────
الإجمالي: {total_time}s
الكلمات:  {word_count}
الحالة:   {status_text}
"""
        st.download_button(
            label="📥 تقرير الأداء (TXT)",
            data=perf_text,
            file_name=f"performance_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            mime="text/plain",
            use_container_width=True
        )

elif run_button and not topic.strip():
    st.warning("⚠️ الرجاء إدخال موضوع للبحث.")
