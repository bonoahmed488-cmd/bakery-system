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

# ==========================================
# 8. إدارة حالة التطبيق
# ==========================================
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if st.session_state["logged_in"]:
    show_main_app()
else:
    show_login_page()
