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

# كود CSS لتكبير الخطوط وعكس الاتجاه
st.markdown("""
    <style>
        .block-container {padding-top: 2rem; padding-bottom: 1rem;}
        [data-testid="stSidebar"] {width: 220px !important;}
        [data-testid="stDataFrame"] {direction: rtl;}
        
        /* تكبير الأزرار وتخليها شكل كروت أبيض */
        div.stButton > button {
            height: 100px !important;
            width: 100% !important;
            border-radius: 12px !important;
            background-color: #ffffff !important;
            border: 2px solid #e5e7eb !important;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
            transition: all 0.2s !important;
        }
        
        div.stButton > button:hover {
            border-color: #d32f2f !important;
            background-color: #fef2f2 !important;
        }
        
        /* تنسيق النص جوه الزرار */
        div.stButton > button p {
            font-size: 18px !important; 
            font-weight: bold !important;
            color: #1f2937 !important;
            margin-bottom: 5px !important;
        }
        
        div.stButton > button span {
            font-size: 18px !important; 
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
    
    # الأزرار تاخد 3/4 المساحة والسلة 1/4
    col_menu, col_cart = st.columns([3, 1])
    
    with col_menu:
        tabs = st.tabs(list(menu_data.keys()))
        for i, (category, items) in enumerate(menu_data.items()):
            with tabs[i]:
                # عكس الأعمدة عشان تبدأ من اليمين
                cols = st.columns(3)
                reversed_cols = list(reversed(cols)) 
                
                for index, (item_name, item_price) in enumerate(items.items()):
                    col_index = index % 3
                    with reversed_cols[col_index]:
                        # شكل الزرار: الاسم فوق والسعر تحت
                        button_text = f"{item_name}\n{item_price:.3f} د.ك"
                        
                        if st.button(button_text, key=f"btn_{item_name}", use_container_width=True):
                            st.session_state['cart'].append({"item": item_name, "price": item_price, "qty": 1})
                            st.rerun()

    with col_cart:
        st.subheader("🛒 السلة")
        if not st.session_state['cart']:
            st.info("السلة فارغة.")
        else:
            # رجعنا الجدول بتاع الفاتورة
            df_cart = pd.DataFrame(st.session_state['cart'])
            df_grouped = df_cart.groupby(['item', 'price']).agg({'qty': 'sum'}).reset_index()
            df_grouped['total'] = df_grouped['price'] * df_grouped['qty']
            
            # عرض الجدول
            st.dataframe(df_grouped[['item', 'qty', 'total']], use_container_width=True, hide_index=True)
            
            total_bill = df_grouped['total'].sum()
            st.markdown(f"### **الإجمالي: {total_bill:.3f} د.ك**")
            
            # زرار الحذف
            if st.button("🗑️ إلغاء الفاتورة", use_container_width=True):
                st.session_state['cart'] = []
                st.rerun()

            # زرار الحفظ
            if st.button("✅ حفظ الفاتورة", use_container_width=True, type="primary"):
                conn = sqlite3.connect('restaurant.db')
                c = conn.cursor()
                for _, row in df_grouped.iterrows():
                    c.execute("INSERT INTO sales (date, item, price, qty, total, user) VALUES (?, ?, ?, ?, ?, ?)",
                              (datetime.now().strftime("%Y-%m-%d %H:%M"), row['item'], row['price'], row['qty'], row['total'], st.session_state['username']))
                conn.commit()
                conn.close()
                
                st.success("تم الحفظ!")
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

# كود CSS: تكبير الكروت، تصغير القائمة، وإخفاء زرار "أضف"
st.markdown("""
    <style>
        .block-container {padding-top: 2rem; padding-bottom: 1rem;}
        [data-testid="stSidebar"] {width: 220px !important;}
        [data-testid="stDataFrame"] {direction: rtl;}

        /* تنسيق الكارت */
        .menu-card {
            background-color: white;
            border: 2px solid #e5e7eb;
            border-radius: 12px;
            padding: 15px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: -15px; /* عشان يلزق في الزرار اللي تحته */
            height: 100px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            direction: rtl;
            position: relative;
            z-index: 1;
        }
        
        /* إخفاء زرار "أضف" بشكل كامل ولكن يظل شغال */
        div.stButton > button {
            background: transparent !important;
            color: transparent !important;
            border: none !important;
            height: 30px !important; /* مساحة صغيرة عشان ميبوظش الشكل */
            width: 100% !important;
            position: relative;
            z-index: 2;
        }
        div.stButton > button:hover {
            border: none !important;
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
                for index, (item_name, item_price) in enumerate(items.items()):
                    col_index = index % 3
                    with cols[col_index]:
                        # عرض الكارت
                        st.markdown(f"""
                        <div class="menu-card">
                            <div style="font-size: 20px; font-weight: bold; color: #1f2937; margin-bottom: 8px;">{item_name}</div>
                            <div style="font-size: 18px; font-weight: 900; color: #d32f2f;">{item_price:.3f} د.ك</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # الزرار الشفاف (هيظهر كمساحة فاضية تحت الكارت)
                        st.button("أضف", key=f"btn_{item_name}", use_container_width=True)
                        # لو الكاشير دوس على الزرار
                        if st.session_state.get(f"btn_{item_name}"):
                             st.session_state['cart'].append({"item": item_name, "price": item_price, "qty": 1})
                             st.session_state[f"btn_{item_name}"] = False
                             st.rerun()
                        
    with col_cart:
        st.subheader("🛒 السلة")
        if not st.session_state['cart']:
            st.info("السلة فارغة.")
        else:
            for idx, item in enumerate(st.session_state['cart']):
                col_item, col_qty, col_del = st.columns([3, 1, 1])
                with col_item:
                    st.write(f"**{item['item']}**")
                with col_qty:
                    st.write(f"{item['qty']} × {item['price']:.3f}")
                with col_del:
                    # زرار الحذف
                    if st.button("❌", key=f"del_{idx}"):
                        st.session_state['cart'].pop(idx)
                        st.rerun()
                
            total_bill = sum(item['price'] * item['qty'] for item in st.session_state['cart'])
            st.markdown(f"### **الإجمالي: {total_bill:.3f} د.ك**")
            
            if st.button("✅ حفظ الفاتورة", use_container_width=True, type="primary"):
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
