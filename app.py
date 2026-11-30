import streamlit as st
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

# كود CSS: تصميم القائمة الجانبية + تصميم أزرار الأصناف
st.markdown("""
    <style>
        /* إجبار الاتجاه من اليمين لليسار */
        html, body, [class*="css"] {
            direction: rtl;
            text-align: right;
        }
        
        .block-container {padding-top: 2rem; padding-bottom: 1rem; padding-left: 1rem; padding-right: 1rem;}
        
        /* تصغير القائمة الجانبية */
        [data-testid="stSidebar"] {
            width: 200px !important; 
            min-width: 200px !important;
            direction: rtl;
            background-color: #f8f9fa;
        }
        
        [data-testid="stSidebar"] * {
            font-size: 14px !important;
        }
        
        [data-testid="stSidebar"] div.stButton > button {
            height: 40px !important;
            font-size: 14px !important;
            padding: 5px !important;
            border-radius: 8px !important;
            box-shadow: none !important;
            background-color: transparent !important;
            border: 1px solid #d1d5db !important;
        }

        /* تكبير خط التبويبات */
        button[data-baseweb="tab"] {
            font-size: 20px !important;
            font-weight: bold !important;
            padding: 10px 15px !important;
        }

        /* تصميم أزرار الأصناف (الكروت) */
        div[data-testid="stHorizontalBlock"] div.stButton > button {
            height: 110px !important;
            width: 100% !important;
            border-radius: 12px !important;
            background-color: #ffffff !important;
            border: 2px solid #e5e7eb !important;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
            transition: all 0.2s !important;
            white-space: normal !important; /* مهم جداً عشان الكلام ميتقطعش */
        }
        
        div[data-testid="stHorizontalBlock"] div.stButton > button:hover {
            border-color: #d32f2f !important;
            background-color: #fef2f2 !important;
        }
        
        div[data-testid="stHorizontalBlock"] div.stButton > button p {
            font-size: 20px !important; 
            font-weight: bold !important;
            color: #1f2937 !important;
            margin: 0;
        }
        
        div[data-testid="stHorizontalBlock"] div.stButton > button span {
            font-size: 20px !important; 
            font-weight: 900 !important; 
            color: #d32f2f !important; 
        }

        /* تنسيق الجدول */
        [data-testid="stTable"], [data-testid="stDataFrame"] {
            direction: rtl !important;
            text-align: right !important;
            width: 100% !important;
        }
        
        /* تنسيق خاص جداً لأزرار الإلغاء عشان الكلام ميتقطعش */
        div.element-container div.stButton > button {
            white-space: normal !important;
            height: auto !important;
            min-height: 40px !important;
            font-size: 14px !important;
            border: 1px solid #ff4b4b !important;
            color: #ff4b4b !important;
            background-color: white !important;
        }
        div.element-container div.stButton > button:hover {
            background-color: #ff4b4b !important;
            color: white !important;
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
                cols = st.columns(3)
                reversed_cols = list(reversed(cols)) 
                
                for index, (item_name, item_price) in enumerate(items.items()):
                    col_index = index % 3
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
            # عرض السلة في جدول
            df_cart = pd.DataFrame(st.session_state['cart'])
            df_grouped = df_cart.groupby(['item', 'price']).agg({'qty': 'sum'}).reset_index()
            df_grouped['total'] = df_grouped['price'] * df_grouped['qty']
            
            st.table(df_grouped[['item', 'qty', 'total']])
            
            total_bill = df_grouped['total'].sum()
            st.markdown(f"### **الإجمالي: {total_bill:.3f} د.ك**")
            
            # أزرار إلغاء الأصناف
            st.write("**لإلغاء صنف، اضغط عليه:**")
            
            # عرض زرار إلغاء واحد لكل صنف موجود في السلة
            for i, item in enumerate(st.session_state['cart']):
                # عرض الكلمة كاملة ومن غير ما تتقطع
                if st.button(f"إلغاء صنف: {item['item']}", key=f"cancel_{i}_{item['item']}", use_container_width=True):
                    st.session_state['cart'].pop(i)
                    st.rerun()
            
            st.write("---")
            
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
            
            if st.button("🗑️ إلغاء الفاتورة بالكامل", use_container_width=True):
                st.session_state['cart'] = []
                st.rerun()

# ==========================================
# 7. الشاشة الرئيسية وإدارة الصلاحيات
# ==========================================
def show_main_app():
    role = st.session_state['role']
    
    with st.sidebar:
        st.markdown(f"### {st.session_state['username']} 👋")
        st.markdown(f"**{role}**")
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
        if st.button("🚪 خروج", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    if page == "المبيعات":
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
    elif page == "التقارير":
        st.title("📊 التقارير")
        st.info("سيتم إضافة شاشة التقارير هنا قريباً.")

# ==========================================
# 8. إدارة حالة التطبيق
# ==========================================
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if st.session_state['logged_in']:
    show_main_app()
else:
    show_login_page()
