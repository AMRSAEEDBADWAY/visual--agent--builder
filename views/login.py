import streamlit as st
from streamlit_cookies_controller import CookieController
from core.auth import authenticate_user, register_user

# Custom CSS for Glassmorphism & Animations
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(-45deg, #0d0e15, #161824, #1a1525, #241623);
        background-size: 400% 400%;
        animation: gradientBG 15s ease infinite;
        color: white;
    }
    @keyframes gradientBG {
        0% {background-position: 0% 50%;}
        50% {background-position: 100% 50%;}
        100% {background-position: 0% 50%;}
    }
    .glass-container {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 40px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        text-align: center;
        animation: fadeIn 1s ease-out;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    h1 {
        color: #ffffff !important;
        font-family: 'Cairo', sans-serif;
        font-weight: 700;
        margin-bottom: 5px;
    }
    h4 {
        color: #b0b5c1 !important;
        font-weight: 300;
        margin-bottom: 30px;
    }
    .stButton>button {
        width: 100%;
        border-radius: 12px;
        background: linear-gradient(90deg, #6C5CE7, #a29bfe);
        color: white;
        border: none;
        padding: 12px;
        font-size: 16px;
        font-weight: bold;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(108, 92, 231, 0.4);
        color: white;
    }
    div[data-baseweb="input"] {
        border-radius: 10px !important;
        background-color: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
    }
</style>
""", unsafe_allow_html=True)

if 'controller' not in st.session_state:
    st.session_state.controller = CookieController()

st.markdown('<div class="glass-container">', unsafe_allow_html=True)
st.markdown("<h1 style='text-align: center;'>🌟 Visual Agent Builder</h1>", unsafe_allow_html=True)
st.markdown("<h4 style='text-align: center;'>منصة بناء روبوتات الذكاء الاصطناعي</h4>", unsafe_allow_html=True)

# Tabs for login/register
tab1, tab2, tab3 = st.tabs(["تسجيل الدخول", "حساب جديد", "نسيت كلمة المرور"])

with tab1:
    st.markdown("<br>", unsafe_allow_html=True)
    login_user = st.text_input("اسم المستخدم", key="login_user")
    login_pass = st.text_input("كلمة المرور", type="password", key="login_pass")
    
    if st.button("دخول 🚀"):
        if login_user and login_pass:
            from core.auth import authenticate_user
            res = authenticate_user(login_user, login_pass)
            if res['success']:
                st.session_state['user_id'] = res['user_id']
                st.session_state['username'] = res['username']
                st.session_state['role'] = res['role']
                st.session_state.controller.set('vab_session', res['session_token'])
                st.success("تم تسجيل الدخول بنجاح!")
                st.rerun()
            else:
                st.error(res['error'])
        else:
            st.warning("الرجاء إدخال اسم المستخدم وكلمة المرور.")

with tab2:
    st.markdown("<br>", unsafe_allow_html=True)
    from core.auth import SECURITY_QUESTIONS

    reg_user  = st.text_input("اسم المستخدم", key="reg_user")
    reg_email = st.text_input("البريد الإلكتروني", key="reg_email")
    reg_pass  = st.text_input("كلمة المرور", type="password", key="reg_pass")
    reg_pass2 = st.text_input("تأكيد كلمة المرور", type="password", key="reg_pass2")

    st.markdown("---")
    st.markdown("##### 🔐 سؤال الأمان (لاستعادة الحساب)")
    reg_question = st.selectbox("اختر سؤال الأمان", SECURITY_QUESTIONS, key="reg_question")
    reg_answer   = st.text_input("إجابة سؤال الأمان", key="reg_answer",
                                 placeholder="ستُخزَّن بشكل مشفر")

    if st.button("إنشاء حساب ✨", use_container_width=True):
        if not (reg_user and reg_email and reg_pass and reg_answer):
            st.warning("الرجاء تعبئة جميع الحقول بما فيها سؤال الأمان.")
        elif reg_pass != reg_pass2:
            st.error("كلمات المرور غير متطابقة.")
        elif len(reg_pass) < 8:
            st.warning("كلمة المرور يجب أن تكون 8 أحرف على الأقل.")
        else:
            res = register_user(reg_user, reg_email, reg_pass,
                                security_question=reg_question,
                                security_answer=reg_answer)
            if res.get('success'):
                st.success("✅ تم إنشاء حسابك! يمكنك الآن تسجيل الدخول.")
            else:
                st.error(res.get('error'))

with tab3:
    st.markdown("<br>", unsafe_allow_html=True)
    from core.auth import get_user_security_question, reset_password_with_security

    # تهيئة الحالة
    if "sq_step" not in st.session_state:
        st.session_state.sq_step = 1
    if "sq_username" not in st.session_state:
        st.session_state.sq_username = ""
    if "sq_question" not in st.session_state:
        st.session_state.sq_question = ""

    # ── الخطوة 1: إدخال اسم المستخدم ──
    if st.session_state.sq_step == 1:
        st.markdown("#### 🔐 استعادة الحساب")
        st.info("أدخل اسم المستخدم لعرض سؤال الأمان.")

        sq_user = st.text_input("اسم المستخدم", key="sq_user_s1")

        if st.button("التالي ←", use_container_width=True):
            if not sq_user:
                st.warning("الرجاء إدخال اسم المستخدم.")
            else:
                res = get_user_security_question(sq_user)
                if res.get("success"):
                    st.session_state.sq_username = sq_user
                    st.session_state.sq_question = res["question"]
                    st.session_state.sq_step     = 2
                    st.rerun()
                else:
                    st.error(res.get("error"))

    # ── الخطوة 2: الإجابة وتعيين كلمة مرور جديدة ──
    elif st.session_state.sq_step == 2:
        st.markdown("#### 🛡️ سؤال الأمان")

        st.markdown(f"""
        <div style='background: rgba(108,92,231,0.12); border: 1px solid rgba(108,92,231,0.4);
                    border-radius: 12px; padding: 16px 20px; margin-bottom: 16px; text-align: center;'>
            <p style='color:#a29bfe; font-size: 15px; margin: 0;'>❓ {st.session_state.sq_question}</p>
        </div>
        """, unsafe_allow_html=True)

        sq_answer   = st.text_input("إجابة سؤال الأمان", key="sq_answer_s2",
                                    placeholder="أدخل إجابتك...")
        new_pass    = st.text_input("كلمة المرور الجديدة", type="password", key="sq_new_pass")
        new_pass2   = st.text_input("تأكيد كلمة المرور", type="password", key="sq_new_pass2")

        col_back, col_save = st.columns(2)
        with col_back:
            if st.button("← رجوع", use_container_width=True):
                st.session_state.sq_step     = 1
                st.session_state.sq_username = ""
                st.session_state.sq_question = ""
                st.rerun()
        with col_save:
            if st.button("تغيير كلمة المرور 🔑", use_container_width=True):
                if not sq_answer or not new_pass or not new_pass2:
                    st.warning("الرجاء تعبئة جميع الحقول.")
                elif new_pass != new_pass2:
                    st.error("كلمتا المرور غير متطابقين.")
                elif len(new_pass) < 8:
                    st.warning("كلمة المرور يجب أن تكون 8 أحرف على الأقل.")
                else:
                    res = reset_password_with_security(
                        st.session_state.sq_username, sq_answer, new_pass
                    )
                    if res.get("success"):
                        st.success(res.get("message") + " سجّل دخولك الآن.")
                        st.session_state.sq_step     = 1
                        st.session_state.sq_username = ""
                        st.session_state.sq_question = ""
                    else:
                        st.error(res.get("error"))
                
st.markdown('</div>', unsafe_allow_html=True)
