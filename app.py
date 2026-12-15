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
    /* Streamlit يحط margin سالب تحت الـmarkdown بيقص آخر سطر في الكروت */
    [data-testid="stMarkdownContainer"]:has(> div) { margin-bottom: 0 !important; }
    .block-container {
        padding-top: 3.6rem !important; padding-bottom: 5rem !important;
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

# ------------------------------------------------------------------
# طبقة قاعدة البيانات: لو فيه DATABASE_URL في أسرار Streamlit (Supabase)
# البرنامج يشتغل على Postgres والبيانات تفضل محفوظة دايماً،
# ولو مفيش يشتغل على ملف SQLite المحلي زي الأول.
# ------------------------------------------------------------------
import re
import math
import time
import tempfile
import numpy as np


def _database_url():
    try:
        url = st.secrets.get("DATABASE_URL", "")
    except Exception:
        url = ""
    return (url or os.environ.get("DATABASE_URL", "")).strip()


DATABASE_URL = _database_url()
USE_PG = DATABASE_URL.startswith(("postgres://", "postgresql://"))

ALL_TABLES = ["users", "sales", "purchases", "expenses", "employees", "advances", "payroll", "settings",
              "cash_closings", "audit_log"]

_RE_USER = re.compile(r'(?<![\w"])user(?![\w"])')


def _pg_sql(sql: str) -> str:
    """يحوّل جملة SQLite لصيغة Postgres."""
    s = sql
    s = s.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
    s = re.sub(r"\bREAL\b", "DOUBLE PRECISION", s)
    s = _RE_USER.sub('"user"', s)
    upsert = ""
    if re.search(r"INSERT OR IGNORE", s):
        s = s.replace("INSERT OR IGNORE", "INSERT")
        upsert = " ON CONFLICT DO NOTHING"
    elif re.search(r"INSERT OR REPLACE INTO settings", s):
        s = s.replace("INSERT OR REPLACE", "INSERT")
        upsert = " ON CONFLICT (key) DO UPDATE SET value=EXCLUDED.value"
    elif re.search(r"INSERT OR REPLACE INTO users", s):
        s = s.replace("INSERT OR REPLACE", "INSERT")
        upsert = " ON CONFLICT (username) DO UPDATE SET password=EXCLUDED.password, role=EXCLUDED.role"
    s = s.replace("%", "%%").replace("?", "%s")
    return s.rstrip().rstrip(";") + upsert


def _pg_params(params):
    out = []
    for p in params or ():
        if isinstance(p, np.generic):
            p = p.item()
        elif isinstance(p, pd.Timestamp):
            p = p.to_pydatetime()
        if isinstance(p, datetime):
            p = p.strftime("%Y-%m-%d %H:%M:%S")
        elif hasattr(p, "isoformat") and not isinstance(p, str):
            p = p.isoformat()
        out.append(p)
    return tuple(out)


class _PGCursor:
    def __init__(self, cur):
        self._cur = cur

    def execute(self, sql, params=()):
        self._cur.execute(_pg_sql(sql), _pg_params(params))
        return self

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()

    @property
    def description(self):
        return self._cur.description

    def __iter__(self):
        return iter(self._cur.fetchall())


class _PGConn:
    """غلاف بسيط يخلّي اتصال Postgres يتعامل زي sqlite3 في باقي الكود."""
    is_pg = True

    def __init__(self, pool, raw):
        self._pool, self._raw = pool, raw

    def cursor(self):
        return _PGCursor(self._raw.cursor())

    def execute(self, sql, params=()):
        return self.cursor().execute(sql, params)

    def commit(self):
        self._raw.commit()

    def rollback(self):
        self._raw.rollback()

    def close(self):
        if self._raw is None:
            return
        try:
            if not self._raw.closed:
                self._raw.rollback()
            self._pool.putconn(self._raw, close=bool(self._raw.closed))
        except Exception:
            pass
        self._raw = None


@st.cache_resource(show_spinner=False)
def _pg_pool(url: str):
    from psycopg2.pool import ThreadedConnectionPool
    kw = {"connect_timeout": 15, "keepalives": 1, "keepalives_idle": 30}
    if "sslmode=" not in url:
        kw["sslmode"] = "require"
    return ThreadedConnectionPool(1, 8, url, **kw)


_LAST_USED = {}


def get_connection():
    if not USE_PG:
        conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL;")
        return conn
    pool = _pg_pool(DATABASE_URL)
    for _ in range(3):
        raw = pool.getconn()
        idle = time.time() - _LAST_USED.get(id(raw), 0)
        try:
            if raw.closed:
                raise Exception("closed")
            if idle > 20:          # اتصال قعد فترة: نتأكد إنه لسه شغال
                with raw.cursor() as cur:
                    cur.execute("SELECT 1")
                raw.rollback()
        except Exception:
            try:
                pool.putconn(raw, close=True)
            except Exception:
                pass
            continue
        _LAST_USED[id(raw)] = time.time()
        return _PGConn(pool, raw)
    raise RuntimeError("تعذّر الاتصال بقاعدة البيانات")


def read_sql(sql, conn, params=()):
    if not getattr(conn, "is_pg", False):
        return pd.read_sql_query(sql, conn, params=params)
    cur = conn.execute(sql, params)
    cols = [d[0] for d in cur.description]
    return pd.DataFrame(cur.fetchall(), columns=cols)


def table_columns(conn, table):
    if getattr(conn, "is_pg", False):
        rows = conn.execute("SELECT column_name FROM information_schema.columns WHERE table_schema=current_schema() AND table_name=?", (table,)).fetchall()
        return {r[0] for r in rows}
    return {r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()}


def copy_tables(src, dst, clear=True):
    """ينسخ كل جداول البرنامج من قاعدة لقاعدة (للنسخ الاحتياطي والنقل)."""
    for t in ALL_TABLES:
        try:
            src_cols = table_columns(src, t)
        except Exception:
            continue
        if not src_cols:
            continue
        cols = [c for c in table_columns(dst, t) if c in src_cols]
        if not cols:
            continue
        qcols = ", ".join(f'"{c}"' for c in cols)
        rows = src.execute(f"SELECT {qcols} FROM {t}").fetchall()
        if clear:
            dst.execute(f"DELETE FROM {t}")
        ph = ", ".join("?" for _ in cols)
        cur = dst.cursor()
        for r in rows:
            cur.execute(f"INSERT INTO {t} ({qcols}) VALUES ({ph})", tuple(r))
        if getattr(dst, "is_pg", False) and "id" in cols:
            dst.execute(f"SELECT setval(pg_get_serial_sequence('{t}', 'id'), COALESCE((SELECT MAX(id) FROM {t}), 0) + 1, false)")


# ==========================================
# 2. قاعدة البيانات وتسجيل الدخول
# ==========================================
def make_hashes(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


SCHEMA_SQL = [
    """CREATE TABLE IF NOT EXISTS users(
            username TEXT PRIMARY KEY, password TEXT, role TEXT)""",
    """CREATE TABLE IF NOT EXISTS sales(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receipt_no TEXT, date TEXT, item TEXT, price REAL, qty INTEGER,
            total REAL, payment_method TEXT, user TEXT, order_type TEXT)""",
    """CREATE TABLE IF NOT EXISTS purchases(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, supplier TEXT, item TEXT, qty REAL, unit TEXT,
            unit_price REAL, total REAL, payment_method TEXT, notes TEXT, user TEXT, invoice_no TEXT)""",
    """CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, category TEXT, description TEXT, amount REAL,
            payment_method TEXT, user TEXT)""",
    """CREATE TABLE IF NOT EXISTS employees(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, job TEXT, phone TEXT, base_salary REAL,
            start_date TEXT, active INTEGER DEFAULT 1)""",
    """CREATE TABLE IF NOT EXISTS advances(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER, date TEXT, amount REAL, notes TEXT, user TEXT,
            settled_month TEXT)""",
    """CREATE TABLE IF NOT EXISTS payroll(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER, month TEXT, base_salary REAL, bonus REAL,
            deductions REAL, advances_deducted REAL, net REAL, paid_date TEXT, user TEXT,
            UNIQUE(employee_id, month))""",
    """CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT)""",
    # جرد الكاش آخر اليوم (إقفال الدرج)
    """CREATE TABLE IF NOT EXISTS cash_closings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            close_day TEXT, closed_at TEXT, user TEXT,
            opening_float REAL, cash_sales REAL, cash_expenses REAL, cash_purchases REAL, cash_advances REAL,
            expected REAL, counted REAL, difference REAL,
            knet_system REAL, knet_terminal REAL, wamd_system REAL, wamd_received REAL,
            taken_out REAL, left_in_drawer REAL, notes TEXT)""",
    # سجل الرقابة: إلغاء طلب، تقليل صنف، إعادة طباعة، حذف سجل...
    """CREATE TABLE IF NOT EXISTS audit_log(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT, user TEXT, action TEXT, item TEXT, qty REAL, amount REAL,
            ref TEXT, after_pay INTEGER DEFAULT 0, details TEXT)""",
]


def create_schema(conn):
    for ddl in SCHEMA_SQL:
        conn.execute(ddl)
    if "invoice_no" not in table_columns(conn, "purchases"):
        conn.execute("ALTER TABLE purchases ADD COLUMN invoice_no TEXT")
    if "order_type" not in table_columns(conn, "sales"):
        conn.execute("ALTER TABLE sales ADD COLUMN order_type TEXT")


def _migrate_local_sqlite_to_pg(conn):
    """أول مرة يشتغل على Supabase: لو فيه ملف restaurant.db فيه بيانات وقاعدة Supabase فاضية، ننقلها تلقائياً."""
    if not os.path.exists(DB_PATH):
        return
    n = sum(conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            for t in ("sales", "purchases", "expenses", "employees"))
    if n:
        return
    src_db = sqlite3.connect(DB_PATH)
    try:
        local_n = sum(src_db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                      for t in ("sales", "purchases", "expenses", "employees")
                      if t in table_columns_names(src_db))
        if local_n:
            copy_tables(src_db, conn)
    finally:
        src_db.close()


def table_columns_names(sqlite_conn):
    return {r[0] for r in sqlite_conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def init_db():
    conn = get_connection()
    try:
        create_schema(conn)
        c = conn.cursor()
        c.execute("SELECT 1 FROM users WHERE username='cashier'")
        if not c.fetchone():
            c.execute("INSERT OR IGNORE INTO users VALUES (?,?,?)", ("admin", make_hashes("admin123"), "مدير"))
            c.execute("INSERT OR IGNORE INTO users VALUES (?,?,?)", ("cashier", make_hashes("123456"), "كاشير"))
            c.execute("INSERT OR IGNORE INTO users VALUES (?,?,?)", ("accountant", make_hashes("123456"), "محاسب"))

        existing_cols = table_columns(conn, "sales")
        if "receipt_no" not in existing_cols:
            c.execute("ALTER TABLE sales ADD COLUMN receipt_no TEXT DEFAULT ''")
        if "payment_method" not in existing_cols:
            c.execute("ALTER TABLE sales ADD COLUMN payment_method TEXT DEFAULT 'كاش'")
        if USE_PG:
            _migrate_local_sqlite_to_pg(conn)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@st.cache_resource(show_spinner=False)
def _init_db_once(key):
    init_db()
    return True


if USE_PG:
    try:
        # المفتاح بيتغير لما الجداول تتغير، عشان التحديث يتطبّق حتى لو الموقع ما اتعمله restart
        _init_db_once(DATABASE_URL + hashlib.md5("".join(SCHEMA_SQL).encode()).hexdigest()[:8])
    except Exception as _e:
        st.error("⚠️ البرنامج مش قادر يتصل بقاعدة بيانات Supabase. راجع سطر DATABASE_URL في Secrets "
                 "(الباسورد، وعلامة : قبله وعلامة @ بعده).")
        st.caption(f"تفاصيل: {type(_e).__name__}: {str(_e).splitlines()[0] if str(_e) else ''}"
                   .replace(DATABASE_URL, "***"))
        st.stop()
else:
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

# صور الأصناف الجاهزة (ملف item_images.py جنب app.py). لو الملف مش موجود بتظهر رسومات بديلة.
try:
    from item_images import ITEM_PHOTOS
except ImportError:
    ITEM_PHOTOS = {}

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


# ==========================================
# صور الأصناف (مرسومة بالكود SVG — بدون ملفات خارجية)
# ==========================================
import random as _rnd

_C = {  # ألوان الحشوات
    "meat": ("#7c3f1d", "#a0522d"), "cheese": ("#fcd34d", "#fbbf24"), "white": ("#fffbeb", "#f5f5f4"),
    "kraft": ("#fde68a", "#f59e0b"), "halloumi": ("#fef3c7", "#e7c98a"), "nutella": ("#5b3418", "#3f2210"),
    "chicken": ("#f4c27a", "#d98b3a"), "pizza": ("#dc2626", "#fde047"), "honey": ("#fef9c3", "#f59e0b"),
    "labneh": ("#fafaf9", "#a3e635"), "sausage": ("#e07a5f", "#b5543c"), "zaatar": ("#4d7c0f", "#a16207"),
    "falafel": ("#8b5a2b", "#65a30d"), "potato": ("#fde68a", "#eab308"), "muhammara": ("#c2410c", "#9a3412"),
    "spinach": ("#166534", "#22c55e"), "egg": ("#fffbeb", "#f59e0b"), "veg": ("#16a34a", "#dc2626"),
    "pomegranate": ("#7c3f1d", "#be123c"), "ketchup": ("#e07a5f", "#dc2626"), "mexican": ("#d98b3a", "#16a34a"),
    "burger": ("#6b3a1e", "#16a34a"), "shawarma": ("#e3a857", "#f5f5f4"), "mozzarella": ("#fffbeb", "#fde68a"),
}

ITEM_FILLING = {
    "مشلتت سادة": None, "مشلتت قشطة عسل": "honey", "مشلتت كرافت": "kraft", "مشلتت لحم": "meat",
    "مشلتت حلوم": "halloumi", "مشلتت عكاوي": "white", "مشلتت بيتزا": "pizza", "مشلتت لبنة": "labneh",
    "مشلتت نوتيلا": "nutella", "مشلتت دجاج": "chicken",
    "لحم سادة طازج": "meat", "لحم دبس رمان": "pomegranate", "نقانق سادة": "sausage", "نقانق كاتشب": "ketchup",
    "دجاج مكسيكي": "mexican", "همبرجر": "burger", "شاورما دجاج": "shawarma",
    "جبن عكاوي": "white", "جبن حلوم سادة": "halloumi", "جبن موزاريلا": "mozzarella", "جبن كرافت": "kraft",
    "لبنة سادة": "labneh", "لبنة فلافل": "falafel", "بيض سادة": "egg", "بيض نقانق": "egg",
    "فلافل مشكل": "falafel", "بطاطا مهروسة": "potato", "محمرة سادة": "muhammara", "زعتر سادة مفتوح": "zaatar",
    "زعتر جبن": "zaatar", "سبانخ سادة": "spinach",
    "بيتزا خضار": "veg", "بيتزا مرجريتا": "mozzarella", "بيتزا لحم": "meat", "بيتزا دجاج": "chicken",
}


def _dots(rng, cx, cy, rx, ry, n, colors, rmin=3, rmax=6, shape="circle"):
    out = []
    for _ in range(n):
        while True:
            x, y = rng.uniform(-1, 1), rng.uniform(-1, 1)
            if x * x + y * y <= 1:
                break
        col = rng.choice(colors)
        r = rng.uniform(rmin, rmax)
        px, py = cx + x * rx, cy + y * ry
        if shape == "rect":
            out.append(f"<rect x='{px:.0f}' y='{py:.0f}' width='{r*1.6:.0f}' height='{r:.0f}' rx='1.5' fill='{col}' "
                       f"transform='rotate({rng.randint(0,90)} {px:.0f} {py:.0f})'/>")
        else:
            out.append(f"<circle cx='{px:.0f}' cy='{py:.0f}' r='{r:.1f}' fill='{col}'/>")
    return "".join(out)


def _topping(rng, kind, cx, cy, rx, ry):
    """طبقة الحشوة فوق العجينة."""
    if kind is None:
        return ""
    a, b = _C[kind]
    if kind in ("meat", "pomegranate"):
        extra = _dots(rng, cx, cy, rx * .8, ry * .7, 6, ["#be123c"], 2.5, 3.5) if kind == "pomegranate" else ""
        return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='{b}' opacity='.9'/>"
                + _dots(rng, cx, cy, rx * .9, ry * .8, 28, [a, "#5c2c12", b], 2.5, 5) + extra)
    if kind in ("sausage", "ketchup"):
        s = "".join(f"<ellipse cx='{cx + dx}' cy='{cy + dy}' rx='9' ry='6' fill='{_C['sausage'][0]}' stroke='{_C['sausage'][1]}' stroke-width='2'/>"
                    for dx, dy in [(-rx*.5, -3), (0, 4), (rx*.5, -2), (-rx*.2, -ry*.5), (rx*.25, ry*.45)])
        k = f"<path d='M{cx-rx*.8},{cy} q{rx*.4},-10 {rx*.8},0 t{rx*.8},0' stroke='#dc2626' stroke-width='3' fill='none'/>" if kind == "ketchup" else ""
        return f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='#fde68a' opacity='.8'/>" + s + k
    if kind == "egg":
        return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='#fffbeb'/>"
                f"<circle cx='{cx}' cy='{cy}' r='{min(rx, ry)*.55:.0f}' fill='#f59e0b'/>"
                f"<circle cx='{cx-4}' cy='{cy-4}' r='3' fill='#fde68a'/>")
    if kind == "zaatar":
        return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='#65a30d' opacity='.85'/>"
                + _dots(rng, cx, cy, rx * .95, ry * .9, 70, ["#365314", "#4d7c0f", "#a16207"], 1, 2))
    if kind in ("falafel",):
        return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='#fafaf9' opacity='.9'/>"
                + _dots(rng, cx, cy, rx * .7, ry * .6, 6, ["#8b5a2b", "#7c4a1e"], 6, 8)
                + _dots(rng, cx, cy, rx * .9, ry * .8, 10, ["#65a30d"], 1.5, 2.5))
    if kind == "spinach":
        return ""  # السبانخ فطيرة مقفولة
    if kind == "labneh":
        return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='#fafaf9'/>"
                + _dots(rng, cx, cy, rx * .8, ry * .7, 10, ["#4d7c0f", "#84cc16"], 1.5, 2.5)
                + f"<path d='M{cx-rx*.6},{cy} q{rx*.3},-6 {rx*.6},0 t{rx*.6},0' stroke='#eab308' stroke-width='2' fill='none' opacity='.8'/>")
    if kind == "honey":
        return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='#fffbeb'/>"
                f"<path d='M{cx-rx*.8},{cy-ry*.3} q{rx*.4},14 {rx*.8},0 t{rx*.8},0 M{cx-rx*.7},{cy+ry*.35} q{rx*.35},-12 {rx*.7},0 t{rx*.7},0' "
                f"stroke='#f59e0b' stroke-width='4' fill='none' stroke-linecap='round'/>")
    if kind == "nutella":
        return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='{a}'/>"
                f"<path d='M{cx-rx*.6},{cy} q{rx*.3},-8 {rx*.6},0 t{rx*.6},0' stroke='#7c4a1e' stroke-width='3' fill='none'/>"
                + _dots(rng, cx, cy, rx * .8, ry * .7, 8, ["#fafaf9"], 1.5, 2))
    if kind in ("pizza", "veg"):
        base = f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='#dc2626'/><ellipse cx='{cx}' cy='{cy}' rx='{rx*.92}' ry='{ry*.9}' fill='#fde047' opacity='.85'/>"
        return base + _dots(rng, cx, cy, rx * .85, ry * .8, 9, ["#b91c1c", "#16a34a", "#1f2937"], 3, 5)
    if kind in ("chicken", "shawarma", "mexican"):
        cols = [a, b, "#c2410c"] + (["#16a34a", "#dc2626"] if kind == "mexican" else [])
        return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='#fde68a' opacity='.8'/>"
                + _dots(rng, cx, cy, rx * .85, ry * .75, 14, cols, 4, 7, "rect"))
    if kind == "burger":
        return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='#fde68a' opacity='.8'/>"
                + _dots(rng, cx, cy, rx * .8, ry * .7, 18, ["#6b3a1e", "#5c2c12"], 3, 5)
                + _dots(rng, cx, cy, rx * .8, ry * .7, 6, ["#16a34a", "#dc2626"], 2.5, 3.5))
    if kind == "muhammara":
        return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='{a}'/>"
                + _dots(rng, cx, cy, rx * .85, ry * .8, 14, ["#7c2d12", "#a16207"], 1.5, 3))
    if kind == "potato":
        return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='{a}'/>"
                + _dots(rng, cx, cy, rx * .85, ry * .8, 12, ["#16a34a", "#dc2626"], 1.2, 2))
    # أجبان
    return (f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='{a}'/>"
            + _dots(rng, cx, cy, rx * .85, ry * .75, 10, [b], 2, 4)
            + (_dots(rng, cx, cy, rx * .8, ry * .7, 6, ["#15803d"], 1.5, 2) if kind in ("white", "halloumi") else ""))


_SVG_DEFS = (
    "<defs>"
    # إضاءة وتجسيم 3D لكل الأشكال (ضوء من فوق على الشمال)
    "<filter id='emb' x='-10%' y='-10%' width='120%' height='130%'>"
    "<feGaussianBlur in='SourceAlpha' stdDeviation='2.2' result='b'/>"
    "<feSpecularLighting in='b' surfaceScale='3.5' specularConstant='.75' specularExponent='18' lighting-color='#fff' result='s'>"
    "<fePointLight x='40' y='-30' z='90'/></feSpecularLighting>"
    "<feComposite in='s' in2='SourceAlpha' operator='in' result='s2'/>"
    "<feDiffuseLighting in='b' surfaceScale='3.5' diffuseConstant='1' lighting-color='#fff' result='d'>"
    "<feDistantLight azimuth='225' elevation='55'/></feDiffuseLighting>"
    "<feComposite in='SourceGraphic' in2='d' operator='arithmetic' k1='1.15' k2='0' k3='0' k4='0' result='lit'/>"
    "<feComposite in='lit' in2='s2' operator='arithmetic' k1='0' k2='1' k3='.55' k4='0' result='o'/>"
    "<feComposite in='o' in2='SourceAlpha' operator='in'/></filter>"
    "<filter id='shadow' x='-20%' y='-50%' width='140%' height='200%'><feGaussianBlur stdDeviation='4'/></filter>"
    "<radialGradient id='dough' cx='40%' cy='35%' r='75%'><stop offset='0' stop-color='#fde7b8'/>"
    "<stop offset='.6' stop-color='#f0c27a'/><stop offset='1' stop-color='#d99a4e'/></radialGradient>"
    "<radialGradient id='crust' cx='40%' cy='30%' r='80%'><stop offset='0' stop-color='#f3c97f'/>"
    "<stop offset='1' stop-color='#b8732f'/></radialGradient>"
    "<radialGradient id='crust2' cx='40%' cy='30%' r='80%'><stop offset='0' stop-color='#e9ad62'/>"
    "<stop offset='1' stop-color='#9a5a22'/></radialGradient>"
    "<linearGradient id='shine' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#000' stop-opacity='.25'/>"
    "<stop offset='.3' stop-color='#fff' stop-opacity='.35'/><stop offset='.55' stop-color='#fff' stop-opacity='0'/>"
    "<stop offset='1' stop-color='#000' stop-opacity='.3'/></linearGradient>"
    "</defs>"
)


def _svg(inner: str, bg: str) -> str:
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 120' preserveAspectRatio='xMidYMid meet'>"
            f"{_SVG_DEFS}"
            f"<radialGradient id='bg' cx='50%' cy='40%' r='75%'><stop offset='0' stop-color='#ffffff'/>"
            f"<stop offset='1' stop-color='{bg}'/></radialGradient>"
            f"<rect width='200' height='120' fill='url(#bg)'/>"
            f"<ellipse cx='104' cy='106' rx='76' ry='9' fill='#000' opacity='.28' filter='url(#shadow)'/>"
            f"<g filter='url(#emb)'>{inner}</g></svg>")


def _mshaltat(rng, kind):
    layers = "".join(f"<path d='M{38+i*3},{30+i*2} L{162-i*3},{30+i*2}' stroke='#c2852f' stroke-width='1.2' opacity='.5'/>"
                     for i in range(0, 30, 6))
    body = ("<rect x='34' y='22' width='132' height='80' rx='10' fill='url(#crust)'/>"
            "<rect x='38' y='26' width='124' height='72' rx='8' fill='url(#dough)'/>"
            + layers
            + "".join(f"<path d='M{40+i*14},96 l12,-70' stroke='#d39b4a' stroke-width='1.5' opacity='.45'/>" for i in range(9)))
    return _svg(body + _topping(rng, kind, 100, 62, 46, 24), "#fff3e0")


def _fatayer(rng, kind):
    if kind == "spinach":
        body = ("<path d='M100,18 L168,98 L32,98 Z' fill='url(#crust)' stroke='#c98a3c' stroke-width='3' stroke-linejoin='round'/>"
                "<path d='M100,18 L100,98 M66,58 L100,98 L134,58' stroke='#c98a3c' stroke-width='2' fill='none'/>"
                + _dots(rng, 100, 70, 30, 12, 14, ["#d39b4a"], 1, 1.6))
        return _svg(body, "#ecfccb")
    if kind in ("zaatar", "muhammara", "potato") or kind is None:
        body = "<ellipse cx='100' cy='62' rx='72' ry='42' fill='url(#crust)'/><ellipse cx='100' cy='62' rx='64' ry='35' fill='url(#dough)'/>"
        return _svg(body + _topping(rng, kind, 100, 62, 58, 30), "#fef9c3")
    body = ("<path d='M14,62 Q30,20 100,24 Q170,20 186,62 Q170,104 100,100 Q30,104 14,62 Z' fill='url(#crust2)'/>"
            "<path d='M26,62 Q42,32 100,34 Q158,32 174,62 Q158,92 100,90 Q42,92 26,62 Z' fill='url(#dough)'/>")
    return _svg(body + _topping(rng, kind, 100, 62, 60, 22), "#fff7ed")


def _pizza(rng, kind):
    body = "<circle cx='100' cy='60' r='50' fill='url(#crust2)'/><circle cx='100' cy='60' r='43' fill='#dc2626'/>"
    body += "<circle cx='100' cy='60' r='40' fill='#fde68a'/>"
    if kind == "mozzarella":  # مرجريتا
        body += _dots(rng, 100, 60, 32, 32, 7, ["#fffbeb"], 6, 9) + _dots(rng, 100, 60, 30, 30, 6, ["#15803d"], 3, 4)
    elif kind == "veg":
        body += _dots(rng, 100, 60, 34, 34, 22, ["#16a34a", "#dc2626", "#1f2937", "#f59e0b"], 3, 5)
    elif kind == "meat":
        body += _dots(rng, 100, 60, 34, 34, 26, ["#7c3f1d", "#5c2c12"], 3, 5) + _dots(rng, 100, 60, 32, 32, 6, ["#16a34a"], 2, 3)
    else:
        body += _dots(rng, 100, 60, 34, 34, 16, ["#d98b3a", "#c2410c", "#f4c27a"], 4, 7, "rect") + _dots(rng, 100, 60, 32, 32, 6, ["#16a34a"], 2, 3)
    body += "".join(f"<path d='M100,60 L{100+50*__import__('math').cos(t):.0f},{60+50*__import__('math').sin(t):.0f}' stroke='#b45309' stroke-width='1.2' opacity='.5'/>"
                    for t in [i * 1.047 for i in range(6)])
    return _svg(body, "#fee2e2")


def _meal(rng, name):
    wrap = {"وجبة تشكن": "#f4c27a", "وجبة طلياني": "#dc2626", "وجبة شح": "#7c3f1d", "وجبة زعيم": "#16a34a"}.get(name, "#f4c27a")
    body = ("<rect x='22' y='52' width='156' height='50' rx='8' fill='#78350f' opacity='.85'/>"
            "<rect x='26' y='48' width='148' height='48' rx='8' fill='#fbbf24' opacity='.35'/>"
            f"<path d='M40,74 L110,58 L118,74 L48,90 Z' fill='url(#dough)' stroke='#d39b4a' stroke-width='2'/>"
            f"<path d='M48,74 L108,61 L112,70 L52,83 Z' fill='{wrap}' opacity='.85'/>"
            "<rect x='126' y='40' width='38' height='46' rx='4' fill='#dc2626'/>"
            + "".join(f"<rect x='{129+i*6}' y='{24+(i%2)*5}' width='5' height='24' rx='2' fill='#facc15' stroke='#eab308'/>" for i in range(6))
            + "<rect x='126' y='40' width='38' height='46' rx='4' fill='#dc2626'/>"
            "<text x='145' y='70' font-size='14' text-anchor='middle' fill='#fff' font-weight='bold'>★</text>")
    return _svg(body, "#ede9fe")


def _side(rng, name):
    if name == "شيبسي":
        body = ("<path d='M66,16 L134,16 L140,104 L60,104 Z' fill='#f59e0b'/>"
                "<path d='M66,16 L134,16 L135,26 L65,26 Z M61,94 L139,94 L140,104 L60,104 Z' fill='#b45309'/>"
                "<ellipse cx='100' cy='60' rx='24' ry='18' fill='#fde68a'/>"
                "<ellipse cx='100' cy='60' rx='16' ry='11' fill='#facc15' stroke='#eab308' stroke-width='2'/>")
    else:
        body = ("".join(f"<rect x='{70+i*8}' y='{18+(i%3)*6}' width='7' height='44' rx='2' fill='#facc15' stroke='#eab308'/>" for i in range(8))
                + "<path d='M62,48 L138,48 L128,104 L72,104 Z' fill='#dc2626'/>"
                "<path d='M62,48 L138,48 L136,58 L64,58 Z' fill='#b91c1c'/>"
                "<text x='100' y='86' font-size='16' text-anchor='middle' fill='#fff' font-weight='bold'>★</text>")
    return _svg(body, "#cffafe")


def _drink(rng, name):
    if name == "مياه":
        body = ("<rect x='86' y='8' width='28' height='12' rx='3' fill='#2563eb'/>"
                "<path d='M84,22 L116,22 Q128,34 128,48 L128,100 Q128,106 122,106 L78,106 Q72,106 72,100 L72,48 Q72,34 84,22 Z' fill='#bfdbfe' stroke='#60a5fa' stroke-width='2'/>"
                "<rect x='72' y='58' width='56' height='24' fill='#3b82f6'/>"
                "<path d='M80,42 q6,-4 12,0' stroke='#fff' stroke-width='3' fill='none' opacity='.7'/>"
                "<path d='M84,22 L116,22 Q128,34 128,48 L128,100 Q128,106 122,106 L78,106 Q72,106 72,100 L72,48 Q72,34 84,22 Z' fill='url(#shine)'/>")
    else:
        main, acc = ("#1d4ed8", "#dc2626") if name == "بيبسي" else ("#16a34a", "#facc15")
        body = (f"<rect x='74' y='14' width='52' height='92' rx='10' fill='{main}'/>"
                "<rect x='78' y='10' width='44' height='8' rx='3' fill='#cbd5e1'/>"
                "<rect x='78' y='100' width='44' height='8' rx='3' fill='#94a3b8'/>"
                f"<path d='M74,52 q13,-10 26,0 t26,0 L126,66 q-13,10 -26,0 t-26,0 Z' fill='{acc}'/>"
                "<path d='M74,70 q13,-8 26,0 t26,0' stroke='#fff' stroke-width='3' fill='none'/>"
                "<rect x='74' y='14' width='52' height='92' rx='10' fill='url(#shine)'/>")
    return _svg(body, "#dbeafe")


def item_svg_data_uri(item_name: str) -> str:
    rng = _rnd.Random(item_name)  # نفس الصنف = نفس الرسمة دايماً
    cat = ITEM_CATEGORY.get(item_name, "")
    kind = ITEM_FILLING.get(item_name)
    if cat == "المشلتت":
        svg = _mshaltat(rng, kind)
    elif cat == "البيتزا":
        svg = _pizza(rng, kind)
    elif cat == "الوجبات":
        svg = _meal(rng, item_name)
    elif cat == "المقبلات":
        svg = _side(rng, item_name)
    elif cat == "المشروبات":
        svg = _drink(rng, item_name)
    else:
        svg = _fatayer(rng, kind)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode()


def item_image_html(item_name: str) -> str:
    src = ITEM_IMAGES.get(item_name) or _local_image_data_uri(item_name) or ITEM_PHOTOS.get(item_name)
    if src:
        return f"<img src='{html.escape(src, quote=True)}' alt=''>"
    return f"<img src='{item_svg_data_uri(item_name)}' alt=''>"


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
            """INSERT INTO sales (receipt_no, date, item, price, qty, total, payment_method, user, order_type)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (receipt_no, now_str, row["item"], row["price"], row["qty"], line_total, payment_method, cashier_name,
             st.session_state.get("order_type", "سفري"))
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
    st.session_state["pay_opened"] = False
    st.session_state["trigger_print"] = auto_print
    return receipt_no


def load_invoice_from_db(receipt_no: str):
    conn = get_connection()
    df = read_sql(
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
    df = read_sql(
        "SELECT receipt_no, total FROM sales WHERE substr(date, 1, 10) = ?",
        conn, params=(today_str,)
    )
    conn.close()
    total_sales = float(df["total"].sum()) if not df.empty else 0.0
    inv_count = int(df["receipt_no"].nunique()) if not df.empty else 0
    return total_sales, inv_count


# أنواع الأحداث في سجل الرقابة
EV_CANCEL = "إلغاء طلب"
EV_REDUCE = "تقليل صنف"
EV_REPRINT = "إعادة طباعة"
EV_DELETE = "حذف سجل"
EV_LOGOUT_OPEN = "خروج والطلب مفتوح"


def log_event(action: str, item: str = "", qty: float = 0, amount: float = 0, ref: str = "",
              after_pay: bool = False, details: str = ""):
    """يسجّل حدث في سجل الرقابة. أي خطأ هنا ما يوقفش الكاشير."""
    try:
        conn = get_connection()
        try:
            conn.execute("""INSERT INTO audit_log(date, user, action, item, qty, amount, ref, after_pay, details)
                            VALUES (?,?,?,?,?,?,?,?,?)""",
                         (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), st.session_state.get("username", ""),
                          action, item, float(qty or 0), round(float(amount or 0), 3), str(ref or ""),
                          1 if after_pay else 0, details))
            conn.commit()
        finally:
            conn.close()
    except Exception:
        pass


# ==========================================
# 5. الشريط العلوي (بدل الشريط الجانبي)
# ==========================================
st.markdown("""
<style>
    .block-container { padding-top: 0.8rem !important; }
    .stElementContainer:has(style):not(:has(div div div div)) { display: none !important; }
    header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
    [data-testid="stStatusWidget"], #MainMenu, footer { display: none !important; height: 0 !important; }
    .st-key-topbar { background: #1e293b; border-radius: 14px; padding: 8px 14px 10px !important; gap: 6px !important; }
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
    .tile-top { height: 120px; display: flex; align-items: center; justify-content: center; position: relative; }
    .tile-top img { width: 100%; height: 100%; object-fit: cover; }
    .tile-top .emoji { font-size: 44px; }
    .tile-name { font-size: 15px; font-weight: 900; color: #0f172a; padding: 6px 6px 0; line-height: 1.3; min-height: 44px;
                 display: flex; align-items: center; justify-content: center; text-align: center !important; }
    .tile-price { font-size: 16px; font-weight: 900; color: #15803d; padding: 2px 0 10px; text-align: center !important; direction: rtl; }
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
    .st-key-otype label[data-testid="stRadioOption"] { display: flex !important; margin: 0 !important; }
    .st-key-otype label[data-testid="stRadioOption"] > div { width: 100%; display: flex; justify-content: center; margin: 0 !important; }
    .st-key-otype label[data-testid="stRadioOption"] [data-testid="stMarkdownContainer"] { width: 100%; text-align: center; margin: 0 !important; padding: 0 !important; }
    .st-key-otype label[data-testid="stRadioOption"] p { text-align: center; margin: 0 !important; }
    .st-key-otype label[data-testid="stRadioOption"][data-selected="true"] { background: #0f172a; }
    .st-key-otype label[data-testid="stRadioOption"][data-selected="true"] p { color: #fff !important; }
    .st-key-otype label[data-testid="stRadioOption"] p { font-weight: 800 !important; font-size: 14px !important; }

    [class*="st-key-oline_"] { border-bottom: 1px dashed #e2e8f0; padding: 6px 0 !important; gap: 0 !important; }
    .ol-name { font-size: 14px; font-weight: 800; color: #0f172a; line-height: 1.3; }
    .ol-sub { font-size: 13px; color: #334155; font-weight: 800; }
    .ol-tot { font-size: 15px; direction: rtl; font-weight: 900; color: #0f172a; text-align: left !important; padding-top: 4px; }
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
    .st-key-paym [data-testid="stRadioGroup"] { display: grid !important; grid-template-columns: 1fr 1fr 1fr; gap: 10px; }
    .st-key-paym .stElementContainer { width: 100% !important; }
    .st-key-paym label[data-testid="stRadioOption"] { width: 100%; justify-content: center; border: 2px solid #e2e8f0;
        border-radius: 12px; padding: 14px 0; margin: 0 !important; }
    .st-key-paym label[data-testid="stRadioOption"][data-selected="true"] { border-color: #16a34a; background: #f0fdf4; }
    .st-key-paym label[data-testid="stRadioOption"] p { font-size: 15px !important; font-weight: 900 !important; }
    .change-box { text-align: center !important; font-size: 22px; font-weight: 900; padding: 10px; border-radius: 10px; background: #f0fdf4; color: #166534; }
    .st-key-confirm_pay button { background: #16a34a !important; border: none !important; min-height: 50px; }
    .st-key-confirm_pay button p { font-size: 17px !important; font-weight: 900 !important; }
    [class*="st-key-qc_"] button p { font-size: 12px !important; font-weight: 800 !important; }
    .due-box { text-align: center !important; font-size: 28px; font-weight: 900; color: #0f172a; }
</style>
""", unsafe_allow_html=True)

CATEGORY_COLORS = ["#ea580c", "#dc2626", "#ca8a04", "#16a34a", "#db2777", "#7c3aed", "#0891b2", "#2563eb"]
APP_CHANNELS = ["طلبات", "كيتا", "ديليفرو"]
ORDER_TYPES = ["سفري", "محلي", "توصيل"] + APP_CHANNELS


def get_setting(key: str, default: str = "") -> str:
    try:
        df = q_df("SELECT value FROM settings WHERE key=?", (key,))
        return str(df.iloc[0, 0]) if not df.empty else default
    except Exception:
        return default


def set_setting(key: str, value: str):
    q_exec("INSERT OR REPLACE INTO settings(key, value) VALUES (?,?)", (key, str(value)))


def app_rates() -> dict:
    out = {}
    for n in APP_CHANNELS:
        try:
            out[n] = float(get_setting(f"comm_{n}", "0") or 0)
        except ValueError:
            out[n] = 0.0
    return out


def cat_color(cat: str) -> str:
    return CATEGORY_COLORS[list(MENU_DATA).index(cat) % len(CATEGORY_COLORS)]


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
    ot = st.session_state.get("order_type")
    if ot in APP_CHANNELS:
        rate = app_rates().get(ot, 0.0)
        st.info(f"📱 طلب من تطبيق **{ot}**. الدفع بيتم عن طريق التطبيق، والمبلغ هيتحوّل لك بعد خصم عمولة التطبيق"
                + (f" ({rate:g}% = {total * rate / 100:.3f} د.ك)." if rate else "."))
        if st.button("✅ تأكيد وحفظ الفاتورة", key="confirm_pay_app", type="primary", use_container_width=True):
            save_invoice_to_db(f"تطبيق {ot}", auto_print=st.session_state.get("auto_print", True))
            st.rerun()
        return
    with st.container(key="paym"):
        method = st.radio("طريقة الدفع", ["💵 كاش", "💳 كي نت (KNET)", "📲 ومض (تحويل)"], horizontal=True, label_visibility="collapsed")
    payment_method = "كاش" if "كاش" in method else ("ومض (تحويل)" if "ومض" in method else "كي نت (KNET)")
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
                                log_event(EV_REDUCE, row["item"], 1, row["price"],
                                          after_pay=st.session_state.get("pay_opened", False),
                                          details="شيل الصنف من الطلب" if row["qty"] == 1 else "")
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
                        li = st.session_state["last_invoice"]
                        log_event(EV_REPRINT, "", 0, li.get("total", 0), ref=li.get("receipt_no", ""))
                        st.session_state["trigger_print"] = True
                        st.rerun()
                    else:
                        st.toast("لا توجد فاتورة محفوظة بعد.")
            with a2:
                if st.button("🗑️ إلغاء الطلب", key="cancel_bill_btn", use_container_width=True, disabled=not cart):
                    log_event(EV_CANCEL, "، ".join(f"{r['item']} ×{r['qty']}" for r in cart), pcs, total,
                              after_pay=st.session_state.get("pay_opened", False))
                    st.session_state["cart"] = []
                    st.session_state["pay_opened"] = False
                    st.rerun()

        if st.button(f"الدفع  ·  {total:.3f} د.ك", key="pay_btn", use_container_width=True, disabled=not cart):
            st.session_state.pop("paid", None)
            st.session_state["pay_opened"] = True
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
    a, b = period_picker("sales", 0)
    if b < a:
        st.warning("تاريخ البداية أكبر من تاريخ النهاية.")
        return
    d_from, d_to = str(a), str(b)

    df = q_df("""SELECT receipt_no, date, item, price, qty, total, payment_method, user, order_type
                 FROM sales WHERE substr(date, 1, 10) BETWEEN ? AND ? ORDER BY id DESC""", (d_from, d_to))
    if df.empty:
        st.info("لا توجد مبيعات في هذه الفترة.")
        return

    df["order_type"] = df["order_type"].fillna("")
    invoices = (df.groupby(["receipt_no", "date", "payment_method", "user", "order_type"], as_index=False)
                  .agg(pcs=("qty", "sum"), الإجمالي=("total", "sum"))
                  .sort_values("date", ascending=False))
    total = float(df["total"].sum())
    n_inv = int(invoices.shape[0])
    avg = total / n_inv if n_inv else 0.0
    cash = float(df[df["payment_method"] == "كاش"]["total"].sum())
    knet = float(df[df["payment_method"].astype(str).str.startswith("كي نت")]["total"].sum())
    wamd = float(df[df["payment_method"].astype(str).str.startswith("ومض")]["total"].sum())
    rates = app_rates()
    app_df = df[df["order_type"].isin(APP_CHANNELS)]
    app_gross = float(app_df["total"].sum())
    app_comm = float(sum(r["total"] * rates.get(r["order_type"], 0.0) / 100 for _, r in app_df.iterrows()))
    other = total - cash - knet - wamd - app_gross
    q_s = "SELECT COALESCE(SUM(total),0) FROM sales WHERE substr(date,1,10) BETWEEN ? AND ?"
    q_n = "SELECT COUNT(DISTINCT receipt_no) FROM sales WHERE substr(date,1,10) BETWEEN ? AND ?"
    prev_s, prev_n = _prev_sum(q_s, a, b), _prev_sum(q_n, a, b)
    kpi_cards([
        ("💰 إجمالي المبيعات", money(total), _delta_html(total, prev_s), REP_COLORS["sales"]),
        ("🧾 عدد الفواتير", f"{n_inv}", _delta_html(n_inv, prev_n), "#0ea5e9"),
        ("🛍️ متوسط الفاتورة", money(avg), _delta_html(avg, prev_s / prev_n if prev_n else 0), "#14b8a6"),
        ("💵 كاش", money(cash), f"<div class='d flat'>{cash / total * 100:.0f}% من المبيعات</div>", "#f59e0b"),
        ("💳 كي نت", money(knet), f"<div class='d flat'>{knet / total * 100:.0f}% من المبيعات</div>", "#8b5cf6"),
        ("📲 ومض (تحويل)", money(wamd), f"<div class='d flat'>{wamd / total * 100:.0f}% من المبيعات</div>", "#0ea5e9"),
    ] + ([("📱 تطبيقات التوصيل", money(app_gross),
           f"<div class='d flat'>عمولة {money(app_comm)} · صافي {money(app_gross - app_comm)}</div>", "#ec4899")] if app_gross else [])
      + ([("🏦 أخرى", money(other), f"<div class='d flat'>{other / total * 100:.0f}% من المبيعات</div>", "#64748b")] if other > 0.0005 else []))

    daily_bar_card("📊 المبيعات يومياً", df.assign(d=df["date"].str[:10]), "d", "total", d_from, d_to, REP_COLORS["sales"])

    c1, c2 = st.columns(2)
    pal = ["#16a34a", "#0ea5e9", "#f59e0b", "#8b5cf6", "#ef4444"]
    pay = df.groupby("payment_method", as_index=False)["total"].sum()
    c1.markdown("<div class='rp-card'><h4>💳 حسب طريقة الدفع</h4>" + _donut_html(
        [(str(r["payment_method"] or "غير محدد"), r["total"], pal[i % len(pal)]) for i, r in pay.iterrows()], "المبيعات") + "</div>",
        unsafe_allow_html=True)
    top = (df.groupby("item", as_index=False).agg(q=("qty", "sum"), t=("total", "sum")).sort_values("t", ascending=False).head(8))
    c2.markdown("<div class='rp-card'><h4>🏆 الأصناف الأكثر مبيعاً</h4>" + _hbars_html(
        [(f"{r['item']} ({int(r['q'])} قطعة)", r["t"]) for _, r in top.iterrows()], "#f97316") + "</div>", unsafe_allow_html=True)

    chan = df.assign(ch=df["order_type"].replace("", "غير محدد")).groupby("ch", as_index=False)["total"].sum()
    cpal = {"سفري": "#f59e0b", "محلي": "#16a34a", "توصيل": "#0ea5e9", "طلبات": "#f97316", "كيتا": "#8b5cf6", "ديليفرو": "#14b8a6"}
    st.markdown("<div class='rp-card'><h4>🛵 المبيعات حسب نوع الطلب</h4>" + _donut_html(
        [(r["ch"], r["total"], cpal.get(r["ch"], "#94a3b8")) for _, r in chan.iterrows()], "المبيعات") + "</div>", unsafe_allow_html=True)

    st.markdown("#### الفواتير")
    st.dataframe(
        invoices.rename(columns={"receipt_no": "رقم الفاتورة", "date": "التاريخ", "order_type": "نوع الطلب",
                                 "payment_method": "الدفع", "user": "الكاشير", "pcs": "عدد القطع"}),
        use_container_width=True, hide_index=True,
        column_config={"الإجمالي": st.column_config.NumberColumn(format="%.3f")},
    )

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
# 10. باقي النظام: المشتريات، المصروفات، الموظفين، السلف، الرواتب، التقارير
# ==========================================
def init_more_tables():
    if USE_PG:
        return
    conn = get_connection()
    create_schema(conn)
    conn.commit()
    conn.close()


init_more_tables()

ADMIN_ROLES = ("مدير", "محاسب")
PURCHASE_UNITS = ["كيلو", "كرتون", "كيس", "علبة", "حبة", "لتر", "ربطة"]
EXPENSE_CATEGORIES = ["إيجار", "كهرباء وماء", "غاز", "صيانة", "تغليف وأكياس", "توصيل", "نظافة", "تسويق", "رسوم حكومية", "أخرى"]
PAY_METHODS = ["كاش", "كي نت (KNET)", "ومض (تحويل)", "تحويل بنكي"]
PURCHASE_ITEM_PRESETS = {
    "طحين": "كيس", "سكر": "كيس", "ملح": "كيس", "خميرة": "علبة", "زيت": "لتر", "سمن": "كيلو", "زبدة": "كيلو",
    "جبنة": "كيلو", "جبنة موزاريلا": "كيلو", "لبنة": "كيلو", "لحم مفروم": "كيلو", "دجاج": "كيلو", "سجق": "كيلو",
    "خضار": "كيلو", "زعتر": "كيلو", "سمسم": "كيلو", "نوتيلا": "علبة", "عسل": "علبة", "قشطة": "علبة", "حلاوة": "كيلو",
    "تمر": "كيلو", "بيض": "كرتون", "لبن": "لتر", "علب تغليف": "كرتون", "أكياس": "ربطة", "ورق زبدة": "ربطة",
    "مشروبات غازية": "كرتون", "مياه": "كرتون",
}
EXPENSE_PRESETS = {
    "إيجار": ["إيجار المحل", "إيجار سكن العمال", "إيجار مخزن"],
    "كهرباء وماء": ["فاتورة كهرباء", "فاتورة ماء", "فاتورة كهرباء وماء"],
    "غاز": ["أسطوانة غاز", "تعبئة غاز"],
    "صيانة": ["صيانة فرن", "صيانة ثلاجة", "صيانة معدات", "صيانة تكييف", "سباكة", "كهربائي"],
    "تغليف وأكياس": ["علب تغليف", "أكياس", "ورق", "مناديل"],
    "توصيل": ["بنزين", "أجرة سائق توصيل", "صيانة سيارة"],
    "نظافة": ["مواد تنظيف", "عامل نظافة"],
    "تسويق": ["إعلان", "طباعة منيو", "عروض"],
    "رسوم حكومية": ["تجديد رخصة", "رسوم بلدية", "تأشيرات وإقامات", "تأمينات"],
    "أخرى": ["بقشيش", "ضيافة", "مصروف متفرقات"],
}
OTHER_OPT = "✍️ غير ذلك (اكتبه)"


def is_admin() -> bool:
    return st.session_state.get("role") in ADMIN_ROLES


def q_df(sql: str, params=()) -> pd.DataFrame:
    conn = get_connection()
    df = read_sql(sql, conn, params=params)
    conn.close()
    return df


def q_exec(sql: str, params=()):
    conn = get_connection()
    conn.execute(sql, params)
    conn.commit()
    conn.close()


def money(v) -> str:
    return f"{float(v or 0):.3f} د.ك"


def date_range_picker(key: str, default_days_back: int = 0):
    today = datetime.now().date()
    start = today.replace(day=1) if default_days_back == -1 else today
    c_from, c_to = st.columns(2)
    d_from = c_from.date_input("من تاريخ", value=start, key=f"{key}_from")
    d_to = c_to.date_input("إلى تاريخ", value=today, key=f"{key}_to")
    return str(d_from), str(d_to)


TABLE_NAMES_AR = {"purchases": "مشتريات", "expenses": "مصروفات", "advances": "سلفة", "payroll": "راتب"}


def delete_row_widget(table: str, df: pd.DataFrame, key: str, label_col: str):
    """حذف سجل (للمدير والمحاسب فقط)."""
    if df.empty or not is_admin():
        return
    with st.expander("🗑️ حذف سجل"):
        opts = {f"#{r['id']} — {r[label_col]}": int(r["id"]) for _, r in df.iterrows()}
        sel = st.selectbox("اختر السجل", list(opts), key=f"{key}_sel")
        if st.button("حذف نهائي", key=f"{key}_del"):
            row = df[df["id"] == opts[sel]].iloc[0]
            amt = row.get("total", row.get("amount", 0))
            log_event(EV_DELETE, TABLE_NAMES_AR.get(table, table), 0, amt, ref=f"{table}#{opts[sel]}",
                      details=f"{row.get('date', '')} — {row[label_col]}")
            q_exec(f"DELETE FROM {table} WHERE id=?", (opts[sel],))
            st.success("تم الحذف.")
            st.rerun()


# ---------- المشتريات ----------
def show_purchases():
    st.markdown("<div class='page-title'>🛒 المشتريات</div>", unsafe_allow_html=True)

    if st.session_state.get("flash"):
        st.success(st.session_state.pop("flash"))

    hist = q_df("SELECT supplier, item, unit, unit_price FROM purchases ORDER BY id DESC LIMIT 800")
    suppliers = [x for x in dict.fromkeys(hist["supplier"].astype(str).str.strip()) if x]
    last = {}
    for _, r in hist.iterrows():
        last.setdefault(str(r["item"]).strip(), (r["unit"], float(r["unit_price"] or 0)))
    for k, u in PURCHASE_ITEM_PRESETS.items():
        last.setdefault(k, (u, 0.0))
    item_opts = sorted(last)

    cart = st.session_state.setdefault("pur_cart", [])
    with st.container(border=True):
        st.markdown("**🧾 فاتورة شراء جديدة**  — أضف الأصناف واحد واحد، وبعدين احفظ الفاتورة كلها")
        c3, c2, c1 = st.columns(3)
        p_date = c1.date_input("التاريخ", value=datetime.now().date(), key="pur_date")
        if suppliers:
            sup_sel = c2.selectbox("المورد", suppliers + [OTHER_OPT], key="pur_sup")
            supplier = c2.text_input("اسم المورد الجديد", key="pur_sup_new") if sup_sel == OTHER_OPT else sup_sel
        else:
            supplier = c2.text_input("المورد", placeholder="مثال: مطاحن الكويت", key="pur_sup_new")
        pay = c3.selectbox("طريقة الدفع", PAY_METHODS + ["آجل (دين للمورد)"], key="pur_pay")

        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
        st.markdown("**➕ إضافة صنف للفاتورة**")
        i5, i4, i3, i2, i1 = st.columns([2.2, 1, 1, 1, 1])
        sel = i1.selectbox("الصنف", item_opts + [OTHER_OPT], key="pur_item_sel", help="اكتب أول حروف الصنف للبحث")
        if sel == OTHER_OPT:
            item_name = i1.text_input("اسم الصنف الجديد", key="pur_item_new").strip()
            def_unit, def_price = PURCHASE_UNITS[0], 0.0
        else:
            item_name = sel
            def_unit, def_price = last.get(sel, (PURCHASE_UNITS[0], 0.0))
        units = PURCHASE_UNITS if def_unit in PURCHASE_UNITS else PURCHASE_UNITS + [def_unit]
        kk = item_name or "new"
        qty = i2.number_input("الكمية", min_value=0.0, value=1.0, step=1.0, key=f"pur_qty_{kk}")
        unit = i3.selectbox("الوحدة", units, index=units.index(def_unit), key=f"pur_unit_{kk}")
        price = i4.number_input("سعر الوحدة (د.ك)", min_value=0.0, value=float(def_price), step=0.250, format="%.3f", key=f"pur_price_{kk}")
        i5.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        if i5.button("➕ أضف للفاتورة", key="pur_add", use_container_width=True):
            if not item_name or qty <= 0 or price <= 0:
                st.error("اختار الصنف واكتب الكمية والسعر.")
            else:
                base = st.session_state.get("pur_last_edit", cart) if cart else []
                cart[:] = list(base) + [{"الصنف": item_name, "الكمية": float(qty), "الوحدة": unit, "سعر الوحدة": float(price)}]
                st.session_state["pur_ver"] = st.session_state.get("pur_ver", 0) + 1
                st.rerun()

        if cart:
            st.markdown("**📋 أصناف الفاتورة** (تقدر تعدّل الكمية والسعر، أو تمسح سطر من علامة الحذف)")
            edited = st.data_editor(
                pd.DataFrame(cart), key=f"pur_cart_ed_{st.session_state.get('pur_ver', 0)}", hide_index=True, num_rows="dynamic", use_container_width=True,
                disabled=["الصنف", "الوحدة"],
                column_config={"الكمية": st.column_config.NumberColumn(min_value=0.0, format="%.2f"),
                               "سعر الوحدة": st.column_config.NumberColumn(min_value=0.0, format="%.3f")})
            lines = [r for r in edited.to_dict("records") if r.get("الصنف") and float(r.get("الكمية") or 0) > 0]
            st.session_state["pur_last_edit"] = lines
            total = sum(float(r["الكمية"]) * float(r["سعر الوحدة"] or 0) for r in lines)
            st.markdown(f"<div style='font-size:20px;font-weight:900;margin:6px 0'>إجمالي الفاتورة: {money(total)} "
                        f"<span style='font-size:13px;color:#6b7280;font-weight:700'>({len(lines)} صنف)</span></div>", unsafe_allow_html=True)
            notes = st.text_input("ملاحظات على الفاتورة", key="pur_notes")
            s1, s2 = st.columns([3, 1])
            if s2.button("🗑️ فاضي الفاتورة", key="pur_clear", use_container_width=True):
                st.session_state["pur_cart"] = []
                st.session_state["pur_ver"] = st.session_state.get("pur_ver", 0) + 1
                st.rerun()
            if s1.button(f"💾 حفظ الفاتورة ({money(total)})", type="primary", key="pur_save", use_container_width=True):
                if not lines:
                    st.error("الفاتورة فاضية.")
                else:
                    inv_no = f"PUR-{datetime.now().strftime('%y%m%d-%H%M%S')}"
                    conn = get_connection()
                    try:
                        for r in lines:
                            q_, pr_ = float(r["الكمية"]), float(r["سعر الوحدة"] or 0)
                            conn.execute("""INSERT INTO purchases(date, supplier, item, qty, unit, unit_price, total, payment_method, notes, user, invoice_no)
                                            VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                                         (str(p_date), (supplier or "").strip(), r["الصنف"], q_, r["الوحدة"], pr_,
                                          round(q_ * pr_, 3), pay, (notes or "").strip(), st.session_state["username"], inv_no))
                        conn.commit()
                    except Exception:
                        conn.rollback()
                        raise
                    finally:
                        conn.close()
                    st.session_state["pur_cart"] = []
                    st.session_state["pur_ver"] = st.session_state.get("pur_ver", 0) + 1
                    st.session_state["flash"] = f"تم حفظ فاتورة الشراء: {len(lines)} صنف بإجمالي {money(total)}"
                    st.rerun()
        else:
            st.caption("لسه ما أضفتش أصناف. اختار الصنف واكتب الكمية والسعر وادوس «أضف للفاتورة»، وكرر لباقي الأصناف.")

    a, b = period_picker("pur", 2)
    if b < a:
        st.warning("تاريخ البداية أكبر من تاريخ النهاية.")
        return
    d_from, d_to = str(a), str(b)
    df = q_df("""SELECT id, date, invoice_no, supplier, item, qty, unit, unit_price, total, payment_method, notes, user
                 FROM purchases WHERE date BETWEEN ? AND ? ORDER BY date DESC, id DESC""", (d_from, d_to))
    if df.empty:
        st.info("لا توجد مشتريات في هذه الفترة.")
        return
    df["invoice_no"] = df["invoice_no"].fillna("")
    n_inv = df["invoice_no"].where(df["invoice_no"] != "", "id" + df["id"].astype(str)).nunique()
    total = float(df["total"].sum())
    credit = float(df.loc[df["payment_method"].str.startswith("آجل"), "total"].sum())
    sup = df[df["supplier"].astype(str).str.strip() != ""].groupby("supplier")["total"].sum().sort_values(ascending=False)
    prev_t = _prev_sum("SELECT COALESCE(SUM(total),0) FROM purchases WHERE date BETWEEN ? AND ?", a, b)
    kpi_cards([
        ("🛒 إجمالي المشتريات", money(total), _delta_html(total, prev_t, good_up=False), REP_COLORS["pur"]),
        ("🧾 عدد الفواتير", f"{n_inv}", f"<div class='d flat'>{len(df)} سطر / صنف</div>", "#0ea5e9"),
        ("⏳ آجل (دين للموردين)", money(credit), f"<div class='d {'down' if credit else 'flat'}'>{'مطلوب سداده' if credit else 'لا يوجد دين'}</div>", "#ef4444"),
        ("🏭 أكبر مورد", html.escape(str(sup.index[0])) if len(sup) else "—", f"<div class='d flat'>{money(sup.iloc[0])}</div>" if len(sup) else "<div class='d flat'>&nbsp;</div>", "#8b5cf6"),
    ])
    daily_bar_card("📊 المشتريات يومياً", df, "date", "total", d_from, d_to, REP_COLORS["pur"])
    c_a, c_b = st.columns(2)
    pal = ["#f97316", "#8b5cf6", "#0ea5e9", "#16a34a", "#ef4444", "#f59e0b", "#14b8a6"]
    sup_items = [(str(k), v, pal[i % len(pal)]) for i, (k, v) in enumerate(sup.head(6).items())]
    rest = float(sup.iloc[6:].sum()) if len(sup) > 6 else 0.0
    if rest:
        sup_items.append(("موردين آخرين", rest, "#94a3b8"))
    c_a.markdown("<div class='rp-card'><h4>🏭 حسب المورد</h4>" + _donut_html(sup_items, "المشتريات") + "</div>", unsafe_allow_html=True)
    it = df.groupby("item", as_index=False)["total"].sum().sort_values("total", ascending=False).head(8)
    c_b.markdown("<div class='rp-card'><h4>📦 أكثر الأصناف شراءً</h4>" + _hbars_html(list(zip(it["item"], it["total"])), "#f97316") + "</div>", unsafe_allow_html=True)
    st.markdown("#### سجل المشتريات")
    st.dataframe(
        df.rename(columns={"id": "#", "date": "التاريخ", "invoice_no": "رقم الفاتورة", "supplier": "المورد", "item": "الصنف", "qty": "الكمية",
                           "unit": "الوحدة", "unit_price": "سعر الوحدة", "total": "الإجمالي",
                           "payment_method": "الدفع", "notes": "ملاحظات", "user": "المستخدم"}),
        use_container_width=True, hide_index=True,
        column_config={"سعر الوحدة": st.column_config.NumberColumn(format="%.3f"),
                       "الإجمالي": st.column_config.NumberColumn(format="%.3f")})
    delete_row_widget("purchases", df, "pur", "item")


# ---------- المصروفات ----------
def show_expenses():
    st.markdown("<div class='page-title'>💸 المصروفات</div>", unsafe_allow_html=True)
    if st.session_state.get("flash"):
        st.success(st.session_state.pop("flash"))
    with st.container(border=True):
        st.markdown("**تسجيل مصروف**")
        c4, c3, c2, c1 = st.columns(4)
        e_date = c1.date_input("التاريخ", value=datetime.now().date(), key="exp_date")
        cat = c2.selectbox("البند", EXPENSE_CATEGORIES, key="exp_cat")
        amount = c3.number_input("المبلغ (د.ك)", min_value=0.0, step=0.500, format="%.3f", key="exp_amount")
        pay = c4.selectbox("طريقة الدفع", PAY_METHODS, key="exp_pay")
        old = q_df("SELECT description FROM expenses WHERE category=? AND description<>'' ORDER BY id DESC LIMIT 60", (cat,))
        opts = list(dict.fromkeys(EXPENSE_PRESETS.get(cat, []) + [str(x).strip() for x in old["description"] if str(x).strip()]))
        d_sel = st.selectbox("الوصف", opts + [OTHER_OPT], key=f"exp_desc_{cat}", help="اختار من القايمة أو اكتب وصف جديد")
        desc = st.text_input("اكتب الوصف", key=f"exp_desc_new_{cat}") if d_sel == OTHER_OPT else d_sel
        if st.button("💾 حفظ المصروف", type="primary", key="exp_save"):
            if amount <= 0:
                st.error("اكتب المبلغ.")
            else:
                q_exec("INSERT INTO expenses(date, category, description, amount, payment_method, user) VALUES (?,?,?,?,?,?)",
                       (str(e_date), cat, (desc or "").strip(), amount, pay, st.session_state["username"]))
                st.session_state["flash"] = f"تم حفظ المصروف: {money(amount)} ({cat})"
                st.rerun()

    a, b = period_picker("exp", 2)
    if b < a:
        st.warning("تاريخ البداية أكبر من تاريخ النهاية.")
        return
    d_from, d_to = str(a), str(b)
    df = q_df("""SELECT id, date, category, description, amount, payment_method, user
                 FROM expenses WHERE date BETWEEN ? AND ? ORDER BY date DESC, id DESC""", (d_from, d_to))
    if df.empty:
        st.info("لا توجد مصروفات في هذه الفترة.")
        return
    total = float(df["amount"].sum())
    cats = df.groupby("category")["amount"].sum().sort_values(ascending=False)
    prev_t = _prev_sum("SELECT COALESCE(SUM(amount),0) FROM expenses WHERE date BETWEEN ? AND ?", a, b)
    n_days = (b - a).days + 1
    kpi_cards([
        ("💸 إجمالي المصروفات", money(total), _delta_html(total, prev_t, good_up=False), REP_COLORS["exp"]),
        ("🧾 عدد المصروفات", f"{len(df)}", "<div class='d flat'>&nbsp;</div>", "#0ea5e9"),
        ("📆 متوسط يومي", money(total / n_days), "<div class='d flat'>&nbsp;</div>", "#f59e0b"),
        ("🔝 أكبر بند", html.escape(str(cats.index[0])), f"<div class='d flat'>{money(cats.iloc[0])}</div>", "#8b5cf6"),
    ])
    daily_bar_card("📊 المصروفات يومياً", df, "date", "amount", d_from, d_to, REP_COLORS["exp"])
    c_a, c_b = st.columns(2)
    pal = ["#ef4444", "#f97316", "#f59e0b", "#8b5cf6", "#0ea5e9", "#14b8a6", "#64748b"]
    c_a.markdown("<div class='rp-card'><h4>🥧 حسب البند</h4>" + _donut_html(
        [(str(k), v, pal[i % len(pal)]) for i, (k, v) in enumerate(cats.items())], "المصروفات") + "</div>", unsafe_allow_html=True)
    c_b.markdown("<div class='rp-card'><h4>📋 ترتيب البنود</h4>" + _hbars_html(list(cats.items()), "#ef4444") + "</div>", unsafe_allow_html=True)
    st.markdown("#### سجل المصروفات")
    st.dataframe(df.rename(columns={"id": "#", "date": "التاريخ", "category": "البند", "description": "الوصف",
                                    "amount": "المبلغ", "payment_method": "الدفع", "user": "المستخدم"}),
                 use_container_width=True, hide_index=True,
                 column_config={"المبلغ": st.column_config.NumberColumn(format="%.3f")})
    delete_row_widget("expenses", df, "exp", "description")


# ---------- الموظفين والسلف والرواتب ----------
def outstanding_advances(up_to_date: str) -> pd.DataFrame:
    """السلف اللي لسه ما اتخصمتش من راتب، لحد تاريخ معيّن."""
    return q_df("""SELECT employee_id, SUM(amount) AS adv FROM advances
                   WHERE settled_month IS NULL AND date <= ? GROUP BY employee_id""", (up_to_date,))


def month_end(month: str) -> str:
    y, m = map(int, month.split("-"))
    nxt = datetime(y + (m == 12), (m % 12) + 1, 1)
    return (nxt - pd.Timedelta(days=1)).strftime("%Y-%m-%d")


def show_staff():
    st.markdown("<div class='page-title'>👥 الموظفين والرواتب والسلف</div>", unsafe_allow_html=True)
    st.markdown(REPORTS_CSS, unsafe_allow_html=True)
    _now = datetime.now()
    _e = q_df("SELECT COUNT(*) AS n, COALESCE(SUM(base_salary),0) AS s FROM employees WHERE active=1")
    _adv = outstanding_advances(_now.strftime("%Y-%m-%d"))
    _paid = q_df("SELECT COALESCE(SUM(net),0) AS t, COUNT(*) AS c FROM payroll WHERE month=?", (_now.strftime("%Y-%m"),))
    _n_emp = int(_e.iloc[0]["n"])
    kpi_cards([
        ("👥 الموظفين على رأس العمل", f"{_n_emp}", "<div class='d flat'>&nbsp;</div>", "#0ea5e9"),
        ("💼 إجمالي الرواتب الأساسية", money(_e.iloc[0]["s"]), "<div class='d flat'>شهرياً</div>", "#8b5cf6"),
        ("🤝 سلف غير مخصومة", money(_adv["adv"].sum() if not _adv.empty else 0), "<div class='d flat'>تُخصم من الراتب</div>", "#f59e0b"),
        ("✅ رواتب هذا الشهر المدفوعة", money(_paid.iloc[0]["t"]),
         f"<div class='d flat'>{int(_paid.iloc[0]['c'])} من {_n_emp} موظف</div>", "#16a34a"),
    ])
    t_emp, t_adv, t_pay = st.tabs(["الموظفين", "السلف", "الرواتب"])

    # ----- الموظفين -----
    with t_emp:
        with st.container(border=True):
            st.markdown("**إضافة موظف**")
            with st.form("emp_form", clear_on_submit=True):
                c1, c2, c3, c4 = st.columns(4)
                name = c1.text_input("الاسم")
                job = c2.text_input("الوظيفة", placeholder="خباز، كاشير، توصيل...")
                phone = c3.text_input("الهاتف")
                salary = c4.number_input("الراتب الأساسي (د.ك)", min_value=0.0, step=10.0, format="%.3f")
                start = st.date_input("تاريخ التعيين", value=datetime.now().date())
                if st.form_submit_button("حفظ", type="primary"):
                    if not name.strip():
                        st.error("اكتب اسم الموظف.")
                    else:
                        q_exec("INSERT INTO employees(name, job, phone, base_salary, start_date, active) VALUES (?,?,?,?,?,1)",
                               (name.strip(), job.strip(), phone.strip(), salary, str(start)))
                        st.success("تمت إضافة الموظف.")
                        st.rerun()

        emps = q_df("SELECT id, name, job, phone, base_salary, start_date, active FROM employees ORDER BY active DESC, name")
        if emps.empty:
            st.info("لا يوجد موظفين بعد.")
        else:
            adv = outstanding_advances(datetime.now().strftime("%Y-%m-%d"))
            emps = emps.merge(adv, left_on="id", right_on="employee_id", how="left").fillna({"adv": 0})
            st.markdown("**تعديل بيانات الموظفين** (عدّل في الجدول مباشرة ثم اضغط حفظ التعديلات)")
            edited = st.data_editor(
                emps[["id", "name", "job", "phone", "base_salary", "start_date", "active", "adv"]]
                .assign(active=lambda d: d["active"].astype(bool)),
                key="emp_editor", use_container_width=True, hide_index=True, disabled=["id", "adv"],
                column_config={
                    "id": "#", "name": "الاسم", "job": "الوظيفة", "phone": "الهاتف",
                    "base_salary": st.column_config.NumberColumn("الراتب الأساسي", format="%.3f"),
                    "start_date": "تاريخ التعيين",
                    "active": st.column_config.CheckboxColumn("على رأس العمل"),
                    "adv": st.column_config.NumberColumn("سلف غير مخصومة", format="%.3f"),
                })
            if st.button("💾 حفظ التعديلات", key="emp_save"):
                conn = get_connection()
                for _, r in edited.iterrows():
                    conn.execute("UPDATE employees SET name=?, job=?, phone=?, base_salary=?, start_date=?, active=? WHERE id=?",
                                 (r["name"], r["job"], r["phone"], float(r["base_salary"] or 0), r["start_date"],
                                  int(bool(r["active"])), int(r["id"])))
                conn.commit()
                conn.close()
                st.success("تم حفظ التعديلات.")
                st.rerun()

    active = q_df("SELECT id, name, base_salary FROM employees WHERE active=1 ORDER BY name")

    # ----- السلف -----
    with t_adv:
        if active.empty:
            st.info("أضف موظفين أولاً.")
        else:
            with st.container(border=True):
                st.markdown("**صرف سلفة**")
                with st.form("adv_form", clear_on_submit=True):
                    c1, c2, c3 = st.columns(3)
                    emp_map = dict(zip(active["name"], active["id"]))
                    emp = c1.selectbox("الموظف", list(emp_map))
                    a_date = c2.date_input("التاريخ", value=datetime.now().date())
                    amount = c3.number_input("المبلغ (د.ك)", min_value=0.0, step=5.0, format="%.3f")
                    notes = st.text_input("ملاحظات")
                    if st.form_submit_button("صرف السلفة", type="primary"):
                        if amount <= 0:
                            st.error("اكتب مبلغ السلفة.")
                        else:
                            q_exec("INSERT INTO advances(employee_id, date, amount, notes, user, settled_month) VALUES (?,?,?,?,?,NULL)",
                                   (int(emp_map[emp]), str(a_date), amount, notes.strip(), st.session_state["username"]))
                            st.success(f"تم صرف سلفة {money(amount)} لـ {emp}. ستُخصم تلقائياً من راتب الشهر.")
                            st.rerun()

        adv_all = q_df("""SELECT a.id, a.date, e.name, a.amount, a.notes,
                                 COALESCE(a.settled_month, '') AS settled_month, a.user
                          FROM advances a LEFT JOIN employees e ON e.id = a.employee_id
                          ORDER BY a.date DESC, a.id DESC""")
        if not adv_all.empty:
            open_adv = adv_all[adv_all["settled_month"] == ""]
            st.metric("إجمالي السلف غير المخصومة", money(open_adv["amount"].sum()))
            st.dataframe(adv_all.assign(settled_month=adv_all["settled_month"].replace("", "لم تُخصم بعد"))
                         .rename(columns={"id": "#", "date": "التاريخ", "name": "الموظف", "amount": "المبلغ",
                                          "notes": "ملاحظات", "settled_month": "خُصمت من راتب شهر", "user": "المستخدم"}),
                         use_container_width=True, hide_index=True,
                         column_config={"المبلغ": st.column_config.NumberColumn(format="%.3f")})
            if is_admin() and not open_adv.empty:
                with st.expander("🗑️ حذف سلفة (غير مخصومة فقط)"):
                    opts = {f"#{r['id']} — {r['name']} — {money(r['amount'])}": int(r["id"]) for _, r in open_adv.iterrows()}
                    sel = st.selectbox("اختر السلفة", list(opts), key="adv_sel")
                    if st.button("حذف نهائي", key="adv_del"):
                        log_event(EV_DELETE, "سلفة", 0, 0, ref=f"advances#{opts[sel]}", details=sel)
                        q_exec("DELETE FROM advances WHERE id=? AND settled_month IS NULL", (opts[sel],))
                        st.rerun()

    # ----- الرواتب -----
    with t_pay:
        months = pd.period_range(end=pd.Timestamp.now(), periods=12, freq="M").strftime("%Y-%m").tolist()[::-1]
        month = st.selectbox("الشهر", months)
        paid = q_df("""SELECT p.id, e.name, p.base_salary, p.bonus, p.deductions, p.advances_deducted, p.net, p.paid_date, p.user
                       FROM payroll p LEFT JOIN employees e ON e.id = p.employee_id WHERE p.month=? ORDER BY e.name""", (month,))
        paid_ids = set(q_df("SELECT employee_id FROM payroll WHERE month=?", (month,))["employee_id"].tolist())
        pending = active[~active["id"].isin(paid_ids)]

        if not pending.empty:
            adv = outstanding_advances(month_end(month))
            sheet = pending.merge(adv, left_on="id", right_on="employee_id", how="left").fillna({"adv": 0})
            sheet = sheet[["id", "name", "base_salary", "adv"]].assign(bonus=0.0, deductions=0.0)
            st.markdown(f"**كشف رواتب شهر {month}** — السلف غير المخصومة تُخصم تلقائياً. اكتب المكافآت والخصومات إن وجدت:")
            ed = st.data_editor(
                sheet, key=f"pay_editor_{month}", use_container_width=True, hide_index=True,
                disabled=["id", "name", "base_salary", "adv"],
                column_config={
                    "id": "#", "name": "الموظف",
                    "base_salary": st.column_config.NumberColumn("الراتب الأساسي", format="%.3f"),
                    "adv": st.column_config.NumberColumn("سلف تُخصم", format="%.3f"),
                    "bonus": st.column_config.NumberColumn("مكافأة / إضافي", min_value=0.0, format="%.3f"),
                    "deductions": st.column_config.NumberColumn("خصومات / غياب", min_value=0.0, format="%.3f"),
                })
            ed["net"] = ed["base_salary"] + ed["bonus"] - ed["deductions"] - ed["adv"]
            st.dataframe(ed[["name", "net"]].rename(columns={"name": "الموظف", "net": "الصافي المستحق"}),
                         use_container_width=True, hide_index=True,
                         column_config={"الصافي المستحق": st.column_config.NumberColumn(format="%.3f")})
            st.metric("إجمالي الصافي للصرف", money(ed["net"].sum()))
            if (ed["net"] < 0).any():
                st.warning("فيه موظف صافيه بالسالب (السلف أكبر من الراتب). الزيادة هتفضل سلفة على الشهر الجاي.")
            if st.button(f"✅ صرف رواتب {month}", key="run_payroll", type="primary", disabled=not is_admin()):
                conn = get_connection()
                today = datetime.now().strftime("%Y-%m-%d")
                for _, r in ed.iterrows():
                    emp_id = int(r["id"])
                    gross = float(r["base_salary"] + r["bonus"] - r["deductions"])
                    adv_amt = float(r["adv"])
                    deducted = min(adv_amt, max(gross, 0))
                    net = round(gross - deducted, 3)
                    conn.execute("""INSERT INTO payroll(employee_id, month, base_salary, bonus, deductions,
                                    advances_deducted, net, paid_date, user) VALUES (?,?,?,?,?,?,?,?,?)""",
                                 (emp_id, month, float(r["base_salary"]), float(r["bonus"]), float(r["deductions"]),
                                  deducted, net, today, st.session_state["username"]))
                    conn.execute("UPDATE advances SET settled_month=? WHERE employee_id=? AND settled_month IS NULL AND date<=?",
                                 (month, emp_id, month_end(month)))
                    leftover = round(adv_amt - deducted, 3)
                    if leftover > 0:   # باقي السلفة يترحّل للشهر الجاي
                        conn.execute("INSERT INTO advances(employee_id, date, amount, notes, user, settled_month) VALUES (?,?,?,?,?,NULL)",
                                     (emp_id, today, leftover, f"باقي سلف مرحّل من رواتب {month}", st.session_state["username"]))
                conn.commit()
                conn.close()
                st.success(f"تم صرف رواتب {month} وخصم السلف.")
                st.rerun()
            if not is_admin():
                st.caption("صرف الرواتب متاح للمدير والمحاسب فقط.")
        elif active.empty:
            st.info("أضف موظفين أولاً.")
        else:
            st.success(f"تم صرف رواتب كل الموظفين لشهر {month}.")

        if not paid.empty:
            st.markdown(f"**رواتب مصروفة لشهر {month}**")
            st.dataframe(paid.rename(columns={"id": "#", "name": "الموظف", "base_salary": "الأساسي", "bonus": "مكافأة",
                                              "deductions": "خصومات", "advances_deducted": "سلف مخصومة",
                                              "net": "الصافي المدفوع", "paid_date": "تاريخ الصرف", "user": "المستخدم"}),
                         use_container_width=True, hide_index=True,
                         column_config={c: st.column_config.NumberColumn(format="%.3f")
                                        for c in ["الأساسي", "مكافأة", "خصومات", "سلف مخصومة", "الصافي المدفوع"]})
            if is_admin():
                with st.expander("↩️ إلغاء صرف راتب (يرجّع السلف كما كانت)"):
                    opts = {f"#{r['id']} — {r['name']}": int(r["id"]) for _, r in paid.iterrows()}
                    sel = st.selectbox("اختر", list(opts), key="pay_undo_sel")
                    if st.button("إلغاء الصرف", key="pay_undo"):
                        log_event(EV_DELETE, "راتب", 0, 0, ref=f"payroll#{opts[sel]}", details=f"إلغاء صرف راتب {month} — {sel}")
                        conn = get_connection()
                        emp_id = conn.execute("SELECT employee_id FROM payroll WHERE id=?", (opts[sel],)).fetchone()[0]
                        conn.execute("DELETE FROM payroll WHERE id=?", (opts[sel],))
                        conn.execute("UPDATE advances SET settled_month=NULL WHERE employee_id=? AND settled_month=?", (emp_id, month))
                        conn.execute("DELETE FROM advances WHERE employee_id=? AND settled_month IS NULL AND notes=?",
                                     (emp_id, f"باقي سلف مرحّل من رواتب {month}"))
                        conn.commit()
                        conn.close()
                        st.rerun()


# ---------- التقارير ----------
# ---------- التقارير ----------
REP_COLORS = {"sales": "#16a34a", "pur": "#f97316", "exp": "#ef4444", "sal": "#8b5cf6", "adv": "#0ea5e9", "net": "#0f172a"}

REPORTS_CSS = """
<style>
[class*="st-key-"][class*="period_box"] [data-testid="stRadioGroup"] { display: grid !important; grid-template-columns: repeat(5, 1fr); gap: 6px; }
[class*="st-key-"][class*="period_box"] .stElementContainer { width: 100% !important; }
[class*="st-key-"][class*="period_box"] label[data-testid="stRadioOption"] { display: flex !important; width: 100%; justify-content: center; margin: 0 !important;
    border-radius: 10px; padding: 8px 0; background: #fff; border: 1px solid #e5e7eb; }
[class*="st-key-"][class*="period_box"] label[data-testid="stRadioOption"] > div > div:first-child { display: none; }
[class*="st-key-"][class*="period_box"] label[data-testid="stRadioOption"] > div { width: 100%; display: flex; justify-content: center; margin: 0 !important; }
[class*="st-key-"][class*="period_box"] label[data-testid="stRadioOption"] p { font-weight: 800 !important; font-size: 14px !important; margin: 0 !important; text-align: center; }
[class*="st-key-"][class*="period_box"] label[data-testid="stRadioOption"][data-selected="true"] { background: #0f172a; border-color: #0f172a; }
[class*="st-key-"][class*="period_box"] label[data-testid="stRadioOption"][data-selected="true"] p { color: #fff !important; }
.rp-hero { border-radius: 18px; padding: 20px 24px; color: #fff; display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap; margin: 6px 0 14px; }
.rp-hero.up { background: linear-gradient(135deg, #15803d, #22c55e); }
.rp-hero.down { background: linear-gradient(135deg, #b91c1c, #f87171); }
.rp-hero .t { font-size: 15px; font-weight: 700; opacity: .92; }
.rp-hero .v { font-size: 40px; font-weight: 900; line-height: 1.15; }
.rp-hero .s { font-size: 13px; opacity: .9; margin-top: 2px; }
.rp-chip { background: rgba(255,255,255,.2); border-radius: 999px; padding: 6px 14px; font-weight: 800; font-size: 14px; white-space: nowrap; }
.rp-kpis { display: grid; grid-template-columns: repeat(var(--cols, 4), 1fr); gap: 12px; margin-bottom: 14px; }
@media (max-width: 900px) { .rp-kpis { grid-template-columns: repeat(2, 1fr); } .rp-hero .v { font-size: 30px; } }
.rp-kpi { background: #fff; border: 1px solid #eceef1; border-radius: 14px; padding: 14px 16px; border-top: 4px solid var(--c, #94a3b8); }
.rp-kpi .l { color: #6b7280; font-size: 13px; font-weight: 700; }
.rp-kpi .n { color: #111827; font-size: 22px; font-weight: 900; margin-top: 4px; }
.rp-kpi .d { font-size: 12px; font-weight: 800; margin-top: 2px; }
.rp-kpi .d.up { color: #16a34a; } .rp-kpi .d.down { color: #dc2626; } .rp-kpi .d.flat { color: #9ca3af; }
.rp-card { background: #fff; border: 1px solid #eceef1; border-radius: 16px; padding: 16px 18px; margin-bottom: 14px; }
.rp-card h4 { margin: 0 0 10px; font-size: 16px; font-weight: 900; color: #111827; }
.rp-legend { display: flex; gap: 16px; flex-wrap: wrap; font-size: 13px; font-weight: 700; color: #374151; margin-bottom: 6px; }
.rp-legend i { display: inline-block; width: 11px; height: 11px; border-radius: 3px; margin-left: 6px; vertical-align: -1px; }
.rp-donut { display: flex; align-items: center; gap: 18px; flex-wrap: wrap; }
.rp-donut svg { width: 170px; height: 170px; flex: none; }
.rp-donut .lg { flex: 1; min-width: 150px; }
.rp-donut .row { display: flex; justify-content: space-between; gap: 10px; font-size: 13.5px; padding: 5px 0; border-bottom: 1px dashed #eef0f3; }
.rp-donut .row i { display: inline-block; width: 11px; height: 11px; border-radius: 3px; margin-left: 7px; }
.rp-donut .row b { white-space: nowrap; }
.rp-hbar { margin: 9px 0; }
.rp-hbar .top { display: flex; justify-content: space-between; font-size: 13.5px; font-weight: 700; color: #1f2937; margin-bottom: 4px; gap: 8px; }
.rp-hbar .track { background: #f1f5f9; border-radius: 8px; height: 11px; overflow: hidden; }
.rp-hbar .fill { height: 100%; border-radius: 8px; }
.rp-hours { display: flex; align-items: flex-end; gap: 4px; height: 130px; direction: ltr; }
.rp-hours .c { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; height: 100%; font-size: 10px; color: #6b7280; }
.rp-hours .b { width: 100%; border-radius: 5px 5px 0 0; background: #f59e0b; min-height: 2px; }
.rp-note { color: #6b7280; font-size: 12.5px; margin: 4px 0 12px; }
</style>
"""


def _fmt_short(v: float) -> str:
    v = float(v)
    return f"{v:.0f}" if abs(v) >= 100 else (f"{v:.1f}" if abs(v) >= 10 else f"{v:.2f}")


def _delta_html(cur: float, prev: float, good_up: bool = True) -> str:
    if not prev:
        return "<div class='d flat'>— لا توجد فترة سابقة للمقارنة</div>" if not cur else "<div class='d flat'>جديد</div>"
    pct = (cur - prev) / abs(prev) * 100
    if abs(pct) < 0.05:
        return "<div class='d flat'>● ثابت عن الفترة السابقة</div>"
    up = pct > 0
    good = up if good_up else not up
    arrow = "▲" if up else "▼"
    return f"<div class='d {'up' if good else 'down'}'>{arrow} {abs(pct):.1f}% عن الفترة السابقة</div>"


def _svg_daily(labels, sales_v, cost_v, net_v) -> str:
    n = len(labels)
    W, H, pl, pr, pt, pb = 1100, 290, 10, 56, 14, 30
    hi = max(max(sales_v), max(cost_v), max(net_v), 0.001)
    lo = min(0.0, min(net_v))
    rng = max(hi - lo, 0.001)
    raw = rng / 4
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    lo = math.floor(lo / step) * step
    hi = math.ceil(hi / step) * step
    ticks = [lo + step * k for k in range(int(round((hi - lo) / step)) + 1)]
    ph = H - pt - pb

    def y(v):
        return pt + ph * (1 - (v - lo) / (hi - lo))

    slot = (W - pl - pr) / n
    bw = max(3.0, min(26.0, slot * 0.34))
    parts = [f"<svg viewBox='0 0 {W} {H}' style='width:100%;height:auto;direction:ltr' xmlns='http://www.w3.org/2000/svg'>"]
    for v in ticks:
        yy = y(v)
        parts.append(f"<line x1='{pl}' x2='{W - pr + 4}' y1='{yy:.1f}' y2='{yy:.1f}' stroke='#eef0f3' stroke-width='1'/>")
        parts.append(f"<text x='{W - pr + 8}' y='{yy + 4:.1f}' font-size='13' fill='#9ca3af'>{_fmt_short(v)}</text>")
    y0 = y(0)
    parts.append(f"<line x1='{pl}' x2='{W - pr + 4}' y1='{y0:.1f}' y2='{y0:.1f}' stroke='#cbd5e1' stroke-width='1.2'/>")
    every = max(1, -(-n // 10))
    pts = []
    for i in range(n):
        cx = W - pr - slot * (i + 0.5)
        for off, val, col, nm in ((bw * 0.55, sales_v[i], REP_COLORS["sales"], "المبيعات"), (-bw * 0.55, cost_v[i], REP_COLORS["exp"], "التكاليف")):
            top = y(val)
            hh = max(0.0, y0 - top)
            if hh > 0:
                parts.append(f"<rect x='{cx + off - bw / 2:.1f}' y='{top:.1f}' width='{bw:.1f}' height='{hh:.1f}' rx='3' fill='{col}'>"
                             f"<title>{html.escape(labels[i])} · {nm}: {val:.3f}</title></rect>")
        pts.append((cx, y(net_v[i]), net_v[i]))
        if i % every == 0:
            parts.append(f"<text x='{cx:.1f}' y='{H - 9}' font-size='13' fill='#6b7280' text-anchor='middle'>{html.escape(labels[i])}</text>")
    if n > 1:
        parts.append("<polyline fill='none' stroke='#0f172a' stroke-width='2.4' stroke-linejoin='round' points='"
                     + " ".join(f"{x:.1f},{yy:.1f}" for x, yy, _ in pts) + "'/>")
    for x, yy, v in pts:
        parts.append(f"<circle cx='{x:.1f}' cy='{yy:.1f}' r='3.6' fill='#fff' stroke='#0f172a' stroke-width='2'><title>الصافي: {v:.3f}</title></circle>")
    parts.append("</svg>")
    return "".join(parts)


def _donut_html(items, center_title: str) -> str:
    items = [(n, float(v), c) for n, v, c in items if v and v > 0]
    total = sum(v for _, v, _ in items)
    if total <= 0:
        return "<div class='rp-note'>لا توجد بيانات في هذه الفترة.</div>"
    segs, cum = [], 0.0
    for n, v, c in items:
        pct = v / total * 100
        segs.append(f"<circle cx='21' cy='21' r='15.9155' fill='none' stroke='{c}' stroke-width='6.5' "
                    f"stroke-dasharray='{pct:.3f} {100 - pct:.3f}' stroke-dashoffset='{25 - cum:.3f}'><title>{html.escape(n)}: {v:.3f}</title></circle>")
        cum += pct
    svg = ("<svg viewBox='0 0 42 42'><circle cx='21' cy='21' r='15.9155' fill='none' stroke='#f1f5f9' stroke-width='6.5'/>"
           + "".join(segs)
           + f"<text x='21' y='19.5' text-anchor='middle' font-size='3.4' fill='#6b7280' font-weight='700'>{html.escape(center_title)}</text>"
           + f"<text x='21' y='25' text-anchor='middle' font-size='4.6' fill='#111827' font-weight='900'>{total:.3f}</text></svg>")
    rows = "".join(f"<div class='row'><span><i style='background:{c}'></i>{html.escape(n)}</span><b>{v:.3f} <small style='color:#9ca3af'>({v / total * 100:.0f}%)</small></b></div>"
                   for n, v, c in items)
    return f"<div class='rp-donut'>{svg}<div class='lg'>{rows}</div></div>"


def _hbars_html(rows, color: str, suffix: str = " د.ك") -> str:
    rows = [(str(n), float(v)) for n, v in rows if v and float(v) > 0]
    if not rows:
        return "<div class='rp-note'>لا توجد بيانات في هذه الفترة.</div>"
    mx = max(v for _, v in rows)
    return "".join(f"<div class='rp-hbar'><div class='top'><span>{html.escape(n)}</span><span>{v:.3f}{suffix}</span></div>"
                   f"<div class='track'><div class='fill' style='width:{max(2.0, v / mx * 100):.1f}%;background:{color}'></div></div></div>"
                   for n, v in rows)


def period_picker(key: str, default_idx: int = 2):
    """شريط اختيار الفترة (اليوم / 7 أيام / الشهر / الشهر الماضي / مخصص). يرجع (من، إلى) كتواريخ."""
    st.markdown(REPORTS_CSS, unsafe_allow_html=True)
    today = datetime.now().date()
    with st.container(key=f"{key}_period_box"):
        period = st.radio("الفترة", ["اليوم", "آخر 7 أيام", "هذا الشهر", "الشهر الماضي", "تاريخ مخصص"],
                          index=default_idx, horizontal=True, key=f"{key}_period", label_visibility="collapsed")
    if period == "اليوم":
        return today, today
    if period == "آخر 7 أيام":
        return today - pd.Timedelta(days=6), today
    if period == "هذا الشهر":
        return today.replace(day=1), today
    if period == "الشهر الماضي":
        b = today.replace(day=1) - pd.Timedelta(days=1)
        return b.replace(day=1), b
    d_from, d_to = date_range_picker(key, -1)
    return pd.Timestamp(d_from).date(), pd.Timestamp(d_to).date()


def prev_range(a, b):
    n = (b - a).days + 1
    p_to = a - pd.Timedelta(days=1)
    return str(p_to - pd.Timedelta(days=n - 1)), str(p_to)


def kpi_cards(items):
    """items: [(العنوان، النص، html المقارنة، اللون)]"""
    st.markdown(f"<div class='rp-kpis' style='--cols:{len(items) if len(items) <= 5 else (3 if len(items) in (6, 9) else 4)}'>" + "".join(
        f"<div class='rp-kpi' style='--c:{c}'><div class='l'>{l}</div><div class='n'>{v}</div>{d}</div>" for l, v, d, c in items) + "</div>",
        unsafe_allow_html=True)


def _svg_single(labels, values, color: str, title: str = "") -> str:
    n = len(labels)
    W, H, pl, pr, pt, pb = 1100, 250, 10, 56, 14, 30
    hi = max(max(values), 0.001)
    raw = hi / 4
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    hi = math.ceil(hi / step) * step
    ph = H - pt - pb
    y = lambda v: pt + ph * (1 - v / hi)
    slot = (W - pl - pr) / n
    bw = max(4.0, min(34.0, slot * 0.6))
    out = [f"<svg viewBox='0 0 {W} {H}' style='width:100%;height:auto;direction:ltr' xmlns='http://www.w3.org/2000/svg'>"]
    for k in range(int(round(hi / step)) + 1):
        v = step * k
        out.append(f"<line x1='{pl}' x2='{W - pr + 4}' y1='{y(v):.1f}' y2='{y(v):.1f}' stroke='#eef0f3'/>"
                   f"<text x='{W - pr + 8}' y='{y(v) + 4:.1f}' font-size='13' fill='#9ca3af'>{_fmt_short(v)}</text>")
    every = max(1, -(-n // 10))
    for i in range(n):
        cx = W - pr - slot * (i + 0.5)
        if values[i] > 0:
            out.append(f"<rect x='{cx - bw / 2:.1f}' y='{y(values[i]):.1f}' width='{bw:.1f}' height='{y(0) - y(values[i]):.1f}' rx='4' fill='{color}'>"
                       f"<title>{html.escape(labels[i])}: {values[i]:.3f}</title></rect>")
        if i % every == 0:
            out.append(f"<text x='{cx:.1f}' y='{H - 9}' font-size='13' fill='#6b7280' text-anchor='middle'>{html.escape(labels[i])}</text>")
    out.append("</svg>")
    return "".join(out)


def daily_bar_card(title: str, df: pd.DataFrame, date_col: str, val_col: str, d_from, d_to, color: str):
    """رسم أعمدة يومي (أو أسبوعي للفترات الطويلة) لعمود قيمة واحد."""
    days = pd.DataFrame({"d": pd.date_range(d_from, d_to).strftime("%Y-%m-%d")})
    g = df.groupby(date_col)[val_col].sum() if not df.empty else pd.Series(dtype=float)
    days["v"] = days["d"].map(g).fillna(0.0)
    if len(days) > 62:
        days["bucket"] = pd.to_datetime(days["d"]).dt.to_period("W-SAT").apply(lambda p: str(p.start_time.date()))
        days = days.groupby("bucket", as_index=False)["v"].sum().rename(columns={"bucket": "d"})
        title += " (أسبوعياً)"
    if len(days) < 2:
        return
    labels = [f"{x[8:10]}/{x[5:7]}" for x in days["d"]]
    st.markdown(f"<div class='rp-card'><h4>{title}</h4>{_svg_single(labels, days['v'].tolist(), color)}</div>", unsafe_allow_html=True)


def _prev_sum(sql: str, a, b) -> float:
    pf, pt_ = prev_range(a, b)
    return float(q_df(sql, (pf, pt_)).iloc[0, 0] or 0)


def _period_totals(d1: str, d2: str) -> dict:
    one = lambda sql: float(q_df(sql, (d1, d2)).iloc[0, 0] or 0)
    t = {
        "sales": one("SELECT COALESCE(SUM(total),0) FROM sales WHERE substr(date,1,10) BETWEEN ? AND ?"),
        "pur": one("SELECT COALESCE(SUM(total),0) FROM purchases WHERE date BETWEEN ? AND ?"),
        "exp": one("SELECT COALESCE(SUM(amount),0) FROM expenses WHERE date BETWEEN ? AND ?"),
        "sal": one("SELECT COALESCE(SUM(net),0) FROM payroll WHERE paid_date BETWEEN ? AND ?"),
        "adv": one("SELECT COALESCE(SUM(amount),0) FROM advances WHERE date BETWEEN ? AND ? AND notes NOT LIKE 'باقي سلف مرحّل%'"),
    }
    rates = app_rates()
    ch = q_df("SELECT order_type, SUM(total) AS t FROM sales WHERE substr(date,1,10) BETWEEN ? AND ? GROUP BY order_type", (d1, d2))
    t["comm"] = float(sum(r["t"] * rates.get(r["order_type"], 0.0) / 100 for _, r in ch.iterrows() if r["order_type"] in rates))
    t["costs"] = t["pur"] + t["exp"] + t["sal"] + t["adv"] + t["comm"]
    t["profit"] = t["sales"] - t["costs"]
    return t


def show_reports():
    st.markdown("<div class='page-title'>📈 التقارير والأرباح</div>", unsafe_allow_html=True)
    a, b = period_picker("rep", 2)
    if b < a:
        st.warning("تاريخ البداية أكبر من تاريخ النهاية.")
        return
    d_from, d_to = str(a), str(b)
    n_days = (b - a).days + 1
    p_to = a - pd.Timedelta(days=1)
    p_from = p_to - pd.Timedelta(days=n_days - 1)

    cur = _period_totals(d_from, d_to)
    prev = _period_totals(str(p_from), str(p_to))
    inv = q_df("SELECT COUNT(DISTINCT receipt_no) AS c FROM sales WHERE substr(date,1,10) BETWEEN ? AND ?", (d_from, d_to)).iloc[0, 0]
    inv = int(inv or 0)
    inv_prev = int(q_df("SELECT COUNT(DISTINCT receipt_no) AS c FROM sales WHERE substr(date,1,10) BETWEEN ? AND ?",
                        (str(p_from), str(p_to))).iloc[0, 0] or 0)

    if cur["sales"] == 0 and cur["costs"] == 0:
        st.info("لا توجد حركة في هذه الفترة.")
        return

    # ----- البطاقة الرئيسية: صافي الربح -----
    profit = cur["profit"]
    margin = (profit / cur["sales"] * 100) if cur["sales"] else 0.0
    cls = "up" if profit >= 0 else "down"
    chip = ""
    if prev["profit"]:
        pct = (profit - prev["profit"]) / abs(prev["profit"]) * 100
        chip = f"<div class='rp-chip'>{'▲' if pct >= 0 else '▼'} {abs(pct):.0f}% عن الفترة السابقة</div>"
    st.markdown(
        f"<div class='rp-hero {cls}'><div><div class='t'>{'✅ صافي الربح' if profit >= 0 else '⚠️ صافي الخسارة'} · {d_from} → {d_to}</div>"
        f"<div class='v'>{money(profit)}</div>"
        f"<div class='s'>هامش الربح {margin:.1f}% من المبيعات</div></div>{chip}</div>",
        unsafe_allow_html=True)

    # ----- بطاقات المؤشرات -----
    avg_inv = cur["sales"] / inv if inv else 0.0
    avg_prev = prev["sales"] / inv_prev if inv_prev else 0.0
    kp = [
        ("💰 المبيعات", money(cur["sales"]), _delta_html(cur["sales"], prev["sales"]), REP_COLORS["sales"]),
        ("🧾 عدد الفواتير", f"{inv}", _delta_html(inv, inv_prev), "#0ea5e9"),
        ("🛍️ متوسط الفاتورة", money(avg_inv), _delta_html(avg_inv, avg_prev), "#14b8a6"),
        ("🛒 المشتريات", money(cur["pur"]), _delta_html(cur["pur"], prev["pur"], good_up=False), REP_COLORS["pur"]),
        ("💸 المصروفات", money(cur["exp"]), _delta_html(cur["exp"], prev["exp"], good_up=False), REP_COLORS["exp"]),
        ("📱 عمولة التطبيقات", money(cur["comm"]), _delta_html(cur["comm"], prev["comm"], good_up=False), "#ec4899"),
        ("👥 الرواتب", money(cur["sal"]), _delta_html(cur["sal"], prev["sal"], good_up=False), REP_COLORS["sal"]),
        ("🤝 السلف", money(cur["adv"]), _delta_html(cur["adv"], prev["adv"], good_up=False), REP_COLORS["adv"]),
        ("📦 إجمالي التكاليف", money(cur["costs"]), _delta_html(cur["costs"], prev["costs"], good_up=False), "#64748b"),
    ]
    kpi_cards(kp)

    # ----- الرسم اليومي -----
    sales = q_df("SELECT substr(date,1,10) AS d, total, order_type FROM sales WHERE substr(date,1,10) BETWEEN ? AND ?", (d_from, d_to))
    _rt = app_rates()
    comm_daily = sales.assign(c=[(t * _rt.get(o, 0.0) / 100) if o in _rt else 0.0 for t, o in zip(sales["total"], sales["order_type"])]
                              ).groupby("d")["c"].sum() if not sales.empty else pd.Series(dtype=float)
    pur = q_df("SELECT date AS d, total FROM purchases WHERE date BETWEEN ? AND ?", (d_from, d_to))
    exp = q_df("SELECT date AS d, amount AS total FROM expenses WHERE date BETWEEN ? AND ?", (d_from, d_to))
    sal = q_df("SELECT paid_date AS d, net AS total FROM payroll WHERE paid_date BETWEEN ? AND ?", (d_from, d_to))
    adv = q_df("SELECT date AS d, amount AS total FROM advances WHERE date BETWEEN ? AND ? AND notes NOT LIKE 'باقي سلف مرحّل%'", (d_from, d_to))
    days = pd.DataFrame({"d": pd.date_range(d_from, d_to).strftime("%Y-%m-%d")})
    for name, df in (("المبيعات", sales), ("المشتريات", pur), ("المصروفات", exp), ("الرواتب والسلف", pd.concat([sal, adv]))):
        g = df.groupby("d")["total"].sum() if not df.empty else pd.Series(dtype=float)
        days[name] = days["d"].map(g).fillna(0.0)
    days["عمولة التطبيقات"] = days["d"].map(comm_daily).fillna(0.0)
    days["التكاليف"] = days["المشتريات"] + days["المصروفات"] + days["الرواتب والسلف"] + days["عمولة التطبيقات"]
    days["الصافي"] = days["المبيعات"] - days["التكاليف"]

    chart = days.copy()
    weekly = len(chart) > 62
    if weekly:
        chart["bucket"] = pd.to_datetime(chart["d"]).dt.to_period("W-SAT").apply(lambda p: str(p.start_time.date()))
        chart = chart.groupby("bucket", as_index=False)[["المبيعات", "التكاليف", "الصافي"]].sum().rename(columns={"bucket": "d"})
    labels = [f"{x[8:10]}/{x[5:7]}" for x in chart["d"]]
    st.markdown(
        "<div class='rp-card'><h4>📊 المبيعات مقابل التكاليف" + (" (أسبوعياً)" if weekly else " يومياً") + "</h4>"
        "<div class='rp-legend'><span><i style='background:#16a34a'></i>المبيعات</span><span><i style='background:#ef4444'></i>التكاليف (مشتريات + مصروفات + رواتب + سلف)</span>"
        "<span><i style='background:#0f172a'></i>الصافي</span></div>"
        + _svg_daily(labels, chart["المبيعات"].tolist(), chart["التكاليف"].tolist(), chart["الصافي"].tolist()) + "</div>",
        unsafe_allow_html=True)

    # ----- توزيع التكاليف + طرق الدفع -----
    c1, c2 = st.columns(2)
    cost_items = [("المشتريات", cur["pur"], REP_COLORS["pur"]), ("المصروفات", cur["exp"], REP_COLORS["exp"]),
                  ("الرواتب", cur["sal"], REP_COLORS["sal"]), ("السلف", cur["adv"], REP_COLORS["adv"]),
                  ("عمولة التطبيقات", cur["comm"], "#ec4899")]
    c1.markdown("<div class='rp-card'><h4>🥧 أين راحت الفلوس؟</h4>" + _donut_html(cost_items, "التكاليف") + "</div>", unsafe_allow_html=True)
    pay = q_df("SELECT payment_method, SUM(total) AS total FROM sales WHERE substr(date,1,10) BETWEEN ? AND ? GROUP BY payment_method", (d_from, d_to))
    pal = ["#16a34a", "#0ea5e9", "#f59e0b", "#8b5cf6", "#ef4444"]
    pay_items = [(str(r["payment_method"] or "غير محدد"), r["total"], pal[i % len(pal)]) for i, r in pay.iterrows()]
    c2.markdown("<div class='rp-card'><h4>💳 المبيعات حسب طريقة الدفع</h4>" + _donut_html(pay_items, "المبيعات") + "</div>", unsafe_allow_html=True)

    # ----- أكثر الأصناف + المصروفات حسب البند -----
    c3, c4 = st.columns(2)
    top = q_df("""SELECT item, SUM(qty) AS q, SUM(total) AS t FROM sales
                  WHERE substr(date,1,10) BETWEEN ? AND ? GROUP BY item ORDER BY t DESC LIMIT 8""", (d_from, d_to))
    c3.markdown("<div class='rp-card'><h4>🏆 أكثر الأصناف مبيعاً</h4>"
                + _hbars_html([(f"{r['item']} ({int(r['q'])} قطعة)", r["t"]) for _, r in top.iterrows()], "#f97316") + "</div>",
                unsafe_allow_html=True)
    cats = q_df("SELECT category, SUM(amount) AS t FROM expenses WHERE date BETWEEN ? AND ? GROUP BY category ORDER BY t DESC", (d_from, d_to))
    c4.markdown("<div class='rp-card'><h4>💸 المصروفات حسب البند</h4>"
                + _hbars_html([(r["category"], r["t"]) for _, r in cats.iterrows()], "#ef4444") + "</div>", unsafe_allow_html=True)

    # ----- ساعات الذروة -----
    hrs = q_df("SELECT substr(date,12,2) AS h, SUM(total) AS t FROM sales WHERE substr(date,1,10) BETWEEN ? AND ? GROUP BY substr(date,12,2)", (d_from, d_to))
    if not hrs.empty:
        hv = {int(r["h"]): float(r["t"]) for _, r in hrs.iterrows() if str(r["h"]).strip().isdigit()}
        if hv:
            lo_h, hi_h = min(hv), max(hv)
            mx = max(hv.values()) or 1
            cols = "".join(
                f"<div class='c' title='{h}:00 → {hv.get(h, 0):.3f}'><div class='b' style='height:{hv.get(h, 0) / mx * 100:.0f}%;"
                f"{'background:#ea580c' if hv.get(h, 0) == mx else ''}'></div><span>{h}</span></div>" for h in range(lo_h, hi_h + 1))
            peak = max(hv, key=hv.get)
            st.markdown(f"<div class='rp-card'><h4>⏰ المبيعات حسب ساعات اليوم</h4><div class='rp-hours'>{cols}</div>"
                        f"<div class='rp-note'>أعلى ساعة مبيعات: الساعة {peak}:00 ({hv[peak]:.3f} د.ك)</div></div>", unsafe_allow_html=True)

    # ----- الجدول اليومي -----
    with st.expander("📋 الجدول اليومي التفصيلي"):
        t = days[days[["المبيعات", "التكاليف"]].abs().sum(axis=1) > 0].rename(columns={"d": "اليوم"}).iloc[::-1]
        st.dataframe(t[["اليوم", "المبيعات", "المشتريات", "المصروفات", "الرواتب والسلف", "عمولة التطبيقات", "الصافي"]],
                     use_container_width=True, hide_index=True,
                     column_config={c: st.column_config.NumberColumn(format="%.3f")
                                    for c in ["المبيعات", "المشتريات", "المصروفات", "الرواتب والسلف", "عمولة التطبيقات", "الصافي"]})
    st.markdown("<div class='rp-note'>صافي الربح = المبيعات − المشتريات − المصروفات − الرواتب المدفوعة − السلف المصروفة − عمولة تطبيقات التوصيل "
                "(حساب نقدي: كل فلس طلع من الدرج). العمولة بتتحسب بالنسبة الحالية المسجلة في الاعدادات. المقارنة بفترة سابقة بنفس عدد الأيام.</div>", unsafe_allow_html=True)


# ---------- عمولات تطبيقات التوصيل ----------
def app_commission_settings():
    if not is_admin():
        return
    with st.container(border=True):
        st.markdown("**📱 عمولة تطبيقات التوصيل**")
        st.caption("اكتب نسبة العمولة اللي بيخصمها كل تطبيق من المبيعات (%). بتتحسب في التقارير كتكلفة، وفي المبيعات كصافي المحوّل لك.")
        rates = app_rates()
        cols = st.columns(len(APP_CHANNELS))
        new = {}
        for col, n in zip(cols, APP_CHANNELS):
            new[n] = col.number_input(f"عمولة {n} (%)", min_value=0.0, max_value=100.0, value=float(rates[n]), step=0.5, key=f"comm_in_{n}")
        if st.button("💾 حفظ العمولات", key="comm_save"):
            for n, v in new.items():
                set_setting(f"comm_{n}", v)
            st.success("تم حفظ العمولات.")
            st.rerun()


# ---------- النسخة الاحتياطية ----------
def make_backup_bytes() -> bytes:
    """ملف .db (SQLite) فيه كل البيانات، سواء البرنامج شغال على Supabase أو SQLite."""
    if not USE_PG:
        conn = get_connection()
        conn.execute("PRAGMA wal_checkpoint(FULL);")
        conn.close()
        with open(DB_PATH, "rb") as f:
            return f.read()
    fd, tmp = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    try:
        dst = sqlite3.connect(tmp)
        create_schema(dst)
        src_conn = get_connection()
        try:
            copy_tables(src_conn, dst)
        finally:
            src_conn.close()
        dst.commit()
        dst.close()
        with open(tmp, "rb") as f:
            return f.read()
    finally:
        os.remove(tmp)


def backup_restore():
    if not is_admin():
        return
    with st.container(border=True):
        st.markdown("**💾 النسخة الاحتياطية للبيانات**")
        if USE_PG:
            st.success("البيانات محفوظة على Supabase ✅ ومش هتتمسح لو الموقع اتقفل أو اتحدّث.")
        else:
            st.warning("البيانات لسه محفوظة على الموقع نفسه وممكن تتمسح. نزّل نسخة احتياطية كل يوم.")
        st.caption("نزّل نسخة من كل البيانات (مبيعات، مشتريات، مصروفات، موظفين، سلف، رواتب، مستخدمين) "
                   "واحتفظ بيها على جهازك. لو البيانات اتمسحت ارفع آخر نسخة وكل حاجة ترجع زي ما كانت.")
        data = make_backup_bytes()
        st.download_button("⬇️ تنزيل نسخة احتياطية الآن", data=data, type="primary",
                           file_name=f"backup-{datetime.now().strftime('%Y-%m-%d_%H-%M')}.db",
                           mime="application/octet-stream", use_container_width=True)

        up = st.file_uploader("⬆️ استرجاع من نسخة احتياطية (ملف .db)", type=["db"], key="restore_up")
        if up is not None:
            st.warning("الاسترجاع هيستبدل كل البيانات الحالية بالبيانات اللي في الملف.")
            if st.button("تأكيد الاسترجاع", key="restore_btn"):
                raw = up.getvalue()
                tmp = DB_PATH + ".restore"
                with open(tmp, "wb") as f:
                    f.write(raw)
                try:
                    t = sqlite3.connect(tmp)
                    tables = {r[0] for r in t.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                    t.close()
                    if not {"users", "sales"} <= tables:
                        raise ValueError("bad file")
                except Exception:
                    os.remove(tmp)
                    st.error("الملف ده مش نسخة احتياطية من البرنامج.")
                else:
                    ok = True
                    if USE_PG:
                        src_db = sqlite3.connect(tmp)
                        conn = get_connection()
                        try:
                            copy_tables(src_db, conn)
                            conn.commit()
                        except Exception:
                            conn.rollback()
                            ok = False
                        finally:
                            conn.close()
                            src_db.close()
                            os.remove(tmp)
                    else:
                        for ext in ("-wal", "-shm"):
                            if os.path.exists(DB_PATH + ext):
                                os.remove(DB_PATH + ext)
                        os.replace(tmp, DB_PATH)
                        init_db()
                        init_more_tables()
                    if ok:
                        st.session_state["restore_done"] = True
                        st.rerun()
                    else:
                        st.error("حصلت مشكلة أثناء الاسترجاع، البيانات الحالية ما اتغيرتش.")
        if st.session_state.pop("restore_done", False):
            st.success("تم استرجاع البيانات ✅")


# ---------- المستخدمين (للمدير) ----------
def manage_users():
    if st.session_state.get("role") != "مدير":
        return
    with st.container(border=True):
        st.markdown("**المستخدمين** (للمدير فقط)")
        users = q_df("SELECT username, role FROM users ORDER BY role, username")
        st.dataframe(users.rename(columns={"username": "اسم المستخدم", "role": "الصلاحية"}),
                     use_container_width=True, hide_index=True)
        with st.form("user_form", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            u = c1.text_input("اسم المستخدم (إنجليزي)")
            pw = c2.text_input("كلمة المرور", type="password")
            role = c3.selectbox("الصلاحية", ["كاشير", "محاسب", "مدير"])
            if st.form_submit_button("إضافة / تحديث مستخدم"):
                if not u.strip() or len(pw) < 4:
                    st.error("اكتب اسم المستخدم وكلمة مرور 4 حروف على الأقل.")
                else:
                    q_exec("INSERT OR REPLACE INTO users(username, password, role) VALUES (?,?,?)",
                           (u.strip().lower(), make_hashes(pw), role))
                    st.success("تم الحفظ.")
                    st.rerun()


# ---------- جرد الكاش آخر اليوم وكشف السرقة ----------
KWD_DENOMS = [(20, "20 دينار"), (10, "10 دنانير"), (5, "5 دنانير"), (1, "1 دينار"), (0.5, "نص دينار"),
              (0.25, "ربع دينار"), (0.1, "100 فلس"), (0.05, "50 فلس"), (0.02, "20 فلس"), (0.01, "10 فلوس"),
              (0.005, "5 فلوس")]

# حدود التنبيه (المدير يغيّرها من شاشة الرقابة)
CONTROL_DEFAULTS = {
    "ctl_short_limit": "0.500",   # فرق الدرج اللي يستاهل تنبيه (د.ك)
    "ctl_card_limit": "0.500",    # فرق الكي نت / ومض بين السيستم والجهاز (د.ك)
    "ctl_cancel_pct": "3",        # نسبة الإلغاء والتقليل من مبيعات الكاشير (%)
    "ctl_reprint_day": "3",       # عدد مرات إعادة الطباعة في اليوم للكاشير
    "ctl_adv_drawer": "1",        # السلف بتتصرف من الدرج؟
}

CONTROL_CSS = """
<style>
.cl-big { text-align: center !important; font-size: 30px; font-weight: 900; color: #0f172a; padding: 6px 0; direction: rtl; }
.cl-big small { display: block; font-size: 13px; color: #64748b; font-weight: 700; }
.cl-res { border-radius: 14px; padding: 14px 18px; direction: rtl; margin: 6px 0 12px; font-weight: 800; }
.cl-res.ok { background: #f0fdf4; color: #166534; border: 1px solid #bbf7d0; }
.cl-res.short { background: #fef2f2; color: #991b1b; border: 1px solid #fecaca; }
.cl-res.over { background: #fffbeb; color: #92400e; border: 1px solid #fde68a; }
.cl-res .v { font-size: 26px; font-weight: 900; }
.cl-line { display: flex; justify-content: space-between; font-size: 14px; font-weight: 700; color: #334155;
           padding: 6px 0; border-bottom: 1px dashed #e2e8f0; direction: rtl; }
.cl-line.tot { font-size: 17px; font-weight: 900; color: #0f172a; border-bottom: none; border-top: 2px solid #0f172a; margin-top: 4px; }
.fl { direction: rtl; padding: 9px 12px; border-radius: 10px; margin: 6px 0; font-size: 14px; font-weight: 700; line-height: 1.6; }
.fl.red { background: #fef2f2; color: #991b1b; border-right: 5px solid #dc2626; }
.fl.amber { background: #fffbeb; color: #92400e; border-right: 5px solid #f59e0b; }
.fl.ok { background: #f0fdf4; color: #166534; border-right: 5px solid #16a34a; }
</style>
"""


def ctl_setting(key: str) -> float:
    try:
        return float(get_setting(key, CONTROL_DEFAULTS[key]) or CONTROL_DEFAULTS[key])
    except ValueError:
        return float(CONTROL_DEFAULTS[key])


def period_cash_figures(d_from: str, d_to: str) -> pd.DataFrame:
    """لكل يوم: مبيعات الكاش والكي نت وومض، والمصروفات والمشتريات الكاش والسلف."""
    s = q_df("""SELECT substr(date, 1, 10) AS d, payment_method AS m, COALESCE(SUM(total), 0) AS t FROM sales
                WHERE substr(date, 1, 10) BETWEEN ? AND ? GROUP BY substr(date, 1, 10), payment_method""", (d_from, d_to))
    e = q_df("""SELECT date AS d, COALESCE(SUM(amount), 0) AS t FROM expenses
                WHERE date BETWEEN ? AND ? AND payment_method = 'كاش' GROUP BY date""", (d_from, d_to))
    p = q_df("""SELECT date AS d, COALESCE(SUM(total), 0) AS t FROM purchases
                WHERE date BETWEEN ? AND ? AND payment_method = 'كاش' GROUP BY date""", (d_from, d_to))
    a = q_df("""SELECT date AS d, COALESCE(SUM(amount), 0) AS t FROM advances
                WHERE date BETWEEN ? AND ? GROUP BY date""", (d_from, d_to))
    days = sorted(set(s["d"]) | set(e["d"]) | set(p["d"]) | set(a["d"]))
    out = pd.DataFrame(0.0, index=days, columns=["cash_sales", "knet", "wamd", "cash_exp", "cash_pur", "cash_adv"])
    for _, r in s.iterrows():
        m = str(r["m"] or "")
        col = "cash_sales" if m == "كاش" else ("knet" if m.startswith("كي نت") else ("wamd" if m.startswith("ومض") else None))
        if col:
            out.loc[r["d"], col] += float(r["t"])
    for df_, col in ((e, "cash_exp"), (p, "cash_pur"), (a, "cash_adv")):
        for _, r in df_.iterrows():
            out.loc[r["d"], col] += float(r["t"])
    if not ctl_setting("ctl_adv_drawer"):
        out["cash_adv"] = 0.0
    return out


def day_cash_figures(day: str) -> dict:
    f = period_cash_figures(day, day)
    if day in f.index:
        return {k: float(v) for k, v in f.loc[day].items()}
    return {k: 0.0 for k in f.columns}


def expected_cash(opening: float, f: dict) -> float:
    return round(opening + f["cash_sales"] - f["cash_exp"] - f["cash_pur"] - f["cash_adv"], 3)


def last_left_in_drawer(day: str) -> float:
    df = q_df("SELECT left_in_drawer FROM cash_closings WHERE close_day < ? ORDER BY close_day DESC, id DESC LIMIT 1", (day,))
    return float(df.iloc[0, 0] or 0) if not df.empty else 0.0


def diff_label(d: float) -> str:
    if abs(d) < 0.0005:
        return "✅ مظبوط"
    return f"🔴 عجز {abs(d):.3f}" if d < 0 else f"🟡 زيادة {d:.3f}"


def diff_box(d: float, title: str) -> str:
    cls = "ok" if abs(d) < 0.0005 else ("short" if d < 0 else "over")
    txt = ("الدرج مظبوط" if cls == "ok" else
           (f"عجز في الدرج: {money(abs(d))}" if d < 0 else f"زيادة في الدرج: {money(d)}"))
    hint = ("" if cls == "ok" else
            ("<div style='font-size:13px;font-weight:700'>الفلوس اللي في الدرج أقل من المفروض.</div>" if d < 0 else
             "<div style='font-size:13px;font-weight:700'>فلوس زيادة عن المسجّل. ممكن بيع اتعمل من غير فاتورة.</div>"))
    return f"<div class='cl-res {cls}'><div>{html.escape(title)}</div><div class='v'>{txt}</div>{hint}</div>"


def show_closing():
    st.markdown(REPORTS_CSS + CONTROL_CSS, unsafe_allow_html=True)
    st.markdown("<div class='page-title'>🔒 إقفال اليوم (جرد الدرج)</div>", unsafe_allow_html=True)
    if st.session_state.get("cl_flash"):
        kind, msg = st.session_state.pop("cl_flash")
        (st.success if kind == "ok" else st.markdown)(msg, **({} if kind == "ok" else {"unsafe_allow_html": True}))

    admin = is_admin()
    today = datetime.now().date()
    if admin:
        day = st.date_input("يوم الإقفال", value=today, max_value=today, key="cl_day")
    else:
        day = today
        st.caption(f"إقفال يوم {today}. عدّ الفلوس اللي في الدرج واكتبها هنا قبل ما تمشي.")
    day_s = str(day)

    prev = q_df("SELECT closed_at, user FROM cash_closings WHERE close_day=? ORDER BY id DESC", (day_s,))
    if not prev.empty:
        st.warning(f"اليوم ده اتقفل قبل كده {len(prev)} مرة (آخر مرة {prev.iloc[0]['closed_at'][11:16]} "
                   f"بواسطة {prev.iloc[0]['user']}). لو سجّلت تاني هيتسجل إقفال جديد، والقديم هيفضل في السجل.")

    ver = st.session_state.get("cl_ver", 0)
    with st.container(border=True):
        st.markdown("**1️⃣ عدّ الكاش اللي في الدرج**")
        st.caption("اكتب عدد كل فئة. عدّ كل الكاش اللي في الدرج، ومعاه الفكة اللي كانت فيه من الصبح.")
        counted = 0.0
        cols = st.columns(4)
        for i, (val, label) in enumerate(KWD_DENOMS):
            n = cols[i % 4].number_input(label, min_value=0, step=1, value=0, key=f"den_{i}_{ver}")
            counted += n * val
        counted = round(counted, 3)
        st.markdown(f"<div class='cl-big'><small>إجمالي الكاش المعدود</small>{counted:.3f} د.ك</div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("**2️⃣ الكي نت وومض** (اختياري)")
        c1, c2 = st.columns(2)
        knet_t = c1.number_input("إجمالي جهاز الكي نت النهارده (من تقرير الجهاز)", min_value=0.0, step=0.5,
                                 format="%.3f", key=f"cl_knet_{ver}")
        wamd_t = c2.number_input("إجمالي تحويلات ومض اللي وصلت النهارده", min_value=0.0, step=0.5,
                                 format="%.3f", key=f"cl_wamd_{ver}")
        st.caption("سيبهم صفر لو مش معاك الرقم. لو كتبتهم البرنامج بيقارنهم بالمسجّل عشان يكشف فاتورة كاش اتسجّلت كي نت.")

    with st.container(border=True):
        st.markdown("**3️⃣ الفلوس اللي اتسحبت من الدرج**")
        c1, c2 = st.columns(2)
        taken = c1.number_input("المبلغ اللي اتسحب (للمالك أو البنك)", min_value=0.0, step=1.0, format="%.3f",
                                key=f"cl_taken_{ver}")
        left = round(counted - taken, 3)
        c2.markdown(f"<div class='cl-big'><small>هيفضل في الدرج لبكرة (فكة)</small>{left:.3f} د.ك</div>", unsafe_allow_html=True)
        notes = st.text_input("ملاحظات (لو فيه حاجة حصلت النهارده)", key=f"cl_notes_{ver}")

    f = day_cash_figures(day_s)
    opening_def = last_left_in_drawer(day_s)
    if admin:
        with st.container(border=True):
            st.markdown("**💼 حساب المفروض في الدرج** (بيظهر للمدير والمحاسب بس)")
            opening = st.number_input("رصيد الدرج أول اليوم (الفكة)", min_value=0.0, value=float(opening_def), step=1.0,
                                      format="%.3f", key=f"cl_open_{day_s}_{ver}",
                                      help="بيتملى تلقائياً من آخر إقفال (اللي فضل في الدرج). عدّله لو مختلف.")
            exp_now = expected_cash(opening, f)
            lines = [("رصيد أول اليوم", opening, "+"), ("مبيعات الكاش", f["cash_sales"], "+"),
                     ("مصروفات اتدفعت كاش", f["cash_exp"], "−"), ("مشتريات اتدفعت كاش", f["cash_pur"], "−"),
                     ("سلف اتصرفت", f["cash_adv"], "−")]
            st.markdown("".join(f"<div class='cl-line'><span>{sgn} {t}</span><span>{money(v)}</span></div>" for t, v, sgn in lines)
                        + f"<div class='cl-line tot'><span>المفروض في الدرج</span><span>{money(exp_now)}</span></div>",
                        unsafe_allow_html=True)
            if counted > 0:
                st.markdown(diff_box(round(counted - exp_now, 3), "مقارنة بالمعدود فوق"), unsafe_allow_html=True)
    else:
        opening = opening_def

    if st.button("🔒 تسجيل الإقفال", type="primary", use_container_width=True, key="cl_save"):
        if counted <= 0:
            st.error("اكتب عدد الفلوس اللي في الدرج الأول.")
            return
        if taken > counted:
            st.error("المبلغ المسحوب أكبر من اللي في الدرج.")
            return
        exp_v = expected_cash(opening, f)
        diff = round(counted - exp_v, 3)
        q_exec("""INSERT INTO cash_closings(close_day, closed_at, user, opening_float, cash_sales, cash_expenses,
                      cash_purchases, cash_advances, expected, counted, difference, knet_system, knet_terminal,
                      wamd_system, wamd_received, taken_out, left_in_drawer, notes)
                  VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
               (day_s, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), st.session_state["username"], opening,
                f["cash_sales"], f["cash_exp"], f["cash_pur"], f["cash_adv"], exp_v, counted, diff,
                round(f["knet"], 3), knet_t, round(f["wamd"], 3), wamd_t, taken, left, (notes or "").strip()))
        st.session_state["cl_ver"] = ver + 1
        if admin:
            st.session_state["cl_flash"] = ("box", diff_box(diff, f"تم تسجيل إقفال يوم {day_s}: المعدود {money(counted)} والمفروض {money(exp_v)}"))
        else:
            st.session_state["cl_flash"] = ("ok", "تم تسجيل الإقفال ✅ شكراً.")
        st.rerun()

    if admin:
        hist = q_df("""SELECT close_day, closed_at, user, expected, counted, difference, taken_out, left_in_drawer, notes
                       FROM cash_closings ORDER BY close_day DESC, id DESC LIMIT 15""")
        if not hist.empty:
            st.markdown("#### آخر الإقفالات")
            hist["الحالة"] = hist["difference"].map(diff_label)
            hist["closed_at"] = hist["closed_at"].astype(str).str[11:16]
            st.dataframe(hist.rename(columns={"close_day": "اليوم", "closed_at": "الساعة", "user": "قفله",
                                              "expected": "المفروض", "counted": "المعدود", "difference": "الفرق",
                                              "taken_out": "اتسحب", "left_in_drawer": "فضل في الدرج", "notes": "ملاحظات"}),
                         use_container_width=True, hide_index=True,
                         column_config={c: st.column_config.NumberColumn(format="%.3f")
                                        for c in ["المفروض", "المعدود", "الفرق", "اتسحب", "فضل في الدرج"]})


def control_settings():
    with st.expander("⚙️ حدود التنبيه"):
        c1, c2, c3, c4 = st.columns(4)
        v1 = c1.number_input("فرق الدرج اللي يستاهل تنبيه (د.ك)", min_value=0.0, step=0.25, format="%.3f",
                             value=ctl_setting("ctl_short_limit"), key="ctl_in_short")
        v2 = c2.number_input("فرق الكي نت/ومض اللي يستاهل تنبيه (د.ك)", min_value=0.0, step=0.25, format="%.3f",
                             value=ctl_setting("ctl_card_limit"), key="ctl_in_card")
        v3 = c3.number_input("نسبة الإلغاء من مبيعات الكاشير (%)", min_value=0.0, step=0.5,
                             value=ctl_setting("ctl_cancel_pct"), key="ctl_in_pct")
        v4 = c4.number_input("مرات إعادة الطباعة في اليوم", min_value=1, step=1,
                             value=int(ctl_setting("ctl_reprint_day")), key="ctl_in_rep")
        v5 = st.toggle("السلف بتتصرف كاش من الدرج", value=bool(ctl_setting("ctl_adv_drawer")), key="ctl_in_adv")
        if st.button("💾 حفظ الحدود", key="ctl_save"):
            for k, v in (("ctl_short_limit", v1), ("ctl_card_limit", v2), ("ctl_cancel_pct", v3),
                         ("ctl_reprint_day", v4), ("ctl_adv_drawer", 1 if v5 else 0)):
                set_setting(k, v)
            st.success("تم الحفظ.")
            st.rerun()


def show_control():
    st.markdown("<div class='page-title'>🕵️ الرقابة وكشف السرقة</div>", unsafe_allow_html=True)
    a, b = period_picker("ctl", 1)
    st.markdown(CONTROL_CSS, unsafe_allow_html=True)
    if b < a:
        st.warning("تاريخ البداية أكبر من تاريخ النهاية.")
        return
    d_from, d_to = str(a), str(b)
    today_s = str(datetime.now().date())
    short_lim, card_lim = ctl_setting("ctl_short_limit"), ctl_setting("ctl_card_limit")
    pct_lim, rep_lim = ctl_setting("ctl_cancel_pct"), ctl_setting("ctl_reprint_day")

    figs = period_cash_figures(d_from, d_to)
    cl_all = q_df("SELECT * FROM cash_closings WHERE close_day BETWEEN ? AND ? ORDER BY close_day, id", (d_from, d_to))
    ev = q_df("SELECT * FROM audit_log WHERE substr(date, 1, 10) BETWEEN ? AND ? ORDER BY id DESC", (d_from, d_to))
    sales_u = q_df("""SELECT user, COALESCE(SUM(total), 0) AS t, COUNT(DISTINCT receipt_no) AS n FROM sales
                      WHERE substr(date, 1, 10) BETWEEN ? AND ? GROUP BY user""", (d_from, d_to))

    flags = []  # (اللون، النص)

    # ----- الإقفالات: آخر إقفال لكل يوم، والفرق بالأرقام الحالية -----
    latest = cl_all.drop_duplicates("close_day", keep="last") if not cl_all.empty else cl_all
    rows = []
    for _, r in latest.iterrows():
        f = {k: float(v) for k, v in figs.loc[r["close_day"]].items()} if r["close_day"] in figs.index else \
            {k: 0.0 for k in figs.columns}
        exp_v = expected_cash(float(r["opening_float"] or 0), f)
        diff = round(float(r["counted"] or 0) - exp_v, 3)
        rows.append({"اليوم": r["close_day"], "قفله": r["user"], "الساعة": str(r["closed_at"])[11:16],
                     "أول اليوم": float(r["opening_float"] or 0), "مبيعات كاش": f["cash_sales"],
                     "مصروفات ومشتريات كاش": f["cash_exp"] + f["cash_pur"], "سلف": f["cash_adv"],
                     "المفروض": exp_v, "المعدود": float(r["counted"] or 0), "الفرق": diff, "الحالة": diff_label(diff),
                     "كي نت (سيستم)": f["knet"], "كي نت (الجهاز)": float(r["knet_terminal"] or 0),
                     "ومض (سيستم)": f["wamd"], "ومض (وصل)": float(r["wamd_received"] or 0), "ملاحظات": r["notes"] or ""})
        who = html.escape(str(r["user"]))
        if diff < -short_lim:
            flags.append(("red", f"عجز <b>{money(-diff)}</b> في درج يوم {r['close_day']} (قفله {who})."))
        elif diff > short_lim:
            flags.append(("amber", f"زيادة <b>{money(diff)}</b> في درج يوم {r['close_day']} (قفله {who}). "
                                   "الزيادة معناها غالباً إن فيه بيع اتعمل من غير ما يتسجل."))
        for name, short, sys_v, real_v in (("الكي نت", "كي نت", f["knet"], float(r["knet_terminal"] or 0)),
                                           ("ومض", "ومض", f["wamd"], float(r["wamd_received"] or 0))):
            if real_v > 0 and abs(sys_v - real_v) > card_lim:
                if sys_v > real_v:
                    flags.append(("red", f"يوم {r['close_day']}: {name} المسجّل في البرنامج {money(sys_v)} وأكتر من اللي وصل فعلاً "
                                         f"{money(real_v)}. ممكن فاتورة اتدفعت كاش واتسجّلت {short}."))
                else:
                    flags.append(("amber", f"يوم {r['close_day']}: {name} اللي وصل {money(real_v)} أكتر من المسجّل "
                                           f"{money(sys_v)}. ممكن فاتورة اتسجّلت كاش غلط."))
    closings = pd.DataFrame(rows)

    if not cl_all.empty:
        multi = cl_all.groupby("close_day").size()
        for d, n in multi[multi > 1].items():
            flags.append(("amber", f"يوم {d} اتقفل {n} مرات. الحساب على آخر إقفال."))

    closed_days = set(latest["close_day"]) if not cl_all.empty else set()
    open_days = [d for d in figs.index if d < today_s and figs.loc[d, "cash_sales"] > 0 and d not in closed_days]
    for d in open_days:
        flags.append(("amber", f"يوم {d} فيه مبيعات كاش {money(figs.loc[d, 'cash_sales'])} ومحدش قفل الدرج."))

    # ----- سجل الأحداث -----
    if not ev.empty:
        ev["after_pay"] = ev["after_pay"].fillna(0).astype(int)
        ev["amount"] = ev["amount"].fillna(0).astype(float)
        ev["d"] = ev["date"].astype(str).str[:10]
    cancels = ev[ev["action"].isin([EV_CANCEL, EV_REDUCE])] if not ev.empty else ev
    after = cancels[cancels["after_pay"] == 1] if not ev.empty else ev
    reprints = ev[ev["action"] == EV_REPRINT] if not ev.empty else ev

    for _, r in after.head(15).iterrows():
        flags.append(("red", f"{html.escape(str(r['user']))} عمل «{r['action']}» بعد ما فتح شاشة الدفع: "
                             f"{html.escape(str(r['item']))} بقيمة <b>{money(r['amount'])}</b> ({str(r['date'])[:16]})."))
    if len(after) > 15:
        flags.append(("red", f"و {len(after) - 15} حالة تانية بعد فتح الدفع. شوفهم في السجل تحت."))

    sales_map = dict(zip(sales_u["user"], sales_u["t"])) if not sales_u.empty else {}
    if not cancels.empty:
        for u, g in cancels.groupby("user"):
            s_v = float(sales_map.get(u, 0))
            c_v = float(g["amount"].sum())
            if s_v > 0 and c_v / s_v * 100 > pct_lim:
                flags.append(("amber", f"{html.escape(str(u))} لغى وقلّل أصناف بقيمة <b>{money(c_v)}</b> "
                                       f"= {c_v / s_v * 100:.1f}% من مبيعاته ({money(s_v)})، والحد {pct_lim:g}%."))
    if not reprints.empty:
        rep_c = reprints.groupby(["user", "d"]).size()
        for (u, d), n in rep_c[rep_c > rep_lim].items():
            flags.append(("amber", f"{html.escape(str(u))} أعاد طباعة فواتير {n} مرات يوم {d}. "
                                   "إعادة طباعة فاتورة قديمة ممكن تتدّي لزبون جديد وفلوسه ما تتسجلش."))
    if not ev.empty:
        for _, r in ev[ev["action"] == EV_DELETE].iterrows():
            flags.append(("amber", f"{html.escape(str(r['user']))} حذف {html.escape(str(r['item']))} "
                                   f"({html.escape(str(r['details']))}) يوم {r['d']}."))
        for _, r in ev[ev["action"] == EV_LOGOUT_OPEN].iterrows():
            flags.append(("amber", f"{html.escape(str(r['user']))} خرج من البرنامج وفيه طلب مش مدفوع بقيمة "
                                   f"{money(r['amount'])} ({str(r['date'])[:16]})."))

    # ----- المؤشرات -----
    shortage = float(-closings.loc[closings["الفرق"] < 0, "الفرق"].sum()) if not closings.empty else 0.0
    surplus = float(closings.loc[closings["الفرق"] > 0, "الفرق"].sum()) if not closings.empty else 0.0
    kpi_cards([
        ("🔴 إجمالي العجز", money(shortage), f"<div class='d {'down' if shortage else 'flat'}'>"
                                             f"{int((closings['الفرق'] < 0).sum()) if not closings.empty else 0} يوم فيه عجز</div>", "#dc2626"),
        ("🟡 إجمالي الزيادة", money(surplus), "<div class='d flat'>فلوس زيادة عن المسجّل</div>", "#f59e0b"),
        ("📅 أيام من غير إقفال", f"{len(open_days)}", f"<div class='d flat'>من {len(figs.index)} يوم فيه حركة</div>", "#64748b"),
        ("🗑️ إلغاء وتقليل أصناف", money(cancels["amount"].sum() if not cancels.empty else 0),
         f"<div class='d flat'>{len(cancels)} مرة</div>", "#8b5cf6"),
        ("⚠️ بعد فتح الدفع", f"{len(after)}", f"<div class='d {'down' if len(after) else 'flat'}'>"
                                              f"بقيمة {money(after['amount'].sum() if not after.empty else 0)}</div>", "#ef4444"),
        ("🖨️ إعادة طباعة", f"{len(reprints)}", "<div class='d flat'>فاتورة</div>", "#0ea5e9"),
    ])

    order = {"red": 0, "amber": 1}
    flags.sort(key=lambda x: order[x[0]])
    st.markdown("<div class='rp-card'><h4>🚩 تنبيهات الفترة</h4>" + (
        "".join(f"<div class='fl {c}'>{t}</div>" for c, t in flags) if flags else
        "<div class='fl ok'>مفيش حاجة غريبة في الفترة دي ✅</div>") + "</div>", unsafe_allow_html=True)

    st.markdown("#### 🔒 إقفالات الدرج")
    if closings.empty:
        st.info("مفيش إقفالات في الفترة دي. الكاشير يقفل من صفحة «🔒 إقفال اليوم» آخر كل يوم.")
    else:
        money_cols = ["أول اليوم", "مبيعات كاش", "مصروفات ومشتريات كاش", "سلف", "المفروض", "المعدود", "الفرق",
                      "كي نت (سيستم)", "كي نت (الجهاز)", "ومض (سيستم)", "ومض (وصل)"]
        st.dataframe(closings.sort_values("اليوم", ascending=False), use_container_width=True, hide_index=True,
                     column_config={c: st.column_config.NumberColumn(format="%.3f") for c in money_cols})
        st.markdown("<div class='rp-note'>الفرق = المعدود − (أول اليوم + مبيعات الكاش − المصروفات والمشتريات الكاش − السلف). "
                    "بيتحسب بالأرقام الحالية، فلو اتسجّل مصروف بعد الإقفال الفرق بيتعدّل لوحده. "
                    "كي نت الجهاز وومض بيظهروا صفر لو الكاشير ما كتبهمش.</div>", unsafe_allow_html=True)

    st.markdown("#### 👤 حسب الكاشير")
    users = sorted({str(x) for x in (list(sales_map) + (list(ev["user"]) if not ev.empty else []) +
                                     (list(closings["قفله"]) if not closings.empty else [])) if x is not None})
    if users:
        urows = []
        for u in users:
            cu = cancels[cancels["user"] == u] if not cancels.empty else cancels
            s_v = float(sales_map.get(u, 0))
            urows.append({
                "الكاشير": u, "المبيعات": s_v,
                "الفواتير": int(sales_u.loc[sales_u["user"] == u, "n"].sum()) if not sales_u.empty else 0,
                "مرات الإلغاء والتقليل": len(cu), "قيمة الإلغاء": float(cu["amount"].sum()) if not cu.empty else 0.0,
                "نسبة الإلغاء %": round(float(cu["amount"].sum()) / s_v * 100, 1) if s_v and not cu.empty else 0.0,
                "بعد فتح الدفع": int((cu["after_pay"] == 1).sum()) if not cu.empty else 0,
                "إعادة طباعة": int((reprints["user"] == u).sum()) if not reprints.empty else 0,
                "فرق الإقفالات": float(closings.loc[closings["قفله"] == u, "الفرق"].sum()) if not closings.empty else 0.0,
            })
        st.dataframe(pd.DataFrame(urows), use_container_width=True, hide_index=True,
                     column_config={c: st.column_config.NumberColumn(format="%.3f")
                                    for c in ["المبيعات", "قيمة الإلغاء", "فرق الإقفالات"]})
    else:
        st.info("مفيش حركة في الفترة دي.")

    st.markdown("#### 📜 سجل الأحداث")
    if ev.empty:
        st.info("مفيش أحداث متسجلة في الفترة دي.")
    else:
        c1, c2 = st.columns(2)
        f_act = c1.selectbox("نوع الحدث", ["الكل"] + sorted(ev["action"].dropna().unique().tolist()), key="ctl_f_act")
        f_usr = c2.selectbox("المستخدم", ["الكل"] + sorted(ev["user"].dropna().astype(str).unique().tolist()), key="ctl_f_usr")
        v = ev
        if f_act != "الكل":
            v = v[v["action"] == f_act]
        if f_usr != "الكل":
            v = v[v["user"].astype(str) == f_usr]
        v = v.assign(after_pay=v["after_pay"].map({1: "⚠️ نعم", 0: ""}))
        st.dataframe(v[["date", "user", "action", "item", "qty", "amount", "after_pay", "ref", "details"]].rename(columns={
            "date": "الوقت", "user": "المستخدم", "action": "الحدث", "item": "الصنف / التفاصيل", "qty": "الكمية",
            "amount": "القيمة", "after_pay": "بعد فتح الدفع", "ref": "مرجع", "details": "ملاحظة"}),
            use_container_width=True, hide_index=True,
            column_config={"القيمة": st.column_config.NumberColumn(format="%.3f")})

    control_settings()


# ---------- الشريط العلوي والتنقل ----------
NAV_PAGES = [
    ("cashier", "🧾 الكاشير", False),
    ("history", "📊 المبيعات", False),
    ("purchases", "🛒 المشتريات", True),
    ("expenses", "💸 المصروفات", True),
    ("staff", "👥 الموظفين والرواتب", True),
    ("reports", "📈 التقارير", True),
    ("close", "🔒 إقفال اليوم", False),
    ("control", "🕵️ الرقابة", True),
    ("settings", "⚙️ الاعدادات", False),
]


def render_top_bar():
    today_sales, inv_count = get_today_totals()
    page = st.session_state.get("page", "cashier")
    pages = [(k, label) for k, label, admin_only in NAV_PAGES if is_admin() or not admin_only]
    with st.container(key="topbar"):
        c = st.columns([2.4, 1.3, 2], gap="small", vertical_alignment="center")
        c[0].markdown(f"<div class='tb-brand'>🥐 {SHOP_NAME}</div>", unsafe_allow_html=True)
        c[1].markdown(f"<div class='tb-meta'>👤 <b>{html.escape(st.session_state['username'])}</b>"
                      f" · {html.escape(st.session_state.get('role', ''))}</div>", unsafe_allow_html=True)
        c[2].markdown(f"<div class='tb-meta'>اليوم: <b>{inv_count}</b> فاتورة · <b>{today_sales:.3f}</b> د.ك</div>",
                      unsafe_allow_html=True)
        cols = st.columns([1.3 if "الموظفين" in label else 1 for _, label in pages] + [0.7], gap="small")
        for col, (key, label) in zip(cols, pages):
            with col:
                if st.button(label, key=f"nav_{key}", use_container_width=True,
                             type="primary" if page == key else "secondary"):
                    st.session_state["page"] = key
                    st.rerun()
        with cols[-1]:
            if st.button("خروج", key="nav_logout", use_container_width=True):
                cart = st.session_state.get("cart") or []
                if cart:
                    log_event(EV_LOGOUT_OPEN, "، ".join(f"{r['item']} ×{r['qty']}" for r in cart),
                              sum(r["qty"] for r in cart), sum(r["price"] * r["qty"] for r in cart),
                              after_pay=st.session_state.get("pay_opened", False))
                st.session_state.clear()
                st.rerun()


PAGE_FUNCS = {
    "history": lambda: show_history(),
    "purchases": lambda: show_purchases(),
    "expenses": lambda: show_expenses(),
    "staff": lambda: show_staff(),
    "reports": lambda: show_reports(),
    "close": lambda: show_closing(),
    "control": lambda: show_control(),
    "settings": lambda: (show_settings(), app_commission_settings(), backup_restore(), manage_users()),
}


# ==========================================
# 11. التشغيل
# ==========================================
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if st.session_state["logged_in"]:
    for k, v in (("cart", []), ("last_invoice", None), ("trigger_print", False),
                 ("page", "cashier"), ("auto_print", True)):
        st.session_state.setdefault(k, v)

    # الكاشير يشوف الصفحات المسموحة له بس
    allowed = {k for k, _, admin_only in NAV_PAGES if is_admin() or not admin_only}
    if st.session_state["page"] not in allowed:
        st.session_state["page"] = "cashier"

    render_top_bar()
    PAGE_FUNCS.get(st.session_state["page"], show_cashier)()
else:
    show_login()
