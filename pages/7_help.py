"""
📖 صفحة المساعدة — Visual Agent Builder
المطوّر: محمد
الملف: pages/7_help.py

ملاحظة: النسخة الكاملة والمستخدمة فعلياً موجودة في views/7_help.py
هذا الملف مرجعي فقط للتوافق مع هيكل المشروع القديم.
"""

# يعيد توجيه للملف الرئيسي في views/
import streamlit as st

st.markdown("""
<meta http-equiv="refresh" content="0; url=/" />
""", unsafe_allow_html=True)

# استدعاء مباشر للمحتوى
exec(open("views/7_help.py", encoding="utf-8").read())
