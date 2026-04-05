"""
Planner Agent — روبوت التخطيط الذكي
يأخد موضوعاً من المستخدم ويعمل خطة بحث منظمة (3-5 استعلامات بحث محددة مع شرح لكل واحد).

المسؤول: سامية
الدور: أول Agent في الـ Pipeline — يخطط قبل ما الباحث يبدأ
"""

import os
import json
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Google ADK import (اختياري — يعمل بدونه)
try:
    from google.adk.agents import LlmAgent
    ADK_AVAILABLE = True
except ImportError:
    ADK_AVAILABLE = False

# Google Generative AI (Gemini) — للتشغيل المباشر بدون ADK
try:
    import google.generativeai as genai
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if api_key:
        genai.configure(api_key=api_key)
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

# ════════════════════════════════════════════════════════════════
# التعليمات الخاصة بروبوت التخطيط
# ════════════════════════════════════════════════════════════════

PLANNER_INSTRUCTIONS = """أنت مخطط بحث محترف (Research Planner). مهمتك هي:
1. تحليل الموضوع المعطى لك بعمق وفهم جوانبه المختلفة.
2. وضع خطة بحث منظمة تحتوي على 3 إلى 5 استعلامات بحث (Search Queries) محددة وقابلة للتنفيذ.
3. لكل استعلام، اذكر:
   - نص الاستعلام (query): سؤال أو عبارة بحث دقيقة يمكن كتابتها في محرك بحث Google.
   - الهدف (goal): ما الذي نريد معرفته من هذا الاستعلام.
   - الأولوية (priority): عالية / متوسطة / منخفضة.

أرجع النتيجة بصيغة JSON فقط، كالتالي:
{
    "topic": "الموضوع الأصلي",
    "summary": "ملخص مختصر لخطة البحث في جملتين",
    "queries": [
        {
            "query": "نص الاستعلام هنا",
            "goal": "الهدف من هذا الاستعلام",
            "priority": "عالية"
        }
    ]
}

ملاحظات مهمة:
- اكتب الاستعلامات بنفس لغة الموضوع المعطى.
- اجعل الاستعلامات متنوعة تغطي جوانب مختلفة للموضوع.
- لا تضف أي نص خارج الـ JSON.
"""


class PlannerAgent:
    """
    روبوت التخطيط — المرحلة الأولى في خط الإنتاج (Pipeline).
    يستقبل موضوعاً ويرجع خطة بحث منظمة بصيغة JSON.

    يعمل بطريقتين:
    1. عبر Google ADK (LlmAgent) — إذا كان مثبتاً.
    2. عبر Gemini API مباشرةً — كبديل.
    """

    def __init__(self, model_name: str = None):
        self.name = "Planner"
        self.output_key = "plan"
        self.model_name = model_name or os.getenv("DEFAULT_MODEL", "gemini-2.5-flash")
        self.instructions = PLANNER_INSTRUCTIONS
        self._adk_agent = None
        self._genai_model = None

        # محاولة إنشاء الموديل
        if GENAI_AVAILABLE:
            try:
                self._genai_model = genai.GenerativeModel(self.model_name)
            except Exception:
                try:
                    self._genai_model = genai.GenerativeModel("gemini-1.5-flash")
                except Exception as e:
                    logger.warning(f"⚠️ فشل تحميل موديل Gemini: {e}")

        # إنشاء ADK Agent إذا كان متاحاً
        if ADK_AVAILABLE:
            try:
                self._adk_agent = LlmAgent(
                    name="Planner",
                    instructions=PLANNER_INSTRUCTIONS,
                    output_key="plan"
                )
            except Exception as e:
                logger.warning(f"⚠️ فشل إنشاء ADK Agent: {e}")

    def get_adk_agent(self) -> Optional[object]:
        """إرجاع الـ ADK LlmAgent (لاستخدامه في الـ Runner)."""
        return self._adk_agent

    def plan(self, topic: str) -> dict:
        """
        إنشاء خطة بحث لموضوع معين.

        Args:
            topic: الموضوع المراد البحث عنه.

        Returns:
            dict يحتوي: topic, summary, queries[]
        """
        prompt = f"{self.instructions}\n\nالموضوع: {topic}"

        try:
            if self._genai_model:
                response = self._genai_model.generate_content(prompt)
                return self._parse_response(response.text, topic)
            else:
                # Fallback — خطة وهمية للاختبار
                return self._generate_fallback_plan(topic)
        except Exception as e:
            logger.error(f"❌ خطأ في التخطيط: {e}")
            return self._generate_fallback_plan(topic)

    def _parse_response(self, raw_text: str, topic: str) -> dict:
        """تحليل رد الـ AI واستخراج الـ JSON."""
        text = raw_text.strip()

        # تنظيف الماركداون
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        try:
            result = json.loads(text)
            # التحقق من البنية الصحيحة
            if "queries" not in result:
                raise ValueError("مفيش queries في الرد")
            return result
        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"⚠️ فشل تحليل JSON — محاولة استخراج يدوي: {e}")
            # نحاول نرجع النص الخام كخطة بسيطة
            return {
                "topic": topic,
                "summary": "خطة بحث تم إنشاؤها من النص الخام",
                "queries": [
                    {"query": topic, "goal": "بحث عام عن الموضوع", "priority": "عالية"}
                ],
                "raw_response": raw_text[:500]
            }

    @staticmethod
    def _generate_fallback_plan(topic: str) -> dict:
        """خطة بحث بديلة في حالة عدم توفر الـ AI."""
        return {
            "topic": topic,
            "summary": f"خطة بحث مبدئية عن: {topic}",
            "queries": [
                {"query": f"ما هو {topic}؟", "goal": "فهم المفهوم الأساسي", "priority": "عالية"},
                {"query": f"أحدث الأبحاث في مجال {topic}", "goal": "معرفة آخر التطورات", "priority": "عالية"},
                {"query": f"تطبيقات {topic} في الحياة العملية", "goal": "فهم الاستخدامات الفعلية", "priority": "متوسطة"},
                {"query": f"تحديات ومشاكل {topic}", "goal": "معرفة العوائق والصعوبات", "priority": "متوسطة"},
                {"query": f"مستقبل {topic}", "goal": "استشراف التطورات المستقبلية", "priority": "منخفضة"},
            ]
        }

    def __repr__(self):
        return f"PlannerAgent(model='{self.model_name}')"


# ════════════════════════════════════════════════════════════════
# اختبار سريع
# ════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    planner = PlannerAgent()
    result = planner.plan("الذكاء الاصطناعي في التعليم")
    print(json.dumps(result, ensure_ascii=False, indent=2))
