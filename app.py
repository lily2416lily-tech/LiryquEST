import streamlit as st
from janome.tokenizer import Tokenizer
import random

# -------------------------------
# 背景色（ピンク→水色グラデ）
# -------------------------------
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(to right, #FFC0CB, #ADD8E6);
        color: #333333;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -------------------------------
# 初期化
# -------------------------------
if "songs" not in st.session_state:
    st.session_state.songs = {}

if "page" not in st.session_state:
    st.session_state.page = "home"

if "current_song" not in st.session_state:
    st.session_state.current_song = None
    st.session_state.current_artist = None

if "current_token" not in st.session_state:
    st.session_state.current_token = None

if "quiz_stats" not in st.session_state:
    st.session_state.quiz_stats = {}  # {"アーティスト|曲名": {"correct": 0, "total":0}}

# -------------------------------
# 関数
# -------------------------------
def go_home():
    st.session_state.page = "home"
    st.session_state.current_song = None
    st.session_state.current_artist = None
    st.session_state.current_token = None

def start_quiz(artist, title, lyrics):
    st.session_state.page = "quiz"
    st.session_state.current_song = lyrics
    st.session_state.current_artist = artist
    st.session_state.current_title = title
    st.session_state.current_token = None
    key = f"{artist}|{title}"
    if key not in st.session_state.quiz_stats:
        st.session_state.quiz_stats[key] = {"correct":0, "total":0}

# -------------------------------
# ページ: ホーム（曲一覧）
# -------------------------------
if st.session_state.page == "home":
    st.title("🎵 LyriQuEST - 歌詞クイズアプリ 🎵")
    st.subheader("登録済みの曲一覧")

    if not st.session_state.songs:
        st.info("まだ曲が登録されていません！")
    else:
        for artist, songs in st.session_state.songs.items():
            st.markdown(f"### 🎤 {artist}")
            for title, lyrics in songs.items():
                key = f"{artist}|{title}"
                stats = st.session_state.quiz_stats.get(key, {"correct":0, "total":0})
                st.write(f"正答率: {stats['correct']}/{stats['total']}")

                if st.button(f"▶ {title}", key=f"{artist}_{title}"):
                    start_quiz(artist, title, lyrics)

    st.write("---")
    if st.button("➕ 曲を追加する"):
        st.session_state.page = "add_song"

# -------------------------------
# ページ: 曲追加
# -------------------------------
elif st.session_state.page == "add_song":
    st.title("➕ 曲を追加")

    artist = st.text_input("アーティスト名")
    title = st.text_input("曲名")
    lyrics = st.text_area("歌詞をここにコピペ")

    if st.button("保存"):
        if artist and title and lyrics:
            if artist not in st.session_state.songs:
                st.session_state.songs[artist] = {}
            st.session_state.songs[artist][title] = lyrics
            st.success(f"{artist} - {title} を保存しました！")
            go_home()
        else:
            st.error("すべての項目を入力してください！")

    if st.button("⬅ 戻る"):
        go_home()

# -------------------------------
# ページ: クイズ
# -------------------------------
elif st.session_state.page == "quiz":
    st.title(f"📝 クイズ: {st.session_state.current_title} - {st.session_state.current_artist}")

    lyrics = st.session_state.current_song

    tokenizer = Tokenizer()
    tokens = tokenizer.tokenize(lyrics)

    quiz_candidates = []
    for token in tokens:
        surface = token.surface
        pos = token.part_of_speech.split(",")[0]
        pos_detail = token.part_of_speech.split(",")[1]
        conjugation = token.infl_type if token.infl_type != "*" else "なし"

        quiz_candidates.append({
            "surface": surface,
            "pos": pos,
            "pos_detail": pos_detail,
            "conjugation": conjugation
        })

    if not quiz_candidates:
        st.error("歌詞から問題を作れませんでした…")
        go_home()

    if st.session_state.current_token is None:
        st.session_state.current_token = random.choice(quiz_candidates)

    token = st.session_state.current_token

    quiz_type_key = st.radio("クイズの種類を選んでね", ["品詞", "詳しい品詞", "活用型"])

    if quiz_type_key == "品詞":
        question = f"Q: 「{token['surface']}」の品詞は何でしょう？"
        answer = token["pos"]
        options = ["名詞", "動詞", "形容詞", "形容動詞", "助詞", "助動詞", "副詞", "連体詞", "感動詞", "接続詞"]
    elif quiz_type_key == "詳しい品詞":
        question = f"Q: 「{token['surface']}」の詳しい品詞は何でしょう？"
        answer = token["pos_detail"]
        options = ["自立", "接尾", "接頭", "副助詞", "係助詞", "終助詞", "格助詞", "準体助詞", "並立助詞", "その他"]
    else:
        question = f"Q: 「{token['surface']}」の活用型は何でしょう？"
        answer = token["conjugation"]
        options = ["なし", "五段活用", "一段活用", "カ変活用", "サ変活用", "形容詞型", "特殊"]

    st.write(question)

    user_choice = st.radio("答えを選んでください", options, index=None)

    if st.button("解答"):
        key = f"{st.session_state.current_artist}|{st.session_state.current_title}"
        if user_choice is None:
            st.warning("選択肢を選んでね！")
        elif user_choice == answer:
            st.success("🎉 正解！")
            st.session_state.quiz_stats[key]["correct"] += 1
            st.session_state.quiz_stats[key]["total"] += 1
            st.balloons()
        else:
            st.error(f"❌ 不正解！ 正しい答えは {answer}")
            st.session_state.quiz_stats[key]["total"] += 1
            st.snow()

    if st.button("次の問題"):
        st.session_state.current_token = random.choice(quiz_candidates)
        st.experimental_rerun()

    if st.button("⬅ 戻る"):
        go_home()
