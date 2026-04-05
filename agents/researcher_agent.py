"""
Researcher Agent — روبوت البحث الذكي
يقرأ خطة الـ Planner ← يبحث عن كل استعلام بشكل فعلي ← يجمع النتائج وينظمها بالمصادر.

المسؤول: سامية
الدور: ثاني Agent في الـ Pipeline — يبحث بناءً على خطة المخطط
"""

import os
import json
import logging
import time
from typing import Optional, List, Dict, Any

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

# استيراد أداة البحث من شهد
try:
    from tools.builtin_tools import google_search, TOOL_REGISTRY
    TOOLS_AVAILABLE = True
except ImportError:
    TOOLS_AVAILABLE = False
    def google_search(query):
        return f"[SIMULATED] نتائج بحث عن: {query}"

# ════════════════════════════════════════════════════════════════
# التعليمات الخاصة بروبوت البحث
# ════════════════════════════════════════════════════════════════

RESEARCHER_INSTRUCTIONS = """أنت باحث ذكي (AI Researcher). مهمتك هي:
1. استقبال خطة بحث أو استعلامات بحث من المخطِّط (Planner).
2. البحث عن كل استعلام باستخدام أداة البحث المتاحة لك.
3. تنظيم النتائج وتلخيصها في صيغة واضحة ومنظمة.
4. الاحتفاظ بمصادر المعلومات (URLs) لاستخدامها لاحقاً.

عند كتابة التقرير البحثي:
- ابدأ بملخص عام قصير (2-3 جمل).
- قسّم المعلومات حسب كل استعلام بحث.
- تحت كل قسم، اذكر أهم النقاط المستخلصة.
- في النهاية، ضع قائمة بالمصادر.

أرجع النتيجة بصيغة JSON كالتالي:
{
    "summary": "ملخص عام للبحث",
    "results": [
        {
            "query": "الاستعلام",
            "findings": "النتائج المستخلصة من هذا الاستعلام",
            "key_points": ["نقطة 1", "نقطة 2"],
            "sources": ["رابط 1", "رابط 2"]
        }
    ],
    "total_sources": 5,
    "research_quality": "ممتاز / جيد / مقبول"
}
"""


class ResearcherAgent:
    """
    روبوت البحث — المرحلة الثانية في خط الإنتاج (Pipeline).
    يستقبل خطة بحث من الـ Planner ويبحث فعلياً عن كل استعلام.

    يعمل بطريقتين:
    1. عبر Google ADK (LlmAgent) مع أداة google_search.
    2. عبر Gemini API مباشرةً — كبديل.
    """

    def __init__(self, model_name: str = None):
        self.name = "Researcher"
        self.output_key = "research"
        self.model_name = model_name or os.getenv("DEFAULT_MODEL", "gemini-2.5-flash")
        self.instructions = RESEARCHER_INSTRUCTIONS
        self._adk_agent = None
        self._genai_model = None
        self.search_results_cache = []  # كاش نتائج البحث

        # تحميل موديل Gemini
        if GENAI_AVAILABLE:
            try:
                self._genai_model = genai.GenerativeModel(self.model_name)
            except Exception:
                try:
                    self._genai_model = genai.GenerativeModel("gemini-1.5-flash")
                except Exception as e:
                    logger.warning(f"⚠️ فشل تحميل موديل Gemini: {e}")

        # إنشاء ADK Agent مع أداة البحث
        if ADK_AVAILABLE:
            try:
                self._adk_agent = LlmAgent(
                    name="Researcher",
                    instructions=RESEARCHER_INSTRUCTIONS,
                    tools=[google_search],
                    output_key="research"
                )
            except Exception as e:
                logger.warning(f"⚠️ فشل إنشاء ADK Agent: {e}")

    def get_adk_agent(self) -> Optional[object]:
        """إرجاع الـ ADK LlmAgent."""
        return self._adk_agent

    def research(self, plan_input: Any) -> dict:
        """
        إجراء بحث بناءً على خطة الـ Planner أو موضوع مباشر.

        Args:
            plan_input: إما dict (خطة بحث من Planner)، أو str (موضوع او نص الخطة).

        Returns:
            dict يحتوي: summary, results[], total_sources, research_quality
        """
        # تحويل الإدخال لشكل موحد
        queries = self._extract_queries(plan_input)

        if not queries:
            return {"summary": "لم يتم العثور على استعلامات للبحث.", "results": [], "total_sources": 0, "research_quality": "غير متاح"}

        # الخطوة 1: البحث عن كل استعلام باستخدام أداة البحث
        raw_search_results = self._execute_searches(queries)

        # الخطوة 2: تحليل وتلخيص النتائج بالـ AI
        analyzed = self._analyze_with_ai(queries, raw_search_results, plan_input)

        return analyzed

    def _extract_queries(self, plan_input: Any) -> List[str]:
        """استخراج الاستعلامات من الإدخال (سواء dict أو str)."""
        queries = []

        if isinstance(plan_input, dict):
            # خطة بحث من الـ Planner
            for q in plan_input.get("queries", []):
                if isinstance(q, dict):
                    queries.append(q.get("query", ""))
                elif isinstance(q, str):
                    queries.append(q)
        elif isinstance(plan_input, str):
            # محاولة تحليل كـ JSON
            try:
                parsed = json.loads(plan_input)
                return self._extract_queries(parsed)
            except (json.JSONDecodeError, TypeError):
                # نعتبره موضوع واحد
                queries = [plan_input]

        return [q for q in queries if q.strip()]

    def _execute_searches(self, queries: List[str]) -> List[Dict[str, Any]]:
        """تنفيذ البحث الفعلي لكل استعلام."""
        results = []
        self.search_results_cache = []

        for i, query in enumerate(queries):
            try:
                logger.info(f"🔍 [{i+1}/{len(queries)}] جاري البحث عن: {query}")
                search_result = google_search(query)

                result_entry = {
                    "query": query,
                    "raw_result": search_result,
                    "status": "success",
                    "search_index": i + 1
                }
                results.append(result_entry)
                self.search_results_cache.append(result_entry)

                # تأخير بسيط لتجنب rate limiting
                if i < len(queries) - 1:
                    time.sleep(0.3)

            except Exception as e:
                logger.error(f"❌ خطأ في البحث عن '{query}': {e}")
                results.append({
                    "query": query,
                    "raw_result": f"خطأ في البحث: {str(e)}",
                    "status": "error",
                    "search_index": i + 1
                })

        return results

    def _analyze_with_ai(self, queries: List[str], raw_results: List[Dict], plan_input: Any) -> dict:
        """تحليل نتائج البحث باستخدام الـ AI وإنتاج تقرير منظم."""
        # تجميع نتائج البحث في نص واحد
        search_context = self._format_search_results(raw_results)

        # الموضوع الأساسي
        topic = ""
        if isinstance(plan_input, dict):
            topic = plan_input.get("topic", plan_input.get("summary", ""))
        elif isinstance(plan_input, str):
            topic = plan_input[:200]

        prompt = f"""{self.instructions}

الموضوع الرئيسي: {topic}

الاستعلامات ونتائج البحث:
{search_context}

قم بتحليل النتائج أعلاه وتلخيصها في صيغة JSON كما هو مطلوب في التعليمات.
"""

        try:
            if self._genai_model:
                response = self._genai_model.generate_content(prompt)
                return self._parse_response(response.text, queries, raw_results)
            else:
                return self._generate_fallback_research(queries, raw_results)
        except Exception as e:
            logger.error(f"❌ خطأ في التحليل: {e}")
            return self._generate_fallback_research(queries, raw_results)

    @staticmethod
    def _format_search_results(raw_results: List[Dict]) -> str:
        """تنسيق نتائج البحث كنص لإرسالها للـ AI."""
        parts = []
        for r in raw_results:
            status_icon = "✅" if r["status"] == "success" else "❌"
            parts.append(f"""{status_icon} استعلام #{r['search_index']}: {r['query']}
النتيجة: {r['raw_result'][:800]}
---""")
        return "\n".join(parts)

    def _parse_response(self, raw_text: str, queries: List[str], raw_results: List[Dict]) -> dict:
        """تحليل رد الـ AI واستخراج الـ JSON."""
        text = raw_text.strip()

        # تنظيف الماركداون
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
            text = text.split("```")[1].split("```")[0].strip()

        try:
            result = json.loads(text)
            if "results" in result:
                return result
        except (json.JSONDecodeError, ValueError):
            pass

        # fallback - إنشاء JSON من النص الخام
        return {
            "summary": raw_text[:300],
            "results": [
                {
                    "query": q,
                    "findings": r.get("raw_result", "")[:400],
                    "key_points": [],
                    "sources": []
                }
                for q, r in zip(queries, raw_results)
            ],
            "total_sources": len(raw_results),
            "research_quality": "جيد"
        }

    @staticmethod
    def _generate_fallback_research(queries: List[str], raw_results: List[Dict]) -> dict:
        """بحث بديل في حالة عدم توفر الـ AI."""
        results = []
        for q, r in zip(queries, raw_results):
            results.append({
                "query": q,
                "findings": r.get("raw_result", "لا توجد نتائج"),
                "key_points": [f"نتيجة من البحث عن: {q}"],
                "sources": []
            })

        return {
            "summary": f"تم البحث عن {len(queries)} استعلامات. النتائج الخام متاحة أدناه.",
            "results": results,
            "total_sources": len(raw_results),
            "research_quality": "مقبول (وضع بدون AI)"
        }

    def __repr__(self):
        return f"ResearcherAgent(model='{self.model_name}', tools=['google_search'])"


# ════════════════════════════════════════════════════════════════
# اختبار سريع
# ════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    researcher = ResearcherAgent()

    # اختبار بخطة بحث من الـ Planner
    test_plan = {
        "topic": "الذكاء الاصطناعي في التعليم",
        "queries": [
            {"query": "تطبيقات الذكاء الاصطناعي في التعليم", "goal": "فهم التطبيقات", "priority": "عالية"},
            {"query": "أدوات AI المستخدمة في المدارس", "goal": "معرفة الأدوات", "priority": "متوسطة"},
        ]
    }
    result = researcher.research(test_plan)
    print(json.dumps(result, ensure_ascii=False, indent=2))
