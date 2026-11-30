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
# 5. الشريط العلوي (بدل الشريط الجانبي)
# ==========================================
st.markdown("""
<style>
    .block-container { padding-top: 3.4rem !important; }
    .st-key-topbar { background: #1e293b; border-radius: 14px; padding: 8px 14px !important; }
    .st-key-topbar .tb-brand { color: #fff; font-size: 17px; font-weight: 900; white-space: nowrap; padding-top: 4px; }
    .st-key-topbar .tb-meta { color: #cbd5e1; font-size: 13px; font-weight: 700; white-space: nowrap; padding-top: 7px; text-align: center !important; }
    .st-key-topbar .tb-meta b { color: #fff; }
    .st-key-topbar div.stButton > button { background: #334155; border: none; min-height: 36px; }
    .st-key-topbar div.stButton > button p { color: #f1f5f9; font-weight: 800; font-size: 13px; }
    .st-key-topbar div.stButton > button[kind="primary"] { background: #f97316; }
    .st-key-topbar div.stButton > button:hover { background: #475569; }

    /* شريط الأقسام الملوّن */
    [class*="st-key-cat_"] div.stButton > button {
        min-height: 54px; border-radius: 12px; border: none; color: #fff;
        box-shadow: 0 2px 6px rgba(0,0,0,.12);
    }
    [class*="st-key-cat_"] div.stButton > button p { color: #fff !important; font-weight: 900; font-size: 15px; }
    [class*="st-key-cat_"] div.stButton > button[kind="secondary"] { opacity: .55; }
    [class*="st-key-cat_"] div.stButton > button[kind="primary"] { outline: 3px solid #0f172a; outline-offset: 2px; }

    /* بلاطات الأصناف */
    [class*="st-key-tile_"] { position: relative; border-radius: 12px; overflow: hidden; background: #fff;
        border: 1px solid #e2e8f0; box-shadow: 0 1px 3px rgba(0,0,0,.06); gap: 0 !important; transition: transform .1s; }
    [class*="st-key-tile_"]:hover { transform: scale(1.02); box-shadow: 0 4px 12px rgba(0,0,0,.12); }
    [class*="st-key-tile_"]:active { transform: scale(.98); }
    [class*="st-key-tile_"] .stElementContainer:has(.stButton) { position: absolute !important; inset: 0; z-index: 5; margin: 0 !important; width: 100% !important; }
    [class*="st-key-tile_"] .stButton, [class*="st-key-tile_"] .stButton > button { width: 100% !important; height: 100% !important; opacity: 0; cursor: pointer; }
    .tile { direction: rtl; text-align: center; }
    .tile-top { height: 78px; display: flex; align-items: center; justify-content: center; position: relative; }
    .tile-top img { width: 100%; height: 100%; object-fit: cover; }
    .tile-top .emoji { font-size: 44px; }
    .tile-name { font-size: 15px; font-weight: 900; color: #0f172a; padding: 6px 6px 0; line-height: 1.3; min-height: 44px;
                 display: flex; align-items: center; justify-content: center; text-align: center !important; }
    .tile-price { font-size: 14px; font-weight: 800; color: #475569; padding-bottom: 8px; text-align: center !important; }
    .tile-badge { position: absolute; top: 6px; left: 6px; background: #0f172a; color: #fff; border-radius: 999px;
                  min-width: 26px; height: 26px; font-size: 13px; font-weight: 900; display: flex; align-items: center; justify-content: center; }

    /* لوحة الطلب */
    .st-key-order_panel { background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 12px !important;
                          box-shadow: 0 2px 10px rgba(0,0,0,.05); }
    .ord-head { display: flex; justify-content: space-between; align-items: center; direction: rtl; }
    .ord-head .t { font-size: 19px; font-weight: 900; color: #0f172a; }
    .ord-head .n { font-size: 12px; font-weight: 800; color: #64748b; background: #f1f5f9; padding: 3px 8px; border-radius: 6px; }
    .st-key-otype [data-testid="stRadioGroup"] { display: grid !important; grid-template-columns: repeat(3, 1fr); gap: 6px; }
    .st-key-otype .stElementContainer { width: 100% !important; }
    .st-key-otype label[data-testid="stRadioOption"] { width: 100%; justify-content: center; border-radius: 9px; padding: 6px 0;
        background: #f1f5f9; margin: 0 !important; }
    .st-key-otype label[data-testid="stRadioOption"] > div > div:first-child { display: none; }
    .st-key-otype label[data-testid="stRadioOption"][data-selected="true"] { background: #0f172a; }
    .st-key-otype label[data-testid="stRadioOption"][data-selected="true"] p { color: #fff !important; }
    .st-key-otype label[data-testid="stRadioOption"] p { font-weight: 800 !important; font-size: 14px !important; }

    [class*="st-key-oline_"] { border-bottom: 1px dashed #e2e8f0; padding: 6px 0 !important; gap: 0 !important; }
    .ol-name { font-size: 14px; font-weight: 800; color: #0f172a; line-height: 1.3; }
    .ol-sub { font-size: 12px; color: #64748b; font-weight: 700; }
    .ol-tot { font-size: 14px; font-weight: 900; color: #0f172a; text-align: left !important; padding-top: 4px; }
    .ol-qty { text-align: center !important; font-size: 15px; font-weight: 900; padding-top: 4px; }
    [class*="st-key-oline_"] div.stButton > button { min-height: 30px !important; height: 30px; padding: 0 !important;
        border-radius: 50% !important; width: 30px !important; background: #f1f5f9; border: none; }
    [class*="st-key-oline_"] div.stButton > button p { font-weight: 900; font-size: 15px; }
    [class*="st-key-oline_"] [data-testid="stColumn"] { min-width: 0 !important; }
    .ord-empty { text-align: center !important; color: #94a3b8; font-weight: 700; padding: 40px 0; }
    .ord-empty .i { font-size: 42px; display: block; }

    .sumbox { background: #f8fafc; border-radius: 10px; padding: 8px 12px; margin-top: 8px; direction: rtl; }
    .sumbox .r { display: flex; justify-content: space-between; font-size: 13px; font-weight: 700; color: #475569; padding: 2px 0; }
    .sumbox .r.g { font-size: 18px; font-weight: 900; color: #0f172a; border-top: 1px solid #e2e8f0; margin-top: 4px; padding-top: 6px; }

    .st-key-ord_actions div.stButton > button { min-height: 38px; border-radius: 9px; background: #f1f5f9; border: none; }
    .st-key-ord_actions div.stButton > button p { font-size: 13px; font-weight: 800; color: #334155; }
    .st-key-pay_btn button { min-height: 58px !important; border-radius: 12px !important; background: #16a34a !important; border: none !important; }
    .st-key-pay_btn button p { color: #fff !important; font-size: 19px !important; font-weight: 900 !important; }
    .st-key-pay_btn button:hover { background: #15803d !important; }
    .st-key-pay_btn button:disabled { background: #cbd5e1 !important; }

    /* نافذة الدفع */
    .st-key-paym [data-testid="stRadioGroup"] { display: grid !important; grid-template-columns: 1fr 1fr; gap: 10px; }
    .st-key-paym .stElementContainer { width: 100% !important; }
    .st-key-paym label[data-testid="stRadioOption"] { width: 100%; justify-content: center; border: 2px solid #e2e8f0;
        border-radius: 12px; padding: 14px 0; margin: 0 !important; }
    .st-key-paym label[data-testid="stRadioOption"][data-selected="true"] { border-color: #16a34a; background: #f0fdf4; }
    .st-key-paym label[data-testid="stRadioOption"] p { font-size: 16px !important; font-weight: 900 !important; }
    .change-box { text-align: center !important; font-size: 22px; font-weight: 900; padding: 10px; border-radius: 10px; background: #f0fdf4; color: #166534; }
    .st-key-confirm_pay button { background: #16a34a !important; border: none !important; min-height: 50px; }
    .st-key-confirm_pay button p { font-size: 17px !important; font-weight: 900 !important; }
    [class*="st-key-qc_"] button p { font-size: 12px !important; font-weight: 800 !important; }
    .due-box { text-align: center !important; font-size: 28px; font-weight: 900; color: #0f172a; }
</style>
""", unsafe_allow_html=True)

CATEGORY_COLORS = ["#ea580c", "#dc2626", "#ca8a04", "#16a34a", "#db2777", "#7c3aed", "#0891b2", "#2563eb"]
ORDER_TYPES = ["سفري", "محلي", "توصيل"]


def cat_color(cat: str) -> str:
    return CATEGORY_COLORS[list(MENU_DATA).index(cat) % len(CATEGORY_COLORS)]


def render_top_bar():
    today_sales, inv_count = get_today_totals()
    page = st.session_state.get("page", "cashier")
    with st.container(key="topbar"):
        c = st.columns([2.2, 1.4, 1.6, 1, 1.1, 1, 0.8], gap="small", vertical_alignment="center")
        c[0].markdown(f"<div class='tb-brand'>🥐 {SHOP_NAME}</div>", unsafe_allow_html=True)
        c[1].markdown(f"<div class='tb-meta'>👤 <b>{html.escape(st.session_state['username'])}</b></div>", unsafe_allow_html=True)
        c[2].markdown(f"<div class='tb-meta'>اليوم: <b>{inv_count}</b> فاتورة · <b>{today_sales:.3f}</b> د.ك</div>",
                      unsafe_allow_html=True)
        for col, (key, label) in zip(c[3:6], [("cashier", "🧾 الكاشير"), ("history", "📊 المبيعات"), ("settings", "⚙️ الاعدادات")]):
            with col:
                if st.button(label, key=f"nav_{key}", use_container_width=True,
                             type="primary" if page == key else "secondary"):
                    st.session_state["page"] = key
                    st.rerun()
        with c[6]:
            if st.button("خروج", key="nav_logout", use_container_width=True):
                st.session_state.clear()
                st.rerun()


# ==========================================
# 6. شاشة الكاشير
# ==========================================
def product_tile(name: str, price: float, key: str):
    qty = get_cart_qty(name)
    color = cat_color(ITEM_CATEGORY.get(name, list(MENU_DATA)[0]))
    badge = f"<div class='tile-badge'>{qty}</div>" if qty else ""
    with st.container(key=f"tile_{key}"):
        st.markdown(f"""
            <div class="tile">
                <div class="tile-top" style="background:{color}22; border-bottom: 4px solid {color};">{item_image_html(name)}{badge}</div>
                <div class="tile-name">{html.escape(name)}</div>
                <div class="tile-price">{price:.3f} د.ك</div>
            </div>""", unsafe_allow_html=True)
        if st.button(f"إضافة {name}", key=f"tbtn_{key}", use_container_width=True):
            add_to_cart(name, price)
            st.rerun()


def tiles_grid(items, prefix: str, n_cols: int = 5):
    items = list(items)
    for start in range(0, len(items), n_cols):
        cols = st.columns(n_cols, gap="small")
        for off, (name, price) in enumerate(items[start:start + n_cols]):
            with cols[off]:
                product_tile(name, price, f"{prefix}_{start + off}")


@st.dialog("الدفع")
def payment_dialog():
    cart = st.session_state["cart"]
    total = sum(round(r["price"] * r["qty"], 3) for r in cart)
    st.markdown(f"<div class='due-box'>{total:.3f} د.ك</div>", unsafe_allow_html=True)
    with st.container(key="paym"):
        method = st.radio("طريقة الدفع", ["💵 كاش", "💳 كي نت (KNET)"], horizontal=True, label_visibility="collapsed")
    payment_method = "كاش" if "كاش" in method else "كي نت (KNET)"
    if payment_method == "كاش":
        st.session_state.setdefault("paid", float(total))
        q = st.columns(5)
        for col, v in zip(q, [None, 1, 5, 10, 20]):
            with col:
                if st.button("المبلغ بالظبط" if v is None else f"{v} د.ك", key=f"qc_{v}", use_container_width=True):
                    st.session_state["paid"] = float(total if v is None else v)
        paid = st.number_input("المبلغ المستلم من العميل (د.ك)", min_value=0.0, step=0.250, format="%.3f", key="paid")
        change = paid - total
        if change >= 0:
            st.markdown(f"<div class='change-box'>الباقي للعميل: {change:.3f} د.ك</div>", unsafe_allow_html=True)
        else:
            st.error(f"المبلغ ناقص {abs(change):.3f} د.ك")
    else:
        change = 0
    if st.button("✅ تأكيد وحفظ الفاتورة", key="confirm_pay", type="primary", use_container_width=True,
                 disabled=change < 0):
        save_invoice_to_db(payment_method, auto_print=st.session_state.get("auto_print", True))
        st.rerun()


def render_order_panel():
    cart = st.session_state["cart"]
    st.session_state.setdefault("order_type", "سفري")
    _, inv_count = get_today_totals()
    with st.container(key="order_panel"):
        st.markdown(f"<div class='ord-head'><span class='t'>الطلب الحالي</span><span class='n'>#{inv_count + 1}</span></div>",
                    unsafe_allow_html=True)
        with st.container(key="otype"):
            st.session_state["order_type"] = st.radio("نوع الطلب", ORDER_TYPES, horizontal=True,
                                                      label_visibility="collapsed",
                                                      index=ORDER_TYPES.index(st.session_state["order_type"]))

        if not cart:
            st.markdown("<div class='ord-empty'><span class='i'>🛒</span>اختر الأصناف من القائمة</div>", unsafe_allow_html=True)
        else:
            with st.container(height=330, border=False):
                to_delete = None
                for idx, row in enumerate(cart):
                    with st.container(key=f"oline_{idx}"):
                        c_name, c_plus, c_qty, c_minus, c_tot = st.columns([2.6, 0.55, 0.5, 0.55, 1.1],
                                                                          gap="small", vertical_alignment="center")
                        c_name.markdown(f"<div class='ol-name'>{html.escape(row['item'])}</div>"
                                        f"<div class='ol-sub'>{row['price']:.3f} د.ك</div>", unsafe_allow_html=True)
                        with c_plus:
                            if st.button("+", key=f"p_{idx}"):
                                row["qty"] += 1
                                st.rerun()
                        c_qty.markdown(f"<div class='ol-qty'>{row['qty']}</div>", unsafe_allow_html=True)
                        with c_minus:
                            if st.button("−", key=f"m_{idx}"):
                                if row["qty"] > 1:
                                    row["qty"] -= 1
                                else:
                                    to_delete = idx
                        c_tot.markdown(f"<div class='ol-tot'>{row['price'] * row['qty']:.3f}</div>", unsafe_allow_html=True)
                if to_delete is not None:
                    cart.pop(to_delete)
                    st.rerun()

        total = sum(round(r["price"] * r["qty"], 3) for r in cart)
        pcs = sum(r["qty"] for r in cart)
        st.markdown(f"""
            <div class="sumbox">
                <div class="r"><span>عدد القطع</span><span>{pcs}</span></div>
                <div class="r"><span>المجموع الفرعي</span><span>{total:.3f} د.ك</span></div>
                <div class="r g"><span>الإجمالي</span><span>{total:.3f} د.ك</span></div>
            </div>""", unsafe_allow_html=True)

        with st.container(key="ord_actions"):
            a1, a2 = st.columns(2, gap="small")
            with a1:
                if st.button("🖨️ آخر فاتورة", key="reprint_btn", use_container_width=True):
                    if st.session_state["last_invoice"]:
                        st.session_state["trigger_print"] = True
                        st.rerun()
                    else:
                        st.toast("لا توجد فاتورة محفوظة بعد.")
            with a2:
                if st.button("🗑️ إلغاء الطلب", key="cancel_bill_btn", use_container_width=True, disabled=not cart):
                    st.session_state["cart"] = []
                    st.rerun()

        if st.button(f"الدفع  ·  {total:.3f} د.ك", key="pay_btn", use_container_width=True, disabled=not cart):
            st.session_state.pop("paid", None)
            payment_dialog()


def show_cashier():
    st.session_state.setdefault("cat", list(MENU_DATA)[0])
    col_menu, col_order = st.columns([2.9, 1.2], gap="medium")  # RTL: القائمة يمين والطلب شمال

    with col_menu:
        search_txt = st.text_input("بحث", placeholder="🔎 ابحث عن صنف...", label_visibility="collapsed")

        if st.session_state["last_invoice"]:
            last_inv = st.session_state["last_invoice"]
            with st.expander(f"🧾 آخر فاتورة ({last_inv['receipt_no']}) — {last_inv['total']:.3f} د.ك",
                             expanded=st.session_state["trigger_print"]):
                render_printable_receipt(last_inv, auto_open=st.session_state["trigger_print"])
                st.session_state["trigger_print"] = False

        cats = list(MENU_DATA)
        cc = st.columns(len(cats), gap="small")
        css = "".join(f".st-key-cat_{i} button {{ background: {cat_color(c)} !important; }}" for i, c in enumerate(cats))
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
        for i, (col, cat) in enumerate(zip(cc, cats)):
            with col:
                with st.container(key=f"cat_{i}"):
                    if st.button(f"{CATEGORY_EMOJI.get(cat, '')} {cat}", key=f"catbtn_{i}", use_container_width=True,
                                 type="primary" if st.session_state["cat"] == cat and not search_txt.strip() else "secondary"):
                        st.session_state["cat"] = cat
                        st.rerun()

        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
        if search_txt.strip():
            q = search_txt.strip()
            matches = [(n, p) for items in MENU_DATA.values() for n, p in items.items() if q in n]
            if matches:
                tiles_grid(matches, "s")
            else:
                st.info("لا توجد أصناف مطابقة.")
        else:
            cat = st.session_state["cat"]
            tiles_grid(MENU_DATA[cat].items(), f"c{cats.index(cat)}")

    with col_order:
        render_order_panel()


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

    render_top_bar()
    page = st.session_state["page"]
    if page == "history":
        show_history()
    elif page == "settings":
        show_settings()
    else:
        show_cashier()
else:
    show_login()
