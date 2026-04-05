import bcrypt
import uuid
import secrets
from typing import Optional, Dict, Any
from core.database import (
    create_user,
    get_user_by_username,
    update_session_token,
    get_user_by_session_token,
    update_password,
    get_security_question,
)

# ============================================================
# دوال التشفير الأساسية
# ============================================================

def hash_password(password: str) -> str:
    """تشفير bcrypt مناسب للكلمات السرية وإجابات أسئلة الأمان."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False

# ============================================================
# تسجيل المستخدمين
# ============================================================

SECURITY_QUESTIONS = [
    "ما اسم أول مدرسة التحقت بها؟",
    "ما اسم حيوانك الأليف الأول؟",
    "ما اسم مدينة مولدك؟",
    "ما هو طبقك المفضل؟",
    "ما اسم أفضل صديق في طفولتك؟",
    "ما هو اسم والدتك قبل الزواج؟",
]

def register_user(username: str, email: str, password: str,
                  security_question: str = "", security_answer: str = "") -> Dict[str, Any]:
    """إنشاء مستخدم جديد مع سؤال الأمان."""
    existing_user = get_user_by_username(username)
    if existing_user:
        return {"success": False, "error": "اسم المستخدم موجود مسبقاً."}

    user_id      = str(uuid.uuid4())
    hashed_pw    = hash_password(password)
    hashed_ans   = hash_password(security_answer.strip().lower()) if security_answer else ""

    try:
        create_user(
            user_id=user_id, username=username, email=email,
            password_hash=hashed_pw,
            security_question=security_question,
            security_answer_hash=hashed_ans,
        )
        return {"success": True, "user_id": user_id}
    except Exception as e:
        return {"success": False, "error": str(e)}

# ============================================================
# تسجيل الدخول والجلسات
# ============================================================

def authenticate_user(username: str, password: str) -> Dict[str, Any]:
    user = get_user_by_username(username)
    if not user:
        return {"success": False, "error": "اسم المستخدم غير صحيح."}

    if verify_password(password, user['password_hash']):
        session_token = secrets.token_hex(32)
        update_session_token(user['id'], session_token)
        return {
            "success": True,
            "user_id": user['id'],
            "username": user['username'],
            "role": user['role'],
            "session_token": session_token,
        }
    return {"success": False, "error": "كلمة المرور غير صحيحة."}

def verify_session(token: str) -> Optional[Dict[str, Any]]:
    user = get_user_by_session_token(token)
    if user:
        return {"user_id": user['id'], "username": user['username'], "role": user['role']}
    return None

def logout_user(user_id: str):
    update_session_token(user_id, None)

# ============================================================
# إعادة تعيين كلمة المرور — سؤال الأمان
# ============================================================

def get_user_security_question(username: str) -> Dict[str, Any]:
    """إرجاع سؤال الأمان المرتبط بالمستخدم."""
    user = get_user_by_username(username)
    if not user:
        return {"success": False, "error": "اسم المستخدم غير صحيح."}

    question, answer_hash = get_security_question(username)
    if not question or not answer_hash:
        return {"success": False, "error": "لم يتم ضبط سؤال أمان لهذا الحساب. تواصل مع المسؤول."}

    return {"success": True, "question": question}

def reset_password_with_security(username: str, security_answer: str,
                                  new_password: str) -> Dict[str, Any]:
    """
    إعادة تعيين كلمة المرور بعد التحقق من إجابة سؤال الأمان.
    الإجابة تُقارن بعد تحويلها لحروف صغيرة وإزالة المسافات الزائدة.
    """
    _, answer_hash = get_security_question(username)
    if not answer_hash:
        return {"success": False, "error": "لا يوجد سؤال أمان مضبوط لهذا الحساب."}

    if not verify_password(security_answer.strip().lower(), answer_hash):
        return {"success": False, "error": "إجابة سؤال الأمان غير صحيحة."}

    hashed_pw = hash_password(new_password)
    try:
        update_password(username, hashed_pw)
        return {"success": True, "message": "تم تغيير كلمة المرور بنجاح! 🎉"}
    except Exception as e:
        return {"success": False, "error": str(e)}
