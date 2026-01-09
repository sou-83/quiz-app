import streamlit as st
import random
import time

# --- データの読み込み ---
def load_quizzes():
    quizzes = []
    try:
        with open("quiz_data.txt", "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split(",")
                if len(parts) >= 2:
                    q = parts[0]
                    a = parts[1].replace("〇", "○")
                    ex = parts[2] if len(parts) > 2 else "解説なし"
                    quizzes.append([q, a, ex])
    except FileNotFoundError:
        st.error("quiz_data.txt が見つかりません！")
    return quizzes

# --- アプリの初期設定（セッション状態の管理） ---
if 'quizzes' not in st.session_state:
    data = load_quizzes()
    if data:
        random.shuffle(data)
        st.session_state.quizzes = data
        st.session_state.index = 0
        st.session_state.score = 0
        st.session_state.wrong_quizzes = []
        st.session_state.finished = False
        st.session_state.start_time = time.time()

# --- クイズ回答時の処理 ---
def check_answer(user_choice):
    current_q = st.session_state.quizzes[st.session_state.index]
    correct_a = current_q[1]
    
    # 正誤判定と解説を一時保存
    if user_choice == correct_a:
        st.session_state.score += 1
        st.session_state.last_result = "正解！"
    else:
        st.session_state.wrong_quizzes.append(current_q)
        st.session_state.last_result = f"残念... 正解は {correct_a}"
    
    st.session_state.last_explanation = current_q[2]
    st.session_state.show_explanation = True # 解説画面モードにする

# --- 次の問題へ進む処理 ---
def next_question():
    st.session_state.show_explanation = False
    st.session_state.index += 1
    if st.session_state.index >= len(st.session_state.quizzes):
        st.session_state.finished = True

# --- 解き直し設定 ---
def retry():
    st.session_state.quizzes = list(st.session_state.wrong_quizzes)
    st.session_state.wrong_quizzes = []
    random.shuffle(st.session_state.quizzes)
    st.session_state.index = 0
    st.session_state.score = 0
    st.session_state.finished = False
    st.session_state.start_time = time.time()
    st.rerun()

# ==========================
#      ここから画面表示
# ==========================

st.title("スマホで○×クイズ")

# データがない場合のガード
if 'quizzes' not in st.session_state or not st.session_state.quizzes:
    st.warning("問題データがありません。quiz_data.txtを確認してください。")
    st.stop()

# --- 終了画面 ---
if st.session_state.finished:
    duration = int(time.time() - st.session_state.start_time)
    st.success(f"終了！ スコア: {st.session_state.score} / {len(st.session_state.quizzes)}")
    st.write(f"かかった時間: {duration}秒")
    
    if st.session_state.wrong_quizzes:
        st.write(f"{len(st.session_state.wrong_quizzes)}問 間違えました。")
        if st.button("間違えた問題だけ解き直す"):
            retry()
    else:
        st.balloons() # 全問正解のエフェクト
        st.write("全問正解おめでとう！")
        if st.button("最初からリセット"):
            st.session_state.clear()
            st.rerun()

# --- 解説画面 ---
elif st.session_state.get('show_explanation', False):
    st.subheader(st.session_state.last_result)
    st.info(f"【解説】\n{st.session_state.last_explanation}")
    if st.button("次の問題へ"):
        next_question()
        st.rerun()

# --- 出題画面 ---
else:
    # 進捗バー
    progress = (st.session_state.index) / len(st.session_state.quizzes)
    st.progress(progress)
    st.caption(f"第 {st.session_state.index + 1} 問 / 全 {len(st.session_state.quizzes)} 問")

    # 問題文
    q_text = st.session_state.quizzes[st.session_state.index][0]
    st.header(f"Q. {q_text}")

    # ボタン（スマホで押しやすいようにカラム分け）
    col1, col2 = st.columns(2)
    with col1:
        if st.button("○ (正解)", use_container_width=True):
            check_answer("○")
            st.rerun()
    with col2:
        if st.button("× (不正解)", use_container_width=True):
            check_answer("×")
            st.rerun()