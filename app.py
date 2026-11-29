import streamlit as st
import pandas as pd
import sqlite3
import hashlib

# ==========================================
# 1. إعدادات الصفحة الأساسية
# ==========================================
st.set_page_config(
    page_title="نظام إدارة المطعم",
    page_icon="🥐",
    layout="centered" # مناسبة للموبايل والكمبيوتر
)

# ==========================================
# 2. دالة تشفير كلمات المرور
# ==========================================
def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

# ==========================================
# 3. إعداد قاعدة البيانات (المستخدمين)
# ==========================================
def init_db():
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    # إنشاء جدول المستخدمين
    c.execute('''
        CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY,
            password TEXT,
            role TEXT
        )
    ''')
    
    # إضافة المدير الافتراضي إذا لم يكن موجوداً
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users VALUES (?,?,?)", 
                  ('admin', make_hashes('admin123'), 'مدير'))
        # إضافة كاشير افتراضي
        c.execute("INSERT INTO users VALUES (?,?,?)", 
                  ('cashier', make_hashes('123456'), 'كاشير'))
        # إضافة محاسب افتراضي
        c.execute("INSERT INTO users VALUES (?,?,?)", 
                  ('accountant', make_hashes('123456'), 'محاسب'))
    conn.commit()
    conn.close()

# تشغيل إعداد قاعدة البيانات عند بدء التطبيق
init_db()

# ==========================================
# 4. دالة التحقق من تسجيل الدخول
# ==========================================
def login_user(username, password):
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    hashed_pw = make_hashes(password)
    c.execute("SELECT role FROM users WHERE username=? AND password=?", (username, hashed_pw))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

# ==========================================
# 5. صفحة تسجيل الدخول
# ==========================================
def show_login_page():
    # إخفاء القائمة الجانبية في صفحة الدخول
    st.markdown("""
        <style>
            [data-testid="stSidebar"] {display: none;}
            .stApp { background-color: #f4f4f9; }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("<h1 style='text-align: center; color: #d32f2f;'>🥐 مطاعم العدنان التركي</h1>", unsafe_allow_html=True)
    st.markdown("<h4 style='text-align: center;'>نظام إدارة المبيعات والمحاسبة</h4>", unsafe_allow_html=True)
    st.write("---")

    # نموذج تسجيل الدخول
    with st.form("login_form"):
        username = st.text_input("👤 اسم المستخدم")
        password = st.text_input("🔒 كلمة المرور", type="password")
        submit = st.form_submit_button("تسجيل الدخول", use_container_width=True)

        if submit:
            role = login_user(username, password)
            if role:
                # حفظ بيانات المستخدم في الجلسة
                st.session_state['logged_in'] = True
                st.session_state['username'] = username
                st.session_state['role'] = role
                st.rerun() # إعادة تحميل الصفحة للدخول للنظام
            else:
                st.error("❌ اسم المستخدم أو كلمة المرور غير صحيحة")

# ==========================================
# 6. الشاشة الرئيسية (بعد الدخول)
# ==========================================
def show_main_app():
    role = st.session_state['role']
    username = st.session_state['username']

    # القائمة الجانبية
    with st.sidebar:
        st.markdown(f"### مرحباً، {username} 👋")
        st.markdown(f"**الصلاحية:** {role}")
        st.write("---")
        
        # زر تسجيل الخروج
        if st.button("🚪 تسجيل الخروج", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    st.title("🏠 الشاشة الرئيسية")
    
    # عرض الأزرار بناءً على الصلاحية
    if role == "مدير":
        st.success("أنت مسجل كـ **مدير**. لديك صلاحية الوصول لكل شيء.")
        st.subheader("الصلاحيات المتاحة لك:")
        st.info("- إدارة المنيو\n- المبيعات\n- المشتريات\n- المصروفات\n- الرواتب\n- التقارير\n- إدارة المستخدمين")

    elif role == "كاشير":
        st.info("أنت مسجل كـ **كاشير**. يمكنك تسجيل المبيعات فقط.")
        st.subheader("الصلاحيات المتاحة لك:")
        st.warning("- شاشة المبيعات\n- عرض المنيو")

    elif role == "محاسب":
        st.info("أنت مسجل كـ **محاسب**. يمكنك إدارة الحسابات والتقارير.")
        st.subheader("الصلاحيات المتاحة لك:")
        st.warning("- المشتريات\n- المصروفات\n- الرواتب\n- التقارير المالية")

# ==========================================
# 7. إدارة حالة التطبيق (Routing)
# ==========================================
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if st.session_state['logged_in']:
    show_main_app()
else:
    show_login_page()