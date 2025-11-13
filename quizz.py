import streamlit as st
import pandas as pd
import random

# Cấu hình trang
st.set_page_config(page_title="Trắc nghiệm Luật Đấu thầu", layout="wide")

if "quiz_seed" not in st.session_state:
    st.session_state.quiz_seed = 42

if "current_page" not in st.session_state:
    st.session_state.current_page = 0

if "show_answers" not in st.session_state:
    st.session_state.show_answers = False

@st.cache_data
def load_quiz_data(seed):
    df = pd.read_excel("TVT-DKV-HV.xlsx")
    random.seed(seed)
    return df.sample(n=50).reset_index(drop=True)

quiz_df = load_quiz_data(st.session_state.quiz_seed)

# Tiêu đề ứng dụng
st.title("📝 Trắc nghiệm ôn thi CHỨNG CHỈ NGHIỆP VỤ CHUYÊN MÔN VỀ ĐẤU THẦU (50 câu ngẫu nhiên)")

# Khởi tạo session state để lưu đáp án người dùng
if "answers" not in st.session_state:
    st.session_state.answers = {}

# Tính toán phân trang
questions_per_page = 5
total_pages = (len(quiz_df) + questions_per_page - 1) // questions_per_page
start_idx = st.session_state.current_page * questions_per_page
end_idx = min(start_idx + questions_per_page, len(quiz_df))

# Hiển thị thông tin trang
st.subheader(f"Trang {st.session_state.current_page + 1}/{total_pages}")

# Hiển thị câu hỏi cho trang hiện tại
for i in range(start_idx, end_idx):
    row = quiz_df.iloc[i]
    
    st.markdown(f"**Câu {i+1}: {row['Câu hỏi']}**")
    
    options = [row["Phương án A"], row["Phương án B"], row["Phương án C"], row["Phương án D"]]
    user_answer = st.radio(
        f"Chọn đáp án cho câu {i+1}", 
        options, 
        key=f"q{i}",
        index=options.index(st.session_state.answers[i]) if i in st.session_state.answers else 0
    )
    st.session_state.answers[i] = user_answer
    
    # Hiển thị kết quả nếu đã bấm kiểm tra
    if st.session_state.show_answers:
        correct_option = row[f"Phương án {row['Đáp án đúng']}"]
        if user_answer == correct_option:
            st.success(f"✅ Đúng! Đáp án đúng là: {correct_option}")
        else:
            st.error(f"❌ Sai! Đáp án đúng là: {correct_option}")
    
    st.markdown("---")

# Điều khiển phân trang
col1, col2, col3, col4 = st.columns([1, 1, 1, 1])

with col1:
    if st.button("⬅️ Trang trước") and st.session_state.current_page > 0:
        st.session_state.current_page -= 1
        st.rerun()

with col2:
    if st.button("Trang sau ➡️") and st.session_state.current_page < total_pages - 1:
        st.session_state.current_page += 1
        st.rerun()

# Nút kiểm tra kết quả
with col3:
    if st.button("🔍 Kiểm tra đáp án"):
        st.session_state.show_answers = True
        st.rerun()

# Nút làm lại
with col4:
    if st.button("🔄 Làm lại"):
        st.session_state.quiz_seed = random.randint(0, 1000000)
        st.session_state.current_page = 0
        st.session_state.answers = {}
        st.session_state.show_answers = False
        st.rerun()

# Hiển thị tổng điểm khi đã kiểm tra
if st.session_state.show_answers:
    score = 0
    for i, (_, row) in enumerate(quiz_df.iterrows()):
        correct_option = row[f"Phương án {row['Đáp án đúng']}"]
        user_answer = st.session_state.answers.get(i, "")
        if user_answer == correct_option:
            score += 1
    
    st.markdown("---")
    st.subheader("📊 Kết quả tổng thể")
    st.markdown(f"### 🎯 Tổng điểm: **{score}/50** ({score/50*100:.1f}%)")
    
    # Hiển thị phân tích kết quả
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Số câu đúng", score)
    with col2:
        st.metric("Số câu sai", 50 - score)
    with col3:
        st.metric("Tỷ lệ đúng", f"{score/50*100:.1f}%")