import streamlit as st
from database import get_elections, get_candidates, has_voted, save_encrypted_vote
from crypto import encrypt_vector
from ui import page_header, metric

def dashboard():
    page_header("Voter Dashboard", "Khu vực cử tri — xem election, review và xác nhận phiếu.", "🗳️")
    active = [e for e in get_elections() if e["status"] == "ACTIVE"]
    voted = sum(has_voted(st.session_state.user["id"], e["id"]) for e in active)
    a,b,c = st.columns(3)
    with a: metric("Election đang mở", len(active), "🟢")
    with b: metric("Đã bỏ phiếu", voted, "✅")
    with c: metric("Có thể tham gia", max(0,len(active)-voted), "🗳️")
    st.write("")
    st.info("Chọn **Bỏ phiếu** ở sidebar để bắt đầu.")

def vote():
    page_header("Bỏ phiếu", "Một người chỉ được bỏ một phiếu cho mỗi election.", "🗳️")
    user = st.session_state.user
    active = [e for e in get_elections() if e["status"] == "ACTIVE"]
    if not active:
        st.warning("Hiện không có election ACTIVE.")
        return

    for e in active:
        candidates = get_candidates(e["id"])
        already = has_voted(user["id"], e["id"])
        with st.container(border=True):
            st.subheader(e["name"])
            st.caption(e["description"] or "")
            if already:
                st.success("✅ Bạn đã bỏ phiếu cho election này.")
                continue

            key = f"pending_{e['id']}"
            choice = st.radio(
                "Chọn một ứng viên:",
                [c["name"] for c in candidates],
                key=f"choice_{e['id']}",
            )
            if st.button("🔍 Review phiếu", type="primary", key=f"review_{e['id']}", use_container_width=True):
                st.session_state[key] = choice

            pending = st.session_state.get(key)
            if pending:
                st.divider()
                st.warning(f"Bạn chọn **{pending}**. Sau khi xác nhận, phiếu sẽ được mã hóa và không thể thay đổi.")
                c1,c2 = st.columns(2)
                with c1:
                    if st.button("🔐 Xác nhận & bỏ phiếu", type="primary", key=f"confirm_{e['id']}", use_container_width=True):
                        vector = [1 if c["name"] == pending else 0 for c in candidates]
                        encrypted = encrypt_vector(vector)
                        save_encrypted_vote(e["id"], user["id"], encrypted)
                        st.session_state[key] = None
                        st.success("🎉 Bỏ phiếu thành công. Server chỉ nhận ciphertext.")
                        st.rerun()
                with c2:
                    if st.button("↩ Chọn lại", key=f"cancel_{e['id']}", use_container_width=True):
                        st.session_state[key] = None
                        st.rerun()

def ballot_info():
    page_header("Ballot Privacy", "Thông tin về cách lá phiếu của bạn được bảo vệ.", "🔐")
    st.markdown("""
    ### 🔒 Privacy flow
    1. Lựa chọn được chuyển thành vector **0/1**.
    2. Vector được mã hóa bằng **Public Key Paillier**.
    3. Database chỉ lưu **ciphertext**.
    4. Server có thể cộng ciphertext bằng tính chất đồng cấu.
    5. Chỉ ciphertext tổng mới được giải mã để tạo kết quả.
    """)
    st.success("Không lưu trực tiếp tên ứng viên mà bạn đã chọn trong bảng encrypted_votes.")

def history():
    page_header("Voting Status", "Trạng thái tham gia của bạn theo từng election.", "📋")
    user_id = st.session_state.user["id"]
    rows = []
    for e in get_elections():
        if e["status"] == "DRAFT":
            continue
        rows.append({
            "Election": e["name"],
            "Status": e["status"],
            "Your ballot": "Submitted" if has_voted(user_id, e["id"]) else "Not submitted",
        })
    st.dataframe(rows, use_container_width=True, hide_index=True)

def render(menu):
    pages = {"Dashboard": dashboard, "Bỏ phiếu": vote, "Ballot Privacy": ballot_info, "Trạng thái": history}
    pages.get(menu, dashboard)()
