
import streamlit as st
import pickle
import requests
import pandas as pd

# -----------------------------
# Load Movie Data
# -----------------------------

movies_dict = pickle.load(open("movies_dict.pkl", "rb"))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open("similarity.pkl", "rb"))

# -----------------------------
# TMDB API KEY
# -----------------------------

API_KEY = "aed40e44216c8bd572dd0ae45eac40f3"


# -----------------------------
# Fetch Movie Poster
# -----------------------------


from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

@st.cache_data(ttl=86400)
def fetch_poster(movie_title):

    url = "https://api.themoviedb.org/3/search/movie"

    params = {
        "api_key": API_KEY,
        "query": movie_title
    }

    # Automatic retry settings
    retry_strategy = Retry(
        total=3,
        connect=3,
        read=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)

    session = requests.Session()
    session.mount("https://", adapter)

    try:
        response = session.get(
            url,
            params=params,
            timeout=(10, 20)
        )

        response.raise_for_status()

        data = response.json()

        if data.get("results"):

            poster_path = data["results"][0].get("poster_path")

            if poster_path:
                return (
                    "https://image.tmdb.org/t/p/w500"
                    + poster_path
                )

        return "https://placehold.co/500x750?text=No+Poster"

    except requests.exceptions.Timeout:
        st.warning(f"Request timed out: {movie_title}")

    except requests.exceptions.ConnectionError as e:
        st.warning(f"Connection problem for {movie_title}: {e}")

    except requests.exceptions.HTTPError as e:
        st.warning(f"TMDB HTTP error for {movie_title}: {e}")

    except requests.exceptions.RequestException as e:
        st.warning(f"TMDB request failed: {e}")

    return "https://placehold.co/500x750?text=No+Poster"


# -----------------------------
# Recommendation Function
# -----------------------------

def recommend(movie):

    movie_index = movies[movies['title'] == movie].index[0]

    distance = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distance)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_posters = []

    for i in movies_list:

        movie_title = movies.iloc[i[0]].title

        poster = fetch_poster(movie_title)

        recommended_movies.append(movie_title)
        recommended_posters.append(poster)

    return recommended_movies, recommended_posters


# -----------------------------
# Streamlit Website
# -----------------------------

st.set_page_config(
    page_title="Movie Recommender System",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Movie Recommender System")

st.write(
    "Discover movies similar to your favourite movie!"
)

selected_movie_name = st.selectbox(
    "Select a movie you like:",
    movies['title'].values
)


# -----------------------------
# Recommend Button
# -----------------------------

if st.button("Recommend"):

    recommendations, posters = recommend(
        selected_movie_name
    )

    st.subheader("Recommended Movies")

    cols = st.columns(5)

    for col, movie, poster in zip(
        cols,
        recommendations,
        posters
    ):

        with col:

            st.image(
                poster,
                use_container_width=True
            )

            st.caption(movie)

