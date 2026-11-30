import streamlit as st
import pandas as pd
import sqlite3
import hashlib
from datetime import datetime

# ==========================================
# 1. إعدادات الصفحة
# ==========================================
st.set_page_config(
    page_title="كاشير - فطاير جمعية العدان التركي",
    page_icon="🥐",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
    <style>
        html, body, [class*="css"] {
            direction: rtl;
            text-align: right;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #f8f9fa;
        }

        /* شريط علوي للكاشير */
        .pos-header {
            background: linear-gradient(90deg, #b71c1c 0%, #d32f2f 100%);
            color: #ffffff;
            padding: 14px 22px;
            border-radius: 14px;
            margin-bottom: 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 4px 12px rgba(183, 28, 28, 0.18);
        }

        .pos-header h2 {
            margin: 0;
            font-size: 24px;
            font-weight: 800;
            color: #ffffff;
        }

        .pos-badge {
            background-color: rgba(255, 255, 255, 0.16);
            padding: 6px 14px;
            border-radius: 999px;
            font-size: 14px;
            font-weight: 700;
        }

        /* تنسيق التبويبات */
        button[data-baseweb="tab"] {
            font-size: 18px !important;
            font-weight: 800 !important;
            padding: 10px 18px !important;
        }

        /* كروت الأصناف */
        div.stButton > button {
            min-height: 86px !important;
            width: 100% !important;
            border-radius: 14px !important;
            background-color: #ffffff !important;
            border: 1.5px solid #e5e7eb !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05) !important;
            white-space: pre-wrap !important;
            padding: 12px 10px !important;
            transition: all 0.15s ease-in-out !important;
        }

        div.stButton > button:hover {
            border-color: #d32f2f !important;
            background-color: #fff5f5 !important;
            transform: translateY(-1px);
        }

        div.stButton > button p {
            font-size: 16px !important;
            font-weight: 800 !important;
            color: #111827 !important;
            margin: 0 !important;
            line-height: 1.4 !important;
        }

        /* أزرار التحكم الصغيرة داخل السلة */
        .qty-btn div.stButton > button {
            min-height: 36px !important;
            padding: 4px 8px !important;
            border-radius: 8px !important;
            box-shadow: none !important;
        }

        .qty-btn div.stButton > button p {
            font-size: 14px !important;
        }

        /* بطاقة السلة */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border: 1.5px solid #e5e7eb !important;
            border-radius: 16px !important;
            padding: 16px !important;
            background-color: #ffffff !important;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.05) !important;
        }

        .total-box {
            background-color: #fef2f2;
            border: 1.5px solid #fecaca;
            border-radius: 12px;
            padding: 12px 14px;
            margin: 12px 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .total-label {
            font-size: 18px;
            font-weight: 800;
            color: #7f1d1d;
        }

        .total-amount {
            font-size: 22px;
            font-weight: 900;
            color: #b91c1c;
        }
    </style>
""", unsafe_allow_html=True)

DB_PATH = "restaurant.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


# ==========================================
# 2. قاعدة البيانات والمصادقة
# ==========================================
def make_hashes(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY, password TEXT, role TEXT)""")

    c.execute("SELECT 1 FROM users WHERE username='cashier'")
    if not c.fetchone():
        c.execute("INSERT OR IGNORE INTO users VALUES (?,?,?)", ("admin", make_hashes("admin123"), "مدير"))
        c.execute("INSERT OR IGNORE INTO users VALUES (?,?,?)", ("cashier", make_hashes("123456"), "كاشير"))
        c.execute("INSERT OR IGNORE INTO users VALUES (?,?,?)", ("accountant", make_hashes("123456"), "محاسب"))

    c.execute("""CREATE TABLE IF NOT EXISTS sales(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_no TEXT,
            date TEXT,
            item TEXT,
            price REAL,
            qty INTEGER,
            total REAL,
            payment_method TEXT,
            user TEXT)""")

    # ترقية الجدول بأمان إذا كان قديماً بدون بعض الأعمدة
    c.execute("PRAGMA table_info(sales)")
    existing_cols = {row[1] for row in c.fetchall()}
    if "receipt_no" not in existing_cols:
        c.execute("ALTER TABLE sales ADD COLUMN receipt_no TEXT DEFAULT ''")
    if "payment_method" not in existing_cols:
        c.execute("ALTER TABLE sales ADD COLUMN payment_method TEXT DEFAULT 'كاش'")

    conn.commit()
    conn.close()


init_db()


def login_user(username: str, password: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT username, role FROM users WHERE LOWER(username)=? AND password=?",
        (username.strip().lower(), make_hashes(password))
    )
    row = c.fetchone()
    conn.close()
    return row if row else None


def show_login():
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align:center; color:#b91c1c;'>🥐 فطاير جمعية العدان التركي</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#4b5563; font-size:18px;'>نقطة بيع الكاشير</p>", unsafe_allow_html=True)

    _, col_mid, _ = st.columns([1.2, 1.6, 1.2])
    with col_mid:
        with st.container(border=True):
            with st.form("cashier_login_form"):
                username = st.text_input("👤 اسم المستخدم", placeholder="مثال: cashier")
                password = st.text_input("🔒 كلمة المرور", type="password", placeholder="••••••")
                submitted = st.form_submit_button("دخول الكاشير", use_container_width=True, type="primary")

                if submitted:
                    auth = login_user(username, password)
                    if auth:
                        st.session_state["logged_in"] = True
                        st.session_state["username"] = auth[0]
                        st.session_state["role"] = auth[1]
                        st.session_state["cart"] = []
                        st.session_state["last_receipt"] = None
                        st.rerun()
                    else:
                        st.error("❌ بيانات الدخول غير صحيحة")


# ==========================================
# 3. بيانات القائمة وإدارة السلة
# ==========================================
MENU_DATA = {
    "المشلتت": {
        "مشلتت سادة": 1.500,
        "مشلتت قشطة عسل": 1.750,
        "مشلتت كرافت": 1.750,
        "مشلتت لحم": 1.750,
        "مشلتت حلوم": 1.750,
        "مشلتت عكاوي": 1.750,
        "مشلتت بيتزا": 1.750,
        "مشلتت لبنة": 1.750,
        "مشلتت نوتيلا": 1.750,
        "مشلتت دجاج": 1.750,
    },
    "اللحوم": {
        "لحم سادة طازج": 0.450,
        "لحم دبس رمان": 0.500,
        "نقانق سادة": 0.400,
        "نقانق كاتشب": 0.500,
        "دجاج مكسيكي": 0.500,
        "همبرجر": 0.600,
        "شاورما دجاج": 0.500,
    },
    "الأجبان": {
        "جبن عكاوي": 0.450,
        "جبن حلوم سادة": 0.450,
        "جبن موزاريلا": 0.450,
        "جبن كرافت": 0.450,
        "لبنة سادة": 0.500,
        "لبنة فلافل": 0.500,
        "بيض سادة": 0.500,
        "بيض نقانق": 0.600,
    },
    "الخضروات": {
        "فلافل مشكل": 0.350,
        "بطاطا مهروسة": 0.350,
        "محمرة سادة": 0.400,
        "زعتر سادة مفتوح": 0.250,
        "زعتر جبن": 0.500,
        "سبانخ سادة": 0.400,
    },
    "البيتزا": {
        "بيتزا خضار": 2.000,
        "بيتزا مرجريتا": 2.000,
        "بيتزا لحم": 2.000,
        "بيتزا دجاج": 2.000,
    },
    "الوجبات": {
        "وجبة تشكن": 1.500,
        "وجبة طلياني": 1.500,
        "وجبة شح": 1.500,
        "وجبة زعيم": 1.500,
    },
    "المقبلات": {
        "شيبسي": 0.500,
        "بطاطا مقلية": 0.750,
    },
    "المشروبات": {
        "بيبسي": 0.150,
        "سفن اب": 0.150,
        "مياه": 0.100,
    },
}


def add_item(name: str, price: float):
    for row in st.session_state["cart"]:
        if row["item"] == name:
            row["qty"] += 1
            return
    st.session_state["cart"].append({"item": name, "price": price, "qty": 1})


def generate_receipt_no() -> str:
    return f"INV-{datetime.now().strftime('%y%m%d-%H%M%S')}"


def save_invoice(payment_method: str):
    cart = st.session_state["cart"]
    if not cart:
        return None

    receipt_no = generate_receipt_no()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cashier_name = st.session_state["username"]

    conn = get_connection()
    c = conn.cursor()
    for row in cart:
        line_total = round(row["price"] * row["qty"], 3)
        c.execute(
            """INSERT INTO sales (receipt_no, date, item, price, qty, total, payment_method, user)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (receipt_no, now_str, row["item"], row["price"], row["qty"], line_total, payment_method, cashier_name)
        )
    conn.commit()
    conn.close()

    total_amount = sum(round(r["price"] * r["qty"], 3) for r in cart)
    st.session_state["last_receipt"] = {
        "receipt_no": receipt_no,
        "time": now_str,
        "payment": payment_method,
        "total": total_amount,
        "items_count": sum(r["qty"] for r in cart),
    }
    st.session_state["cart"] = []
    return receipt_no


def get_today_summary():
    today_str = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT receipt_no, date, item, qty, total, payment_method FROM sales WHERE substr(date, 1, 10) = ? ORDER BY id DESC",
        conn,
        params=(today_str,)
    )
    conn.close()

    total_sales = float(df["total"].sum()) if not df.empty else 0.0
    invoices_count = int(df["receipt_no"].nunique()) if not df.empty else 0
    return total_sales, invoices_count, df


# ==========================================
# 4. واجهة الكاشير الرئيسية
# ==========================================
def show_cashier_pos():
    if "cart" not in st.session_state:
        st.session_state["cart"] = []
    if "last_receipt" not in st.session_state:
        st.session_state["last_receipt"] = None

    today_total, invoices_count, today_df = get_today_summary()
    now_label = datetime.now().strftime("%Y-%m-%d | %I:%M %p")

    st.markdown(f"""
        <div class="pos-header">
            <div>
                <h2>🥐 كاشير فطاير جمعية العدان التركي</h2>
            </div>
            <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
                <span class="pos-badge">👤 {st.session_state['username']} ({st.session_state['role']})</span>
                <span class="pos-badge">🧾 فواتير اليوم: {invoices_count}</span>
                <span class="pos-badge">💰 مبيعات اليوم: {today_total:.3f} د.ك</span>
                <span class="pos-badge">🕒 {now_label}</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    col_top_left, col_top_right = st.columns([3, 1])
    with col_top_left:
        search_query = st.text_input("🔎 بحث سريع عن صنف", placeholder="اكتب اسم الصنف مثلاً: مشلتت، لحم، زعتر، بيبسي...")
    with col_top_right:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 تسجيل الخروج", key="logout_btn", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    if st.session_state["last_receipt"]:
        lr = st.session_state["last_receipt"]
        st.success(
            f"✅ تم حفظ الفاتورة **{lr['receipt_no']}** | طريقة الدفع: **{lr['payment']}** | "
            f"عدد القطع: **{lr['items_count']}** | الإجمالي: **{lr['total']:.3f} د.ك**"
        )

    col_menu, col_cart = st.columns([2.75, 1.25], gap="large")

    # الجهة اليمنى: الأصناف
    with col_menu:
        if search_query.strip():
            q = search_query.strip()
            matches = []
            for cat, items in MENU_DATA.items():
                for name, price in items.items():
                    if q in name or q in cat:
                        matches.append((cat, name, price))

            st.subheader(f"نتائج البحث ({len(matches)})")
            if not matches:
                st.info("لا توجد أصناف مطابقة للبحث.")
            else:
                cols = st.columns(3, gap="medium")
                rev_cols = list(reversed(cols))
                for idx, (cat, name, price) in enumerate(matches):
                    with rev_cols[idx % 3]:
                        if st.button(f"{name}\n{price:.3f} د.ك  •  {cat}", key=f"srch_{idx}_{name}", use_container_width=True):
                            add_item(name, price)
                            st.rerun()
        else:
            tabs = st.tabs(list(MENU_DATA.keys()))
            for t_idx, (_, items) in enumerate(MENU_DATA.items()):
                with tabs[t_idx]:
                    cols = st.columns(3, gap="medium")
                    rev_cols = list(reversed(cols))
                    for i_idx, (name, price) in enumerate(items.items()):
                        with rev_cols[i_idx % 3]:
                            if st.button(f"{name}\n{price:.3f} د.ك", key=f"cat_{t_idx}_{i_idx}_{name}", use_container_width=True):
                                add_item(name, price)
                                st.rerun()

    # الجهة اليسرى: الفاتورة الحالية
    with col_cart:
        with st.container(border=True):
            st.markdown("### 🧾 الفاتورة الحالية")
            cart = st.session_state["cart"]

            if not cart:
                st.info("اختر أصنافاً من القائمة لبدء الفاتورة.")
            else:
                delete_index = None
                for idx, row in enumerate(cart):
                    line_total = round(row["price"] * row["qty"], 3)
                    c_name, c_plus, c_qty, c_minus, c_del = st.columns([3.4, 0.9, 0.9, 0.9, 0.9])

                    with c_name:
                        st.markdown(f"**{row['item']}**")
                        st.caption(f"{row['price']:.3f} × {row['qty']} = **{line_total:.3f} د.ك**")

                    st.markdown('<div class="qty-btn">', unsafe_allow_html=True)
                    with c_plus:
                        if st.button("+", key=f"plus_{idx}", use_container_width=True):
                            row["qty"] += 1
                            st.rerun()
                    with c_qty:
                        st.markdown(f"<div style='text-align:center; padding-top:6px; font-weight:800;'>{row['qty']}</div>", unsafe_allow_html=True)
                    with c_minus:
                        if st.button("-", key=f"minus_{idx}", use_container_width=True):
                            if row["qty"] > 1:
                                row["qty"] -= 1
                            else:
                                delete_index = idx
                            st.rerun()
                    with c_del:
                        if st.button("✕", key=f"del_{idx}", use_container_width=True):
                            delete_index = idx
                    st.markdown('</div>', unsafe_allow_html=True)

                    st.markdown("<hr style='margin:6px 0; border-color:#f1f5f9;'>", unsafe_allow_html=True)

                if delete_index is not None:
                    cart.pop(delete_index)
                    st.rerun()

                total_bill = sum(round(r["price"] * r["qty"], 3) for r in cart)
                total_items = sum(r["qty"] for r in cart)

                st.markdown(f"""
                    <div class="total-box">
                        <span class="total-label">الإجمالي ({total_items} قطعة)</span>
                        <span class="total-amount">{total_bill:.3f} د.ك</span>
                    </div>
                """, unsafe_allow_html=True)

                payment_method = st.radio(
                    "طريقة الدفع",
                    ["كاش", "كي نت (KNET)"],
                    horizontal=True,
                    label_visibility="collapsed"
                )

                if st.button("✅ تأكيد وحفظ الفاتورة", key="save_invoice_btn", use_container_width=True, type="primary"):
                    save_invoice(payment_method)
                    st.rerun()

                if st.button("🗑️ تفريغ السلة", key="clear_cart_btn", use_container_width=True):
                    st.session_state["cart"] = []
                    st.rerun()

    # سجل سريع لفواتير اليوم أسفل الصفحة
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("📋 سجل مبيعات اليوم (للكاشير)", expanded=False):
        if today_df.empty:
            st.caption("لم يتم تسجيل فواتير اليوم بعد.")
        else:
            st.dataframe(
                today_df.rename(columns={
                    "receipt_no": "رقم الفاتورة",
                    "date": "الوقت",
                    "item": "الصنف",
                    "qty": "الكمية",
                    "total": "الإجمالي (د.ك)",
                    "payment_method": "طريقة الدفع"
                }),
                use_container_width=True,
                hide_index=True
            )


if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if st.session_state["logged_in"]:
    show_cashier_pos()
else:
    show_login()
