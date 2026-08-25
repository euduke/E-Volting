import streamlit as st
from database import authenticate

def _portal(title, icon, role, description, username_placeholder, password_placeholder):
    st.markdown(f"## {icon} {title}")
    st.caption(description)
    with st.form(f"login_{role}"):
        username = st.text_input("Tên tài khoản", placeholder=username_placeholder)
        password = st.text_input("Mật khẩu", type="password", placeholder=password_placeholder)
        submit = st.form_submit_button(f"Đăng nhập {title}", type="primary", use_container_width=True)
        if submit:
            user = authenticate(username.strip(), password, role)
            if user:
                st.session_state.user = user
                st.session_state.menu = "Dashboard"
                st.rerun()
            else:
                st.error("Sai tài khoản/mật khẩu hoặc tài khoản không thuộc khu vực này.")

def login_page():
    st.markdown(
        "<div class='login-hero'><div class='eyebrow'>SECURE • PRIVATE • VERIFIABLE</div>"
        "<h1>🔐 E-Voting</h1><p>Bầu cử điện tử bảo toàn tính riêng tư với Paillier Homomorphic Encryption.</p></div>",
        unsafe_allow_html=True,
    )
    left, right = st.columns(2, gap="large")
    with left:
        with st.container(border=True):
            _portal("Admin Portal", "🛡️", "admin", "Quản trị election, tally, database và audit.", "admin", "Mật khẩu Admin")
    with right:
        with st.container(border=True):
            _portal("Voter Portal", "🗳️", "voter", "Xem election, review và bỏ phiếu an toàn.", "voter1", "Mật khẩu Voter")
    st.divider()
    with st.expander("🔑 Demo credentials"):
        c1, c2 = st.columns(2)
        c1.code("Admin\nadmin / admin123")
        c2.code("Voter\nvoter1 / 123456\nvoter2 / 123456\nvoter3 / 123456")
