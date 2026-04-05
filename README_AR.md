# 🤖 Visual Agent Builder — دليل المشروع بالعربي

<div align="center">

## مشروع تخرج — قسم الذكاء الاصطناعي

**منصة بصرية لبناء فرق روبوتات ذكاء اصطناعي بالسحب والإفلات**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) 
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red)
![Gemini](https://img.shields.io/badge/Google%20Gemini-API-orange)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

---

## 📌 وصف المشروع

**Visual Agent Builder** هو منصة ذكاء اصطناعي تسمح لأي شخص ببناء **فريق كامل من روبوتات الذكاء الاصطناعي** عن طريق الرسم البصري (Drag & Drop) بدون كتابة كود.

المستخدم يرسم **صناديق** (كل صندوق = روبوت AI) ويربطهم **بأسهم** (ترتيب الشغل) → النظام يحوّل الرسمة لروبوتات حقيقية تشتغل وتتعاون مع بعض.

### ✨ المميزات الرئيسية
- 🎨 **محرر بصري تفاعلي** — ارسم فريق الروبوتات بالسحب والإفلات
- 🤝 **Multi-Agent Pipeline** — 3 روبوتات تتعاون (مخطط + باحث + كاتب)
- 💬 **نظام دردشة ذكي** مع ذاكرة طويلة المدى
- 📊 **لوحة مراقبة** بإحصائيات وتحليلات بيانية
- 🧪 **تدريب نماذج ML** بدون كود
- 🔌 **API Server** للتكامل مع تطبيقات خارجية
- 📤 **تصدير** المشاريع كـ JSON أو Python code

---

## 🛠️ التقنيات المستخدمة

| التقنية | الهدف | الإصدار |
|---------|-------|---------|
| Python | لغة البرمجة الأساسية | 3.10+ |
| Streamlit | واجهة المستخدم | 1.x |
| Google Gemini API | نماذج الذكاء الاصطناعي | gemini-2.0-flash |
| Google ADK | بناء وتشغيل الـ Agents | latest |
| SQLite | قاعدة البيانات المحلية | مدمج مع Python |
| scikit-learn | نماذج التعلم الآلي | 1.x |
| Plotly | الرسوم البيانية التفاعلية | 5.x |
| Pydantic | التحقق من صحة البيانات | 2.x |

---

## 📋 المتطلبات

### متطلبات النظام
- **Python** 3.10 أو أعلى
- **اتصال بالإنترنت** (للـ Gemini API)
- **Google Gemini API Key** — احصل عليه مجاناً من [Google AI Studio](https://aistudio.google.com)

### المكتبات المطلوبة
```
streamlit
google-generativeai
google-adk
scikit-learn
pandas
numpy
plotly
pydantic
requests
Pillow
streamlit-drawable-canvas
fastapi
uvicorn
python-jose
```

---

## 🚀 خطوات التشغيل

### 1. نسّخ المشروع (Clone)
```bash
git clone https://github.com/your-team/visual-agent-builder.git
cd visual-agent-builder
```

### 2. أنشئ بيئة افتراضية (Virtual Environment)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. ثبّت المكتبات
```bash
pip install -r requirements.txt
```

### 4. اضبط الـ API Key
أنشئ ملف `.env` في مجلد المشروع:
```env
GEMINI_API_KEY=your_api_key_here
```

أو حدّده مباشرة من صفحة **الإعدادات** داخل المنصة.

### 5. شغّل المنصة
```bash
streamlit run app.py
```

المنصة هتفتح تلقائياً في المتصفح على:
```
http://localhost:8501
```

### على Windows — الطريقة السريعة 🪟
اضغط دبل كليك على ملف `Start.bat` وهيشغّل كل حاجة تلقائياً!

---

## 📁 هيكل المجلدات

```
Visual-Agent-Builder/
│
├── 📁 core/                    ← المكونات الأساسية
│   ├── agent_engine.py         ← 👑 القائد: محرّك تشغيل الـ Agents
│   ├── database.py             ← 💪 ادهم: قاعدة البيانات SQLite
│   ├── auth.py                 ← 💪 ادهم: نظام المصادقة والتشفير
│   ├── memory_manager.py       ← 💪 ادهم: الذاكرة الذكية للـ AI
│   ├── flow_builder.py         ← ⚡ عبد الرحمن: بناء الـ Flow البصري
│   └── project_manager.py      ← ⚡ بافلي: إدارة المشاريع
│
├── 📁 agents/                  ← روبوتات الذكاء الاصطناعي
│   ├── ml_agent.py             ← 👑 القائد: ML Agent
│   ├── vision_agent.py         ← ⚡ عبد الرحمن: تحليل الصور
│   ├── planner_agent.py        ← ⚡ ساميه: التخطيط
│   ├── researcher_agent.py     ← ⚡ ساميه: البحث على Google
│   └── writer_agent.py         ← ⚡ ساميه: كتابة التقارير
│
├── 📁 tools/                   ← أدوات الـ Agents
│   ├── builtin_tools.py        ← ⚡ شهد: الأدوات المدمجة
│   ├── ml_tools.py             ← 👑 القائد: أدوات ML
│   └── data_tools.py           ← 👑 القائد: تحليل البيانات
│
├── 📁 pages/                   ← صفحات Streamlit
│   ├── 0_generator.py          ← 🟢 رفيق: المولّد الذكي
│   ├── 1_dashboard.py          ← ⚡ بافلي: لوحة التحكم
│   ├── 2_flow_editor.py        ← ⚡ عبد الرحمن: محرر الـ Flow
│   ├── 3_multi_agent_demo.py   ← ⚡ ساميه: عرض Multi-Agent
│   ├── 4_chat.py               ← 🟢 ابانوب: الدردشة
│   ├── 5_monitoring.py         ← 🟢 رنا: المراقبة
│   ├── 6_ml_training.py        ← 👑 القائد: تدريب ML
│   ├── 7_help.py               ← 🟢 محمد: صفحة المساعدة (هذا الملف)
│   ├── login.py                ← 💪 ادهم: تسجيل الدخول
│   └── settings.py             ← 🟢 زياد: الإعدادات
│
├── config.py                   ← 🟢 زياد: إعدادات المشروع
├── export_manager.py           ← 🟢 زياد: تصدير المشاريع
├── template_manager.py         ← ⚡ بافلي: قوالب المشاريع
├── version_history.py          ← ⚡ بافلي: تاريخ النسخ
├── agent_library.py            ← ⚡ اهله: مكتبة الـ Agents
├── evaluator.py                ← ⚡ شهد: تقييم الـ Agents
├── agent_tester.py             ← ⚡ شهد: اختبار الـ Agents
├── analytics.py                ← 🟢 رنا: تحليل البيانات
├── api_server.py               ← 🟢 ابانوب: API Server
├── app.py                      ← 👑 القائد: نقطة البداية
├── requirements.txt            ← قائمة المكتبات
├── README.md                   ← 🟢 رفيق: README بالإنجليزي
└── README_AR.md                ← 🟢 محمد: هذا الملف
```

---

## 👥 فريق التطوير

| الرمز | الاسم | الدور | الملفات |
|-------|-------|-------|---------|
| 👑 | القائد | Execution Engine + ML | `agent_engine.py`, `ml_tools.py`, `6_ml_training.py` |
| 💪 | ادهم | Database + Auth + Memory | `database.py`, `auth.py`, `memory_manager.py` |
| ⚡ | عبد الرحمن | Flow Editor + Vision | `flow_builder.py`, `2_flow_editor.py`, `vision_agent.py` |
| ⚡ | بافلي | Project Management | `project_manager.py`, `1_dashboard.py`, `template_manager.py` |
| ⚡ | ساميه | AI Agents Pipeline | `planner/researcher/writer_agent.py`, `3_multi_agent_demo.py` |
| ⚡ | شهد | Tools + Evaluator | `builtin_tools.py`, `evaluator.py`, `agent_tester.py` |
| ⚡ | اهله | Agent Library | `agent_library.py`, `agent_templates.py` |
| 🟢 | زياد | Config + Export + Settings | `config.py`, `export_manager.py`, `settings.py` |
| 🟢 | رفيق | Smart Generator + README | `0_generator.py`, `README.md` |
| 🟢 | ابانوب | Chat + API | `4_chat.py`, `api_server.py` |
| 🟢 | رنا | Monitoring Dashboard | `5_monitoring.py`, `analytics.py` |
| 🟢 | محمد | Documentation + Help | `7_help.py`, `README_AR.md` |

---

## 📊 إحصائيات المشروع

- 👥 **13 مطوّر** في الفريق
- 📁 **~27 ملف** برمجي
- 💻 **~7,000 سطر** كود
- 🤖 **6 روبوتات AI** متخصصة
- 📅 **14 يوم** للتطوير والتسليم

---

## 🔐 الأمان والخصوصية

- ✅ **كلمات المرور** مشفرة بـ SHA-256 — لا تُحفظ كنص عادي أبداً
- ✅ **الـ API Keys** محفوظة في ملف `.env` — مش في الكود
- ✅ **قاعدة البيانات** محلية على جهازك — بياناتك لا ترفع لأي خادم
- ✅ **SQL Injection** محمي بـ Parameterized Queries

---

## 🐛 المشاكل الشائعة وحلولها

### ❌ المنصة مش بتشتغل
```bash
# تأكد إن Python مثبت
python --version

# تأكد إن المكتبات متثبتة
pip install -r requirements.txt
```

### ❌ خطأ في الـ API Key
- تأكد إن الـ API Key صح في ملف `.env`
- تأكد من اتصالك بالإنترنت
- جرّب تولّد API Key جديد من [Google AI Studio](https://aistudio.google.com)

### ❌ الـ Flow مش بيشتغل
- تأكد إن كل الـ Agents عندهم تعليمات (Instructions) مش فاضية
- تأكد إن الأسهم أيّها مرسومة صح
- شوف رسالة الخطأ في أسفل الصفحة

---

## 📄 الرخصة

هذا المشروع مرخّص تحت **رخصة MIT** — يمكن استخدامه وتعديله وتوزيعه بحرية مع الإشارة للمصدر.

---

<div align="center">

**🎓 Visual Agent Builder — مشروع تخرج قسم الذكاء الاصطناعي**

صُنع بـ ❤️ بواسطة فريق من 13 مطوّر متحمس | © 2026

</div>
