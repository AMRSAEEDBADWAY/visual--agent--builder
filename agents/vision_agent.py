import os
import io
import json
import google.generativeai as genai
from PIL import Image
from typing import Dict, Any


class VisionAgent:
    """
    وكيل الرؤية — بيحلل الصور باستخدام Gemini Vision API
    عنده 3 مهام: وصف الصورة، استخراج النصوص، استخراج البيانات المنظمة
    """

    # الحد الأقصى لحجم الصورة قبل الـ Resize (بالبكسل)
    MAX_SIZE = (800, 800)

    def __init__(self, api_key: str = None):
        """
        تهيئة الـ Agent والاتصال بـ Gemini
        لو ما اتحددش api_key بيقرأه من متغير البيئة تلقائياً
        """
        # اقرأ الـ API key من المعطى أو من الـ .env
        key = api_key or os.getenv("GEMINI_API_KEY", "")
        if not key:
            raise ValueError("❌ لازم تحدد GEMINI_API_KEY في ملف .env أو تمرره مباشرة")

        # اتصل بـ Gemini API
        genai.configure(api_key=key)

        # نموذج Gemini اللي بيفهم الصور
        self.model = genai.GenerativeModel("gemini-1.5-flash")

    # ──────────────────────────────────────────────
    # دالة مساعدة داخلية (مش للمستخدم مباشرة)
    # ──────────────────────────────────────────────

    def _resize_image(self, image: Image.Image) -> Image.Image:
        """
        بيصغّر الصورة لو كانت أكبر من الحد المسموح — عشان Gemini ما يرفضهاش
        بيحافظ على نسبة العرض للطول (Aspect Ratio)
        """
        # thumbnail بتصغّر الصورة فقط لو أكبر من MAX_SIZE
        image = image.copy()
        image.thumbnail(self.MAX_SIZE, Image.Resampling.LANCZOS)
        return image

    def _prepare_image(self, image: Image.Image) -> Image.Image:
        """بيجهّز الصورة للإرسال — تحويل للـ RGB وتصغير"""
        # تحويل للـ RGB لو كانت RGBA أو mode تاني
        if image.mode != "RGB":
            image = image.convert("RGB")
        # تصغير لو محتاج
        return self._resize_image(image)

    # ──────────────────────────────────────────────
    # الدالة 1: وصف الصورة
    # ──────────────────────────────────────────────

    def describe_image(self, image: Image.Image) -> Dict[str, Any]:
        """
        بيوصف محتوى الصورة بالتفصيل
        بيرجع: {"description": "صورة تحتوي على ...", "status": "success"}
        """
        try:
            # جهّز الصورة قبل الإرسال
            image = self._prepare_image(image)

            # الأمر اللي بنبعته لـ Gemini
            prompt = "صف محتوى هذه الصورة بالتفصيل باللغة العربية. اذكر الأشياء الرئيسية والألوان والتفاصيل المهمة."

            # أرسل الصورة مع الأمر لـ Gemini
            response = self.model.generate_content([prompt, image])

            return {
                "description": response.text,
                "status": "success"
            }
        except Exception as e:
            return {
                "description": "",
                "status": "error",
                "error": str(e)
            }

    # ──────────────────────────────────────────────
    # الدالة 2: استخراج النص (OCR)
    # ──────────────────────────────────────────────

    def extract_text(self, image: Image.Image) -> Dict[str, Any]:
        """
        بيقرأ ويستخرج أي نص موجود في الصورة (OCR)
        مفيد للفواتير، الشهادات، اللافتات، إلخ
        بيرجع: {"extracted_text": "النص المستخرج", "status": "success"}
        """
        try:
            image = self._prepare_image(image)

            prompt = (
                "استخرج كل النصوص الموجودة في هذه الصورة بدقة. "
                "أعد النص كما هو بدون أي تعليق أو إضافة. "
                "لو ما في نص، قل: 'لا يوجد نص في الصورة'."
            )

            response = self.model.generate_content([prompt, image])

            return {
                "extracted_text": response.text,
                "status": "success"
            }
        except Exception as e:
            return {
                "extracted_text": "",
                "status": "error",
                "error": str(e)
            }

    # ──────────────────────────────────────────────
    # الدالة 3: استخراج البيانات المنظمة
    # ──────────────────────────────────────────────

    def extract_data(self, image: Image.Image) -> Dict[str, Any]:
        """
        بيستخرج بيانات منظمة من الصورة (جداول، أرقام، قوائم، إلخ)
        مفيد لتحليل الجداول والتقارير والفواتير
        بيرجع: {"data": [{"label": "...", "value": "..."}], "status": "success"}
        """
        try:
            image = self._prepare_image(image)

            prompt = """
حلّل هذه الصورة واستخرج أي بيانات منظمة موجودة فيها (جداول، قوائم، أرقام، إحصائيات).
أرجع النتيجة كـ JSON فقط بهذا الشكل بالضبط:
{"items": [{"label": "اسم البند", "value": "القيمة"}]}
لو ما في بيانات منظمة، أرجع: {"items": []}
"""

            response = self.model.generate_content([prompt, image])

            # حاول تحوّل الرد لـ JSON
            try:
                # نظّف الرد لو فيه markdown code blocks
                raw = response.text.strip()
                raw = raw.replace("```json", "").replace("```", "").strip()
                parsed = json.loads(raw)
                return {
                    "data": parsed.get("items", []),
                    "status": "success"
                }
            except json.JSONDecodeError:
                # لو ما اتحوّلش لـ JSON، رجعه كنص
                return {
                    "data": [],
                    "raw_response": response.text,
                    "status": "partial"
                }

        except Exception as e:
            return {
                "data": [],
                "status": "error",
                "error": str(e)
            }

    # ──────────────────────────────────────────────
    # دالة شاملة: تحليل الصورة كاملة
    # ──────────────────────────────────────────────

    def analyze_full(self, image: Image.Image) -> Dict[str, Any]:
        """
        بيعمل التحليل الكامل للصورة — وصف + نص + بيانات
        مفيد لما عايز كل المعلومات مرة واحدة
        """
        return {
            "description": self.describe_image(image),
            "extracted_text": self.extract_text(image),
            "data": self.extract_data(image)
        }
