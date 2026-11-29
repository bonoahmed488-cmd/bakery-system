import streamlit as st
import pandas as pd
import sqlite3
import hashlib

# ==========================================
# 1. إعدادات الصفحة الأساسية
# ==========================================
st.set_page_config(
    page_title="فطاير جمعية العدان التركي",
    page_icon="🥐",
    layout="centered"
)

# ==========================================
# 2. دالة تشفير كلمات المرور
# ==========================================
def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

# ==========================================
# 3. إعداد قاعدة البيانات
# ==========================================
def init_db():
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    
    # جدول المستخدمين
    c.execute('''CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY, password TEXT, role TEXT)''')
    
    # إضافة المستخدمين الافتراضيين
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users VALUES (?,?,?)", ('admin', make_hashes('admin123'), 'مدير'))
        c.execute("INSERT INTO users VALUES (?,?,?)", ('cashier', make_hashes('123456'), 'كاشير'))
        c.execute("INSERT INTO users VALUES (?,?,?)", ('accountant', make_hashes('123456'), 'محاسب'))
    
    # جدول المبيعات
    c.execute('''CREATE TABLE IF NOT EXISTS sales(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, item TEXT, price REAL, qty INTEGER, total REAL, user TEXT)''')
    
    # جدول المشتريات
    c.execute('''CREATE TABLE IF NOT EXISTS purchases(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, item TEXT, qty REAL, price REAL, total REAL)''')

    # جدول المصروفات
    c.execute('''CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, category TEXT, amount REAL, notes TEXT)''')

    # جدول الرواتب
    c.execute('''CREATE TABLE IF NOT EXISTS salaries(
            id INTEGER PRIMARY KEY AUTOINCREMENT, month TEXT, employee TEXT, basic REAL, allowances REAL, deductions REAL, net REAL)''')

    conn.commit()
    conn.close()

init_db()

# ==========================================
# 4. دالة التحقق من تسجيل الدخول
# ==========================================
def login_user(username, password):
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    c.execute("SELECT role FROM users WHERE username=? AND password=?", (username, make_hashes(password)))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

# ==========================================
# 5. صفحة تسجيل الدخول
# ==========================================
def show_login_page():
    st.markdown("""
        <style>
            [data-testid="stSidebar"] {display: none;}
            .stApp { background-color: #f4f4f9; }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("<h1 style='text-align: center; color: #d32f2f;'>🥐 فطاير جمعية العدان التركي</h1>", unsafe_allow_html=True)
    st.markdown("<h4 style='text-align: center;'>نظام إدارة المبيعات والمحاسبة</h4>", unsafe_allow_html=True)
    st.write("---")

    with st.form("login_form"):
        username = st.text_input("👤 اسم المستخدم")
        password = st.text_input("🔒 كلمة المرور", type="password")
        submit = st.form_submit_button("تسجيل الدخول", use_container_width=True)

        if submit:
            role = login_user(username, password)
            if role:
                st.session_state['logged_in'] = True
                st.session_state['username'] = username
                st.session_state['role'] = role
                st.rerun()
            else:
                st.error("❌ اسم المستخدم أو كلمة المرور غير صحيحة")

# ==========================================
# 6. شاشة المبيعات (الكاشير)
# ==========================================
def show_sales():
    st.title("🧾 شاشة المبيعات (الكاشير)")
    
    # المنيو
    menu = {
        "فطائر": ["فطيرة جبن", "فطيرة زعتر", "فطيرة لحمة", "فطيرة سبانخ", "فطيرة دجاج", "فطيرة بيتزا"],
        "معجنات": ["كرواسون", "معجنات جبن", "معجنات نوتيلا"],
        "مشروبات": ["شاي", "قهوة", "بيبسي", "مياه"]
    }
    
    with st.form("sales_form"):
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("الفئة:", list(menu.keys()))
        with col2:
            item = st.selectbox("الصنف:", menu[category])
            
        price = st.number_input("السعر (د.ك):", min_value=0.050, value=0.350, step=0.050)
        qty = st.number_input("الكمية:", min_value=1, value=1, step=1)
        
        if st.form_submit_button("➕ تسجيل البيع", use_container_width=True):
            total = price * qty
            conn = sqlite3.connect('restaurant.db')
            c = conn.cursor()
            c.execute("INSERT INTO sales (date, item, price, qty, total, user) VALUES (date('now'), ?, ?, ?, ?, ?)",
                      (item, price, qty, total, st.session_state['username']))
            conn.commit()
            conn.close()
            st.success(f"تم تسجيل بيع {qty} من {item} بإجمالي {total:.3f} د.ك")

    st.write("---")
    st.subheader("آخر المبيعات")
    conn = sqlite3.connect('restaurant.db')
    df = pd.read_sql_query("SELECT date as 'التاريخ', item as 'الصنف', price as 'السعر', qty as 'الكمية', total as 'الإجمالي' FROM sales ORDER BY id DESC LIMIT 10", conn)
    st.dataframe(df, use_container_width=True)
    conn.close()

# ==========================================
# 7. الشاشة الرئيسية وإدارة الصلاحيات
# ==========================================
def show_main_app():
    role = st.session_state['role']
    
    with st.sidebar:
        st.markdown(f"### مرحباً، {st.session_state['username']} 👋")
        st.markdown(f"**الصلاحية:** {role}")
        st.write("---")
        
        # أزرار التنقل (تظهر حسب الصلاحية)
        if role == "مدير":
            page = st.radio("انتقل إلى:", ["الرئيسية", "المبيعات", "المشتريات", "المصروفات", "الرواتب"])
        elif role == "كاشير":
            page = st.radio("انتقل إلى:", ["المبيعات"])
        elif role == "محاسب":
            page = st.radio("انتقل إلى:", ["المشتريات", "المصروفات", "الرواتب"])
        else:
            page = "الرئيسية"
            
        st.write("---")
        if st.button("🚪 تسجيل الخروج", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    # عرض الشاشة المطلوبة
    if page == "الرئيسية" or page is None:
        st.title("🏠 الشاشة الرئيسية")
        st.success("مرحباً بك في نظام إدارة المطعم.")
        st.info("استخدم القائمة الجانبية للتنقل بين الشاشات.")
    elif page == "المبيعات":
        show_sales()
    elif page == "المشتريات":
        st.title("📦 المشتريات")
        st.info("سيتم إضافة شاشة المشتريات هنا قريباً.")
    elif page == "المصروفات":
        st.title("💸 المصروفات")
        st.info("سيتم إضافة شاشة المصروفات هنا قريباً.")
    elif page == "الرواتب":
        st.title("👨‍🍳 الرواتب")
        st.info("سيتم إضافة شاشة الرواتب هنا قريباً.")

# ==========================================
# 8. إدارة حالة التطبيق
# ==========================================
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if st.session_state['logged_in']:
    show_main_app()
else:
    show_login_page()
