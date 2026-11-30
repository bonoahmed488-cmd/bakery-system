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
    st.markdown("<p
