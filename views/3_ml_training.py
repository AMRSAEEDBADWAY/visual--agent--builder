"""
صفحة تدريب نماذج ML — Streamlit Page.
الصفحة دي بتسمح للمستخدم:
1. يرفع ملف CSV
2. يستكشف البيانات (إحصائيات + رسوم)
3. يختار النموذج ويدرّبه
4. يشوف النتائج بـ Plotly
5. أو يستخدم التدريب التلقائي

المسؤول: القائد (AMR)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import sys
import os
import io
import joblib

# إضافة المسار الأب
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tools.data_tools import (
    describe_data, detect_outliers, correlation_analysis,
    normalize_data, pca_analysis, kmeans_clustering,
)
from tools.ml_tools import (
    load_csv_data, train_classifier, train_regressor,
    evaluate_model, auto_select_model,
    CLASSIFIERS, REGRESSORS,
)

# ═══════════════════════════════════════════════════════════════
# إعدادات الصفحة
# ═══════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="🧠 ML Training — Visual Agent Builder",
    page_icon="🧠",
    layout="wide",
)

# ═══════════════════════════════════════════════════════════════
# CSS مخصص
# ═══════════════════════════════════════════════════════════════

st.markdown("""
<style>
    .main-title {
        text-align: center;
        color: #a5b4fc;
        font-size: 2rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    .sub-title {
        text-align: center;
        color: #94a3b8;
        font-size: 1rem;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #1e293b, #172032);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 900;
        color: #818cf8;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #64748b;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: rgba(30,41,59,0.6);
        border-radius: 10px;
        padding: 8px 20px;
    }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
# Header
# ═══════════════════════════════════════════════════════════════

st.markdown('<div class="main-title">🧠 ML Training Studio</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">ارفع بياناتك → حلّلها → درّب نموذج → شوف النتائج</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
# Session State
# ═══════════════════════════════════════════════════════════════

if "ml_df" not in st.session_state:
    st.session_state.ml_df = None
if "ml_data" not in st.session_state:
    st.session_state.ml_data = None
if "ml_results" not in st.session_state:
    st.session_state.ml_results = None
if "ml_auto_results" not in st.session_state:
    st.session_state.ml_auto_results = None


# ═══════════════════════════════════════════════════════════════
# Step 1: رفع البيانات
# ═══════════════════════════════════════════════════════════════

st.sidebar.markdown("## 📁 رفع البيانات")
uploaded_file = st.sidebar.file_uploader("ارفع ملف CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.session_state.ml_df = df
    st.sidebar.success(f"✅ تم تحميل {len(df)} صف × {len(df.columns)} عمود")

    # اختيار عمود الهدف
    st.sidebar.markdown("## 🎯 عمود الهدف")
    target_col = st.sidebar.selectbox("اختار العمود اللي عايز تتنبأ بيه:", df.columns.tolist())

    # ═══════════════════════════════════════════════════════════
    # Tabs رئيسية
    # ═══════════════════════════════════════════════════════════

    tab_explore, tab_train, tab_auto, tab_predict, tab_advanced = st.tabs([
        "📊 استكشاف البيانات",
        "🏋️ تدريب يدوي",
        "🤖 تدريب تلقائي",
        "🔮 تجربة النموذج",
        "🔬 تحليل متقدم",
    ])

    # ───────────────────────────────────────────────────────
    # Tab 1: استكشاف البيانات
    # ───────────────────────────────────────────────────────
    with tab_explore:
        st.markdown("### 📋 معاينة البيانات")
        st.dataframe(df.head(20), use_container_width=True)

        # إحصائيات عامة
        desc = describe_data(df)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📝 الصفوف", desc["rows"])
        with col2:
            st.metric("📊 الأعمدة", desc["columns"])
        with col3:
            st.metric("❌ القيم الفارغة", desc["total_missing"])
        with col4:
            st.metric("💾 الحجم (MB)", desc["memory_usage_mb"])

        # أنواع الأعمدة
        st.markdown("### 📂 أنواع الأعمدة")
        col_types = desc["column_types"]
        cols = st.columns(4)
        with cols[0]:
            st.info(f"🔢 رقمي: {len(col_types.get('numeric', []))}")
        with cols[1]:
            st.info(f"📝 نصي: {len(col_types.get('text', []))}")
        with cols[2]:
            st.info(f"📅 تاريخ: {len(col_types.get('datetime', []))}")
        with cols[3]:
            st.info(f"✅ منطقي: {len(col_types.get('boolean', []))}")

        # رسوم بيانية تلقائية
        numeric_cols = col_types.get("numeric", [])

        if numeric_cols:
            st.markdown("### 📈 توزيع الأعمدة الرقمية")

            # اختيار عمود لعرض التوزيع
            selected_col = st.selectbox("اختر عمود:", numeric_cols)
            if selected_col:
                fig_hist = px.histogram(
                    df, x=selected_col, nbins=30,
                    title=f"توزيع {selected_col}",
                    color_discrete_sequence=["#818cf8"],
                    template="plotly_dark",
                )
                fig_hist.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_hist, use_container_width=True)

            # Box Plot
            if len(numeric_cols) >= 2:
                st.markdown("### 📦 Box Plot")
                fig_box = px.box(
                    df[numeric_cols[:6]], title="مقارنة التوزيعات",
                    template="plotly_dark",
                    color_discrete_sequence=px.colors.qualitative.Set2,
                )
                fig_box.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_box, use_container_width=True)

            # Correlation Heatmap
            if len(numeric_cols) >= 2:
                st.markdown("### 🔥 خريطة الارتباط (Correlation Heatmap)")
                corr = correlation_analysis(df, min_correlation=0.0)
                if "matrix" in corr:
                    matrix_df = pd.DataFrame(corr["matrix"])
                    fig_corr = px.imshow(
                        matrix_df, text_auto=".2f",
                        title="مصفوفة الارتباط",
                        color_continuous_scale="RdBu_r",
                        template="plotly_dark",
                    )
                    fig_corr.update_layout(
                        plot_bgcolor="rgba(0,0,0,0)",
                        paper_bgcolor="rgba(0,0,0,0)",
                    )
                    st.plotly_chart(fig_corr, use_container_width=True)

    # ───────────────────────────────────────────────────────
    # Tab 2: تدريب يدوي
    # ───────────────────────────────────────────────────────
    with tab_train:
        st.markdown("### 🏋️ تدريب نموذج يدوي")

        # تحديد نوع المهمة
        y = df[target_col]
        if y.dtype == "object" or y.nunique() <= 10:
            task_type = "classification"
            st.info(f"🎯 نوع المهمة: **تصنيف (Classification)** — {y.nunique()} فئة")
            available_models = CLASSIFIERS
        else:
            task_type = "regression"
            st.info(f"🎯 نوع المهمة: **انحدار (Regression)** — قيم متواصلة")
            available_models = REGRESSORS

        # اختيار النموذج
        col1, col2 = st.columns(2)
        with col1:
            model_name = st.selectbox(
                "اختر النموذج:",
                list(available_models.keys()),
                format_func=lambda x: available_models[x][0],
            )
        with col2:
            test_size = st.slider("نسبة بيانات الاختبار:", 0.1, 0.4, 0.2, 0.05)

        # زرار التدريب
        if st.button("🚀 ابدأ التدريب", type="primary", use_container_width=True):
            with st.spinner("⏳ جاري التدريب..."):
                # تحميل وتجهيز
                import io
                buffer = io.StringIO()
                df.to_csv(buffer, index=False)
                buffer.seek(0)

                data = load_csv_data(buffer, target_column=target_col, test_size=test_size)

                if "error" in data:
                    st.error(f"❌ {data['error']}")
                else:
                    # تدريب
                    if task_type == "classification":
                        train_result = train_classifier(data["X_train"], data["y_train"], model_name)
                    else:
                        train_result = train_regressor(data["X_train"], data["y_train"], model_name)

                    if "error" in train_result:
                        st.error(f"❌ {train_result['error']}")
                    else:
                        # تقييم
                        eval_result = evaluate_model(
                            train_result["model"], data["X_test"], data["y_test"], task_type
                        )

                        st.session_state.ml_results = {
                            "training": train_result,
                            "evaluation": eval_result,
                            "task_type": task_type,
                        }
                        st.session_state.ml_data = data

                        st.success(f"✅ تم التدريب بنجاح! — {train_result['display_name']}")

        # عرض النتائج
        if st.session_state.ml_results:
            results = st.session_state.ml_results
            eval_r = results["evaluation"]
            train_r = results["training"]

            st.markdown("---")
            st.markdown(f"### 📊 نتائج {train_r['display_name']}")

            if results["task_type"] == "classification":
                # مقاييس التصنيف
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    st.metric("🎯 الدقة", f"{eval_r['accuracy']*100:.1f}%")
                with c2:
                    st.metric("📌 Precision", f"{eval_r['precision']*100:.1f}%")
                with c3:
                    st.metric("🔄 Recall", f"{eval_r['recall']*100:.1f}%")
                with c4:
                    st.metric("⚖️ F1-Score", f"{eval_r['f1_score']*100:.1f}%")

                st.info(f"🏆 تقييم الجودة: **{eval_r.get('quality', 'N/A')}**")

                # Confusion Matrix
                if "confusion_matrix" in eval_r:
                    st.markdown("### 🔢 Confusion Matrix")
                    cm = np.array(eval_r["confusion_matrix"])
                    fig_cm = px.imshow(
                        cm, text_auto=True,
                        title="مصفوفة الالتباس",
                        color_continuous_scale="Blues",
                        template="plotly_dark",
                    )
                    fig_cm.update_layout(
                        plot_bgcolor="rgba(0,0,0,0)",
                        paper_bgcolor="rgba(0,0,0,0)",
                    )
                    st.plotly_chart(fig_cm, use_container_width=True)

            else:
                # مقاييس الانحدار
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    st.metric("📐 R²", f"{eval_r['r2_score']:.4f}")
                with c2:
                    st.metric("📉 RMSE", f"{eval_r['rmse']:.4f}")
                with c3:
                    st.metric("📊 MAE", f"{eval_r['mae']:.4f}")
                with c4:
                    st.metric("📏 MSE", f"{eval_r['mse']:.4f}")

                st.info(f"🏆 تقييم الجودة: **{eval_r.get('quality', 'N/A')}**")

                # Actual vs Predicted
                if "predictions_sample" in eval_r and "actual_sample" in eval_r:
                    st.markdown("### 📈 الفعلي vs المتوقع")
                    pred_df = pd.DataFrame({
                        "الفعلي": eval_r["actual_sample"],
                        "المتوقع": eval_r["predictions_sample"],
                    })
                    fig_pred = px.scatter(
                        pred_df, x="الفعلي", y="المتوقع",
                        title="مقارنة القيم الفعلية والمتوقعة",
                        template="plotly_dark",
                        color_discrete_sequence=["#818cf8"],
                    )
                    fig_pred.add_shape(
                        type="line", x0=pred_df["الفعلي"].min(), y0=pred_df["الفعلي"].min(),
                        x1=pred_df["الفعلي"].max(), y1=pred_df["الفعلي"].max(),
                        line=dict(color="#f87171", dash="dash"),
                    )
                    fig_pred.update_layout(
                        plot_bgcolor="rgba(0,0,0,0)",
                        paper_bgcolor="rgba(0,0,0,0)",
                    )
                    st.plotly_chart(fig_pred, use_container_width=True)

            # أهمية الميزات
            if train_r.get("feature_importance"):
                st.markdown("### 🏷️ أهمية الميزات (Feature Importance)")
                fi = train_r["feature_importance"]
                fi_df = pd.DataFrame({"الميزة": fi.keys(), "الأهمية": fi.values()})
                fi_df = fi_df.sort_values("الأهمية", ascending=True)

                fig_fi = px.bar(
                    fi_df, x="الأهمية", y="الميزة", orientation="h",
                    title="أهمية كل ميزة في النموذج",
                    template="plotly_dark",
                    color="الأهمية",
                    color_continuous_scale="Viridis",
                )
                fig_fi.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                )
                st.plotly_chart(fig_fi, use_container_width=True)

            st.markdown("---")
            st.markdown("### 💾 تفريغ وحفظ النموذج (Download)")
            
            # حفظ النموذج في الذاكرة
            model_buffer = io.BytesIO()
            joblib.dump(train_r["model"], model_buffer)
            model_bytes = model_buffer.getvalue()
            
            st.download_button(
                label=f"📥 اضغط هنا لتحميل نموذج ({train_r['display_name']})",
                data=model_bytes,
                file_name=f"{train_r['model_name']}_model.joblib",
                mime="application/octet-stream",
                use_container_width=True,
                type="primary"
            )

    # ───────────────────────────────────────────────────────
    # Tab 3: تدريب تلقائي
    # ───────────────────────────────────────────────────────
    with tab_auto:
        st.markdown("### 🤖 التدريب التلقائي — جرّب كل النماذج واختار الأفضل")
        st.markdown("هنجرّب كل النماذج المتاحة ونرتبهم حسب الأداء.")

        if st.button("🚀 ابدأ التدريب التلقائي", type="primary", use_container_width=True):
            with st.spinner("⏳ جاري تجربة كل النماذج... (ممكن ياخد شوية وقت)"):
                import io
                buffer = io.StringIO()
                df.to_csv(buffer, index=False)
                buffer.seek(0)

                data = load_csv_data(buffer, target_column=target_col, test_size=0.2)
                if "error" in data:
                    st.error(f"❌ {data['error']}")
                else:
                    auto_result = auto_select_model(
                        data["X_train"], data["y_train"],
                        data["X_test"], data["y_test"],
                        data["task_type"],
                    )
                    st.session_state.ml_auto_results = auto_result
                    st.session_state.ml_data = data

                    if "error" in auto_result:
                        st.error(f"❌ {auto_result['error']}")
                    else:
                        st.success(f"✅ تم! أفضل نموذج: **{auto_result['best_model_name']}**")

        if st.session_state.ml_auto_results and "error" not in st.session_state.ml_auto_results:
            auto = st.session_state.ml_auto_results

            # أفضل نموذج
            st.markdown(f"### 🏆 الأفضل: {auto['best_model_name']}")
            st.metric(
                f"{'الدقة' if auto['task_type'] == 'classification' else 'R²'}",
                f"{auto['best_score']*100:.1f}%"
                if auto["task_type"] == "classification"
                else f"{auto['best_score']:.4f}"
            )

            # جدول المقارنة
            st.markdown("### 📊 ترتيب النماذج")
            ranking_df = pd.DataFrame(auto["ranking"])
            st.dataframe(ranking_df, use_container_width=True)

            # رسم مقارنة
            metric_key = auto["metric_used"]
            fig_compare = px.bar(
                ranking_df, x="model", y=metric_key,
                title="مقارنة أداء النماذج",
                template="plotly_dark",
                color=metric_key,
                color_continuous_scale="Viridis",
            )
            fig_compare.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                xaxis_title="النموذج",
                yaxis_title=metric_key,
            )
            st.plotly_chart(fig_compare, use_container_width=True)

            # رسم الوقت
            fig_time = px.bar(
                ranking_df, x="model", y="time",
                title="وقت التدريب (ثانية)",
                template="plotly_dark",
                color_discrete_sequence=["#f59e0b"],
            )
            fig_time.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig_time, use_container_width=True)

            st.markdown("---")
            st.markdown("### 💾 تفريغ وحفظ أفضل نموذج (Download)")
            
            # حفظ أفضل نموذج في الذاكرة
            auto_model_buffer = io.BytesIO()
            joblib.dump(auto["best_model"], auto_model_buffer)
            auto_model_bytes = auto_model_buffer.getvalue()
            
            st.download_button(
                label=f"📥 اضغط هنا لتحميل الأفضل ({auto['best_model_name']})",
                data=auto_model_bytes,
                file_name=f"best_auto_model.joblib",
                mime="application/octet-stream",
                use_container_width=True,
                type="primary"
            )

    # ───────────────────────────────────────────────────────
    # Tab 4: تجربة النموذج على بيانات جديدة
    # ───────────────────────────────────────────────────────
    with tab_predict:
        st.markdown("### 🔮 تجربة النموذج المختار على بيانات خارجية (Testing Data)")
        
        # التأكد إن في نموذج متدرب
        model = None
        task_type = None
        model_name = ""
        
        if st.session_state.ml_results:
            model = st.session_state.ml_results["training"]["model"]
            task_type = st.session_state.ml_results["task_type"]
            model_name = st.session_state.ml_results["training"]["display_name"]
        elif st.session_state.ml_auto_results and "error" not in st.session_state.ml_auto_results:
            model = st.session_state.ml_auto_results["best_model"]
            task_type = st.session_state.ml_auto_results["task_type"]
            model_name = st.session_state.ml_auto_results["best_model_name"]
            
        if not model or not st.session_state.ml_data:
            st.warning("⚠️ مفيش نموذج متدرب لسه! محتاج تدرب نموذج الأول من (تدريب يدوي) أو (تدريب تلقائي).")
        else:
            st.success(f"✅ نموذج **{model_name}** جاهز للاستخدام والتوقع.")
            st.markdown("ارفع ملف CSV جديد بيحتوي على نفس خصائص البيانات القديمة اللي اتدرب عليها الموديل المختار. (عمود التوقع/النتيجة ميعتبرش ضروري هنا)")
            
            test_file = st.file_uploader("ارفع بيانات الاختبار", type=["csv"], key="test_file")
            
            if test_file:
                test_df = pd.read_csv(test_file)
                st.write("معاينة البيانات المرفوعة:")
                st.dataframe(test_df.head(10))
                
                # المعالجة المسبقة زي جزء التدريب بالظبط
                train_data = st.session_state.ml_data
                feature_cols = [col for col in train_data["feature_names"] if col != train_data["target_column"]]
                
                # التحقق من وجود الأعمدة المطلوبة للنموذج عشان ميضربش (Crash)
                missing_cols = [col for col in feature_cols if col not in test_df.columns]
                if missing_cols:
                    st.error(f"❌ الملف المرفوع بينقصه الأعمدة دي المطلوبة للتوقع: {missing_cols}")
                else:
                    X_new = test_df[feature_cols].copy()
                    
                    # معالجة للقيم الفارغة زي الـ data_tools.py بالظبط
                    X_new = X_new.fillna(X_new.median(numeric_only=True))
                    X_new = X_new.fillna(0)
                    
                    # تحويل نصوص الأعمدة لأرقام بنفس طريقة المودل (LabelEncoders السابقة)
                    label_encoders = train_data["label_encoders"]
                    for col, le in label_encoders.items():
                        if col in X_new.columns:
                            # للعمود ده، أي كلمة جديدة أول مرة نشوفها هنديها قيمة أول عنصر افتراضياً لتجنب الكراش
                            known_classes = set(le.classes_)
                            X_new[col] = X_new[col].astype(str).map(lambda x: x if x in known_classes else le.classes_[0])
                            X_new[col] = le.transform(X_new[col])
                            
                    with st.spinner("⏳ جاري إنشاء التوقعات..."):
                        y_pred = model.predict(X_new)
                        
                        # لو كانت 분류 بنرجع القيم لحالتها النصية عشان تكون واضحة للمستخدم
                        target_encoder = train_data.get("target_encoder")
                        if task_type == "classification" and target_encoder:
                            predicted_labels = target_encoder.inverse_transform(y_pred)
                        else:
                            predicted_labels = y_pred
                            
                        # إضافة النتيجة للملف الأصلي المرفوع
                        result_df = test_df.copy()
                        result_df["التوقع (Prediction)"] = predicted_labels
                        
                        st.success("🎉 عملية التوقع تمت بنجاح!")
                        st.dataframe(result_df)
                        
                        # إمكانية تنزيل الملف مع التوقعات بسلاسة
                        csv_result = result_df.to_csv(index=False)
                        st.download_button(
                            label="💾 تحميل النتائج والتوقعات كاملة (CSV)",
                            data=csv_result,
                            file_name="predictions_result.csv",
                            mime="text/csv",
                            type="primary",
                            use_container_width=True
                        )

    # ───────────────────────────────────────────────────────
    # Tab 5: تحليل متقدم
    # ───────────────────────────────────────────────────────
    with tab_advanced:
        st.markdown("### 🔬 تحليل متقدم للبيانات")

        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

        if len(numeric_cols) >= 2:
            # PCA
            st.markdown("#### 🎯 PCA — تقليل الأبعاد")
            n_comp = st.slider("عدد المكونات:", 2, min(5, len(numeric_cols)), 2)

            if st.button("▶️ تطبيق PCA"):
                pca_result = pca_analysis(df, n_components=n_comp)
                if "error" not in pca_result:
                    st.success(f"✅ التباين المفسّر: {pca_result['total_explained']}%")

                    # رسم PCA
                    pca_df = pca_result["pca_df"]
                    if n_comp >= 2:
                        fig_pca = px.scatter(
                            pca_df, x="PC1", y="PC2",
                            title=f"PCA — التباين المفسّر: {pca_result['total_explained']}%",
                            template="plotly_dark",
                            color_discrete_sequence=["#818cf8"],
                        )
                        fig_pca.update_layout(
                            plot_bgcolor="rgba(0,0,0,0)",
                            paper_bgcolor="rgba(0,0,0,0)",
                        )
                        st.plotly_chart(fig_pca, use_container_width=True)

                    # رسم التباين المفسّر
                    var_df = pd.DataFrame({
                        "المكوّن": [f"PC{i+1}" for i in range(len(pca_result["explained_variance"]))],
                        "التباين": pca_result["explained_variance"],
                        "التراكمي": pca_result["cumulative_variance"],
                    })
                    fig_var = px.bar(
                        var_df, x="المكوّن", y="التباين",
                        title="التباين المفسّر لكل مكوّن",
                        template="plotly_dark",
                        color_discrete_sequence=["#a855f7"],
                    )
                    fig_var.update_layout(
                        plot_bgcolor="rgba(0,0,0,0)",
                        paper_bgcolor="rgba(0,0,0,0)",
                    )
                    st.plotly_chart(fig_var, use_container_width=True)
                else:
                    st.error(pca_result["error"])

            st.markdown("---")

            # K-Means
            st.markdown("#### 🎨 K-Means — تجميع البيانات")
            n_clusters = st.slider("عدد المجموعات:", 2, 8, 3)

            if st.button("▶️ تطبيق K-Means"):
                km_result = kmeans_clustering(df, n_clusters=n_clusters)
                if "error" not in km_result:
                    sil = km_result.get("silhouette_score", "N/A")
                    st.success(f"✅ تم التجميع — Silhouette: {sil}")

                    # عرض أحجام المجموعات
                    sizes = km_result["cluster_sizes"]
                    sizes_df = pd.DataFrame([
                        {"المجموعة": k, "العدد": v["count"], "النسبة": f"{v['percentage']}%"}
                        for k, v in sizes.items()
                    ])
                    st.dataframe(sizes_df, use_container_width=True)

                    # رسم التجميع (أول عمودين)
                    result_df = km_result["result_df"]
                    if len(numeric_cols) >= 2:
                        fig_km = px.scatter(
                            result_df, x=numeric_cols[0], y=numeric_cols[1],
                            color=result_df["cluster"].astype(str),
                            title="التجميع على أول عمودين",
                            template="plotly_dark",
                            color_discrete_sequence=px.colors.qualitative.Set2,
                        )
                        fig_km.update_layout(
                            plot_bgcolor="rgba(0,0,0,0)",
                            paper_bgcolor="rgba(0,0,0,0)",
                        )
                        st.plotly_chart(fig_km, use_container_width=True)
                else:
                    st.error(km_result["error"])

            st.markdown("---")

            # Outlier Detection
            st.markdown("#### 🔍 كشف القيم الشاذة")
            method = st.selectbox("الطريقة:", ["iqr", "zscore"])

            if st.button("▶️ كشف القيم الشاذة"):
                out = detect_outliers(df, method=method)
                if "error" not in out:
                    st.info(f"إجمالي القيم الشاذة: **{out['total_outliers']}**")

                    out_data = []
                    for col, info in out.get("columns", {}).items():
                        out_data.append({
                            "العمود": col,
                            "الشاذة": info["count"],
                            "النسبة": f"{info['percentage']}%",
                        })
                    if out_data:
                        st.dataframe(pd.DataFrame(out_data), use_container_width=True)
                else:
                    st.error(out["error"])
        else:
            st.warning("محتاج عمودين رقميين على الأقل للتحليل المتقدم.")

else:
    # لو مفيش ملف مرفوع
    st.markdown("---")
    st.markdown("""
    ### 🚀 ابدأ هنا

    1. **ارفع ملف CSV** من القائمة الجانبية
    2. **استكشف البيانات** — شوف الإحصائيات والرسوم البيانية
    3. **درّب نموذج** — يدوي أو تلقائي
    4. **شوف النتائج** — مقاييس الأداء + رسوم بيانية تفاعلية

    #### 📌 ملفات تجريبية
    جرّب مع أي ملف CSV من [Kaggle](https://www.kaggle.com/datasets) أو أي بيانات عندك.
    """)

    # عرض صورة توضيحية
    st.info(
        "💡 **نصيحة**: لو عندك بيانات فيها عمود **هدف** (زي 'price' أو 'category')، "
        "النظام هيكتشف تلقائياً هل المهمة Classification ولا Regression."
    )
