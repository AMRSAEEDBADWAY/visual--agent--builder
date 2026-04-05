"""
Writer Agent — روبوت الكتابة الاحترافي
يحوّل نتائج الـ Researcher لتقرير احترافي بعناوين + فقرات + خاتمة.

المسؤول: سامية
الدور: ثالث Agent في الـ Pipeline — يكتب التقرير النهائي
"""

import os
import json
import logging
from typing import Optional, Any, Dict
from datetime import datetime

logger = logging.getLogger(__name__)

# Google ADK import
try:
    from google.adk.agents import LlmAgent
    ADK_AVAILABLE = True
except ImportError:
    ADK_AVAILABLE = False

# Google Generative AI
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
# التعليمات الخاصة بروبوت الكتابة
# ════════════════════════════════════════════════════════════════

WRITER_INSTRUCTIONS = """أنت كاتب مقالات وتقارير محترف (Professional Report Writer). مهمتك هي:

1. استقبال نتائج البحث من الباحث (Researcher Agent).
2. تحويل هذه النتائج إلى تقرير احترافي مكتوب بصيغة Markdown.
3. التقرير يجب أن يتضمن:
   - **عنوان رئيسي** واضح ومعبر.
   - **مقدمة** (2-3 فقرات) تمهّد للموضوع وأهميته.
   - **أقسام رئيسية** (كل قسم بعنوان فرعي) مستمدة من نتائج البحث.
   - **نقاط مهمة** مبرزة بالنقاط أو الأرقام لسهولة القراءة.
   - **خلاصة وتوصيات** (فقرتان) تلخص أهم النتائج وتقدم توصيات.
   - **قائمة المصادر** في النهاية.

4. قواعد الكتابة:
   - اكتب بأسلوب أكاديمي لكن سهل الفهم.
   - استخدم لغة الموضوع الأصلي (عربي → عربي، إنجليزي → إنجليزي).
   - استخدم تنسيق Markdown بشكل صحيح (عناوين #، نقاط -، تأكيد **نص**).
   - الحد الأدنى للتقرير: 400 كلمة.
   - لا تذكر أنك روبوت أو ذكاء اصطناعي في التقرير.
"""


class WriterAgent:
    """
    روبوت الكتابة — المرحلة الثالثة والأخيرة في الـ Pipeline.
    يستقبل نتائج البحث ويحولها لتقرير احترافي.

    يعمل بطريقتين:
    1. عبر Google ADK (LlmAgent).
    2. عبر Gemini API مباشرةً.
    """

    def __init__(self, model_name: str = None):
        self.name = "Writer"
        self.output_key = "report"
        self.model_name = model_name or os.getenv("DEFAULT_MODEL", "gemini-2.5-flash")
        self.instructions = WRITER_INSTRUCTIONS
        self._adk_agent = None
        self._genai_model = None

        # تحميل موديل Gemini
        if GENAI_AVAILABLE:
            try:
                self._genai_model = genai.GenerativeModel(self.model_name)
            except Exception:
                try:
                    self._genai_model = genai.GenerativeModel("gemini-1.5-flash")
                except Exception as e:
                    logger.warning(f"⚠️ فشل تحميل موديل Gemini: {e}")

        # إنشاء ADK Agent
        if ADK_AVAILABLE:
            try:
                self._adk_agent = LlmAgent(
                    name="Writer",
                    instructions=WRITER_INSTRUCTIONS,
                    output_key="report"
                )
            except Exception as e:
                logger.warning(f"⚠️ فشل إنشاء ADK Agent: {e}")

    def get_adk_agent(self) -> Optional[object]:
        """إرجاع الـ ADK LlmAgent."""
        return self._adk_agent

    def write(self, research_input: Any) -> dict:
        """
        كتابة تقرير احترافي بناءً على نتائج البحث.

        Args:
            research_input: إما dict (نتائج من Researcher)، أو str (نص البحث).

        Returns:
            dict يحتوي: title, report (Markdown), word_count, sections_count, generated_at
        """
        # تجهيز سياق البحث
        research_context = self._prepare_context(research_input)

        prompt = f"""{self.instructions}

نتائج البحث المطلوب تحويلها لتقرير:
{research_context}

اكتب التقرير الآن بصيغة Markdown:
"""

        try:
            if self._genai_model:
                response = self._genai_model.generate_content(prompt)
                report_text = response.text.strip()
                return self._build_report_metadata(report_text, research_input)
            else:
                return self._generate_fallback_report(research_input)
        except Exception as e:
            logger.error(f"❌ خطأ في كتابة التقرير: {e}")
            return self._generate_fallback_report(research_input)

    def _prepare_context(self, research_input: Any) -> str:
        """تحضير سياق البحث لإرساله للـ AI."""
        if isinstance(research_input, dict):
            parts = []

            # ملخص عام
            if "summary" in research_input:
                parts.append(f"ملخص البحث: {research_input['summary']}")

            # نتائج مفصلة
            results = research_input.get("results", [])
            for i, r in enumerate(results, 1):
                section = f"\n--- نتيجة #{i} ---"
                if isinstance(r, dict):
                    section += f"\nالاستعلام: {r.get('query', 'غير محدد')}"
                    section += f"\nالنتائج: {r.get('findings', '')}"

                    key_points = r.get('key_points', [])
                    if key_points:
                        section += "\nالنقاط الرئيسية:"
                        for kp in key_points:
                            section += f"\n  • {kp}"

                    sources = r.get('sources', [])
                    if sources:
                        section += "\nالمصادر:"
                        for src in sources:
                            section += f"\n  - {src}"
                else:
                    section += f"\n{str(r)}"

                parts.append(section)

            # جودة البحث
            if "research_quality" in research_input:
                parts.append(f"\nجودة البحث: {research_input['research_quality']}")

            return "\n".join(parts)

        elif isinstance(research_input, str):
            # محاولة تحليل كـ JSON
            try:
                parsed = json.loads(research_input)
                return self._prepare_context(parsed)
            except (json.JSONDecodeError, TypeError):
                return research_input

        return str(research_input)

    @staticmethod
    def _build_report_metadata(report_text: str, research_input: Any) -> dict:
        """بناء البيانات الوصفية للتقرير."""
        # استخراج العنوان من أول سطر
        lines = report_text.strip().split("\n")
        title = "تقرير بحثي"
        for line in lines:
            clean = line.strip().lstrip("#").strip()
            if clean:
                title = clean
                break

        # حساب عدد الكلمات
        word_count = len(report_text.split())

        # حساب عدد الأقسام (العناوين)
        sections_count = sum(1 for line in lines if line.strip().startswith("#"))

        # استخراج الموضوع الأصلي
        topic = ""
        if isinstance(research_input, dict):
            topic = research_input.get("topic", research_input.get("summary", ""))[:100]

        return {
            "title": title,
            "topic": topic,
            "report": report_text,
            "word_count": word_count,
            "sections_count": sections_count,
            "generated_at": datetime.now().isoformat(),
            "status": "success"
        }

    @staticmethod
    def _generate_fallback_report(research_input: Any) -> dict:
        """تقرير بديل في حالة عدم توفر الـ AI."""
        # استخراج البيانات المتاحة
        topic = "موضوع البحث"
        content_parts = []

        if isinstance(research_input, dict):
            topic = research_input.get("topic", research_input.get("summary", topic))
            results = research_input.get("results", [])
            for r in results:
                if isinstance(r, dict):
                    content_parts.append(f"- **{r.get('query', '')}**: {r.get('findings', 'لا توجد نتائج')[:200]}")
        elif isinstance(research_input, str):
            content_parts.append(research_input[:500])

        report_md = f"""# تقرير بحثي: {topic}

## مقدمة
هذا التقرير يعرض نتائج البحث المتعلقة بموضوع **{topic}**. تم جمع المعلومات من مصادر متعددة عبر محرك البحث وتحليلها لتقديم صورة شاملة.

## النتائج الرئيسية
{chr(10).join(content_parts) if content_parts else '- لم يتم العثور على نتائج محددة.'}

## الخلاصة
يتطلب الموضوع مزيداً من البحث والتعمق للوصول إلى نتائج أكثر تفصيلاً.

---
*تم إنشاء هذا التقرير تلقائياً بواسطة Writer Agent — {datetime.now().strftime('%Y-%m-%d %H:%M')}*
"""

        return {
            "title": f"تقرير بحثي: {topic}",
            "topic": topic,
            "report": report_md,
            "word_count": len(report_md.split()),
            "sections_count": 3,
            "generated_at": datetime.now().isoformat(),
            "status": "fallback"
        }

    def __repr__(self):
        return f"WriterAgent(model='{self.model_name}')"


# ════════════════════════════════════════════════════════════════
# اختبار سريع
# ════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    writer = WriterAgent()

    # اختبار بنتائج بحث وهمية
    test_research = {
        "summary": "تم البحث عن تطبيقات الذكاء الاصطناعي في التعليم",
        "topic": "الذكاء الاصطناعي في التعليم",
        "results": [
            {
                "query": "تطبيقات AI في التعليم",
                "findings": "يُستخدم الذكاء الاصطناعي في التعليم عبر أنظمة التعلم الذكية والتوصيات المخصصة.",
                "key_points": ["التعلم المخصص", "المساعدات الافتراضية", "تحليل الأداء"],
                "sources": ["https://example.com/ai-edu"]
            },
            {
                "query": "أدوات AI في المدارس",
                "findings": "من أبرز الأدوات: ChatGPT للتعلم، Duolingo للغات، وأنظمة الاختبار الذكي.",
                "key_points": ["ChatGPT", "Duolingo", "الاختبارات التكيفية"],
                "sources": ["https://example.com/tools"]
            }
        ],
        "research_quality": "جيد"
    }

    result = writer.write(test_research)
    print(f"العنوان: {result['title']}")
    print(f"عدد الكلمات: {result['word_count']}")
    print(f"عدد الأقسام: {result['sections_count']}")
    print(f"\n{result['report'][:500]}...")
