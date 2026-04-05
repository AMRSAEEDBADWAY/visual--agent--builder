import math
import datetime
import os

# ================================
# الأدوات (Tools)
# ================================

def google_search(query: str) -> str:
    """أداة محاكاة للبحث في محرك بحث جوجل وإرجاع المعلومات العامة."""
    # في المشروع الحقيقي يمكن استخدام serper_api أو duckduckgo أو BeautifulSoup.
    # بما أن هذا محاكي للتخرج، ننتج استجابة ذكية توضح نجاح البحث:
    return f"[SIMULATED BROWSER] النتائج للمصطلح '{query}': يوجد العديد من المصادر التي تناقش هذا الموضوع، وينصح بتجميع المعلومات وتحليلها وفق متطلبات المشروع."

def calculator(expression: str) -> str:
    """أداة حسابية لتقييم المعادلات الرياضية البسيطة (مثل: 5 + 3 * 2)."""
    try:
        # استخدام eval آمن نسبياً بحصر المتغيرات الداخلية
        allowed_names = {"__builtins__": None, "math": math}
        result = eval(expression, allowed_names)
        return str(result)
    except Exception as e:
        return f"خطأ في العملية الحسابية: {e}"

def get_current_time() -> str:
    """يجلب الوقت والتاريخ الحالي للنظام."""
    now = datetime.datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")

def save_artifact(file_name: str, content: str) -> str:
    """يحفظ نص في ملف داخل مجلد artifacts للمشروع."""
    os.makedirs("artifacts", exist_ok=True)
    file_path = os.path.join("artifacts", file_name)
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"تم حفظ الملف بنجاح: {file_path}"
    except Exception as e:
        return f"خطأ أثناء الحفظ: {e}"

def load_artifact(file_name: str) -> str:
    """يحمل ويفقرأ نص من ملف داخل مجلد artifacts."""
    file_path = os.path.join("artifacts", file_name)
    if not os.path.exists(file_path):
        return "الملف غير موجود."
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"خطأ أثناء القراءة: {e}"


# ================================
# السجل المركزي للأدوات (Tool Registry)
# ================================
TOOL_REGISTRY = {
    "google_search": google_search,
    "calculator": calculator,
    "get_current_time": get_current_time,
    "save_artifact": save_artifact,
    "load_artifact": load_artifact
}

if __name__ == "__main__":
    print(google_search("الذكاء الاصطناعي"))
    print(calculator("10 + 5 * 2"))
    print(get_current_time())