import os
import sys
import subprocess
import socket
import time
import webbrowser

# استخدام 127.0.0.1 يتفادى تعارض IPv6 (::1) مع قارئ localhost على ويندوز
LOCAL_HOST = "127.0.0.1"


def is_port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex((LOCAL_HOST, port)) == 0

def get_python_exe():
    """تحديد مسار مفسر البايثون في مجلد venv_win"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # مسار بايثون الافتراضي على ويندوز داخل البيئة الافتراضية
    python_exe = os.path.join(base_dir, "venv_win", "Scripts", "python.exe")
        
    if os.path.exists(python_exe):
        return python_exe
    
    # إذا لم يوجد، نستخدم مفسر النظام (للحالات الاستثنائية)
    return sys.executable

def run():
    print("==========================================")
    print("  Visual Agent Builder - Professional Runner")
    print("==========================================")
    
    # التأكد من التواجد في المجلد الصحيح
    project_root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_root)
    
    # التحقق مما إذا كان السيرفر يعمل بالفعل
    if is_port_in_use(8501):
        print("[INFO] Server is already running. Opening browser...")
        webbrowser.open(f"http://{LOCAL_HOST}:8501")
        return

    python_exe = get_python_exe()
    print(f"[INFO] Using Python: {python_exe}")
    print("[INFO] Starting the Streamlit server...")
    
    # تشغيل السيرفر
    # ملاحظة: نستخدم --browser.gatherUsageStats false لسرعة البدء
    # كما نستخدم --server.port 8501 لضمان البورت
    cmd = [
        python_exe,
        "-m",
        "streamlit",
        "run",
        "app.py",
        "--browser.gatherUsageStats",
        "false",
        "--server.port",
        "8501",
        "--server.address",
        LOCAL_HOST,
        "--browser.serverAddress",
        LOCAL_HOST,
        "--server.headless",
        "false",
    ]
    
    try:
        # تشغيل العملية مع توجيه المخرجات للنافذة الحالية
        # نستخدم Popen مع shell=True على ويندوز أحياناً لتحسين التوافق
        # لكن هنا سنكتفي بالتأكد من المخرجات
        process = subprocess.Popen(cmd, stdout=sys.stdout, stderr=sys.stderr)
        
        # الانتظار قليلاً لتأكد البدء ثم التحقق
        time.sleep(3)
        if is_port_in_use(8501):
            print("\n[SUCCESS] Server started successfully!")
            print(f"[INFO] Application is available at: http://{LOCAL_HOST}:8501")
        else:
            print("\n[WARN] Server failed to start on port 8501.")
            print("[HELP] Please check if another program is using the port or check the errors above.")
            
        process.wait()
    except Exception as e:
        print(f"\n❌ حدث خطأ غير متوقع: {e}")
        import traceback
        traceback.print_exc()
        input("اضغط Enter للإغلاق...")

if __name__ == "__main__":
    run()

