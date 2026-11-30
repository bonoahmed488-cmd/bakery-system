import streamlit as st
import pandas as pd
import sqlite3
import hashlib
from datetime import datetime
import streamlit.components.v1 as components

# ==========================================
# 1. إعدادات الصفحة الأساسية
# ==========================================
st.set_page_config(
    page_title="فطاير جمعية العدان التركي",
    page_icon="🥐",
    layout="wide"
)

# كود CSS لضبط الشكل النهائي (اتجاه من اليمين لليسار)
st.markdown("""
    <style>
        html, body, [class*="css"] {
            direction: rtl;
            text-align: right;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .block-container {padding-top: 1rem; padding-bottom: 1rem;}

        /* تكبير خط التبويبات */
        button[data-baseweb="tab"] {
            font-size: 20px !important;
            font-weight: 900 !important;
            padding: 12px 20px !important;
            color: #1f2937 !important;
        }

        /* تصميم أزرار الأصناف (المربعات) */
        div[data-testid="stHorizontalBlock"] div.stButton > button {
            height: 90px !important;  
            width: 100% !important;
            border-radius: 8px !important;
            background-color: #ffffff !important;
            border: 1px solid #d1d5db !important;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05) !important;
            transition: all 0.2s !important;
            white-space: pre-wrap !important; 
            padding: 5px !important;
        }
        
        div[data-testid="stHorizontalBlock"] div.stButton > button:hover {
            border-color: #d32f2f !important;
            background-color: #fef2f2 !important;
        }
        
        /* تنسيق النص جوه أزرار الأصناف */
        div[data-testid="stHorizontalBlock"] div.stButton > button p {
            font-size: 16px !important; 
            font-weight: bold !important;
            color: #1f2937 !important;
            margin: 0;
            line-height: 1.2;
        }
        
        div[data-testid="stHorizontalBlock"] div.stButton > button span {
            font-size: 14px !important; 
            font-weight: 900 !important; 
            color: #d32f2f !important; 
        }

        /* تصميم زرار الحذف (سلة المهملات الصغيرة) */
        div[data-testid="stHorizontalBlock"] div.stButton > button[kind="secondary"] {
            height: 30px !important;
            width: 30px !important;
            padding: 0 !important;
            min-height: 30px !important;
            border-radius: 50% !important;
            border: 1px solid #ff4b4b !important;
            color: #ff4b4b !important;
            background-color: transparent !important;
            margin-top: 10px;
        }
        div[data-testid="stHorizontalBlock"] div.stButton > button[kind="secondary"]:hover {
            background-color: #ff4b4b !important;
            color: white !important;
        }

        /* تصميم المربع (Container) الخاص بالفاتورة */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border: 2px solid #d1d5db;
            border-radius: 12px;
            padding: 15px;
            background-color: #ffffff;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }
    </style>
""", unsafe_allow_html=True)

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
    
    c.execute('''CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY, password TEXT, role TEXT)''')
    
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users VALUES (?,?,?)", ('admin', make_hashes('admin123'), 'مدير'))
        c.execute("INSERT INTO users VALUES (?,?,?)", ('cashier', make_hashes('123456'), 'كاشير'))
        c.execute("INSERT INTO users VALUES (?,?,?)", ('accountant', make_hashes('123456'), 'محاسب'))
    
    c.execute('''CREATE TABLE IF NOT EXISTS sales(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, item TEXT, price REAL, qty INTEGER, total REAL, user TEXT)''')
            
    c.execute('''CREATE TABLE IF NOT EXISTS purchases(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, supplier TEXT, item TEXT, amount REAL, notes TEXT)''')

    c.execute('''CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, category TEXT, amount REAL, notes TEXT)''')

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
    st.markdown("<h1 style='text-align: center; color: #d32f2f;'>🥐 فطاير جمعية العدان التركي</h1>", unsafe_allow_html=True)
    st.markdown("<h4 style='text-align: center;'>نظام إدارة المبيعات والمحاسبة</h4>", unsafe_allow_html=True)
    st.write("---")

    col1, col2, col3 = st.columns([1,2,1])
    with col2:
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
                    st.session_state['cart'] = [] 
                    st.rerun()
                else:
                    st.error("❌ اسم المستخدم أو كلمة المرور غير صحيحة")

# ==========================================
# 6. شاشة المبيعات
# ==========================================
def show_sales():
    if 'cart' not in st.session_state:
        st.session_state['cart'] = []
    
    menu_data = {
        "المشلتت": {
            "مشلتت سادة": 1.500, "مشلتت قشطة عسل": 1.750, "مشلتت كرافت": 1.750,
            "مشلتت لحم": 1.750, "مشلتت حلوم": 1.750, "مشلتت عكاوي": 1.750,
            "مشلتت بيتزا": 1.750, "مشلتت لبنة": 1.750, "مشلتت نوتيلا": 1.750, "مشلتت دجاج": 1.750
        },
        "اللحوم": {
            "لحم سادة طازج": 0.450, "لحم ديس رمان": 0.500, "نقانق سادة": 0.400,
            "نقانق كاتشب": 0.500, "دجاج مكسيكي": 0.500, "همبرجر": 0.600, "شاورما دجاج": 0.500
        },
        "الأجبان": {
            "جبن عكاوي": 0.450, "جبن حلوم سادة": 0.450, "جبن موزاريلا": 0.450, "جبن كرافت": 0.450,
            "لبنة سادة": 0.500, "لبنة فلافل": 0.500, "بيض سادة": 0.500, "بيض نقانق": 0.600
        },
        "الخضروات": {
            "فلافل مشكل": 0.350, "بطاطا مهروسة": 0.350, "محمرة سادة": 0.400, 
            "زعتر سادة مفتوح": 0.250, "زعتر جبن": 0.500, "سبانخ سادة": 0.400
        },
        "البيتزا": {
            "بيتزا خضار": 2.000, "بيتزا مرجريتا": 2.000, "بيتزا لحم": 2.000, "بيتزا دجاج": 2.000
        },
        "الوجبات": {
            "وجبة تشكن": 1.500, "وجبة طلياني": 1.500, "وجبة شح": 1.500, "وجبة زعيم": 1.500
        },
        "المقبلات": {
            "شيبسي": 0.500, "بطاطا مقلية": 0.750
        },
        "المشروبات": {
            "بيبسي": 0.150, "سفن اب": 0.150, "مياه": 0.100
        }
    }
    
    col_menu, col_cart = st.columns([3, 1])
    
    with col_menu:
        tabs = st.tabs(list(menu_data.keys()))
        for i, (category, items) in enumerate(menu_data.items()):
            with tabs[i]:
                cols = st.columns(4)
                reversed_cols = list(reversed(cols)) 
                
                for index, (item_name, item_price) in enumerate(items.items()):
                    col_index = index % 4 
                    with reversed_cols[col_index]:
                        button_text = f"{item_name}\n{item_price:.3f} د.ك"
                        
                        if st.button(button_text, key=f"btn_{item_name}", use_container_width=True):
                            st.session_state['cart'].append({"item": item_name, "price": item_price, "qty": 1})
                            st.rerun()

    with col_cart:
        # استخدام Container عشان نحط الفاتورة جوه مربع
        with st.container(border=True):
            st.subheader("🛒 السلة")
            if not st.session_state['cart']:
                st.info("السلة فارغة.")
            else:
                for idx, item in enumerate(st.session_state['cart']):
                    col_item, col_del = st.columns([4, 1])
                    with col_item:
                        st.write(f"**{item['item']}**")
                        st.write(f"{item['qty']} × {item['price']:.3f} د.ك")
                    with col_del:
                        # سلة المهملات الصغيرة (استخدمت kind="secondary" عشان ياخد التصميم الصغير)
                        if st.button("🗑️", key=f"del_{idx}", use_container_width=False, type="secondary"):
                            st.session_state['cart'].pop(idx)
                            st.rerun()
                    st.write("---") 
                
                total_bill = sum(item['price'] * item['qty'] for item in st.session_state['cart'])
                st.markdown(f"### **الإجمالي: {total_bill:.3f} د.ك**")
                
                if st.button("✅ تأكيد وحفظ الفاتورة", use_container_width=True, type="primary"):
                    conn = sqlite3.connect('restaurant.db')
                    c = conn.cursor()
                    for item in st.session_state['cart']:
                        c.execute("INSERT INTO sales (date, item, price, qty, total, user) VALUES (?, ?, ?, ?, ?, ?)",
                                  (datetime.now().strftime("%Y-%m-%d %H:%M"), item['item'], item['price'], item['qty'], item['price'] * item['qty'], st.session_state['username']))
                    conn.commit()
                    conn.close()
                    
                    st.success("تم الحفظ!")
                    st.session_state['cart'] = [] 
                    st.rerun()
                
                if st.button("🗑️ إلغاء الفاتورة", use_container_width=True):
                    st.session_state['cart'] = []
                    st.rerun()

# ==========================================
# 7. الشاشات الأخرى
# ==========================================
def show_purchases():
    st.title("📦 المشتريات (المواد الخام)")
    with st.form("purchase_form"):
        col1, col2 = st.columns(2)
        with col1:
            supplier = st.text_input("اسم المورد")
            item = st.text_input("اسم المادة")
        with col2:
            amount = st.number_input("المبلغ الإجمالي (د.ك)", min_value=0.000, step=0.100)
            notes = st.text_input("ملاحظات (اختياري)")
        
        if st.form_submit_button("➕ حفظ المشتريات", use_container_width=True):
            conn = sqlite3.connect('restaurant.db')
            c = conn.cursor()
            c.execute("INSERT INTO purchases (date, supplier, item, amount, notes) VALUES (?, ?, ?, ?, ?)",
                      (datetime.now().strftime("%Y-%m-%d"), supplier, item, amount, notes))
            conn.commit()
            conn.close()
            st.success("تم حفظ المشتريات بنجاح!")
    
    st.write("---")
    st.subheader("آخر المشتريات")
    conn = sqlite3.connect('restaurant.db')
    df = pd.read_sql_query("SELECT date, supplier, item, amount FROM purchases ORDER BY id DESC", conn)
    st.dataframe(df, use_container_width=True)
    conn.close()

def show_expenses():
    st.title("💸 المصروفات")
    with st.form("expense_form"):
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("نوع المصروف", ["إيجار", "كهرباء وماء", "غاز", "صيانة", "تسويق", "أخرى"])
        with col2:
            amount = st.number_input("المبلغ (د.ك)", min_value=0.000, step=0.100)
            notes = st.text_input("ملاحظات (اختياري)")
        
        if st.form_submit_button("➕ حفظ المصروف", use_container_width=True):
            conn = sqlite3.connect('restaurant.db')
            c = conn.cursor()
            c.execute("INSERT INTO expenses (date, category, amount, notes) VALUES (?, ?, ?, ?)",
                      (datetime.now().strftime("%Y-%m-%d"), category, amount, notes))
            conn.commit()
            conn.close()
            st.success("تم حفظ المصروف بنجاح!")
    
    st.write("---")
    st.subheader("آخر المصروفات")
    conn = sqlite3.connect('restaurant.db')
    df = pd.read_sql_query("SELECT date, category, amount FROM expenses ORDER BY id DESC", conn)
    st.dataframe(df, use_container_width=True)
    conn.close()

def show_salaries():
    st.title("👨‍🍳 الرواتب")
    with st.form("salary_form"):
        col1, col2 = st.columns(2)
        with col1:
            month = st.text_input("الشهر (مثال: 2024-05)")
            employee = st.text_input("اسم الموظف")
        with col2:
            basic = st.number_input("الراتب الأساسي (د.ك)", min_value=0.000, step=10.0)
            allowances = st.number_input("البدلات (د.ك)", min_value=0.000, step=5.0)
            deductions = st.number_input("الخصومات (د.ك)", min_value=0.000, step=5.0)
        
        if st.form_submit_button("➕ حفظ الراتب", use_container_width=True):
            net = basic + allowances - deductions
            conn = sqlite3.connect('restaurant.db')
            c = conn.cursor()
            c.execute("INSERT INTO salaries (month, employee, basic, allowances, deductions, net) VALUES (?, ?, ?, ?, ?, ?)",
                      (month, employee, basic, allowances, deductions, net))
            conn.commit()
            conn.close()
            st.success(f"تم حفظ راتب {employee} بصافي {net} د.ك")
    
    st.write("---")
    st.subheader("آخر الرواتب")
    conn = sqlite3.connect('restaurant.db')
    df = pd.read_sql_query("SELECT month, employee, net FROM salaries ORDER BY id DESC", conn)
    st.dataframe(df, use_container_width=True)
    conn.close()

def show_reports():
    st.title("📊 التقارير المالية")
    
    conn = sqlite3.connect('restaurant.db')
    
    sales_total = pd.read_sql_query("SELECT SUM(total) as total FROM sales", conn).iloc[0]['total'] or 0
    purchases_total = pd.read_sql_query("SELECT SUM(amount) as total FROM purchases", conn).iloc[0]['total'] or 0
    expenses_total = pd.read_sql_query("SELECT SUM(amount) as total FROM expenses", conn).iloc[0]['total'] or 0
    salaries_total = pd.read_sql_query("SELECT SUM(net) as total FROM salaries", conn).iloc[0]['total'] or 0
    
    profit = sales_total - (purchases_total + expenses_total + salaries_total)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("💰 إجمالي المبيعات", f"{sales_total:.3f} د.ك")
        st.metric("💸 إجمالي المصروفات", f"{expenses_total:.3f} د.ك")
    with col2:
        st.metric("📦 إجمالي المشتريات", f"{purchases_total:.3f} د.ك")
        st.metric("👨‍🍳 إجمالي الرواتب", f"{salaries_total:.3f} د.ك")
        
    st.write("---")
    if profit >= 0:
        st.success(f"### صافي الربح: {profit:.3f} د.ك")
    else:
        st.error(f"### صافي الخسارة: {abs(profit):.3f} د.ك")
        
    conn.close()

# ==========================================
# 8. الشاشة الرئيسية والتنقل
# ==========================================
def show_main_app():
    role = st.session_state['role']
    
    with st.sidebar:
        st.markdown(f"### مرحباً، {st.session_state['username']} 👋")
        st.markdown(f"**الصلاحية:** {role}")
        st.write("---")
        
        if role == "مدير":
            page = st.radio("انتقل إلى:", ["المبيعات", "المشتريات", "المصروفات", "الرواتب", "التقارير"])
        elif role == "كاشير":
            page = st.radio("انتقل إلى:", ["المبيعات"])
        elif role == "محاسب":
            page = st.radio("انتقل إلى:", ["المشتريات", "المصروفات", "الرواتب", "التقارير"])
        else:
            page = "الرئيسية"
            
        st.write("---")
        if st.button("🚪 تسجيل الخروج", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    if page == "المبيعات":
        show_sales()
    elif page == "المشتريات":
        show_purchases()
    elif page == "المصروفات":
        show_expenses()
    elif page == "الرواتب":
        show_salaries()
    elif page == "التقارير":
        show_reports()

# ==========================================
# 9. إدارة حالة التطبيق
# ==========================================
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if st.session_state['logged_in']:
    show_main_app()
else:
    show_login_page()import streamlit as st
import pandas as pd
import sqlite3
import hashlib
from datetime import datetime

# ==========================================
# 1. إعدادات الصفحة الأساسية
# ==========================================
st.set_page_config(
    page_title="فطاير جمعية العدان التركي",
    page_icon="🥐",
    layout="wide"
)

# كود CSS: إجبار الاتجاه من اليمين لليسار + تصميم أزرار الكاشير المربعة
st.markdown("""
    <style>
        /* إجبار الاتجاه من اليمين لليسار */
        html, body, [class*="css"] {
            direction: rtl;
            text-align: right;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        .block-container {padding-top: 1rem; padding-bottom: 1rem;}

        /* تكبير خط التبويبات (المشلتت، اللحوم...) */
        button[data-baseweb="tab"] {
            font-size: 20px !important;
            font-weight: 900 !important;
            padding: 12px 20px !important;
            color: #1f2937 !important;
        }

        /* تصميم أزرار الأصناف (المربعات) */
        div[data-testid="stHorizontalBlock"] div.stButton > button {
            height: 90px !important;  
            width: 100% !important;
            border-radius: 8px !important;
            background-color: #ffffff !important;
            border: 1px solid #d1d5db !important;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05) !important;
            transition: all 0.2s !important;
            white-space: pre-wrap !important; 
            padding: 5px !important;
        }
        
        div[data-testid="stHorizontalBlock"] div.stButton > button:hover {
            border-color: #d32f2f !important;
            background-color: #fef2f2 !important;
        }
        
        /* تنسيق النص جوه أزرار الأصناف */
        div[data-testid="stHorizontalBlock"] div.stButton > button p {
            font-size: 16px !important; 
            font-weight: bold !important;
            color: #1f2937 !important;
            margin: 0;
            line-height: 1.2;
        }
        
        div[data-testid="stHorizontalBlock"] div.stButton > button span {
            font-size: 14px !important; 
            font-weight: 900 !important; 
            color: #d32f2f !important; 
        }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. دالة تشفير كلمات المرور
# ==========================================
def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

# ==========================================
# 3. إعداد قاعدة البيانات (كل الجداول)
# ==========================================
def init_db():
    conn = sqlite3.connect('restaurant.db')
    c = conn.cursor()
    
    # جدول المستخدمين
    c.execute('''CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY, password TEXT, role TEXT)''')
    
    # إضافة الحسابات الافتراضية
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
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, supplier TEXT, item TEXT, amount REAL, notes TEXT)''')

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
    st.markdown("<h1 style='text-align: center; color: #d32f2f;'>🥐 فطاير جمعية العدان التركي</h1>", unsafe_allow_html=True)
    st.markdown("<h4 style='text-align: center;'>نظام إدارة المبيعات والمحاسبة</h4>", unsafe_allow_html=True)
    st.write("---")

    col1, col2, col3 = st.columns([1,2,1])
    with col2:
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
                    st.session_state['cart'] = [] 
                    st.rerun()
                else:
                    st.error("❌ اسم المستخدم أو كلمة المرور غير صحيحة")

# ==========================================
# 6. شاشة المبيعات (الكاشير)
# ==========================================
def show_sales():
    if 'cart' not in st.session_state:
        st.session_state['cart'] = []
    
    menu_data = {
        "المشلتت": {
            "مشلتت سادة": 1.500, "مشلتت قشطة عسل": 1.750, "مشلتت كرافت": 1.750,
            "مشلتت لحم": 1.750, "مشلتت حلوم": 1.750, "مشلتت عكاوي": 1.750,
            "مشلتت بيتزا": 1.750, "مشلتت لبنة": 1.750, "مشلتت نوتيلا": 1.750, "مشلتت دجاج": 1.750
        },
        "اللحوم": {
            "لحم سادة طازج": 0.450, "لحم ديس رمان": 0.500, "نقانق سادة": 0.400,
            "نقانق كاتشب": 0.500, "دجاج مكسيكي": 0.500, "همبرجر": 0.600, "شاورما دجاج": 0.500
        },
        "الأجبان": {
            "جبن عكاوي": 0.450, "جبن حلوم سادة": 0.450, "جبن موزاريلا": 0.450, "جبن كرافت": 0.450,
            "لبنة سادة": 0.500, "لبنة فلافل": 0.500, "بيض سادة": 0.500, "بيض نقانق": 0.600
        },
        "الخضروات": {
            "فلافل مشكل": 0.350, "بطاطا مهروسة": 0.350, "محمرة سادة": 0.400, 
            "زعتر سادة مفتوح": 0.250, "زعتر جبن": 0.500, "سبانخ سادة": 0.400
        },
        "البيتزا": {
            "بيتزا خضار": 2.000, "بيتزا مرجريتا": 2.000, "بيتزا لحم": 2.000, "بيتزا دجاج": 2.000
        },
        "الوجبات": {
            "وجبة تشكن": 1.500, "وجبة طلياني": 1.500, "وجبة شح": 1.500, "وجبة زعيم": 1.500
        },
        "المقبلات": {
            "شيبسي": 0.500, "بطاطا مقلية": 0.750
        },
        "المشروبات": {
            "بيبسي": 0.150, "سفن اب": 0.150, "مياه": 0.100
        }
    }
    
    col_menu, col_cart = st.columns([3, 1])
    
    with col_menu:
        tabs = st.tabs(list(menu_data.keys()))
        for i, (category, items) in enumerate(menu_data.items()):
            with tabs[i]:
                cols = st.columns(4)
                reversed_cols = list(reversed(cols)) 
                
                for index, (item_name, item_price) in enumerate(items.items()):
                    col_index = index % 4 
                    with reversed_cols[col_index]:
                        button_text = f"{item_name}\n{item_price:.3f} د.ك"
                        
                        if st.button(button_text, key=f"btn_{item_name}", use_container_width=True):
                            st.session_state['cart'].append({"item": item_name, "price": item_price, "qty": 1})
                            st.rerun()

    with col_cart:
        st.subheader("🛒 السلة")
        if not st.session_state['cart']:
            st.info("السلة فارغة.")
        else:
            for idx, item in enumerate(st.session_state['cart']):
                col_item, col_del = st.columns([4, 1])
                with col_item:
                    st.write(f"**{item['item']}**")
                    st.write(f"{item['qty']} × {item['price']:.3f} د.ك")
                with col_del:
                    if st.button("🗑️", key=f"del_{idx}", use_container_width=True):
                        st.session_state['cart'].pop(idx)
                        st.rerun()
                st.write("---") 
            
            total_bill = sum(item['price'] * item['qty'] for item in st.session_state['cart'])
            st.markdown(f"### **الإجمالي: {total_bill:.3f} د.ك**")
            
            if st.button("✅ تأكيد وحفظ الفاتورة", use_container_width=True, type="primary"):
                conn = sqlite3.connect('restaurant.db')
                c = conn.cursor()
                for item in st.session_state['cart']:
                    c.execute("INSERT INTO sales (date, item, price, qty, total, user) VALUES (?, ?, ?, ?, ?, ?)",
                              (datetime.now().strftime("%Y-%m-%d %H:%M"), item['item'], item['price'], item['qty'], item['price'] * item['qty'], st.session_state['username']))
                conn.commit()
                conn.close()
                
                st.success("تم الحفظ!")
                st.session_state['cart'] = [] 
                st.rerun()
            
            if st.button("🗑️ إلغاء الفاتورة", use_container_width=True):
                st.session_state['cart'] = []
                st.rerun()

# ==========================================
# 7. الشاشات الأخرى
# ==========================================
def show_purchases():
    st.title("📦 المشتريات (المواد الخام)")
    with st.form("purchase_form"):
        col1, col2 = st.columns(2)
        with col1:
            supplier = st.text_input("اسم المورد")
            item = st.text_input("اسم المادة")
        with col2:
            amount = st.number_input("المبلغ الإجمالي (د.ك)", min_value=0.000, step=0.100)
            notes = st.text_input("ملاحظات (اختياري)")
        
        if st.form_submit_button("➕ حفظ المشتريات", use_container_width=True):
            conn = sqlite3.connect('restaurant.db')
            c = conn.cursor()
            c.execute("INSERT INTO purchases (date, supplier, item, amount, notes) VALUES (?, ?, ?, ?, ?)",
                      (datetime.now().strftime("%Y-%m-%d"), supplier, item, amount, notes))
            conn.commit()
            conn.close()
            st.success("تم حفظ المشتريات بنجاح!")
    
    st.write("---")
    st.subheader("آخر المشتريات")
    conn = sqlite3.connect('restaurant.db')
    df = pd.read_sql_query("SELECT date, supplier, item, amount FROM purchases ORDER BY id DESC", conn)
    st.dataframe(df, use_container_width=True)
    conn.close()

def show_expenses():
    st.title("💸 المصروفات")
    with st.form("expense_form"):
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("نوع المصروف", ["إيجار", "كهرباء وماء", "غاز", "صيانة", "تسويق", "أخرى"])
        with col2:
            amount = st.number_input("المبلغ (د.ك)", min_value=0.000, step=0.100)
            notes = st.text_input("ملاحظات (اختياري)")
        
        if st.form_submit_button("➕ حفظ المصروف", use_container_width=True):
            conn = sqlite3.connect('restaurant.db')
            c = conn.cursor()
            c.execute("INSERT INTO expenses (date, category, amount, notes) VALUES (?, ?, ?, ?)",
                      (datetime.now().strftime("%Y-%m-%d"), category, amount, notes))
            conn.commit()
            conn.close()
            st.success("تم حفظ المصروف بنجاح!")
    
    st.write("---")
    st.subheader("آخر المصروفات")
    conn = sqlite3.connect('restaurant.db')
    df = pd.read_sql_query("SELECT date, category, amount FROM expenses ORDER BY id DESC", conn)
    st.dataframe(df, use_container_width=True)
    conn.close()

def show_salaries():
    st.title("👨‍🍳 الرواتب")
    with st.form("salary_form"):
        col1, col2 = st.columns(2)
        with col1:
            month = st.text_input("الشهر (مثال: 2024-05)")
            employee = st.text_input("اسم الموظف")
        with col2:
            basic = st.number_input("الراتب الأساسي (د.ك)", min_value=0.000, step=10.0)
            allowances = st.number_input("البدلات (د.ك)", min_value=0.000, step=5.0)
            deductions = st.number_input("الخصومات (د.ك)", min_value=0.000, step=5.0)
        
        if st.form_submit_button("➕ حفظ الراتب", use_container_width=True):
            net = basic + allowances - deductions
            conn = sqlite3.connect('restaurant.db')
            c = conn.cursor()
            c.execute("INSERT INTO salaries (month, employee, basic, allowances, deductions, net) VALUES (?, ?, ?, ?, ?, ?)",
                      (month, employee, basic, allowances, deductions, net))
            conn.commit()
            conn.close()
            st.success(f"تم حفظ راتب {employee} بصافي {net} د.ك")
    
    st.write("---")
    st.subheader("آخر الرواتب")
    conn = sqlite3.connect('restaurant.db')
    df = pd.read_sql_query("SELECT month, employee, net FROM salaries ORDER BY id DESC", conn)
    st.dataframe(df, use_container_width=True)
    conn.close()

def show_reports():
    st.title("📊 التقارير المالية")
    
    conn = sqlite3.connect('restaurant.db')
    
    sales_total = pd.read_sql_query("SELECT SUM(total) as total FROM sales", conn).iloc[0]['total'] or 0
    purchases_total = pd.read_sql_query("SELECT SUM(amount) as total FROM purchases", conn).iloc[0]['total'] or 0
    expenses_total = pd.read_sql_query("SELECT SUM(amount) as total FROM expenses", conn).iloc[0]['total'] or 0
    salaries_total = pd.read_sql_query("SELECT SUM(net) as total FROM salaries", conn).iloc[0]['total'] or 0
    
    profit = sales_total - (purchases_total + expenses_total + salaries_total)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("💰 إجمالي المبيعات", f"{sales_total:.3f} د.ك")
        st.metric("💸 إجمالي المصروفات", f"{expenses_total:.3f} د.ك")
    with col2:
        st.metric("📦 إجمالي المشتريات", f"{purchases_total:.3f} د.ك")
        st.metric("👨‍🍳 إجمالي الرواتب", f"{salaries_total:.3f} د.ك")
        
    st.write("---")
    if profit >= 0:
        st.success(f"### صافي الربح: {profit:.3f} د.ك")
    else:
        st.error(f"### صافي الخسارة: {abs(profit):.3f} د.ك")
        
    conn.close()

# ==========================================
# 8. الشاشة الرئيسية والتنقل
# ==========================================
def show_main_app():
    role = st.session_state['role']
    
    with st.sidebar:
        st.markdown(f"### مرحباً، {st.session_state['username']} 👋")
        st.markdown(f"**الصلاحية:** {role}")
        st.write("---")
        
        if role == "مدير":
            page = st.radio("انتقل إلى:", ["المبيعات", "المشتريات", "المصروفات", "الرواتب", "التقارير"])
        elif role == "كاشير":
            page = st.radio("انتقل إلى:", ["المبيعات"])
        elif role == "محاسب":
            page = st.radio("انتقل إلى:", ["المشتريات", "المصروفات", "الرواتب", "التقارير"])
        else:
            page = "الرئيسية"
            
        st.write("---")
        if st.button("🚪 تسجيل الخروج", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    if page == "المبيعات":
        show_sales()
    elif page == "المشتريات":
        show_purchases()
    elif page == "المصروفات":
        show_expenses()
    elif page == "الرواتب":
        show_salaries()
    elif page == "التقارير":
        show_reports()

# ==========================================
# 9. إدارة حالة التطبيق
# ==========================================
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if st.session_state['logged_in']:
    show_main_app()
else:
    show_login_page()
