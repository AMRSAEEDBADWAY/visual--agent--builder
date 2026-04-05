"""
ML Tools — أدوات تدريب نماذج تعلم الآلة.
دوال لتحميل البيانات، تدريب المصنّفات والانحدار، تقييم النماذج،
واختيار أفضل نموذج تلقائياً.

المسؤول: القائد (AMR)
"""

import json
import logging
import warnings
import numpy as np
import pandas as pd
from typing import Any, Optional, Union
from datetime import datetime

# scikit-learn imports
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    mean_squared_error, mean_absolute_error, r2_score,
    confusion_matrix, classification_report,
)

# المصنّفات (Classification)
from sklearn.ensemble import (
    RandomForestClassifier, GradientBoostingClassifier,
    RandomForestRegressor, GradientBoostingRegressor,
)
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression, Ridge, Lasso
from sklearn.svm import SVC, SVR
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor

warnings.filterwarnings("ignore")
logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════
# 1. تحميل البيانات — Load CSV Data
# ═══════════════════════════════════════════════════════════════

def load_csv_data(file_path_or_buffer, target_column: str = None,
                  test_size: float = 0.2, random_state: int = 42) -> dict:
    """
    تحميل بيانات CSV وتجهيزها للتدريب.

    الخطوات:
    1. قراءة الملف
    2. تحديد عمود الهدف (Target)
    3. فصل الميزات (X) عن الهدف (y)
    4. تشفير الأعمدة النصية
    5. تقسيم البيانات train/test

    Args:
        file_path_or_buffer: مسار الملف أو buffer (من Streamlit uploader).
        target_column: اسم عمود الهدف (لو None → آخر عمود).
        test_size: نسبة بيانات الاختبار (0.2 = 20%).
        random_state: للحصول على نتائج متكررة.

    Returns:
        dict مع X_train, X_test, y_train, y_test + معلومات.
    """
    # قراءة البيانات
    try:
        df = pd.read_csv(file_path_or_buffer)
    except Exception as e:
        return {"error": f"خطأ في قراءة الملف: {e}"}

    if df.empty:
        return {"error": "الملف فاضي — مفيش بيانات."}

    # تحديد عمود الهدف
    if target_column is None:
        target_column = df.columns[-1]
    elif target_column not in df.columns:
        return {"error": f"العمود '{target_column}' مش موجود. الأعمدة المتاحة: {list(df.columns)}"}

    # فصل الميزات عن الهدف
    X = df.drop(columns=[target_column])
    y = df[target_column]

    # تحديد نوع المهمة (Classification أو Regression)
    if y.dtype == "object" or y.nunique() <= 10:
        task_type = "classification"
    else:
        task_type = "regression"

    # تشفير الأعمدة النصية في X
    label_encoders = {}
    for col in X.select_dtypes(include=["object"]).columns:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        label_encoders[col] = le

    # تشفير y لو Classification
    target_encoder = None
    class_names = None
    if task_type == "classification" and y.dtype == "object":
        target_encoder = LabelEncoder()
        class_names = list(y.unique())
        y = pd.Series(target_encoder.fit_transform(y), name=target_column)

    # معالجة القيم الفارغة
    X = X.fillna(X.median(numeric_only=True))
    X = X.fillna(0)  # للأعمدة اللي مش رقمية

    # تقسيم البيانات
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state,
        stratify=y if task_type == "classification" and len(y.unique()) > 1 else None,
    )

    logger.info(f"✅ تم تحميل البيانات — {task_type} | Train: {len(X_train)}, Test: {len(X_test)}")
    return {
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "feature_names": list(X.columns),
        "target_column": target_column,
        "task_type": task_type,
        "class_names": class_names,
        "label_encoders": label_encoders,
        "target_encoder": target_encoder,
        "total_rows": len(df),
        "train_size": len(X_train),
        "test_size_count": len(X_test),
        "n_features": X.shape[1],
        "n_classes": int(y.nunique()) if task_type == "classification" else None,
    }


# ═══════════════════════════════════════════════════════════════
# 2. تدريب مصنّف — Train Classifier
# ═══════════════════════════════════════════════════════════════

CLASSIFIERS = {
    "random_forest": ("Random Forest", RandomForestClassifier),
    "gradient_boosting": ("Gradient Boosting", GradientBoostingClassifier),
    "decision_tree": ("Decision Tree", DecisionTreeClassifier),
    "logistic_regression": ("Logistic Regression", LogisticRegression),
    "svm": ("SVM", SVC),
    "knn": ("KNN", KNeighborsClassifier),
}


def train_classifier(X_train, y_train, model_name: str = "random_forest",
                     **params) -> dict:
    """
    تدريب نموذج تصنيف (Classification).

    النماذج المتاحة:
    - random_forest: الأشهر والأقوى للبيانات الجدولية
    - gradient_boosting: دقة عالية بس أبطأ
    - decision_tree: بسيط وسهل الفهم
    - logistic_regression: سريع للبيانات الخطية
    - svm: قوي للبيانات الصغيرة
    - knn: بسيط — يعتمد على الجيران الأقرب

    Args:
        X_train: بيانات التدريب (الميزات).
        y_train: بيانات التدريب (الهدف).
        model_name: اسم النموذج.
        **params: بارامترات إضافية للنموذج.

    Returns:
        dict مع النموذج المدرّب والمعلومات.
    """
    if model_name not in CLASSIFIERS:
        return {"error": f"النموذج '{model_name}' مش موجود. المتاح: {list(CLASSIFIERS.keys())}"}

    display_name, ModelClass = CLASSIFIERS[model_name]

    # بارامترات افتراضية حسب النموذج
    default_params = _get_default_params(model_name, "classification")
    default_params.update(params)

    try:
        start_time = datetime.now()
        model = ModelClass(**default_params)
        model.fit(X_train, y_train)
        training_time = (datetime.now() - start_time).total_seconds()

        # أهمية الميزات (لو النموذج بيدعمها)
        feature_importance = None
        if hasattr(model, "feature_importances_"):
            feature_importance = {
                name: round(float(imp), 4)
                for name, imp in zip(X_train.columns, model.feature_importances_)
            }
            # ترتيب تنازلي
            feature_importance = dict(
                sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
            )

        logger.info(f"✅ تم تدريب {display_name} في {training_time:.2f}s")
        return {
            "model": model,
            "model_name": model_name,
            "display_name": display_name,
            "training_time": round(training_time, 2),
            "feature_importance": feature_importance,
            "n_features": X_train.shape[1],
            "n_samples": len(X_train),
            "params": default_params,
        }

    except Exception as e:
        logger.error(f"❌ خطأ في تدريب {display_name}: {e}")
        return {"error": f"خطأ في التدريب: {e}"}


# ═══════════════════════════════════════════════════════════════
# 3. تدريب نموذج انحدار — Train Regressor
# ═══════════════════════════════════════════════════════════════

REGRESSORS = {
    "random_forest": ("Random Forest", RandomForestRegressor),
    "gradient_boosting": ("Gradient Boosting", GradientBoostingRegressor),
    "decision_tree": ("Decision Tree", DecisionTreeRegressor),
    "linear_regression": ("Linear Regression", LinearRegression),
    "ridge": ("Ridge Regression", Ridge),
    "lasso": ("Lasso Regression", Lasso),
    "svr": ("SVR", SVR),
    "knn": ("KNN", KNeighborsRegressor),
}


def train_regressor(X_train, y_train, model_name: str = "random_forest",
                    **params) -> dict:
    """
    تدريب نموذج انحدار (Regression).

    النماذج المتاحة:
    - random_forest, gradient_boosting, decision_tree
    - linear_regression, ridge, lasso
    - svr, knn

    Args:
        X_train: بيانات التدريب (الميزات).
        y_train: بيانات التدريب (الهدف).
        model_name: اسم النموذج.
        **params: بارامترات إضافية.

    Returns:
        dict مع النموذج المدرّب.
    """
    if model_name not in REGRESSORS:
        return {"error": f"النموذج '{model_name}' مش موجود. المتاح: {list(REGRESSORS.keys())}"}

    display_name, ModelClass = REGRESSORS[model_name]
    default_params = _get_default_params(model_name, "regression")
    default_params.update(params)

    try:
        start_time = datetime.now()
        model = ModelClass(**default_params)
        model.fit(X_train, y_train)
        training_time = (datetime.now() - start_time).total_seconds()

        feature_importance = None
        if hasattr(model, "feature_importances_"):
            feature_importance = {
                name: round(float(imp), 4)
                for name, imp in zip(X_train.columns, model.feature_importances_)
            }
            feature_importance = dict(
                sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
            )

        logger.info(f"✅ تم تدريب {display_name} (Regression) في {training_time:.2f}s")
        return {
            "model": model,
            "model_name": model_name,
            "display_name": display_name,
            "training_time": round(training_time, 2),
            "feature_importance": feature_importance,
            "n_features": X_train.shape[1],
            "n_samples": len(X_train),
            "params": default_params,
        }

    except Exception as e:
        logger.error(f"❌ خطأ في تدريب {display_name}: {e}")
        return {"error": f"خطأ في التدريب: {e}"}


# ═══════════════════════════════════════════════════════════════
# 4. تقييم النموذج — Evaluate Model
# ═══════════════════════════════════════════════════════════════

def evaluate_model(model, X_test, y_test, task_type: str = "classification",
                   class_names: list = None) -> dict:
    """
    تقييم أداء النموذج على بيانات الاختبار.

    مقاييس التصنيف: Accuracy, Precision, Recall, F1, Confusion Matrix
    مقاييس الانحدار: MSE, RMSE, MAE, R²

    Args:
        model: النموذج المدرّب.
        X_test: بيانات الاختبار (الميزات).
        y_test: بيانات الاختبار (الهدف الحقيقي).
        task_type: 'classification' أو 'regression'.
        class_names: أسماء الفئات (للتصنيف).

    Returns:
        dict مع كل مقاييس الأداء.
    """
    try:
        y_pred = model.predict(X_test)
    except Exception as e:
        return {"error": f"خطأ في التنبؤ: {e}"}

    if task_type == "classification":
        # مقاييس التصنيف
        acc = round(float(accuracy_score(y_test, y_pred)), 4)
        prec = round(float(precision_score(y_test, y_pred, average="weighted", zero_division=0)), 4)
        rec = round(float(recall_score(y_test, y_pred, average="weighted", zero_division=0)), 4)
        f1 = round(float(f1_score(y_test, y_pred, average="weighted", zero_division=0)), 4)

        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred)
        cm_list = cm.tolist()

        # تقرير التصنيف
        report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)

        result = {
            "task_type": "classification",
            "accuracy": acc,
            "precision": prec,
            "recall": rec,
            "f1_score": f1,
            "confusion_matrix": cm_list,
            "classification_report": report,
            "predictions_sample": y_pred[:20].tolist(),
            "actual_sample": y_test.values[:20].tolist() if hasattr(y_test, 'values') else list(y_test[:20]),
            "test_size": len(X_test),
        }

        # تصنيف الجودة
        if acc >= 0.95:
            result["quality"] = "ممتاز 🌟"
        elif acc >= 0.85:
            result["quality"] = "جيد جداً ✅"
        elif acc >= 0.75:
            result["quality"] = "جيد 🟡"
        elif acc >= 0.60:
            result["quality"] = "مقبول 🟠"
        else:
            result["quality"] = "ضعيف 🔴"

        logger.info(f"📊 تقييم Classification — Accuracy: {acc} ({result['quality']})")
        return result

    else:
        # مقاييس الانحدار
        mse = round(float(mean_squared_error(y_test, y_pred)), 4)
        rmse = round(float(np.sqrt(mse)), 4)
        mae = round(float(mean_absolute_error(y_test, y_pred)), 4)
        r2 = round(float(r2_score(y_test, y_pred)), 4)

        result = {
            "task_type": "regression",
            "mse": mse,
            "rmse": rmse,
            "mae": mae,
            "r2_score": r2,
            "predictions_sample": y_pred[:20].tolist(),
            "actual_sample": y_test.values[:20].tolist() if hasattr(y_test, 'values') else list(y_test[:20]),
            "test_size": len(X_test),
        }

        if r2 >= 0.9:
            result["quality"] = "ممتاز 🌟"
        elif r2 >= 0.75:
            result["quality"] = "جيد جداً ✅"
        elif r2 >= 0.5:
            result["quality"] = "مقبول 🟡"
        else:
            result["quality"] = "ضعيف 🔴"

        logger.info(f"📊 تقييم Regression — R²: {r2} ({result['quality']})")
        return result


# ═══════════════════════════════════════════════════════════════
# 5. اختيار أفضل نموذج تلقائياً — Auto Select Model
# ═══════════════════════════════════════════════════════════════

def auto_select_model(X_train, y_train, X_test, y_test,
                      task_type: str = "classification") -> dict:
    """
    تجربة كل النماذج المتاحة واختيار الأفضل تلقائياً.

    بيجرّب كل نموذج، يقيّمه، ويرتبهم حسب الأداء.

    Args:
        X_train, y_train: بيانات التدريب.
        X_test, y_test: بيانات الاختبار.
        task_type: 'classification' أو 'regression'.

    Returns:
        dict مع ترتيب النماذج + أفضل نموذج.
    """
    if task_type == "classification":
        models_dict = CLASSIFIERS
        train_fn = train_classifier
        metric_key = "accuracy"
    else:
        models_dict = REGRESSORS
        train_fn = train_regressor
        metric_key = "r2_score"

    results = []

    for model_name in models_dict:
        try:
            # تدريب
            train_result = train_fn(X_train, y_train, model_name)
            if "error" in train_result:
                continue

            # تقييم
            eval_result = evaluate_model(
                train_result["model"], X_test, y_test, task_type
            )
            if "error" in eval_result:
                continue

            results.append({
                "model_name": model_name,
                "display_name": train_result["display_name"],
                "metric_value": eval_result.get(metric_key, 0),
                "training_time": train_result["training_time"],
                "evaluation": eval_result,
                "model": train_result["model"],
                "feature_importance": train_result.get("feature_importance"),
            })

        except Exception as e:
            logger.warning(f"⚠️ فشل {model_name}: {e}")
            continue

    if not results:
        return {"error": "فشل تدريب كل النماذج."}

    # ترتيب حسب الأداء (تنازلي)
    results.sort(key=lambda x: x["metric_value"], reverse=True)

    best = results[0]

    # ملخص الترتيب
    ranking = [
        {
            "rank": i + 1,
            "model": r["display_name"],
            metric_key: round(r["metric_value"], 4),
            "time": r["training_time"],
        }
        for i, r in enumerate(results)
    ]

    logger.info(f"🏆 أفضل نموذج: {best['display_name']} ({metric_key}: {best['metric_value']:.4f})")
    return {
        "best_model": best["model"],
        "best_model_name": best["display_name"],
        "best_score": round(best["metric_value"], 4),
        "best_evaluation": best["evaluation"],
        "best_feature_importance": best.get("feature_importance"),
        "ranking": ranking,
        "task_type": task_type,
        "metric_used": metric_key,
        "models_tested": len(results),
        "all_results": results,
    }


# ═══════════════════════════════════════════════════════════════
# دوال مساعدة
# ═══════════════════════════════════════════════════════════════

def _get_default_params(model_name: str, task_type: str) -> dict:
    """بارامترات افتراضية محسّنة لكل نموذج."""
    defaults = {
        "random_forest": {"n_estimators": 100, "max_depth": 12, "random_state": 42, "n_jobs": -1},
        "gradient_boosting": {"n_estimators": 100, "max_depth": 5, "learning_rate": 0.1, "random_state": 42},
        "decision_tree": {"max_depth": 10, "random_state": 42},
        "logistic_regression": {"max_iter": 1000, "random_state": 42},
        "linear_regression": {},
        "ridge": {"alpha": 1.0},
        "lasso": {"alpha": 1.0, "max_iter": 1000},
        "svm": {"kernel": "rbf", "max_iter": 1000, "random_state": 42},
        "svr": {"kernel": "rbf", "max_iter": 1000},
        "knn": {"n_neighbors": 5},
    }
    return defaults.get(model_name, {}).copy()


# ═══════════════════════════════════════════════════════════════
# اختبار سريع
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    from sklearn.datasets import load_iris, load_diabetes

    print("=" * 60)
    print("🧪 اختبار أدوات التدريب")
    print("=" * 60)

    # --- Classification Test ---
    print("\n📌 اختبار Classification (Iris):")
    iris = load_iris()
    X = pd.DataFrame(iris.data, columns=iris.feature_names)
    y = pd.Series(iris.target)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # تدريب Random Forest
    result = train_classifier(X_train, y_train, "random_forest")
    print(f"   ✅ تدريب: {result['display_name']} ({result['training_time']}s)")

    # تقييم
    eval_result = evaluate_model(result["model"], X_test, y_test, "classification")
    print(f"   📊 Accuracy: {eval_result['accuracy']} — {eval_result['quality']}")

    # Auto Select
    print("\n🔄 اختيار أفضل نموذج تلقائياً:")
    auto = auto_select_model(X_train, y_train, X_test, y_test, "classification")
    print(f"   🏆 الأفضل: {auto['best_model_name']} (Accuracy: {auto['best_score']})")
    for r in auto["ranking"]:
        print(f"      #{r['rank']} {r['model']}: {r['accuracy']}")

    # --- Regression Test ---
    print("\n📌 اختبار Regression (Diabetes):")
    diabetes = load_diabetes()
    X_r = pd.DataFrame(diabetes.data, columns=diabetes.feature_names)
    y_r = pd.Series(diabetes.target)

    X_train_r, X_test_r, y_train_r, y_test_r = train_test_split(X_r, y_r, test_size=0.2, random_state=42)

    result_r = train_regressor(X_train_r, y_train_r, "random_forest")
    eval_r = evaluate_model(result_r["model"], X_test_r, y_test_r, "regression")
    print(f"   📊 R²: {eval_r['r2_score']} — {eval_r['quality']}")

    print("\n✅✅ كل اختبارات ML نجحت!")
