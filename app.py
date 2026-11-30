import streamlit as st
import pandas as pd
import sqlite3
import hashlib
from datetime import datetime, date

# ==========================================
# 1. إعدادات الصفحة الأساسية
# ==========================================
st.set_page_config(
    page_title="فطاير جمعية العدان التركي",
    page_icon="🥐",
    layout="wide"
)

st.markdown("""
    <style>
        html, body, [class*="css"] {
            direction: rtl;
            text-align: right;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        /* تكبير خط التبويبات */
        button[data-baseweb="tab"] {
            font-size: 20px !important;
            font-weight: bold !important;
        }

        /* شكل كروت الأصناف كما في الصورة */
        div.stButton > button {
            min-height: 92px !important;
            width: 100% !important;
            border-radius: 14px !important;
            background-color: #ffffff !important;
            border: 1.5px solid #e5e7eb !important;
            box-shadow: 0 3px 10px rgba(0, 0, 0, 0.06) !important;
            white-space: pre-wrap !important;
            padding: 14px 12px !important;
        }

        div.stButton > button:hover {
            border-color: #d32f2f !important;
            background-color: #fffafa !important;
        }

        div.stButton > button p {
            font-size: 17px !important;
            font-weight: 800 !important;
            color: #1f2937 !important;
            margin: 0 !important;
        }
    </style>
""", unsafe_allow_html=True)

DB_PATH = "restaurant.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

# ==========================================
# 2. تشفير كلمات المرور
# ==========================================
def make_hashes(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

# ==========================================
# 3. إعداد قاعدة البيانات
# ==========================================
def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY, password TEXT, role TEXT)""")

    c.execute("SELECT 1 FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users VALUES (?,?,?)", ("admin", make_hashes("admin123"), "مدير"))
        c.execute("INSERT INTO users VALUES (?,?,?)", ("cashier", make_hashes("123456"), "كاشير"))
        c.execute("INSERT INTO users VALUES (?,?,?)", ("accountant", make_hashes("123456"), "محاسب"))

    c.execute("""CREATE TABLE IF NOT EXISTS sales(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, item TEXT, price REAL, qty INTEGER, total REAL, user TEXT)""")

    c.execute("""CREATE TABLE IF NOT EXISTS purchases(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, supplier TEXT, item TEXT, amount REAL, notes TEXT)""")

    c.execute("""CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, category TEXT, amount REAL, notes TEXT)""")

    c.execute("""CREATE TABLE IF NOT EXISTS salaries(
            id INTEGER PRIMARY KEY AUTOINCREMENT, month TEXT, employee TEXT, basic REAL, allowances REAL, deductions REAL, net REAL)""")

    conn.commit()
    conn.close()

init_db()

# ==========================================
# 4. تسجيل الدخول
# ==========================================
def login_user(username: str, password: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT role FROM users WHERE username=? AND password=?", (username.strip(), make_hashes(password)))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

def show_login_page():
    st.markdown("<h1 style='text-align: center; color: #d32f2f;'>🥐 فطاير جمعية العدان التركي</h1>", unsafe_allow_html=True)
    st.markdown("<h4 style='text-align: center;'>نظام إدارة المبيعات والمحاسبة</h4>", unsafe_allow_html=True)
    st.write("---")

    _, col2, _ = st.columns([1, 2, 1])
    with col2:
        with st.form("login_form"):
            username = st.text_input("👤 اسم المستخدم")
            password = st.text_input("🔒 كلمة المرور", type="password")
            submit = st.form_submit_button("تسجيل الدخول", use_container_width=True)

            if submit:
                role = login_user(username, password)
                if role:
                    st.session_state["logged_in"] = True
                    st.session_state["username"] = username.strip()
                    st.session_state["role"] = role
                    st.session_state["cart"] = []
                    st.rerun()
                else:
                    st.error("❌ اسم المستخدم أو كلمة المرور غير صحيحة")

# ==========================================
# 5. شاشة المبيعات (نفس شكل الصورة)
# ==========================================
def add_to_cart(item_name: str, item_price: float):
    for entry in st.session_state["cart"]:
        if entry["item"] == item_name:
            entry["qty"] += 1
            entry["total"] = round(entry["qty"] * entry["price"], 3)
            return
    st.session_state["cart"].append({
        "item": item_name,
        "price": item_price,
        "qty": 1,
        "total": round(item_price, 3)
    })

def show_sales():
    if "cart" not in st.session_state:
        st.session_state["cart"] = []

    menu_data = {
        "المشلتت": {
            "مشلتت كرافت": 1.750, "مشلتت قشطة عسل": 1.750, "مشلتت سادة": 1.500,
            "مشلتت عكاوي": 1.750, "مشلتت حلوم": 1.750, "مشلتت لحم": 1.750,
            "مشلتت نوتيلا": 1.750, "مشلتت لبنة": 1.750, "مشلتت بيتزا": 1.750,
            "مشلتت دجاج": 1.750
        },
        "الأجبان": {
            "جبن عكاوي": 0.450, "جبن حلوم سادة": 0.450, "جبن موزاريلا": 0.450,
            "جبن كرافت": 0.450, "لبنة سادة": 0.500, "لبنة فلافل": 0.500,
            "بيض سادة": 0.500, "بيض نقانق": 0.600
        },
        "اللحوم": {
            "لحم سادة طازج": 0.450, "لحم دبس رمان": 0.500, "نقانق سادة": 0.400,
            "نقانق كاتشب": 0.500, "دجاج مكسيكي": 0.500, "همبرجر": 0.600,
            "شاورما دجاج": 0.500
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

    # العمود الأيسر للسلة، والعمود الأيمن للأصناف (3 أعمدة كما في الصورة)
    col_cart, col_menu = st.columns([1.15, 2.85], gap="large")

    with col_cart:
        st.markdown("## السلة 🛒")
        cart = st.session_state["cart"]

        if not cart:
            st.info("السلة فارغة.")
        else:
            df_cart = pd.DataFrame([
                {
                    "item": entry["item"],
                    "qty": entry["qty"],
                    "total": f"{entry['total']:.4f}"
                }
                for entry in cart
            ])
            st.dataframe(df_cart, use_container_width=True, hide_index=True)

            total_bill = sum(entry["price"] * entry["qty"] for entry in cart)
            st.markdown(f"### الإجمالي: {total_bill:.3f} د.ك")

            if st.button("✅ تأكيد وحفظ الفاتورة", key="confirm_bill", use_container_width=True):
                conn = get_connection()
                c = conn.cursor()
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
                for entry in cart:
                    c.execute(
                        "INSERT INTO sales (date, item, price, qty, total, user) VALUES (?, ?, ?, ?, ?, ?)",
                        (now_str, entry["item"], entry["price"], entry["qty"], entry["price"] * entry["qty"], st.session_state["username"])
                    )
                conn.commit()
                conn.close()
                st.session_state["cart"] = []
                st.success("تم حفظ الفاتورة بنجاح!")
                st.rerun()

            if st.button("إلغاء الفاتورة", key="clear_bill", use_container_width=True):
                st.session_state["cart"] = []
                st.rerun()

    with col_menu:
        tabs = st.tabs(list(menu_data.keys()))
        for i, (_, items) in enumerate(menu_data.items()):
            with tabs[i]:
                cols = st.columns(3, gap="medium")
                reversed_cols = list(reversed(cols))
                for index, (item_name, item_price) in enumerate(items.items()):
                    with reversed_cols[index % 3]:
                        label = f"{item_name} {item_price:.3f} د.ك"
                        if st.button(label, key=f"btn_{i}_{item_name}", use_container_width=True):
                            add_to_cart(item_name, item_price)
                            st.rerun()

# ==========================================
# 6. المشتريات والمصروفات والرواتب والتقارير
# ==========================================
def show_purchases():
    st.title("📦 المشتريات (المواد الخام)")
    with st.form("purchase_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            supplier = st.text_input("اسم المورد")
            item = st.text_input("اسم المادة")
        with col2:
            amount = st.number_input("المبلغ الإجمالي (د.ك)", min_value=0.000, step=0.100, format="%.3f")
            notes = st.text_input("ملاحظات (اختياري)")

        if st.form_submit_button("➕ حفظ المشتريات", use_container_width=True):
            if not supplier.strip() or not item.strip() or amount <= 0:
                st.warning("يرجى إدخال اسم المورد والمادة ومبلغ أكبر من الصفر.")
            else:
                conn = get_connection()
                c = conn.cursor()
                c.execute(
                    "INSERT INTO purchases (date, supplier, item, amount, notes) VALUES (?, ?, ?, ?, ?)",
                    (datetime.now().strftime("%Y-%m-%d"), supplier.strip(), item.strip(), amount, notes.strip())
                )
                conn.commit()
                conn.close()
                st.success("تم حفظ المشتريات بنجاح!")

    st.write("---")
    st.subheader("آخر المشتريات")
    conn = get_connection()
    df = pd.read_sql_query("SELECT date, supplier, item, amount, notes FROM purchases ORDER BY id DESC", conn)
    conn.close()
    st.dataframe(df, use_container_width=True)

def show_expenses():
    st.title("💸 المصروفات")
    with st.form("expense_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("نوع المصروف", ["إيجار", "كهرباء وماء", "غاز", "صيانة", "تسويق", "أخرى"])
        with col2:
            amount = st.number_input("المبلغ (د.ك)", min_value=0.000, step=0.100, format="%.3f")
            notes = st.text_input("ملاحظات (اختياري)")

        if st.form_submit_button("➕ حفظ المصروف", use_container_width=True):
            if amount <= 0:
                st.warning("يرجى إدخال مبلغ أكبر من الصفر.")
            else:
                conn = get_connection()
                c = conn.cursor()
                c.execute(
                    "INSERT INTO expenses (date, category, amount, notes) VALUES (?, ?, ?, ?)",
                    (datetime.now().strftime("%Y-%m-%d"), category, amount, notes.strip())
                )
                conn.commit()
                conn.close()
                st.success("تم حفظ المصروف بنجاح!")

    st.write("---")
    st.subheader("آخر المصروفات")
    conn = get_connection()
    df = pd.read_sql_query("SELECT date, category, amount, notes FROM expenses ORDER BY id DESC", conn)
    conn.close()
    st.dataframe(df, use_container_width=True)

def show_salaries():
    st.title("👨‍🍳 الرواتب")
    default_month = datetime.now().strftime("%Y-%m")
    with st.form("salary_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            month = st.text_input("الشهر", value=default_month)
            employee = st.text_input("اسم الموظف")
        with col2:
            basic = st.number_input("الراتب الأساسي (د.ك)", min_value=0.000, step=10.0, format="%.3f")
            allowances = st.number_input("البدلات (د.ك)", min_value=0.000, step=5.0, format="%.3f")
            deductions = st.number_input("الخصومات (د.ك)", min_value=0.000, step=5.0, format="%.3f")

        if st.form_submit_button("➕ حفظ الراتب", use_container_width=True):
            net = basic + allowances - deductions
            if not employee.strip() or net < 0:
                st.warning("يرجى إدخال اسم الموظف والتأكد من أن صافي الراتب غير سالب.")
            else:
                conn = get_connection()
                c = conn.cursor()
                c.execute(
                    "INSERT INTO salaries (month, employee, basic, allowances, deductions, net) VALUES (?, ?, ?, ?, ?, ?)",
                    (month.strip(), employee.strip(), basic, allowances, deductions, net)
                )
                conn.commit()
                conn.close()
                st.success(f"تم حفظ راتب {employee} بصافي {net:.3f} د.ك")

    st.write("---")
    st.subheader("آخر الرواتب")
    conn = get_connection()
    df = pd.read_sql_query("SELECT month, employee, basic, allowances, deductions, net FROM salaries ORDER BY id DESC", conn)
    conn.close()
    st.dataframe(df, use_container_width=True)

def show_reports():
    st.title("📊 التقارير المالية")

    col_d1, col_d2 = st.columns(2)
    with col_d1:
        start_date = st.date_input("من تاريخ", value=date.today().replace(day=1))
    with col_d2:
        end_date = st.date_input("إلى تاريخ", value=date.today())

    s_str = start_date.strftime("%Y-%m-%d")
    e_str = end_date.strftime("%Y-%m-%d")
    month_prefix = start_date.strftime("%Y-%m")

    conn = get_connection()
    sales_total = pd.read_sql_query(
        "SELECT COALESCE(SUM(total), 0) AS total FROM sales WHERE substr(date, 1, 10) BETWEEN ? AND ?",
        conn, params=(s_str, e_str)
    ).iloc[0]["total"]

    purchases_total = pd.read_sql_query(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM purchases WHERE date BETWEEN ? AND ?",
        conn, params=(s_str, e_str)
    ).iloc[0]["import streamlit as st
import pandas as pd
import sqlite3
import hashlib
from datetime import datetime, date

# ==========================================
# 1. إعدادات الصفحة الأساسية
# ==========================================
st.set_page_config(
    page_title="فطاير جمعية العدان التركي",
    page_icon="🥐",
    layout="wide"
)

# كود CSS لضبط الشكل النهائي (بناءً على طلبك)
st.markdown("""
    <style>
        html, body, [class*="css"] {
            direction: rtl;
            text-align: right;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        /* تكبير خط التبويبات */
        button[data-baseweb="tab"] {
            font-size: 22px !important;
            font-weight: 900 !important;
            padding: 10px 15px !important;
        }

        /* تصميم أزرار الأصناف (الكروت البيضاء الكبيرة) */
        div[data-testid="stHorizontalBlock"] div.stButton > button {
            height: 120px !important;
            width: 100% !important;
            border-radius: 12px !important;
            background-color: #ffffff !important;
            border: 2px solid #e5e7eb !important;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
            white-space: pre-wrap !important; 
            transition: all 0.2s !important;
        }
        
        div[data-testid="stHorizontalBlock"] div.stButton > button:hover {
            border-color: #d32f2f !important;
            background-color: #fef2f2 !important;
        }
        
        /* تنسيق النص جوه الكروت */
        div[data-testid="stHorizontalBlock"] div.stButton > button p {
            font-size: 20px !important; 
            font-weight: bold !important;
            color: #1f2937 !important;
            margin-bottom: 5px !important;
        }
        
        div[data-testid="stHorizontalBlock"] div.stButton > button span {
            font-size: 18px !important; 
            font-weight: 900 !important; 
            color: #d32f2f !important; 
        }

        /* تصميم المربع الخاص بالفاتورة */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border: 2px solid #d1d5db;
            border-radius: 12px;
            padding: 15px;
            background-color: #ffffff;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }

        /* تصغير زراير السلة (الحذف والزيادة) */
        div[data-testid="stHorizontalBlock"] div[data-testid="stVerticalBlock"] div.stButton > button {
            height: 35px !important;
            min-height: 35px !important;
            padding: 0 !important;
            font-size: 14px !important;
        }
    </style>
""", unsafe_allow_html=True)

DB_PATH = "restaurant.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

# ==========================================
# 2. تشفير كلمات المرور
# ==========================================
def make_hashes(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

# ==========================================
# 3. إعداد قاعدة البيانات
# ==========================================
def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY, password TEXT, role TEXT)""")

    c.execute("SELECT 1 FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users VALUES (?,?,?)", ("admin", make_hashes("admin123"), "مدير"))
        c.execute("INSERT INTO users VALUES (?,?,?)", ("cashier", make_hashes("123456"), "كاشير"))
        c.execute("INSERT INTO users VALUES (?,?,?)", ("accountant", make_hashes("123456"), "محاسب"))

    c.execute("""CREATE TABLE IF NOT EXISTS sales(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, item TEXT, price REAL, qty INTEGER, total REAL, user TEXT)""")

    c.execute("""CREATE TABLE IF NOT EXISTS purchases(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, supplier TEXT, item TEXT, amount REAL, notes TEXT)""")

    c.execute("""CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, category TEXT, amount REAL, notes TEXT)""")

    c.execute("""CREATE TABLE IF NOT EXISTS salaries(
            id INTEGER PRIMARY KEY AUTOINCREMENT, month TEXT, employee TEXT, basic REAL, allowances REAL, deductions REAL, net REAL)""")

    conn.commit()
    conn.close()

init_db()

# ==========================================
# 4. تسجيل الدخول
# ==========================================
def login_user(username: str, password: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT role FROM users WHERE username=? AND password=?", (username.strip(), make_hashes(password)))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

def show_login_page():
    st.markdown("<h1 style='text-align: center; color: #d32f2f;'>🥐 فطاير جمعية العدان التركي</h1>", unsafe_allow_html=True)
    st.markdown("<h4 style='text-align: center;'>نظام إدارة المبيعات والمحاسبة</h4>", unsafe_allow_html=True)
    st.write("---")

    _, col2, _ = st.columns([1, 2, 1])
    with col2:
        with st.form("login_form"):
            username = st.text_input("👤 اسم المستخدم")
            password = st.text_input("🔒 كلمة المرور", type="password")
            submit = st.form_submit_button("تسجيل الدخول", use_container_width=True)

            if submit:
                role = login_user(username, password)
                if role:
                    st.session_state["logged_in"] = True
                    st.session_state["username"] = username.strip()
                    st.session_state["role"] = role
                    st.session_state["cart"] = []
                    st.rerun()
                else:
                    st.error("❌ اسم المستخدم أو كلمة المرور غير صحيحة")

# ==========================================
# 5. شاشة المبيعات (الكاشير)
# ==========================================
def add_to_cart(item_name: str, item_price: float):
    for entry in st.session_state["cart"]:
        if entry["item"] == item_name:
            entry["qty"] += 1
            return
    st.session_state["cart"].append({"item": item_name, "price": item_price, "qty": 1})

def show_sales():
    if "cart" not in st.session_state:
        st.session_state["cart"] = []

    menu_data = {
        "المشلتت": {
            "مشلتت سادة": 1.500, "مشلتت قشطة عسل": 1.750, "مشلتت كرافت": 1.750,
            "مشلتت لحم": 1.750, "مشلتت حلوم": 1.750, "مشلتت عكاوي": 1.750,
            "مشلتت بيتزا": 1.750, "مشلتت لبنة": 1.750, "مشلتت نوتيلا": 1.750, "مشلتت دجاج": 1.750
        },
        "اللحوم": {
            "لحم سادة طازج": 0.450, "لحم دبس رمان": 0.500, "نقانق سادة": 0.400,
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

    col_menu, col_cart = st.columns([3, 1.3])

    with col_menu:
        tabs = st.tabs(list(menu_data.keys()))
        for i, (_, items) in enumerate(menu_data.items()):
            with tabs[i]:
                cols = st.columns(4)
                reversed_cols = list(reversed(cols))
                for index, (item_name, item_price) in enumerate(items.items()):
                    with reversed_cols[index % 4]:
                        # شكل الزرار: الاسم فوق والسعر تحت (بدون أي رموز غريبة)
                        label = f"{item_name}\n\n{item_price:.3f} د.ك"
                        if st.button(label, key=f"btn_{i}_{item_name}", use_container_width=True):
                            add_to_cart(item_name, item_price)
                            st.rerun()

    with col_cart:
        with st.container(border=True):
            st.subheader("🛒 السلة")
            cart = st.session_state["cart"]
            if not cart:
                st.info("السلة فارغة.")
            else:
                remove_idx = None
                for idx, item in enumerate(cart):
                    c1, c2, c3, c4 = st.columns([3, 1, 1, 1])
                    with c1:
                        st.write(f"**{item['item']}**")
                        st.caption(f"{item['price']:.3f} د.ك")
                    with c2:
                        if st.button("➕", key=f"inc_{idx}"):
                            item["qty"] += 1
                            st.rerun()
                    with c3:
                        if st.button("➖", key=f"dec_{idx}"):
                            if item["qty"] > 1:
                                item["qty"] -= 1
                            else:
                                remove_idx = idx
                            st.rerun()
                    with c4:
                        if st.button("🗑️", key=f"del_{idx}"):
                            remove_idx = idx
                            st.rerun()

                if remove_idx is not None:
                    cart.pop(remove_idx)
                    st.rerun()

                st.write("---")
                total_bill = sum(item["price"] * item["qty"] for item in cart)
                st.markdown(f"### الإجمالي: `{total_bill:.3f} د.ك`")

                if st.button("✅ تأكيد وحفظ الفاتورة", use_container_width=True, type="primary"):
                    conn = get_connection()
                    c = conn.cursor()
                    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
                    for item in cart:
                        c.execute(
                            "INSERT INTO sales (date, item, price, qty, total, user) VALUES (?, ?, ?, ?, ?, ?)",
                            (now_str, item["item"], item["price"], item["qty"], item["price"] * item["qty"], st.session_state["username"])
                        )
                    conn.commit()
                    conn.close()
                    st.session_state["cart"] = []
                    st.success("تم حفظ الفاتورة بنجاح!")
                    st.rerun()

                if st.button("إلغاء الفاتورة", use_container_width=True):
                    st.session_state["cart"] = []
                    st.rerun()

# ==========================================
# 6. المشتريات والمصروفات والرواتب والتقارير
# ==========================================
def show_purchases():
    st.title("📦 المشتريات (المواد الخام)")
    with st.form("purchase_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            supplier = st.text_input("اسم المورد")
            item = st.text_input("اسم المادة")
        with col2:
            amount = st.number_input("المبلغ الإجمالي (د.ك)", min_value=0.000, step=0.100, format="%.3f")
            notes = st.text_input("ملاحظات (اختياري)")

        if st.form_submit_button("➕ حفظ المشتريات", use_container_width=True):
            if not supplier.strip() or not item.strip() or amount <= 0:
                st.warning("يرجى إدخال اسم المورد والمادة ومبلغ أكبر من الصفر.")
            else:
                conn = get_connection()
                c = conn.cursor()
                c.execute(
                    "INSERT INTO purchases (date, supplier, item, amount, notes) VALUES (?, ?, ?, ?, ?)",
                    (datetime.now().strftime("%Y-%m-%d"), supplier.strip(), item.strip(), amount, notes.strip())
                )
                conn.commit()
                conn.close()
                st.success("تم حفظ المشتريات بنجاح!")

    st.write("---")
    st.subheader("آخر المشتريات")
    conn = get_connection()
    df = pd.read_sql_query("SELECT date, supplier, item, amount, notes FROM purchases ORDER BY id DESC", conn)
    conn.close()
    st.dataframe(df, use_container_width=True)

def show_expenses():
    st.title("💸 المصروفات")
    with st.form("expense_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("نوع المصروف", ["إيجار", "كهرباء وماء", "غاز", "صيانة", "تسويق", "أخرى"])
        with col2:
            amount = st.number_input("المبلغ (د.ك)", min_value=0.000, step=0.100, format="%.3f")
            notes = st.text_input("ملاحظات (اختياري)")

        if st.form_submit_button("➕ حفظ المصروف", use_container_width=True):
            if amount <= 0:
                st.warning("يرجى إدخال مبلغ أكبر من الصفر.")
            else:
                conn = get_connection()
                c = conn.cursor()
                c.execute(
                    "INSERT INTO expenses (date, category, amount, notes) VALUES (?, ?, ?, ?)",
                    (datetime.now().strftime("%Y-%m-%d"), category, amount, notes.strip())
                )
                conn.commit()
                conn.close()
                st.success("تم حفظ المصروف بنجاح!")

    st.write("---")
    st.subheader("آخر المصروفات")
    conn = get_connection()
    df = pd.read_sql_query("SELECT date, category, amount, notes FROM expenses ORDER BY id DESC", conn)
    conn.close()
    st.dataframe(df, use_container_width=True)

def show_salaries():
    st.title("👨‍🍳 الرواتب")
    default_month = datetime.now().strftime("%Y-%m")
    with st.form("salary_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            month = st.text_input("الشهر", value=default_month)
            employee = st.text_input("اسم الموظف")
        with col2:
            basic = st.number_input("الراتب الأساسي (د.ك)", min_value=0.000, step=10.0, format="%.3f")
            allowances = st.number_input("البدلات (د.ك)", min_value=0.000, step=5.0, format="%.3f")
            deductions = st.number_input("الخصومات (د.ك)", min_value=0.000, step=5.0, format="%.3f")

        if st.form_submit_button("➕ حفظ الراتب", use_container_width=True):
            net = basic + allowances - deductions
            if not employee.strip() or net < 0:
                st.warning("يرجى إدخال اسم الموظف والتأكد من أن صافي الراتب غير سالب.")
            else:
                conn = get_connection()
                c = conn.cursor()
                c.execute(
                    "INSERT INTO salaries (month, employee, basic, allowances, deductions, net) VALUES (?, ?, ?, ?, ?, ?)",
                    (month.strip(), employee.strip(), basic, allowances, deductions, net)
                )
                conn.commit()
                conn.close()
                st.success(f"تم حفظ راتب {employee} بصافي {net:.3f} د.ك")

    st.write("---")
    st.subheader("آخر الرواتب")
    conn = get_connection()
    df = pd.read_sql_query("SELECT month, employee, basic, allowances, deductions, net FROM salaries ORDER BY id DESC", conn)
    conn.close()
    st.dataframe(df, use_container_width=True)

def show_reports():
    st.title("📊 التقارير المالية")

    col_d1, col_d2 = st.columns(2)
    with col_d1:
        start_date = st.date_input("من تاريخ", value=date.today().replace(day=1))
    with col_d2:
        end_date = st.date_input("إلى تاريخ", value=date.today())

    s_str = start_date.strftime("%Y-%m-%d")
    e_str = end_date.strftime("%Y-%m-%d")
    month_prefix = start_date.strftime("%Y-%m")

    conn = get_connection()
    sales_total = pd.read_sql_query(
        "SELECT COALESCE(SUM(total), 0) AS total FROM sales WHERE substr(date, 1, 10) BETWEEN ? AND ?",
        conn, params=(s_str, e_str)
    ).iloc[0]["total"]

    purchases_total = pd.read_sql_query(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM purchases WHERE date BETWEEN ? AND ?",
        conn, params=(s_str, e_str)
    ).iloc[0]["total"]

    expenses_total = pd.read_sql_query(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM expenses WHERE date BETWEEN ? AND ?",
        conn, params=(s_str, e_str)
    ).iloc[0]["total"]

    salaries_total = pd.read_sql_query(
        "SELECT COALESCE(SUM(net), 0) AS total FROM salaries WHERE month = ?",
        conn, params=(month_prefix,)
    ).iloc[0]["total"]
    conn.close()

    profit = sales_total - (purchases_total + expenses_total + salaries_total)

    col1, col2 = st.columns(2)
    with col1:
        st.metric("💰 إجمالي المبيعات", f"{sales_total:.3f} د.ك")
        st.metric("💸 إجمالي المصروفات", f"{expenses_total:.3f} د.ك")
    with col2:
        st.metric("📦 إجمالي المشتريات", f"{purchases_total:.3f} د.ك")
        st.metric(f"👨‍🍳 رواتب ({month_prefix})", f"{salaries_total:.3f} د.ك")

    st.write("---")
    if profit >= 0:
        st.success(f"### صافي الربح: {profit:.3f} د.ك")
    else:
        st.error(f"### صافي الخسارة: {abs(profit):.3f} د.ك")

# ==========================================
# 7. الشاشة الرئيسية والتنقل
# ==========================================
def show_main_app():
    role = st.session_state["role"]

    with st.sidebar:
        st.markdown(f"### مرحباً، {st.session_state['username']} 👋")
        st.markdown(f"**الصلاحية:** {role}")
        st.write("---")

        if role == "مدير":
            options = ["المبيعات", "المشتريات", "المصروفات", "الرواتب", "التقارير"]
        elif role == "كاشير":
            options = ["المبيعات"]
        elif role == "محاسب":
            options = ["المشتريات", "المصروفات", "الرواتب", "التقارير"]
        else:
            options = ["المبيعات"]

        page = st.radio("انتقل إلى:", options)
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

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if st.session_state["logged_in"]:
    show_main_app()
else:
    show_login_page()
