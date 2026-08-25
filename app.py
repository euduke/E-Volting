import streamlit as st
from database import init_db, seed_demo_data
from auth import login_page
from ui import inject_css

st.set_page_config(
    page_title="E-Voting • Paillier",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()
seed_demo_data()

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False
if "user" not in st.session_state:
    st.session_state.user = None
if "menu" not in st.session_state:
    st.session_state.menu = "Dashboard"

inject_css(st.session_state.dark_mode)

if st.session_state.user is None:
    login_page()
else:
    user = st.session_state.user
    role = user["role"]

    if role == "admin":
        menu_items = ["Dashboard","Elections","Database","Tally","Results","Verify","Audit Log","Users"]
        icon_map = {
            "Dashboard":"📊","Elections":"🗳️","Database":"🔐","Tally":"🧮",
            "Results":"📈","Verify":"🔎","Audit Log":"🧾","Users":"👥"
        }
    else:
        menu_items = ["Dashboard","Bỏ phiếu","Ballot Privacy","Trạng thái"]
        icon_map = {"Dashboard":"📊","Bỏ phiếu":"🗳️","Ballot Privacy":"🔐","Trạng thái":"📋"}

    if st.session_state.menu not in menu_items:
        st.session_state.menu = menu_items[0]

    with st.sidebar:
        st.markdown("## 🔐 E-Voting")
        st.caption("Privacy-Preserving Platform")
        st.divider()

        if role == "admin":
            st.markdown("### 🛡️ ADMIN PORTAL")
            st.success(user["full_name"] or user["username"])
            st.caption("Quản trị hệ thống")
        else:
            st.markdown("### 🗳️ VOTER PORTAL")
            st.success(user["full_name"] or user["username"])
            st.caption("Khu vực cử tri")

        st.markdown("<div class='nav-title'>MAIN MENU</div>", unsafe_allow_html=True)
        for item in menu_items:
            if st.button(
                f"{icon_map[item]}  {item}",
                key=f"nav_{item}",
                use_container_width=True,
                type="primary" if st.session_state.menu == item else "secondary",
            ):
                st.session_state.menu = item
                st.rerun()

        st.divider()
        dark_label = "☀️ Light Mode" if st.session_state.dark_mode else "🌙 Dark Mode"
        if st.button(dark_label, use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

        if st.button("🚪 Đăng xuất", use_container_width=True):
            st.session_state.user = None
            st.session_state.menu = "Dashboard"
            st.rerun()

        st.divider()
        st.caption("E-Voting v2.0 • Paillier")
        st.caption("Demo / Academic Project")

    if role == "admin":
        from admin_view import render
        render(st.session_state.menu)
    else:
        from voter_view import render
        render(st.session_state.menu)
