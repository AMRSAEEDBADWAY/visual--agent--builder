import json
import os
import google.generativeai as genai
from dotenv import load_dotenv

# تحميل المتغيرات من ملف .env
load_dotenv()

# إعداد الـ Gemini API
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

class EvaluatorAgent:
    """روبوت الذكاء الاصطناعي الخاص بتقييم ردود الروبوتات الأخرى."""
    
    def __init__(self):
        # استخدام موديل الفلاش لأنه سريع للتقييم
        self.model_name = os.getenv("DEFAULT_MODEL", "gemini-2.5-flash")
        try:
            self.model = genai.GenerativeModel(self.model_name)
        except Exception:
            # لو لم يعمل الموديل الافتراضي نستخدم القديم
            self.model = genai.GenerativeModel("gemini-1.5-flash")

    def evaluate(self, question: str, answer: str) -> dict:
        """يستخدم الجيمناي لتقييم الإجابة بناء على السؤال ويرجع قاموس JSON."""
        prompt = f"""
أنت الآن "مُقيّم جودة ردود الروبوتات" (AI Evaluator). 
سأعطيك سؤال المستخدم، والإجابة التي قدمها الروبوت.
مهمتك هي تقييم الإجابة بناءً على الـ 3 معايير التالية من 10 (بدون شروحات مطولة، أرجع لي JSON فقط):

1. الدقة (accuracy): هل المعلومات صحيحة منطقياً؟
2. الاكتمال (completeness): هل أتمت الإجابة تغطية جوانب السؤال بنجاح؟
3. الملاءمة (relevance): هل الرد ذو صلة مباشرة بالسؤال دون حشو؟

السؤال: {question}
الإجابة: {answer}

أرجع نتيجة التقييم بصيغة JSON فقط كالتالي (تأكد أن تكون المفاتيح بالإنجليزية والقيم أرقام صحيحة من 10):
{{
    "accuracy": 8,
    "completeness": 9,
    "relevance": 10,
    "notes": "الجمل المفيدة للإجابة كانت ممتازة ولكن كان يمكن توضيح النقطة كذا..."
}}
"""
        try:
            response = self.model.generate_content(prompt)
            # استخراج الـ JSON من الرد
            text_resp = response.text
            # تنظيف رد الـ API إذا كان محاط بـ ```json
            if "```json" in text_resp:
                text_resp = text_resp.split("```json")[1].split("```")[0].strip()
            elif "```" in text_resp:
                text_resp = text_resp.split("```")[1].strip()
                
            result_json = json.loads(text_resp)
            return result_json
        except Exception as e:
            return {
                "accuracy": 0,
                "completeness": 0,
                "relevance": 0,
                "notes": f"فشل التقييم التلقائي بسبب خطأ في مزود الذكاء الاصطناعي: {str(e)}"
            }

if __name__ == "__main__":
    evaluator = EvaluatorAgent()
    print(evaluator.evaluate("ما هو ناتج 2+2؟", "4"))