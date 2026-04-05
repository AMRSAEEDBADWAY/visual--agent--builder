"""
Data Tools — أدوات تحليل البيانات (مشابهة لبرنامج Orange).
6 دوال مستقلة، كل واحدة تاخد DataFrame وترجّع نتيجة.

المسؤول: القائد (AMR)
"""

import json
import logging
import numpy as np
import pandas as pd
from typing import Any, Optional, Union

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════
# 1. وصف البيانات — Describe Data
# ═══════════════════════════════════════════════════════════════

def describe_data(df: pd.DataFrame) -> dict:
    """
    وصف شامل للبيانات — زي لما تفتح ملف في Orange وتشوف الملخص.

    يرجّع:
    - عدد الصفوف والأعمدة
    - أنواع الأعمدة (رقمي / نصي / تاريخ)
    - إحصائيات لكل عمود رقمي (المتوسط، الانحراف، أصغر/أكبر قيمة)
    - عدد القيم الفارغة (Missing Values) في كل عمود
    - عدد القيم الفريدة (Unique Values) في كل عمود

    Args:
        df: جدول البيانات (Pandas DataFrame).

    Returns:
        dict مع كل الإحصائيات.
    """
    if df.empty:
        return {"error": "الجدول فاضي — مفيش بيانات للتحليل."}

    # معلومات عامة
    info = {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns),
        "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2),
    }

    # تصنيف الأعمدة
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    text_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
    date_cols = df.select_dtypes(include=["datetime"]).columns.tolist()
    bool_cols = df.select_dtypes(include=["bool"]).columns.tolist()

    info["column_types"] = {
        "numeric": numeric_cols,
        "text": text_cols,
        "datetime": date_cols,
        "boolean": bool_cols,
    }

    # إحصائيات الأعمدة الرقمية
    numeric_stats = {}
    for col in numeric_cols:
        series = df[col].dropna()
        if len(series) == 0:
            continue
        numeric_stats[col] = {
            "mean": round(float(series.mean()), 4),
            "median": round(float(series.median()), 4),
            "std": round(float(series.std()), 4),
            "min": round(float(series.min()), 4),
            "max": round(float(series.max()), 4),
            "q25": round(float(series.quantile(0.25)), 4),
            "q75": round(float(series.quantile(0.75)), 4),
        }
    info["numeric_stats"] = numeric_stats

    # القيم الفارغة
    missing = df.isnull().sum()
    info["missing_values"] = {
        col: int(count) for col, count in missing.items() if count > 0
    }
    info["total_missing"] = int(missing.sum())
    info["missing_percentage"] = round(missing.sum() / (len(df) * len(df.columns)) * 100, 2)

    # القيم الفريدة
    info["unique_counts"] = {
        col: int(df[col].nunique()) for col in df.columns
    }

    # العينة الأولى (أول 5 صفوف)
    info["sample"] = df.head(5).to_dict(orient="records")

    logger.info(f"✅ تم تحليل البيانات: {info['rows']} صف × {info['columns']} عمود")
    return info


# ═══════════════════════════════════════════════════════════════
# 2. كشف القيم الشاذة — Detect Outliers
# ═══════════════════════════════════════════════════════════════

def detect_outliers(df: pd.DataFrame, method: str = "iqr",
                    columns: list[str] = None, threshold: float = 1.5) -> dict:
    """
    كشف القيم الشاذة (Outliers) في البيانات الرقمية.

    الطرق المتاحة:
    - 'iqr': طريقة IQR (Interquartile Range) — القيمة شاذة لو خارج [Q1 - 1.5*IQR, Q3 + 1.5*IQR]
    - 'zscore': طريقة Z-Score — القيمة شاذة لو |z| > threshold (عادةً 3)

    Args:
        df: جدول البيانات.
        method: الطريقة المستخدمة ('iqr' أو 'zscore').
        columns: قائمة الأعمدة (لو None → كل الأعمدة الرقمية).
        threshold: حد الكشف (1.5 لـ IQR، 3 لـ Z-Score).

    Returns:
        dict مع عدد ومواقع القيم الشاذة لكل عمود.
    """
    if df.empty:
        return {"error": "الجدول فاضي."}

    # نحدد الأعمدة الرقمية
    if columns is None:
        columns = df.select_dtypes(include=[np.number]).columns.tolist()
    else:
        columns = [c for c in columns if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]

    if not columns:
        return {"error": "مفيش أعمدة رقمية للتحليل."}

    results = {}
    total_outliers = 0

    for col in columns:
        series = df[col].dropna()
        if len(series) == 0:
            continue

        if method == "zscore":
            # طريقة Z-Score
            # Z = (x - mean) / std
            # القيمة شاذة لو |Z| > threshold
            mean = series.mean()
            std = series.std()
            if std == 0:
                outlier_mask = pd.Series(False, index=series.index)
            else:
                z_scores = np.abs((series - mean) / std)
                outlier_mask = z_scores > threshold
        else:
            # طريقة IQR (الافتراضية)
            # IQR = Q3 - Q1
            # شاذة لو < Q1 - 1.5*IQR أو > Q3 + 1.5*IQR
            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - threshold * iqr
            upper_bound = q3 + threshold * iqr
            outlier_mask = (series < lower_bound) | (series > upper_bound)

        outlier_indices = series[outlier_mask].index.tolist()
        outlier_values = series[outlier_mask].values.tolist()

        count = int(outlier_mask.sum())
        total_outliers += count

        results[col] = {
            "count": count,
            "percentage": round(count / len(series) * 100, 2),
            "indices": outlier_indices[:20],  # أول 20 فقط
            "values": [round(v, 4) for v in outlier_values[:20]],
        }

        if method == "iqr":
            results[col]["bounds"] = {
                "lower": round(float(lower_bound), 4),
                "upper": round(float(upper_bound), 4),
            }

    logger.info(f"🔍 تم كشف {total_outliers} قيمة شاذة في {len(results)} عمود")
    return {
        "method": method,
        "threshold": threshold,
        "total_outliers": total_outliers,
        "columns": results,
    }


# ═══════════════════════════════════════════════════════════════
# 3. تحليل الارتباط — Correlation Analysis
# ═══════════════════════════════════════════════════════════════

def correlation_analysis(df: pd.DataFrame, method: str = "pearson",
                         min_correlation: float = 0.0) -> dict:
    """
    تحليل الارتباط بين الأعمدة الرقمية.

    الطرق:
    - 'pearson': ارتباط خطي (الأشهر)
    - 'spearman': ارتباط رتبي (أقوى مع العلاقات غير الخطية)
    - 'kendall': ارتباط Kendall

    Args:
        df: جدول البيانات.
        method: طريقة الارتباط.
        min_correlation: الحد الأدنى لعرض الارتباط (لتصفية الارتباطات الضعيفة).

    Returns:
        dict مع مصفوفة الارتباط وأقوى الارتباطات.
    """
    if df.empty:
        return {"error": "الجدول فاضي."}

    numeric_df = df.select_dtypes(include=[np.number])
    if numeric_df.shape[1] < 2:
        return {"error": "محتاج عمودين رقميين على الأقل."}

    # حساب مصفوفة الارتباط
    corr_matrix = numeric_df.corr(method=method)

    # تحويل المصفوفة لـ dict
    matrix_dict = {}
    for col in corr_matrix.columns:
        matrix_dict[col] = {
            c: round(float(v), 4)
            for c, v in corr_matrix[col].items()
        }

    # استخراج أقوى الارتباطات (مع تجنب ارتباط العمود مع نفسه)
    strong_pairs = []
    seen = set()
    for i, col1 in enumerate(corr_matrix.columns):
        for j, col2 in enumerate(corr_matrix.columns):
            if i >= j:  # نتجنب التكرار + نفسه
                continue
            value = abs(corr_matrix.iloc[i, j])
            if value >= min_correlation:
                pair_key = tuple(sorted([col1, col2]))
                if pair_key not in seen:
                    seen.add(pair_key)
                    strong_pairs.append({
                        "column_1": col1,
                        "column_2": col2,
                        "correlation": round(float(corr_matrix.iloc[i, j]), 4),
                        "abs_correlation": round(float(value), 4),
                        "strength": _classify_correlation(value),
                    })

    # ترتيب حسب القوة (تنازلي)
    strong_pairs.sort(key=lambda x: x["abs_correlation"], reverse=True)

    logger.info(f"📊 تم تحليل الارتباط — {len(strong_pairs)} زوج بارتباط ≥ {min_correlation}")
    return {
        "method": method,
        "matrix": matrix_dict,
        "strong_pairs": strong_pairs[:20],  # أقوى 20
        "columns_analyzed": list(corr_matrix.columns),
    }


def _classify_correlation(abs_value: float) -> str:
    """تصنيف قوة الارتباط."""
    if abs_value >= 0.9:
        return "قوي جداً 🔴"
    elif abs_value >= 0.7:
        return "قوي 🟠"
    elif abs_value >= 0.5:
        return "متوسط 🟡"
    elif abs_value >= 0.3:
        return "ضعيف 🟢"
    else:
        return "ضعيف جداً ⚪"


# ═══════════════════════════════════════════════════════════════
# 4. تطبيع البيانات — Normalize Data
# ═══════════════════════════════════════════════════════════════

def normalize_data(df: pd.DataFrame, method: str = "minmax",
                   columns: list[str] = None) -> dict:
    """
    تطبيع (Normalization) الأعمدة الرقمية.

    الطرق:
    - 'minmax': Min-Max Scaling → القيم تتحول للفترة [0, 1]
      الصيغة: (x - min) / (max - min)
    - 'zscore': Z-Score Standardization → المتوسط = 0، الانحراف = 1
      الصيغة: (x - mean) / std
    - 'robust': Robust Scaling → يستخدم IQR (أقل تأثراً بالقيم الشاذة)
      الصيغة: (x - median) / IQR

    Args:
        df: جدول البيانات.
        method: طريقة التطبيع.
        columns: الأعمدة المراد تطبيعها (لو None → كل الرقمية).

    Returns:
        dict مع الجدول المطبّع وبارامترات التطبيع.
    """
    if df.empty:
        return {"error": "الجدول فاضي."}

    result_df = df.copy()
    if columns is None:
        columns = df.select_dtypes(include=[np.number]).columns.tolist()
    else:
        columns = [c for c in columns if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]

    if not columns:
        return {"error": "مفيش أعمدة رقمية للتطبيع."}

    params = {}

    for col in columns:
        series = df[col].dropna()
        if len(series) == 0:
            continue

        if method == "zscore":
            mean = float(series.mean())
            std = float(series.std())
            if std == 0:
                result_df[col] = 0.0
            else:
                result_df[col] = (df[col] - mean) / std
            params[col] = {"mean": round(mean, 4), "std": round(std, 4)}

        elif method == "robust":
            median = float(series.median())
            q1 = float(series.quantile(0.25))
            q3 = float(series.quantile(0.75))
            iqr = q3 - q1
            if iqr == 0:
                result_df[col] = 0.0
            else:
                result_df[col] = (df[col] - median) / iqr
            params[col] = {"median": round(median, 4), "iqr": round(iqr, 4)}

        else:  # minmax (الافتراضي)
            min_val = float(series.min())
            max_val = float(series.max())
            range_val = max_val - min_val
            if range_val == 0:
                result_df[col] = 0.0
            else:
                result_df[col] = (df[col] - min_val) / range_val
            params[col] = {"min": round(min_val, 4), "max": round(max_val, 4)}

    logger.info(f"✅ تم تطبيع {len(columns)} عمود بطريقة {method}")
    return {
        "method": method,
        "normalized_df": result_df,
        "params": params,
        "columns_normalized": columns,
        "sample": result_df.head(5).to_dict(orient="records"),
    }


# ═══════════════════════════════════════════════════════════════
# 5. تحليل المكونات الرئيسية — PCA Analysis
# ═══════════════════════════════════════════════════════════════

def pca_analysis(df: pd.DataFrame, n_components: int = 2,
                 columns: list[str] = None) -> dict:
    """
    تحليل المكونات الرئيسية (PCA) — تقليل أبعاد البيانات.

    المبدأ:
    لو عندك 10 أعمدة رقمية، PCA بيكبسهم في 2-3 أعمدة جديدة
    مع الحفاظ على أكبر قدر من المعلومات.

    Args:
        df: جدول البيانات.
        n_components: عدد المكونات المطلوبة (عادةً 2 أو 3).
        columns: الأعمدة (لو None → كل الرقمية).

    Returns:
        dict مع بيانات PCA + نسبة التباين المفسّر.
    """
    from sklearn.decomposition import PCA
    from sklearn.preprocessing import StandardScaler

    if df.empty:
        return {"error": "الجدول فاضي."}

    if columns is None:
        columns = df.select_dtypes(include=[np.number]).columns.tolist()
    else:
        columns = [c for c in columns if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]

    if len(columns) < 2:
        return {"error": "محتاج عمودين رقميين على الأقل لـ PCA."}

    # تحضير البيانات — حذف الصفوف الفاضية + تطبيع
    clean_df = df[columns].dropna()
    if len(clean_df) < n_components:
        return {"error": f"عدد الصفوف ({len(clean_df)}) أقل من عدد المكونات ({n_components})."}

    # تطبيع البيانات أولاً (مهم جداً لـ PCA)
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(clean_df)

    # تطبيق PCA
    n_components = min(n_components, len(columns), len(clean_df))
    pca = PCA(n_components=n_components)
    transformed = pca.fit_transform(scaled_data)

    # نتائج
    component_names = [f"PC{i+1}" for i in range(n_components)]
    pca_df = pd.DataFrame(transformed, columns=component_names, index=clean_df.index)

    # نسبة التباين المفسّر
    explained = pca.explained_variance_ratio_
    cumulative = np.cumsum(explained)

    # أهمية كل عمود أصلي في كل مكوّن
    loadings = {}
    for i, pc_name in enumerate(component_names):
        loadings[pc_name] = {
            col: round(float(pca.components_[i][j]), 4)
            for j, col in enumerate(columns)
        }

    logger.info(f"✅ PCA: {len(columns)} عمود → {n_components} مكوّن | التباين المفسّر: {round(cumulative[-1]*100, 1)}%")
    return {
        "n_components": n_components,
        "pca_df": pca_df,
        "explained_variance": [round(float(v), 4) for v in explained],
        "cumulative_variance": [round(float(v), 4) for v in cumulative],
        "total_explained": round(float(cumulative[-1]) * 100, 2),
        "loadings": loadings,
        "original_columns": columns,
        "rows_used": len(clean_df),
        "sample": pca_df.head(5).to_dict(orient="records"),
    }


# ═══════════════════════════════════════════════════════════════
# 6. تجميع K-Means — K-Means Clustering
# ═══════════════════════════════════════════════════════════════

def kmeans_clustering(df: pd.DataFrame, n_clusters: int = 3,
                      columns: list[str] = None,
                      max_iter: int = 300) -> dict:
    """
    تجميع البيانات باستخدام K-Means — تقسيم الصفوف لمجموعات متشابهة.

    المبدأ:
    K-Means بيقسم البيانات لـ K مجموعة (clusters) بحيث
    كل صف يتبع أقرب مركز (centroid) ليه.

    Args:
        df: جدول البيانات.
        n_clusters: عدد المجموعات المطلوب.
        columns: الأعمدة (لو None → كل الرقمية).
        max_iter: الحد الأقصى للتكرارات.

    Returns:
        dict مع التصنيفات + مراكز المجموعات + تقييم الجودة.
    """
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler
    from sklearn.metrics import silhouette_score

    if df.empty:
        return {"error": "الجدول فاضي."}

    if columns is None:
        columns = df.select_dtypes(include=[np.number]).columns.tolist()
    else:
        columns = [c for c in columns if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]

    if len(columns) < 1:
        return {"error": "محتاج عمود رقمي واحد على الأقل."}

    # تحضير البيانات
    clean_df = df[columns].dropna()
    if len(clean_df) < n_clusters:
        return {"error": f"عدد الصفوف ({len(clean_df)}) أقل من عدد المجموعات ({n_clusters})."}

    # تطبيع
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(clean_df)

    # K-Means
    kmeans = KMeans(n_clusters=n_clusters, max_iter=max_iter, random_state=42, n_init=10)
    labels = kmeans.fit_predict(scaled_data)

    # إضافة التصنيف للجدول
    result_df = clean_df.copy()
    result_df["cluster"] = labels

    # مراكز المجموعات (في المقياس الأصلي)
    centers_scaled = kmeans.cluster_centers_
    centers_original = scaler.inverse_transform(centers_scaled)
    centers = {}
    for i in range(n_clusters):
        centers[f"مجموعة_{i}"] = {
            col: round(float(centers_original[i][j]), 4)
            for j, col in enumerate(columns)
        }

    # حجم كل مجموعة
    cluster_sizes = {}
    for i in range(n_clusters):
        count = int((labels == i).sum())
        cluster_sizes[f"مجموعة_{i}"] = {
            "count": count,
            "percentage": round(count / len(labels) * 100, 1),
        }

    # جودة التجميع (Silhouette Score)
    sil_score = None
    if n_clusters > 1 and len(clean_df) > n_clusters:
        try:
            sil_score = round(float(silhouette_score(scaled_data, labels)), 4)
        except Exception:
            sil_score = None

    # Inertia — مجموع المسافات المربعة لأقرب مركز
    inertia = round(float(kmeans.inertia_), 4)

    logger.info(f"✅ K-Means: {len(clean_df)} صف → {n_clusters} مجموعة | Silhouette: {sil_score}")
    return {
        "n_clusters": n_clusters,
        "labels": labels.tolist(),
        "result_df": result_df,
        "centers": centers,
        "cluster_sizes": cluster_sizes,
        "silhouette_score": sil_score,
        "inertia": inertia,
        "columns_used": columns,
        "rows_used": len(clean_df),
        "iterations": kmeans.n_iter_,
    }


# ═══════════════════════════════════════════════════════════════
# أدوات مساعدة إضافية
# ═══════════════════════════════════════════════════════════════

def auto_analyze(df: pd.DataFrame) -> dict:
    """
    تحليل تلقائي شامل — يجمع كل التحليلات في تقرير واحد.
    مفيد للمستخدم اللي عايز نظرة سريعة على بياناته.
    """
    report = {
        "description": describe_data(df),
        "outliers": detect_outliers(df),
        "correlations": correlation_analysis(df, min_correlation=0.5),
    }

    # PCA لو فيه أكتر من 3 أعمدة رقمية
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if len(numeric_cols) >= 3:
        report["pca"] = pca_analysis(df, n_components=2)

    return report


# ═══════════════════════════════════════════════════════════════
# اختبار سريع
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 60)
    print("🧪 اختبار أدوات تحليل البيانات")
    print("=" * 60)

    # إنشاء بيانات وهمية
    np.random.seed(42)
    n = 100
    test_df = pd.DataFrame({
        "العمر": np.random.randint(18, 65, n),
        "الراتب": np.random.normal(5000, 1500, n).round(2),
        "الخبرة": np.random.randint(0, 25, n),
        "التقييم": np.random.uniform(1, 10, n).round(1),
        "القسم": np.random.choice(["هندسة", "تسويق", "مبيعات", "إدارة"], n),
    })
    # إضافة قيم شاذة
    test_df.loc[0, "الراتب"] = 50000  # قيمة شاذة
    test_df.loc[1, "الراتب"] = -1000  # قيمة شاذة

    # 1. وصف البيانات
    print("\n1️⃣ وصف البيانات:")
    desc = describe_data(test_df)
    print(f"   الصفوف: {desc['rows']}, الأعمدة: {desc['columns']}")
    print(f"   القيم الفارغة: {desc['total_missing']}")
    print(f"   ✅ نجح!")

    # 2. كشف القيم الشاذة
    print("\n2️⃣ كشف القيم الشاذة:")
    outliers = detect_outliers(test_df)
    print(f"   إجمالي الشاذة: {outliers['total_outliers']}")
    print(f"   ✅ نجح!")

    # 3. تحليل الارتباط
    print("\n3️⃣ تحليل الارتباط:")
    corr = correlation_analysis(test_df)
    print(f"   أقوى زوج: {corr['strong_pairs'][0] if corr['strong_pairs'] else 'لا يوجد'}")
    print(f"   ✅ نجح!")

    # 4. التطبيع
    print("\n4️⃣ تطبيع البيانات:")
    norm = normalize_data(test_df, method="minmax")
    print(f"   الأعمدة المطبّعة: {norm['columns_normalized']}")
    print(f"   ✅ نجح!")

    # 5. PCA
    print("\n5️⃣ تحليل PCA:")
    pca_result = pca_analysis(test_df, n_components=2)
    print(f"   التباين المفسّر: {pca_result['total_explained']}%")
    print(f"   ✅ نجح!")

    # 6. K-Means
    print("\n6️⃣ تجميع K-Means:")
    km = kmeans_clustering(test_df, n_clusters=3)
    print(f"   أحجام المجموعات: {km['cluster_sizes']}")
    print(f"   Silhouette: {km['silhouette_score']}")
    print(f"   ✅ نجح!")

    print("\n✅✅ كل الاختبارات نجحت!")
