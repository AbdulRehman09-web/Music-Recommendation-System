import streamlit as st
import pickle


# -----------------------------
# LOAD DATA (CACHED → faster)
# -----------------------------
@st.cache_resource
def load_data():
    df = pickle.load(open("songs_df.pkl", "rb"))
    similarity = pickle.load(open("similarity.pkl", "rb"))
    return df, similarity


df, similarity = load_data()


# -----------------------------
# PAGE TITLE
# -----------------------------
st.title("🎵 Bollywood Music Recommendation System")


# -----------------------------
# SEARCH INPUT
# -----------------------------
user_input = st.text_input("Enter a song name")


# -----------------------------
# RECOMMENDATION FUNCTION
# -----------------------------
def recommend(song_name, k=9):
    song_name = song_name.lower().strip()

    # find song index
    match = df[df["song_name"].str.lower() == song_name]

    if match.empty:
        return None

    index = match.index[0]

    # get similarity scores
    distances = similarity[index]

    # get top k similar songs
    song_list = sorted(
        list(enumerate(distances)),
        key=lambda x: x[1],
        reverse=True
    )[1:k + 1]

    recommended_songs = []

    for i, score in song_list:
        recommended_songs.append({
            "song": df.iloc[i]["song_name"],
            "artist": df.iloc[i]["artist"],
            "album": df.iloc[i]["album"],
            "thumbnail": df.iloc[i]["thumbnail"] if "thumbnail" in df.columns else None
        })

    return recommended_songs


# -----------------------------
# BUTTON ACTION
# -----------------------------
if st.button("Recommend"):

    if not user_input.strip():
        st.warning("Please enter a song name.")
        st.stop()

    recommendations = recommend(user_input)

    # song not found
    if recommendations is None:
        st.error("❌ Song not found. Please try another song name.")
        st.stop()

    # -----------------------------
    # SHOW SEARCHED SONG
    # -----------------------------
    idx = df[df["song_name"].str.lower() == user_input.lower().strip()].index[0]

    st.subheader("🔍 You Searched For:")

    col1, col2 = st.columns([1, 3])

    with col1:
        if "thumbnail" in df.columns and df.iloc[idx]["thumbnail"]:
            st.image(df.iloc[idx]["thumbnail"], width=120)

    with col2:
        st.write(f"**Song:** {df.iloc[idx]['song_name']}")
        st.write(f"**Artist:** {df.iloc[idx]['artist']}")
        st.write(f"**Album:** {df.iloc[idx]['album']}")

    # -----------------------------
    # SHOW RECOMMENDATIONS
    # -----------------------------
    st.subheader("🎯 Recommended Songs:")

    for rec in recommendations:
        col1, col2 = st.columns([1, 3])

        with col1:
            if rec["thumbnail"]:
                st.image(rec["thumbnail"], width=120)

        with col2:
            st.write(f"**Song:** {rec['song']}")
            st.write(f"**Artist:** {rec['artist']}")
            st.write(f"**Album:** {rec['album']}")

        st.divider()
