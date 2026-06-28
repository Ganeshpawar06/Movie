import pickle
import requests
import streamlit as st

# -------------------- Configuration --------------------
API_KEY = "be4cebf011704969ebd589de75f749a6"   # Replace with your TMDB API key
IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

# -------------------- Load Data --------------------
try:
    with open("movie_list.pkl", "rb") as f:
        movies = pickle.load(f)

    with open("similarity.pkl", "rb") as f:
        similarity = pickle.load(f)

except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# -------------------- Fetch Poster --------------------
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"

    params = {
        "api_key": API_KEY,
        "language": "en-US"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        poster_path = data.get("poster_path")

        if poster_path:
            return IMAGE_BASE_URL + poster_path
        else:
            return "https://via.placeholder.com/500x750?text=No+Poster"

    except requests.exceptions.RequestException as e:
        print("TMDB Error:", e)
        return "https://via.placeholder.com/500x750?text=Poster+Unavailable"


# -------------------- Recommend Movies --------------------
def recommend(movie):
    try:
        index = movies[movies["title"] == movie].index[0]
    except IndexError:
        return [], []

    distances = sorted(
        list(enumerate(similarity[index])),
        key=lambda x: x[1],
        reverse=True
    )

    recommended_names = []
    recommended_posters = []

    for i in distances[1:6]:
        movie_id = movies.iloc[i[0]]["movie_id"]

        recommended_names.append(movies.iloc[i[0]]["title"])
        recommended_posters.append(fetch_poster(movie_id))

    return recommended_names, recommended_posters


# -------------------- Streamlit UI --------------------
st.set_page_config(
    page_title="Movie Recommender",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Movie Recommender System")

movie_list = movies["title"].values

selected_movie = st.selectbox(
    "Select a movie",
    movie_list
)

if st.button("Show Recommendations"):

    names, posters = recommend(selected_movie)

    if not names:
        st.error("Movie not found.")
    else:
        cols = st.columns(5)

        for col, name, poster in zip(cols, names, posters):
            with col:
                st.image(poster, use_container_width=True)
                st.caption(name)