"""
ML Agent — روبوت ذكي يستخدم Gemini لفهم البيانات + scikit-learn للتدريب.
يقدر يحلّل بيانات، يقترح نماذج، ويدرّب تلقائياً.

المسؤول: القائد (AMR)
"""

import json
import logging
import pandas as pd
import numpy as np
from typing import Optional, Any

logger = logging.getLogger(__name__)

# محاولة استيراد Google Gemini
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    logger.warning("Google Generative AI غير مثبّت — ML Agent هيشتغل بدون AI")

# محاولة استيراد Google ADK
try:
    from google.adk.agents import LlmAgent
    ADK_AVAILABLE = True
except ImportError:
    ADK_AVAILABLE = False

# استيراد أدواتنا
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tools.data_tools import describe_data, detect_outliers, correlation_analysis
from tools.ml_tools import (
    load_csv_data, train_classifier, train_regressor,
    evaluate_model, auto_select_model,
)


# ═══════════════════════════════════════════════════════════════
# ML Agent — الروبوت الذكي لتحليل البيانات والتدريب
# ═══════════════════════════════════════════════════════════════

class MLAgent:
    """
    روبوت ذكي يجمع بين:
    1. Gemini AI — لفهم طبيعة البيانات والإجابة على أسئلة المستخدم
    2. scikit-learn — لتدريب النماذج والتقييم

    المستخدم يسأل بالعربي، والروبوت يحلّل البيانات ويدرّب النماذج تلقائياً.
    """

    # تعليمات النظام للـ AI
    SYSTEM_INSTRUCTION = """أنت خبير تحليل بيانات وتعلم آلة. مهمتك:
1. تحليل البيانات المُرسلة لك وتوضيح طبيعتها
2. اقتراح أفضل نموذج تعلم آلة مناسب
3. شرح النتائج بطريقة بسيطة ومفهومة بالعربي
4. تقديم توصيات لتحسين الأداء

قواعد مهمة:
- اشرح كل شيء بالعربي المصري البسيط
- استخدم أمثلة عملية
- لو فيه مشكلة في البيانات (قيم ناقصة، شاذة)، وضّح الحل
- قارن بين عدة نماذج واشرح ليه نموذج معين أفضل
- لو المستخدم سأل سؤال مش متعلق بالبيانات، رد بلطف وارجعه للموضوع"""

    def __init__(self, api_key: str = None, model_name: str = "gemini-2.0-flash"):
        """
        تهيئة الروبوت.

        Args:
            api_key: مفتاح Gemini API.
            model_name: النموذج اللغوي المستخدم.
        """
        self.model_name = model_name
        self.api_key = api_key or os.environ.get("GOOGLE_API_KEY", "")
        self.gemini_model = None
        self.chat_history = []
        self.current_df = None
        self.current_data_info = None
        self.trained_models = {}

        # تهيئة Gemini
        if GEMINI_AVAILABLE and self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.gemini_model = genai.GenerativeModel(
                    model_name,
                    system_instruction=self.SYSTEM_INSTRUCTION,
                )
                self.chat = self.gemini_model.start_chat(history=[])
                logger.info("✅ تم تهيئة Gemini للـ ML Agent")
            except Exception as e:
                logger.error(f"⚠️ خطأ في تهيئة Gemini: {e}")
                self.gemini_model = None

    # ──────────── تحميل البيانات ────────────

    def load_data(self, file_path_or_buffer, target_column: str = None) -> dict:
        """
        تحميل بيانات CSV وتحليلها.

        Args:
            file_path_or_buffer: مسار الملف أو buffer.
            target_column: عمود الهدف.

        Returns:
            dict مع ملخص البيانات.
        """
        try:
            self.current_df = pd.read_csv(file_path_or_buffer)
        except Exception as e:
            return {"error": f"خطأ في قراءة الملف: {e}"}

        # تحليل وصفي
        self.current_data_info = describe_data(self.current_df)
        self.current_data_info["target_column"] = target_column

        # كشف القيم الشاذة
        outliers = detect_outliers(self.current_df)

        # تحليل الارتباط
        corr = correlation_analysis(self.current_df, min_correlation=0.5)

        summary = {
            "description": self.current_data_info,
            "outliers_summary": {
                "total": outliers.get("total_outliers", 0),
                "method": outliers.get("method", "iqr"),
            },
            "strong_correlations": len(corr.get("strong_pairs", [])),
        }

        logger.info(f"✅ تم تحميل وتحليل البيانات: {self.current_data_info['rows']} صف")
        return summary

    # ──────────── التدريب التلقائي ────────────

    def auto_train(self, target_column: str = None,
                   test_size: float = 0.2) -> dict:
        """
        تدريب تلقائي — يجرّب كل النماذج ويختار الأفضل.

        Args:
            target_column: عمود الهدف.
            test_size: نسبة بيانات الاختبار.

        Returns:
            dict مع نتائج التدريب والمقارنة.
        """
        if self.current_df is None:
            return {"error": "لازم تحمّل بيانات الأول! استخدم load_data()"}

        df = self.current_df

        # تحديد عمود الهدف
        if target_column is None:
            target_column = df.columns[-1]

        if target_column not in df.columns:
            return {"error": f"العمود '{target_column}' مش موجود."}

        # تحديد نوع المهمة
        y = df[target_column]
        if y.dtype == "object" or y.nunique() <= 10:
            task_type = "classification"
        else:
            task_type = "regression"

        # تجهيز البيانات
        from tools.ml_tools import load_csv_data
        import io

        # حفظ مؤقت وتحميل عبر load_csv_data
        buffer = io.StringIO()
        df.to_csv(buffer, index=False)
        buffer.seek(0)

        data = load_csv_data(buffer, target_column=target_column, test_size=test_size)
        if "error" in data:
            return data

        # اختيار أفضل نموذج تلقائياً
        result = auto_select_model(
            data["X_train"], data["y_train"],
            data["X_test"], data["y_test"],
            task_type,
        )

        if "error" in result:
            return result

        # حفظ أفضل نموذج
        self.trained_models[target_column] = {
            "model": result["best_model"],
            "name": result["best_model_name"],
            "score": result["best_score"],
            "task_type": task_type,
        }

        logger.info(f"🏆 تدريب تلقائي — الأفضل: {result['best_model_name']} ({result['best_score']:.4f})")
        return result

    # ──────────── التدريب اليدوي ────────────

    def train(self, target_column: str, model_name: str = "random_forest",
              test_size: float = 0.2) -> dict:
        """
        تدريب نموذج محدد.

        Args:
            target_column: عمود الهدف.
            model_name: اسم النموذج.
            test_size: نسبة الاختبار.

        Returns:
            dict مع النتائج.
        """
        if self.current_df is None:
            return {"error": "لازم تحمّل بيانات الأول!"}

        import io
        buffer = io.StringIO()
        self.current_df.to_csv(buffer, index=False)
        buffer.seek(0)

        data = load_csv_data(buffer, target_column=target_column, test_size=test_size)
        if "error" in data:
            return data

        task_type = data["task_type"]

        # تدريب
        if task_type == "classification":
            train_result = train_classifier(data["X_train"], data["y_train"], model_name)
        else:
            train_result = train_regressor(data["X_train"], data["y_train"], model_name)

        if "error" in train_result:
            return train_result

        # تقييم
        eval_result = evaluate_model(
            train_result["model"], data["X_test"], data["y_test"], task_type
        )

        # حفظ النموذج
        self.trained_models[f"{target_column}_{model_name}"] = {
            "model": train_result["model"],
            "name": train_result["display_name"],
            "task_type": task_type,
        }

        return {
            "training": train_result,
            "evaluation": eval_result,
            "task_type": task_type,
        }

    # ──────────── التنبؤ ────────────

    def predict(self, new_data: pd.DataFrame, model_key: str = None) -> dict:
        """
        استخدام نموذج مدرّب للتنبؤ ببيانات جديدة.

        Args:
            new_data: بيانات جديدة للتنبؤ.
            model_key: مفتاح النموذج المحفوظ.

        Returns:
            dict مع التنبؤات.
        """
        if not self.trained_models:
            return {"error": "مفيش نماذج مدرّبة. درّب نموذج الأول!"}

        if model_key is None:
            model_key = list(self.trained_models.keys())[0]

        if model_key not in self.trained_models:
            return {"error": f"النموذج '{model_key}' مش موجود."}

        model_info = self.trained_models[model_key]
        model = model_info["model"]

        try:
            predictions = model.predict(new_data)
            return {
                "predictions": predictions.tolist(),
                "model_used": model_info["name"],
                "rows_predicted": len(predictions),
            }
        except Exception as e:
            return {"error": f"خطأ في التنبؤ: {e}"}

    # ──────────── سؤال الـ AI ────────────

    def ask(self, question: str) -> str:
        """
        سؤال الذكاء الاصطناعي عن البيانات.

        المستخدم يسأل بالعربي مثل:
        - "إيه أهم الميزات في البيانات دي؟"
        - "إيه أفضل نموذج ممكن أستخدمه؟"
        - "إيه المشاكل اللي في البيانات؟"

        Args:
            question: سؤال المستخدم.

        Returns:
            str: رد الـ AI.
        """
        # تجهيز السياق
        context_parts = [f"سؤال المستخدم: {question}\n"]

        if self.current_data_info:
            context_parts.append(f"معلومات البيانات: {json.dumps(self.current_data_info, ensure_ascii=False, default=str)[:2000]}")

        if self.trained_models:
            models_info = {k: {"name": v["name"], "task_type": v["task_type"]}
                         for k, v in self.trained_models.items()}
            context_parts.append(f"النماذج المدرّبة: {json.dumps(models_info, ensure_ascii=False)}")

        full_prompt = "\n\n".join(context_parts)

        if self.gemini_model and self.chat:
            try:
                response = self.chat.send_message(full_prompt)
                answer = response.text.strip()
                self.chat_history.append({"role": "user", "content": question})
                self.chat_history.append({"role": "assistant", "content": answer})
                return answer
            except Exception as e:
                logger.error(f"خطأ في Gemini: {e}")
                return self._fallback_answer(question)
        else:
            return self._fallback_answer(question)

    def _fallback_answer(self, question: str) -> str:
        """رد بديل لما Gemini مش متاح."""
        if self.current_data_info:
            info = self.current_data_info
            return (
                f"📊 ملخص البيانات:\n"
                f"- الصفوف: {info.get('rows', '?')}\n"
                f"- الأعمدة: {info.get('columns', '?')}\n"
                f"- الأعمدة الرقمية: {len(info.get('column_types', {}).get('numeric', []))}\n"
                f"- القيم الفارغة: {info.get('total_missing', 0)}\n\n"
                f"⚠️ Gemini API غير متاح — ده ملخص تلقائي فقط.\n"
                f"عشان تحصل على تحليل ذكي، تأكد من إعداد الـ API Key."
            )
        return "⚠️ مفيش بيانات محمّلة ولا Gemini API متاح. حمّل بيانات الأول!"

    # ──────────── معلومات ────────────

    def get_status(self) -> dict:
        """حالة الروبوت الحالية."""
        return {
            "gemini_available": self.gemini_model is not None,
            "data_loaded": self.current_df is not None,
            "data_shape": self.current_df.shape if self.current_df is not None else None,
            "trained_models": list(self.trained_models.keys()),
            "chat_history_length": len(self.chat_history),
        }


# ═══════════════════════════════════════════════════════════════
# إنشاء ML Agent كـ ADK LlmAgent (لو ADK متاح)
# ═══════════════════════════════════════════════════════════════

def create_ml_adk_agent(api_key: str = None) -> Any:
    """
    إنشاء ML Agent كـ Google ADK LlmAgent.
    يُستخدم عشان يتكامل مع الـ Agent Engine.

    Returns:
        LlmAgent أو MLAgent fallback.
    """
    if ADK_AVAILABLE:
        agent = LlmAgent(
            name="ml_analyst",
            model="gemini-2.0-flash",
            instruction=MLAgent.SYSTEM_INSTRUCTION,
            # الأدوات هنا ممكن تتضاف لما نكاملها مع الـ Engine
        )
        logger.info("✅ تم إنشاء ML Agent كـ ADK Agent")
        return agent
    else:
        logger.info("📝 ADK مش متاح — تم إنشاء ML Agent عادي")
        return MLAgent(api_key=api_key)


# ═══════════════════════════════════════════════════════════════
# اختبار سريع
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("🧪 اختبار ML Agent")
    print("=" * 60)

    # إنشاء بيانات وهمية
    np.random.seed(42)
    n = 200
    test_df = pd.DataFrame({
        "feature_1": np.random.normal(50, 10, n),
        "feature_2": np.random.normal(100, 20, n),
        "feature_3": np.random.randint(1, 5, n),
        "target": np.random.choice(["A", "B", "C"], n),
    })

    # حفظ CSV مؤقت
    import tempfile
    tmp = tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w")
    test_df.to_csv(tmp, index=False)
    tmp.close()

    # إنشاء الروبوت
    agent = MLAgent()

    # تحميل البيانات
    summary = agent.load_data(tmp.name, target_column="target")
    print(f"\n📊 تحميل البيانات:")
    print(f"   الصفوف: {summary['description']['rows']}")
    print(f"   القيم الشاذة: {summary['outliers_summary']['total']}")

    # تدريب تلقائي
    result = agent.auto_train(target_column="target")
    if "error" not in result:
        print(f"\n🏆 أفضل نموذج: {result['best_model_name']}")
        print(f"   الدقة: {result['best_score']}")
        print(f"   الترتيب:")
        for r in result['ranking']:
            print(f"      #{r['rank']} {r['model']}: {r['accuracy']:.4f}")

    # حالة الروبوت
    status = agent.get_status()
    print(f"\n📋 حالة الروبوت:")
    print(f"   Gemini: {'✅' if status['gemini_available'] else '❌'}")
    print(f"   بيانات: {'✅' if status['data_loaded'] else '❌'}")
    print(f"   نماذج مدرّبة: {status['trained_models']}")

    # تنظيف
    os.unlink(tmp.name)

    print("\n✅ اختبار ML Agent نجح!")
