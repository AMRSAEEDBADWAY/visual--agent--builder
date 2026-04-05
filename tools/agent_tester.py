import streamlit as st
import time
from tools.evaluator import EvaluatorAgent

# إعداد الصفحة
st.set_page_config(page_title="اختبار الروبوتات والتوليف (Agent Tester)", page_icon="🧪")

st.title("🧪 بيئة اختبار وتقييم الروبوتات")
st.markdown("هذه الصفحة مخصصة للمطور (شهد) لاختبار أداء الروبوتات أو الردود العشوائية وقياس أدائها عبر الـ **EvaluatorAgent**.")

# واجهة الاختبار
st.subheader("محاكاة اختبار الروبوت (Agent Simulation)")

# تحديد معطيات الاختبار
question = st.text_input("سؤال المستخدم (Input):", value="كيف أتعلم برمجة بايثون في شهر؟")
mock_answer = st.text_area("الرد المفترض من الروبوت (Agent Output):", value="لتعلم بايثون في شهر يجب أن تدرس الأساسيات ثم تقوم بتطبيق مشروع صغير.")

if st.button("شغل التقييم 🚀", use_container_width=True):
    if not mock_answer or not question:
        st.warning("الرجاء إدخال السؤال والجواب.")
    else:
        with st.spinner("جاري التواصل مع المقيم التلقائي..."):
            start_time = time.time()
            
            # تقييم
            evaluator = EvaluatorAgent()
            evaluation = evaluator.evaluate(question, mock_answer)
            
            end_time = time.time()
            latency = round(end_time - start_time, 2)
            
        st.success(f"تم الانتهاء من التقييم في {latency} ثانية!")
        
        # عرض الكروت
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🎯 الدقة (Accuracy)", f"{evaluation.get('accuracy', 0)}/10")
        with col2:
            st.metric("✅ الاكتمال (Completeness)", f"{evaluation.get('completeness', 0)}/10")
        with col3:
            st.metric("🔗 الملاءمة (Relevance)", f"{evaluation.get('relevance', 0)}/10")
            
        st.info(f"**ملاحظات المقيم (Notes):** {evaluation.get('notes', '')}")