import streamlit as st
import pandas as pd
import sqlite3
import hashlib
import html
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
            background-color: #f4f6f8;
        }

        .block-container {
            padding-top: 0.9rem !important;
            padding-bottom: 1rem !important;
            padding-left: 1.3rem !important;
            padding-right: 1.3rem !important;
        }

        .top-bar {
            background: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            padding: 8px 16px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
        }

        .brand-title {
            font-size: 19px;
            font-weight: 900;
            color: #111827;
            margin: 0;
        }

        .stat-pill {
            background: #f3f4f6;
            color: #1f2937;
            padding: 4px 10px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 700;
        }

        button[data-baseweb="tab"] {
            font-size: 16px !important;
            font-weight: 800 !important;
            padding: 6px 14px !important;
        }

        /* أزرار الأصناف المدمجة */
        .pos-grid div.stButton > button {
            min-height: 62px !important;
            height: 62px !important;
            width: 100% !important;
            border-radius: 10px !important;
            background-color: #ffffff !important;
            border: 1.5px solid #e5e7eb !important;
            box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04) !important;
            white-space: pre-wrap !important;
            padding: 6px 8px !important;
        }

        .pos-grid div.stButton > button:hover {
            border-color: #16a34a !important;
            background-color: #f0fdf4 !important;
        }

        .pos-grid div.stButton > button p {
            font-size: 14px !important;
            font-weight: 800 !important;
            color: #111827 !important;
            margin: 0 !important;
            line-height: 1.25 !important;
        }

        /* أزرار التحكم الصغيرة في الفاتورة */
        .mini-btn div.stButton > button {
            min-height: 28px !important;
            height: 28px !important;
            width: 100% !important;
            padding: 0 4px !important;
            border-radius: 6px !important;
            background-color: #f9fafb !important;
            border: 1px solid #d1d5db !important;
            box-shadow: none !important;
        }

        .mini-btn div.stButton > button p {
            font-size: 12px !important;
            font-weight: 800 !important;
            color: #111827 !important;
        }

        .save-btn div.stButton > button {
            min-height: 44px !important;
            height: 44px !important;
            border-radius: 10px !important;
            background-color: #1f8a4c !important;
            color: #ffffff !important;
            border: none !important;
        }

        .save-btn div.stButton > button p {
            font-size: 16px !important;
            font-weight: 800 !important;
            color: #ffffff !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            border: 1px solid #e5e7eb !important;
            border-radius: 14px !important;
            padding: 12px 14px !important;
            background-color: #ffffff !important;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04) !important;
        }

        .bill-head {
            display: grid;
            grid-template-columns: 2.2fr 0.7fr 1fr 1.1fr;
            gap: 4px;
            background: #f3f4f6;
            padding: 6px 8px;
            border-radius: 7px;
            font-size: 12px;
            font-weight: 800;
            color: #374151;
            margin-bottom: 6px;
        }

        .bill-row {
            display: grid;
            grid-template-columns: 2.2fr 0.7fr 1fr 1.1fr;
            gap: 4px;
            align-items: center;
            padding: 5px 4px;
            border-bottom: 1px dashed #e5e7eb;
            font-size: 13px;
        }

        .grand-total-line {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 4px 6px 4px;
            border-top: 2px solid #111827;
            margin-top: 8px;
            font-size: 18px;
            font-weight: 900;
            color: #111827;
        }
    </style>
""", unsafe_allow_html=True)

DB_PATH = "restaurant.db"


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


def show_login():
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center;'>🥐 فطاير جمعية العدان التركي</h2>", unsafe_allow_html=True)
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
                        st.rerun()
                    else:
                        st.error("اسم المستخدم أو كلمة المرور غير صحيحة.")


# ==========================================
# 3. بيانات الأصناف والفاتورة والطباعة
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
        items_copy.append({
            "item": row["item"],
            "price": row["price"],
            "qty": row["qty"],
            "total": line_total
        })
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

    auto_script = (
        "<script>setTimeout(function(){ window.print(); }, 250);</script>"
        if auto_open else ""
    )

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
        "@media print { body { padding: 0; } .receipt-box { border: none; max-width: 100%; } }",
        "</style>",
        "</head>",
        "<body>",
        "<div class='receipt-box'>",
        "<div class='center title'>🥐 فطاير جمعية العدان التركي</div>",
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
        auto_script,
        "</body>",
        "</html>"
    ]

    receipt_html = "\n".join(parts)
    st.components.v1.html(receipt_html, height=340, scrolling=True)


def get_today_totals():
    today_str = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT receipt_no, total FROM sales WHERE substr(date, 1, 10) = ?",
        conn,
        params=(today_str,)
    )
    conn.close()
    total_sales = float(df["total"].sum()) if not df.empty else 0.0
    inv_count = int(df["receipt_no"].nunique()) if not df.empty else 0
    return total_sales, inv_count


# ==========================================
# 4. شاشة الكاشير الرئيسية
# ==========================================
def show_cashier():
    if "cart" not in st.session_state:
        st.session_state["cart"] = []
    if "last_invoice" not in st.session_state:
        st.session_state["last_invoice"] = None
    if "trigger_print" not in st.session_state:
        st.session_state["trigger_print"] = False

    today_sales, inv_count = get_today_totals()

    st.markdown(f"""
        <div class="top-bar">
            <div class="brand-title">🥐 فطاير جمعية العدان التركي — الكاشير</div>
            <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
                <span class="stat-pill">👤 {st.session_state['username']}</span>
                <span class="stat-pill">🧾 فواتير اليوم: {inv_count}</span>
                <span class="stat-pill">💰 مبيعات اليوم: {today_sales:.3f} د.ك</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    c_search, c_print_last, c_logout = st.columns([3.4, 0.9, 0.7], gap="small")
    with c_search:
        search_txt = st.text_input(
            "بحث",
            placeholder="🔎 ابحث عن صنف (مثال: مشلتت، لحم، جبن، زعتر، بيبسي)...",
            label_visibility="collapsed"
        )
    with c_print_last:
        if st.button("🖨️ طباعة آخر فاتورة", key="reprint_btn", use_container_width=True):
            if st.session_state["last_invoice"]:
                st.session_state["trigger_print"] = True
                st.rerun()
            else:
                st.toast("لا توجد فاتورة محفوظة بعد.")
    with c_logout:
        if st.button("خروج", key="logout_btn", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    if st.session_state["last_invoice"]:
        last_inv = st.session_state["last_invoice"]
        with st.expander(
            f"🧾 إيصال الفاتورة الأخيرة ({last_inv['receipt_no']}) — جاهز للطباعة",
            expanded=st.session_state["trigger_print"]
        ):
            render_printable_receipt(last_inv, auto_open=st.session_state["trigger_print"])
            if st.session_state["trigger_print"]:
                st.session_state["trigger_print"] = False

    col_menu, col_invoice = st.columns([2.75, 1.25], gap="medium")

    with col_menu:
        st.markdown('<div class="pos-grid">', unsafe_allow_html=True)
        if search_txt.strip():
            q = search_txt.strip()
            matches = [
                (name, price)
                for items in MENU_DATA.values()
                for name, price in items.items()
                if q in name
            ]
            if not matches:
                st.info("لا توجد أصناف مطابقة.")
            else:
                cols = st.columns(4, gap="small")
                rev_cols = list(reversed(cols))
                for idx, (name, price) in enumerate(matches):
                    qty_in_cart = get_cart_qty(name)
                    badge = f"  [{qty_in_cart}]" if qty_in_cart > 0 else ""
                    with rev_cols[idx % 4]:
                        if st.button(f"{name}{badge}\n{price:.3f} د.ك", key=f"s_{idx}_{name}", use_container_width=True):
                            add_to_cart(name, price)
                            st.rerun()
        else:
            tabs = st.tabs(list(MENU_DATA.keys()))
            for t_idx, (_, items) in enumerate(MENU_DATA.items()):
                with tabs[t_idx]:
                    cols = st.columns(4, gap="small")
                    rev_cols = list(reversed(cols))
                    for i_idx, (name, price) in enumerate(items.items()):
                        qty_in_cart = get_cart_qty(name)
                        badge = f"  [{qty_in_cart}]" if qty_in_cart > 0 else ""
                        with rev_cols[i_idx % 4]:
                            if st.button(f"{name}{badge}\n{price:.3f} د.ك", key=f"m_{t_idx}_{i_idx}_{name}", use_container_width=True):
                                add_to_cart(name, price)
                                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with col_invoice:
        with st.container(border=True):
            st.markdown("#### الفاتورة الحالية")
            cart = st.session_state["cart"]

            if not cart:
                st.info("اختر أصنافاً لبدء الفاتورة.")
            else:
                st.markdown("""
                    <div class="bill-head">
                        <div>الصنف</div>
                        <div style="text-align:center;">الكمية</div>
                        <div style="text-align:center;">السعر</div>
                        <div style="text-align:left;">المجموع</div>
                    </div>
                """, unsafe_allow_html=True)

                to_delete = None
                for idx, row in enumerate(cart):
                    line_total = round(row["price"] * row["qty"], 3)
                    st.markdown(f"""
                        <div class="bill-row">
                            <div style="font-weight:700;">{row['item']}</div>
                            <div style="text-align:center; font-weight:900; color:#1f8a4c;">{row['qty']}</div>
                            <div style="text-align:center; color:#4b5563;">{row['price']:.3f}</div>
                            <div style="text-align:left; font-weight:800;">{line_total:.3f}</div>
                        </div>
                    """, unsafe_allow_html=True)

                    st.markdown('<div class="mini-btn">', unsafe_allow_html=True)
                    b1, b2, b3 = st.columns([1, 1, 1.3], gap="small")
                    with b1:
                        if st.button("＋", key=f"p_{idx}", use_container_width=True):
                            row["qty"] += 1
                            st.rerun()
                    with b2:
                        if st.button("－", key=f"m_{idx}", use_container_width=True):
                            if row["qty"] > 1:
                                row["qty"] -= 1
                            else:
                                to_delete = idx
                            st.rerun()
                    with b3:
                        if st.button("حذف", key=f"d_{idx}", use_container_width=True):
                            to_delete = idx
                            st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

                if to_delete is not None:
                    cart.pop(to_delete)
                    st.rerun()

                total_bill = sum(round(r["price"] * r["qty"], 3) for r in cart)
                total_pcs = sum(r["qty"] for r in cart)

                st.markdown(f"""
                    <div class="grand-total-line">
                        <span>المجموع الكلي ({total_pcs} قطعة)</span>
                        <span>{total_bill:.3f} د.ك</span>
                    </div>
                """, unsafe_allow_html=True)

                payment_method = st.radio(
                    "طريقة الدفع",
                    ["كاش", "كي نت (KNET)"],
                    horizontal=True,
                    label_visibility="collapsed"
                )

                auto_print_chk = st.checkbox("طباعة الفاتورة تلقائياً عند الحفظ", value=True)

                st.markdown('<div class="save-btn">', unsafe_allow_html=True)
                if st.button("تأكيد وحفظ الفاتورة", key="save_bill_btn", use_container_width=True):
                    save_invoice_to_db(payment_method, auto_print=auto_print_chk)
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

                st.markdown('<div class="mini-btn" style="margin-top:6px;">', unsafe_allow_html=True)
                if st.button("إلغاء الفاتورة بالكامل", key="cancel_bill_btn", use_container_width=True):
                    st.session_state["cart"] = []
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)


if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if st.session_state["logged_in"]:
    show_cashier()
else:
    show_login()
