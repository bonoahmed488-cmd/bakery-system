import streamlit as st
import pandas as pd
import sqlite3
import hashlib
import html
import base64
import os
from datetime import datetime

# ==========================================
# 1. إعدادات الصفحة
# ==========================================
SHOP_NAME = "فطاير جمعية العدان التركي"

st.set_page_config(
    page_title=f"كاشير - {SHOP_NAME}",
    page_icon="🥐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&display=swap');

    html, body, [class*="css"], .stApp, button, input, textarea, select {
        font-family: 'Cairo', 'Segoe UI', Tahoma, sans-serif !important;
    }
    .stApp { background-color: #f6f7f9; }
    .stApp, .stMarkdown, p, label, h1, h2, h3, h4 { direction: rtl; text-align: right; }

    [data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none; }
    .block-container {
        padding-top: 3.6rem !important; padding-bottom: 1rem !important;
        padding-left: 1.2rem !important; padding-right: 1.2rem !important;
        max-width: 100% !important;
    }

    /* ---------- الشريط الجانبي (يمين) ---------- */
    .st-key-side_nav {
        background: #ffffff; border-radius: 16px; padding: 14px 10px !important;
        border: 1px solid #eceef1; min-height: 88vh;
    }
    .brand-box { display: flex; align-items: center; gap: 10px; direction: rtl;
                 padding: 4px 4px 14px 4px; border-bottom: 1px solid #eceef1; margin-bottom: 10px; }
    .brand-logo { width: 56px; height: 56px; border-radius: 12px; background: #fff7ed;
                  display: flex; align-items: center; justify-content: center; font-size: 34px;
                  box-shadow: 0 2px 6px rgba(0,0,0,.06); flex-shrink: 0; }
    .brand-text { line-height: 1.25; text-align: left; direction: ltr; }
    .brand-text .lbl { font-size: 12px; color: #6b7280; font-weight: 700; letter-spacing: .5px; }
    .brand-text .name { font-size: 14px; color: #111827; font-weight: 900; text-transform: uppercase; }
    .brand-text .role { font-size: 11px; color: #b45309; font-weight: 700; }

    .st-key-side_nav div.stButton > button {
        justify-content: flex-start; background: transparent; border: none; box-shadow: none;
        border-radius: 10px; min-height: 40px; color: #374151; direction: rtl;
    }
    .st-key-side_nav div.stButton > button p { font-size: 14px; font-weight: 700; }
    .st-key-side_nav div.stButton > button:hover { background: #f3f4f6; color: #111827; }
    .st-key-side_nav div.stButton > button[kind="primary"] { background: #eef0f3; color: #111827; }
    .side-stats { margin-top: 14px; padding-top: 12px; border-top: 1px solid #eceef1; direction: rtl; }
    .side-stat { background: #f9fafb; border-radius: 10px; padding: 8px 10px; margin-bottom: 8px; }
    .side-stat .k { font-size: 11px; color: #6b7280; font-weight: 700; }
    .side-stat .v { font-size: 15px; color: #111827; font-weight: 900; }

    /* ---------- التبويبات ---------- */
    .stTabs [data-baseweb="tab-list"] { gap: 22px; direction: rtl; border-bottom: 1px solid #e5e7eb; flex-wrap: wrap; }
    .stTabs button[data-baseweb="tab"] { padding: 4px 2px !important; background: transparent; }
    .stTabs button[data-baseweb="tab"] p { font-size: 18px !important; font-weight: 800 !important; color: #374151; }
    .stTabs button[aria-selected="true"] p { color: #111827 !important; }
    .stTabs [data-baseweb="tab-highlight"] { background-color: #dc2626 !important; height: 3px; }

    /* ---------- كروت الأصناف ---------- */
    [class*="st-key-card_"] {
        position: relative; background: #ffffff; border: 1px solid #e5e7eb; border-radius: 14px;
        padding: 6px !important; gap: 0 !important; transition: all .15s ease;
        box-shadow: 0 1px 4px rgba(0,0,0,.04);
    }
    [class*="st-key-card_"]:hover { border-color: #16a34a; box-shadow: 0 4px 14px rgba(22,163,74,.15); transform: translateY(-1px); }
    [class*="st-key-card_"] .stElementContainer:has(.stButton) {
        position: absolute !important; inset: 0; z-index: 5; margin: 0 !important; width: 100% !important;
    }
    [class*="st-key-card_"] .stButton, [class*="st-key-card_"] .stButton > button {
        width: 100% !important; height: 100% !important; opacity: 0; cursor: pointer;
    }
    .p-card { direction: rtl; text-align: center; }
    .p-img { position: relative; height: 96px; border-radius: 10px; background: #f1f2f4;
             display: flex; align-items: center; justify-content: center; overflow: hidden; }
    .p-img img { height: 100%; width: 100%; object-fit: cover; }
    .p-img .emoji { font-size: 56px; line-height: 1; }
    .p-badge { position: absolute; top: 6px; right: 6px; background: #3b82f6; color: #fff;
               font-size: 13px; font-weight: 900; min-width: 24px; height: 24px; border-radius: 6px;
               display: flex; align-items: center; justify-content: center; padding: 0 6px; }
    .p-name { font-size: 17px; font-weight: 900; color: #111827; margin-top: 6px; line-height: 1.3;
              text-align: center !important; }
    .p-price { font-size: 16px; font-weight: 800; color: #111827; text-align: center !important; padding-bottom: 4px; }

    /* ---------- لوحة الفاتورة (يسار) ---------- */
    .st-key-invoice_panel {
        background: #ffffff; border: 1px solid #e5e7eb; border-radius: 16px; padding: 16px 12px !important;
        box-shadow: 0 2px 10px rgba(0,0,0,.04);
    }
    .inv-title { text-align: center !important; font-size: 21px; font-weight: 900; color: #111827; margin: 4px 0 12px 0; }
    table.inv { width: 100%; border-collapse: collapse; direction: rtl; font-size: 13px; }
    table.inv th { background: #f3f4f6; font-weight: 800; color: #374151; padding: 7px 4px; border: 1px solid #e5e7eb; text-align: center; }
    table.inv td { padding: 8px 4px; border: 1px solid #e5e7eb; text-align: center; color: #111827; }
    table.inv td.n { text-align: right; font-weight: 700; }
    .inv-empty { text-align: center !important; color: #9ca3af; padding: 26px 0; font-weight: 700; }
    .grand { text-align: center !important; font-size: 21px; font-weight: 900; color: #111827;
             padding: 14px 0 8px 0; margin-top: 12px; border-top: 1px solid #e5e7eb; direction: rtl; }
    .grand small { font-size: 13px; color: #6b7280; font-weight: 700; display: block; }

    /* أزرار التعديل الصغيرة */
    [class*="st-key-row_"] { gap: 0 !important; }
    [class*="st-key-row_"] div.stButton > button {
        min-height: 26px !important; height: 26px !important; padding: 0 !important;
        border-radius: 6px !important; background: #f9fafb !important; border: 1px solid #e5e7eb !important;
    }
    [class*="st-key-row_"] div.stButton > button p { font-size: 13px !important; font-weight: 900 !important; }
    .row-lbl { font-size: 12px; font-weight: 700; color: #374151; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; padding-top: 3px; }

    /* كروت طريقة الدفع */
    .st-key-pay_box .stElementContainer { width: 100% !important; }
    .st-key-pay_box [data-testid="stRadioGroup"] { display: grid !important; grid-template-columns: 1fr 1fr; gap: 10px; width: 100%; }
    .st-key-pay_box [data-testid="stRadioGroup"] > div { width: 100%; margin: 0 !important; }
    .st-key-pay_box label[data-testid="stRadioOption"] {
        width: 100%; border: 1.5px solid #e5e7eb; border-radius: 12px; padding: 12px 8px; margin: 0 !important;
        background: #ffffff; min-height: 96px; cursor: pointer; display: flex; align-items: center; justify-content: center;
    }
    .st-key-pay_box label[data-testid="stRadioOption"] > div { flex-direction: column-reverse; align-items: center; gap: 4px; }
    .st-key-pay_box label[data-testid="stRadioOption"][data-selected="true"] { border-color: #1f8a4c; background: #f0fdf4; box-shadow: 0 0 0 1px #1f8a4c inset; }
    .st-key-pay_box label[data-testid="stRadioOption"] p {
        font-size: 15px !important; font-weight: 800 !important; text-align: center !important;
        white-space: pre-line; line-height: 1.6;
    }
    .st-key-pay_box label[data-testid="stRadioOption"] p::first-line { font-size: 30px; }

    /* زر الحفظ الأخضر */
    .st-key-save_bill_btn button {
        min-height: 50px !important; border-radius: 10px !important; background: #2f8f57 !important;
        border: none !important; box-shadow: 0 3px 10px rgba(47,143,87,.3) !important;
    }
    .st-key-save_bill_btn button p { color: #fff !important; font-size: 17px !important; font-weight: 900 !important; }
    .st-key-save_bill_btn button:hover { background: #267a49 !important; }
    .st-key-cancel_bill_btn button { min-height: 34px !important; border-radius: 8px !important; }
    .st-key-cancel_bill_btn button p { font-size: 13px !important; color: #b91c1c !important; font-weight: 700 !important; }

    /* شريط علوي صغير */
    .top-pill { display: inline-block; background: #ffffff; border: 1px solid #e5e7eb; color: #1f2937;
                padding: 5px 12px; border-radius: 9px; font-size: 13px; font-weight: 800; margin-left: 6px; }
    .page-title { font-size: 22px; font-weight: 900; color: #111827; margin-bottom: 6px; }
    div[data-testid="stTextInput"] input { direction: rtl; text-align: right; }
</style>
""", unsafe_allow_html=True)

DB_PATH = "restaurant.db"
IMAGES_DIR = "images"   # ضع صور الأصناف هنا بنفس اسم الصنف، مثال: images/مشلتت سادة.jpg


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


# ==========================================
# 2. قاعدة البيانات وتسجيل الدخول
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


def change_password(username: str, old_pw: str, new_pw: str) -> bool:
    if not login_user(username, old_pw):
        return False
    conn = get_connection()
    conn.execute("UPDATE users SET password=? WHERE username=?", (make_hashes(new_pw), username))
    conn.commit()
    conn.close()
    return True


def show_login():
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown(f"<h2 style='text-align:center;'>🥐 {SHOP_NAME}</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; color:#6b7280;'>تسجيل دخول الكاشير</p>", unsafe_allow_html=True)

    _, mid, _ = st.columns([1.2, 1.5, 1.2])
    with mid:
        with st.container(border=True):
            with st.form("login_form"):
                username = st.text_input("اسم المستخدم", placeholder="cashier")
                password = st.text_input("كلمة المرور", type="password", placeholder="••••••")
                if st.form_submit_button("دخول", use_container_width=True, type="primary"):
                    auth = login_user(username, password)
                    if auth:
                        st.session_state["logged_in"] = True
                        st.session_state["username"] = auth[0]
                        st.session_state["role"] = auth[1]
                        st.session_state["cart"] = []
                        st.session_state["last_invoice"] = None
                        st.session_state["trigger_print"] = False
                        st.session_state["page"] = "cashier"
                        st.rerun()
                    else:
                        st.error("اسم المستخدم أو كلمة المرور غير صحيحة.")


# ==========================================
# 3. بيانات الأصناف والصور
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

# أيقونة احتياطية لكل قسم لو مفيش صورة للصنف
CATEGORY_EMOJI = {
    "المشلتت": "🫓",
    "اللحوم": "🥩",
    "الأجبان": "🧀",
    "الخضروات": "🥬",
    "البيتزا": "🍕",
    "الوجبات": "🍱",
    "المقبلات": "🍟",
    "المشروبات": "🥤",
}

# (اختياري) رابط صورة لصنف معيّن، مثال:
# ITEM_IMAGES = {"مشلتت سادة": "https://example.com/mshaltat.jpg"}
ITEM_IMAGES = {}

ITEM_CATEGORY = {name: cat for cat, items in MENU_DATA.items() for name in items}


@st.cache_data(show_spinner=False)
def _local_image_data_uri(item_name: str):
    for ext in ("jpg", "jpeg", "png", "webp"):
        path = os.path.join(IMAGES_DIR, f"{item_name}.{ext}")
        if os.path.exists(path):
            mime = "jpeg" if ext in ("jpg", "jpeg") else ext
            with open(path, "rb") as f:
                return f"data:image/{mime};base64,{base64.b64encode(f.read()).decode()}"
    return None


def item_image_html(item_name: str) -> str:
    src = ITEM_IMAGES.get(item_name) or _local_image_data_uri(item_name)
    if src:
        return f"<img src='{html.escape(src, quote=True)}' alt=''>"
    return f"<span class='emoji'>{CATEGORY_EMOJI.get(ITEM_CATEGORY.get(item_name, ''), '🥐')}</span>"


# ==========================================
# 4. الفاتورة والطباعة
# ==========================================
def get_cart_qty(item_name: str) -> int:
    for row in st.session_state.get("cart", []):
        if row["item"] == item_name:
            return row["qty"]
    return 0


def add_to_cart(item_name: str, price: float):
    for row in st.session_state["cart"]:
        if row["item"] == item_name:
            row["qty"] += 1
            return
    st.session_state["cart"].append({"item": item_name, "price": price, "qty": 1})


def save_invoice_to_db(payment_method: str, auto_print: bool = True):
    cart = st.session_state["cart"]
    if not cart:
        return None

    receipt_no = f"INV-{datetime.now().strftime('%y%m%d-%H%M%S')}"
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cashier_name = st.session_state["username"]

    items_copy = []
    conn = get_connection()
    c = conn.cursor()
    for row in cart:
        line_total = round(row["price"] * row["qty"], 3)
        c.execute(
            """INSERT INTO sales (receipt_no, date, item, price, qty, total, payment_method, user)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (receipt_no, now_str, row["item"], row["price"], row["qty"], line_total, payment_method, cashier_name)
        )
        items_copy.append({"item": row["item"], "price": row["price"], "qty": row["qty"], "total": line_total})
    conn.commit()
    conn.close()

    total_amount = sum(i["total"] for i in items_copy)
    st.session_state["last_invoice"] = {
        "receipt_no": receipt_no,
        "date": now_str,
        "payment_method": payment_method,
        "cashier": cashier_name,
        "items": items_copy,
        "total": total_amount,
    }
    st.session_state["cart"] = []
    st.session_state["trigger_print"] = auto_print
    return receipt_no


def load_invoice_from_db(receipt_no: str):
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT date, item, price, qty, total, payment_method, user FROM sales WHERE receipt_no=? ORDER BY id",
        conn, params=(receipt_no,)
    )
    conn.close()
    if df.empty:
        return None
    return {
        "receipt_no": receipt_no,
        "date": df["date"].iloc[0],
        "payment_method": df["payment_method"].iloc[0],
        "cashier": df["user"].iloc[0],
        "items": df[["item", "price", "qty", "total"]].to_dict("records"),
        "total": float(df["total"].sum()),
    }


def render_printable_receipt(invoice: dict, auto_open: bool = False):
    rows_html = []
    for row in invoice["items"]:
        rows_html.append(
            f"<tr>"
            f"<td>{html.escape(str(row['item']))}</td>"
            f"<td style='text-align:center;'>{int(row['qty'])}</td>"
            f"<td style='text-align:left;'>{float(row['price']):.3f}</td>"
            f"<td style='text-align:left;'>{float(row['total']):.3f}</td>"
            f"</tr>"
        )
    rows_block = "\n".join(rows_html)

    auto_script = "<script>setTimeout(function(){ window.print(); }, 250);</script>" if auto_open else ""

    parts = [
        "<!DOCTYPE html>",
        "<html lang='ar' dir='rtl'>",
        "<head>",
        "<meta charset='UTF-8'>",
        "<style>",
        "body { font-family: 'Segoe UI', Tahoma, sans-serif; margin: 0; padding: 12px; color: #111827; background: #ffffff; }",
        ".receipt-box { max-width: 340px; margin: auto; border: 1px dashed #9ca3af; padding: 12px; border-radius: 8px; }",
        ".center { text-align: center; }",
        ".title { font-size: 17px; font-weight: 900; margin-bottom: 4px; }",
        ".meta { font-size: 12px; color: #4b5563; margin-bottom: 8px; }",
        "table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 6px; }",
        "th, td { padding: 5px 3px; border-bottom: 1px dotted #d1d5db; }",
        "th { font-weight: 800; background: #f9fafb; text-align: right; }",
        ".total-row { display: flex; justify-content: space-between; font-size: 16px; font-weight: 900; margin-top: 10px; padding-top: 8px; border-top: 2px solid #111827; }",
        ".print-btn { display:block; margin: 10px auto 0; padding: 6px 18px; border-radius: 8px; border: 1px solid #d1d5db; background:#f9fafb; cursor:pointer; font-weight:700; }",
        "@media print { body { padding: 0; } .receipt-box { border: none; max-width: 100%; } .print-btn { display:none; } }",
        "</style>",
        "</head>",
        "<body>",
        "<div class='receipt-box'>",
        f"<div class='center title'>🥐 {SHOP_NAME}</div>",
        f"<div class='center meta'>إيصال مبيعات • رقم: {html.escape(str(invoice['receipt_no']))}</div>",
        "<div class='meta'>",
        f"<div>التاريخ: {html.escape(str(invoice['date']))}</div>",
        f"<div>الكاشير: {html.escape(str(invoice['cashier']))} | الدفع: {html.escape(str(invoice['payment_method']))}</div>",
        "</div>",
        "<table>",
        "<thead><tr><th>الصنف</th><th style='text-align:center;'>الكمية</th><th style='text-align:left;'>السعر</th><th style='text-align:left;'>المجموع</th></tr></thead>",
        f"<tbody>{rows_block}</tbody>",
        "</table>",
        "<div class='total-row'>",
        "<span>الإجمالي النهائي</span>",
        f"<span>{float(invoice['total']):.3f} د.ك</span>",
        "</div>",
        "<div class='center meta' style='margin-top:10px;'>شكراً لزيارتكم</div>",
        "</div>",
        "<button class='print-btn' onclick='window.print()'>🖨️ طباعة</button>",
        auto_script,
        "</body>",
        "</html>",
    ]
    st.components.v1.html("\n".join(parts), height=380, scrolling=True)


def get_today_totals():
    today_str = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT receipt_no, total FROM sales WHERE substr(date, 1, 10) = ?",
        conn, params=(today_str,)
    )
    conn.close()
    total_sales = float(df["total"].sum()) if not df.empty else 0.0
    inv_count = int(df["receipt_no"].nunique()) if not df.empty else 0
    return total_sales, inv_count


# ==========================================
# 5. الشريط الجانبي (يمين الشاشة)
# ==========================================
def render_side_nav():
    today_sales, inv_count = get_today_totals()
    page = st.session_state.get("page", "cashier")
    with st.container(key="side_nav"):
        st.markdown(f"""
            <div class="brand-box">
                <div class="brand-logo">🍞</div>
                <div class="brand-text">
                    <div class="lbl">CASHIER</div>
                    <div class="name">{html.escape(st.session_state['username'])}</div>
                    <div class="role">{html.escape(st.session_state.get('role', ''))}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)

        nav = [("cashier", "🧾  الكاشير"), ("history", "📊  سجل المبيعات"), ("settings", "⚙️  الاعدادات")]
        for key, label in nav:
            if st.button(label, key=f"nav_{key}", use_container_width=True,
                         type="primary" if page == key else "secondary"):
                st.session_state["page"] = key
                st.rerun()
        if st.button("↪️  خروج", key="nav_logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()

        st.markdown(f"""
            <div class="side-stats">
                <div class="side-stat"><div class="k">🧾 فواتير اليوم</div><div class="v">{inv_count}</div></div>
                <div class="side-stat"><div class="k">💰 مبيعات اليوم</div><div class="v">{today_sales:.3f} د.ك</div></div>
            </div>
        """, unsafe_allow_html=True)


# ==========================================
# 6. شاشة الكاشير
# ==========================================
def product_card(name: str, price: float, key: str):
    qty = get_cart_qty(name)
    badge = f"<div class='p-badge'>{qty}</div>" if qty > 0 else ""
    with st.container(key=f"card_{key}"):
        st.markdown(f"""
            <div class="p-card">
                <div class="p-img">{item_image_html(name)}{badge}</div>
                <div class="p-name">{html.escape(name)}</div>
                <div class="p-price">{price:.3f} د.ك</div>
            </div>
        """, unsafe_allow_html=True)
        if st.button(f"إضافة {name}", key=f"btn_{key}", use_container_width=True):
            add_to_cart(name, price)
            st.rerun()


def products_grid(items, prefix: str, n_cols: int = 3):
    items = list(items)
    for start in range(0, len(items), n_cols):
        cols = st.columns(n_cols, gap="small")  # الصفحة RTL: أول عمود على اليمين
        for offset, (name, price) in enumerate(items[start:start + n_cols]):
            with cols[offset]:
                product_card(name, price, f"{prefix}_{start + offset}")


def render_invoice_panel():
    cart = st.session_state["cart"]
    with st.container(key="invoice_panel"):
        st.markdown("<div class='inv-title'>الفاتورة الحالية</div>", unsafe_allow_html=True)

        if not cart:
            st.markdown("""
                <table class="inv"><thead><tr>
                    <th>الصنف</th><th>الكمية</th><th>السعر (د.ك)</th><th>المجموع (د.ك)</th>
                </tr></thead></table>
                <div class="inv-empty">🛒 اضغط على أي صنف لإضافته للفاتورة</div>
            """, unsafe_allow_html=True)
            return

        rows = "".join(
            f"<tr><td class='n'>{html.escape(r['item'])}</td><td><b>{r['qty']}</b></td>"
            f"<td>{r['price']:.3f}</td><td><b>{round(r['price'] * r['qty'], 3):.3f}</b></td></tr>"
            for r in cart
        )
        st.markdown(f"""
            <table class="inv">
                <thead><tr><th>الصنف</th><th>الكمية</th><th>السعر (د.ك)</th><th>المجموع (د.ك)</th></tr></thead>
                <tbody>{rows}</tbody>
            </table>
        """, unsafe_allow_html=True)

        # تعديل الكميات
        with st.expander("✏️ تعديل الكميات", expanded=False):
            to_delete = None
            for idx, row in enumerate(cart):
                with st.container(key=f"row_{idx}"):
                    c_name, c_plus, c_minus, c_del = st.columns([2.4, 0.6, 0.6, 0.8], gap="small")
                    with c_name:
                        st.markdown(f"<div class='row-lbl'>{html.escape(row['item'])} × {row['qty']}</div>",
                                    unsafe_allow_html=True)
                    with c_plus:
                        if st.button("＋", key=f"p_{idx}", use_container_width=True):
                            row["qty"] += 1
                            st.rerun()
                    with c_minus:
                        if st.button("－", key=f"m_{idx}", use_container_width=True):
                            if row["qty"] > 1:
                                row["qty"] -= 1
                            else:
                                to_delete = idx
                    with c_del:
                        if st.button("🗑", key=f"d_{idx}", use_container_width=True):
                            to_delete = idx
            if to_delete is not None:
                cart.pop(to_delete)
                st.rerun()

        total_bill = sum(round(r["price"] * r["qty"], 3) for r in cart)
        total_pcs = sum(r["qty"] for r in cart)
        st.markdown(f"""
            <div class="grand">المجموع الكلي: {total_bill:.3f} د.ك
                <small>{total_pcs} قطعة</small>
            </div>
        """, unsafe_allow_html=True)

        with st.container(key="pay_box"):
            pay_choice = st.radio(
                "طريقة الدفع",
                ["💳\nكي نت (KNET)", "💵\nكاش"],
                index=1,
                horizontal=True,
                label_visibility="collapsed",
            )
        payment_method = "كاش" if "كاش" in pay_choice else "كي نت (KNET)"

        if st.button("✅ تأكيد وحفظ الفاتورة", key="save_bill_btn", use_container_width=True):
            save_invoice_to_db(payment_method, auto_print=st.session_state.get("auto_print", True))
            st.rerun()

        if st.button("إلغاء الفاتورة بالكامل", key="cancel_bill_btn", use_container_width=True):
            st.session_state["cart"] = []
            st.rerun()


def show_cashier():
    # الصفحة RTL: أول عمود يظهر على اليمين
    col_menu, col_invoice = st.columns([2.9, 1.25], gap="medium")

    with col_menu:
        c_search, c_reprint = st.columns([2.6, 1], gap="small")
        with c_search:
            search_txt = st.text_input(
                "بحث", placeholder="🔎 ابحث عن صنف (مثال: مشلتت، لحم، جبن، زعتر، بيبسي)...",
                label_visibility="collapsed",
            )
        with c_reprint:
            if st.button("🖨️ طباعة آخر فاتورة", key="reprint_btn", use_container_width=True):
                if st.session_state["last_invoice"]:
                    st.session_state["trigger_print"] = True
                    st.rerun()
                else:
                    st.toast("لا توجد فاتورة محفوظة بعد.")

        if st.session_state["last_invoice"]:
            last_inv = st.session_state["last_invoice"]
            with st.expander(f"🧾 إيصال الفاتورة الأخيرة ({last_inv['receipt_no']}) — جاهز للطباعة",
                             expanded=st.session_state["trigger_print"]):
                render_printable_receipt(last_inv, auto_open=st.session_state["trigger_print"])
                if st.session_state["trigger_print"]:
                    st.session_state["trigger_print"] = False

        if search_txt.strip():
            q = search_txt.strip()
            matches = [(n, p) for items in MENU_DATA.values() for n, p in items.items() if q in n]
            if not matches:
                st.info("لا توجد أصناف مطابقة.")
            else:
                products_grid(matches, "s")
        else:
            tabs = st.tabs(list(MENU_DATA.keys()))
            for t_idx, (_, items) in enumerate(MENU_DATA.items()):
                with tabs[t_idx]:
                    products_grid(items.items(), f"m{t_idx}")

    with col_invoice:
        render_invoice_panel()


# ==========================================
# 7. سجل المبيعات
# ==========================================
def show_history():
    st.markdown("<div class='page-title'>📊 سجل المبيعات</div>", unsafe_allow_html=True)
    c_from, c_to = st.columns(2)
    with c_from:
        d_from = st.date_input("من تاريخ", value=datetime.now().date())
    with c_to:
        d_to = st.date_input("إلى تاريخ", value=datetime.now().date())

    conn = get_connection()
    df = pd.read_sql_query(
        """SELECT receipt_no, date, item, price, qty, total, payment_method, user
           FROM sales WHERE substr(date, 1, 10) BETWEEN ? AND ? ORDER BY id DESC""",
        conn, params=(str(d_from), str(d_to))
    )
    conn.close()

    if df.empty:
        st.info("لا توجد مبيعات في هذه الفترة.")
        return

    invoices = (df.groupby(["receipt_no", "date", "payment_method", "user"], as_index=False)
                  .agg(pcs=("qty", "sum"), الإجمالي=("total", "sum"))
                  .sort_values("date", ascending=False))

    cash = df[df["payment_method"] == "كاش"]["total"].sum()
    knet = df[df["payment_method"] != "كاش"]["total"].sum()
    m4, m3, m2, m1 = st.columns(4)
    m4.metric("إجمالي المبيعات", f"{df['total'].sum():.3f} د.ك")
    m3.metric("عدد الفواتير", invoices.shape[0])
    m2.metric("كاش", f"{cash:.3f} د.ك")
    m1.metric("كي نت", f"{knet:.3f} د.ك")

    st.markdown("#### الفواتير")
    st.dataframe(
        invoices.rename(columns={"receipt_no": "رقم الفاتورة", "date": "التاريخ",
                                 "payment_method": "الدفع", "user": "الكاشير", "pcs": "عدد القطع"}),
        use_container_width=True, hide_index=True,
        column_config={"الإجمالي": st.column_config.NumberColumn(format="%.3f")},
    )

    st.markdown("#### الأصناف الأكثر مبيعاً")
    top = (df.groupby("item", as_index=False).agg(الكمية=("qty", "sum"), الإجمالي=("total", "sum"))
             .sort_values("الكمية", ascending=False).rename(columns={"item": "الصنف"}))
    st.dataframe(top, use_container_width=True, hide_index=True,
                 column_config={"الإجمالي": st.column_config.NumberColumn(format="%.3f")})

    st.markdown("#### إعادة طباعة فاتورة")
    sel = st.selectbox("اختر رقم الفاتورة", invoices["receipt_no"].tolist())
    if sel:
        inv = load_invoice_from_db(sel)
        if inv:
            render_printable_receipt(inv, auto_open=False)


# ==========================================
# 8. الإعدادات
# ==========================================
def show_settings():
    st.markdown("<div class='page-title'>⚙️ الاعدادات</div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("**الطباعة**")
        st.session_state["auto_print"] = st.toggle(
            "طباعة الفاتورة تلقائياً عند الحفظ", value=st.session_state.get("auto_print", True))

    with st.container(border=True):
        st.markdown("**تغيير كلمة المرور**")
        with st.form("pw_form", clear_on_submit=True):
            old_pw = st.text_input("كلمة المرور الحالية", type="password")
            new_pw = st.text_input("كلمة المرور الجديدة", type="password")
            new_pw2 = st.text_input("تأكيد كلمة المرور الجديدة", type="password")
            if st.form_submit_button("حفظ", type="primary"):
                if not new_pw or new_pw != new_pw2:
                    st.error("كلمتا المرور الجديدتان غير متطابقتين.")
                elif change_password(st.session_state["username"], old_pw, new_pw):
                    st.success("تم تغيير كلمة المرور.")
                else:
                    st.error("كلمة المرور الحالية غير صحيحة.")

    st.caption(f"📷 لإضافة صور الأصناف: ضع الصور داخل مجلد «{IMAGES_DIR}» بجوار الملف، "
               "باسم الصنف نفسه (مثال: مشلتت سادة.jpg).")


# ==========================================
# 9. التشغيل
# ==========================================
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if st.session_state["logged_in"]:
    for k, v in (("cart", []), ("last_invoice", None), ("trigger_print", False),
                 ("page", "cashier"), ("auto_print", True)):
        st.session_state.setdefault(k, v)

    nav_col, main_col = st.columns([1.05, 6], gap="medium")  # الشريط الجانبي على اليمين
    with nav_col:
        render_side_nav()
    with main_col:
        page = st.session_state["page"]
        if page == "history":
            show_history()
        elif page == "settings":
            show_settings()
        else:
            show_cashier()
else:
    show_login()
