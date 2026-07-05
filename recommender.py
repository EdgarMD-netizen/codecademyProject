"""
Recommendation engine (content-based)
======================================
Idea: look at the movies a user liked, build a taste profile out of their
genres, then score every *unseen* movie by how well its genres match that
profile. The scored candidates go into a MaxHeap, and we pull the top N.
"""

import json
import os

from heap import MaxHeap
from search import binary_search


def load_catalog(path=None):
    """Read the movie list from JSON. Demonstrates reading data off disk."""
    if path is None:
        here = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(here, "data", "movies.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def sort_catalog(catalog):
    """
    Return the catalog sorted by lowercased title. Sorting the *records* (not
    just the titles) is what lets binary search return an index we can use to
    fetch the record directly -- no second lookup needed.
    """
    return sorted(catalog, key=lambda m: m["title"].lower())


def search_keys(sorted_cat):
    """Parallel list of lowercased titles to binary-search against."""
    return [movie["title"].lower() for movie in sorted_cat]


def find_movie(sorted_cat, keys, title):
    """
    Locate a movie record by title in O(log n). Case-insensitive and
    whitespace-tolerant. `sorted_cat` and `keys` must be in the same order.
    Returns the record, or None if absent.
    """
    idx = binary_search(keys, title.strip().lower())
    if idx == -1:
        return None
    return sorted_cat[idx]


def build_profile(liked_movies):
    """
    Turn the liked movies into a {genre: weight} taste profile.
    Higher-rated favorites contribute more to the profile.
    """
    profile = {}
    for movie in liked_movies:
        weight = movie["rating"] / 10.0
        for genre in movie["genres"]:
            profile[genre] = profile.get(genre, 0.0) + weight
    return profile


def score_movie(movie, profile):
    """
    Score a candidate by summing profile weights for its genres, then nudge by
    the movie's own rating so well-reviewed films edge ahead on close calls.
    """
    genre_score = sum(profile.get(genre, 0.0) for genre in movie["genres"])
    return genre_score * (movie["rating"] / 10.0)


def recommend(catalog, liked_titles, n=5):
    """
    Return up to `n` (score, title) pairs, best first.
    Already-liked movies are excluded from the results.
    """
    liked_set = set(liked_titles)
    liked_movies = [m for m in catalog if m["title"] in liked_set]
    profile = build_profile(liked_movies)

    # score first, then build the heap in one O(n) pass instead of n inserts.
    scored = []
    for movie in catalog:
        if movie["title"] in liked_set:
            continue
        score = score_movie(movie, profile)
        if score > 0:
            # tuples compare lexicographically: score first, then title.
            scored.append((round(score, 4), movie["title"]))

    heap = MaxHeap()
    heap.build_heap(scored)

    results = []
    for _ in range(n):
        top = heap.retrieve_max()
        if top is None:
            break
        results.append(top)
    return results
