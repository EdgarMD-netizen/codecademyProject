"""
Movie Recommender - command-line interface
==========================================
Run with:  python3 main.py

A small menu loop: browse the catalog, search for a title (binary search),
mark movies you like, and get heap-ranked recommendations.
"""

from recommender import (
    load_catalog,
    sort_catalog,
    search_keys,
    find_movie,
    recommend,
)


def print_catalog(catalog):
    # catalog is already sorted by title, so print it as-is
    print("\n  # | Title                                  | Year | Rating | Genres")
    print("  " + "-" * 78)
    for i, movie in enumerate(catalog, start=1):
        genres = ", ".join(movie["genres"])
        print(f"  {i:>2} | {movie['title']:<38} | {movie['year']} |  {movie['rating']:<4} | {genres}")
    print()


def print_recommendations(results):
    if not results:
        print("\n  No recommendations yet. Like a few movies first (option 3).\n")
        return
    print("\n  Recommended for you:")
    print("  " + "-" * 46)
    for rank, (score, title) in enumerate(results, start=1):
        print(f"  {rank}. {title:<38} (score {score})")
    print()


def main():
    catalog = sort_catalog(load_catalog())   # sorted by title for binary search
    keys = search_keys(catalog)
    liked = []

    menu = """
================ Movie Recommender ================
  1) Browse the catalog
  2) Search for a movie
  3) Add a movie to your 'liked' list
  4) Show my liked movies
  5) Get recommendations
  6) Quit
==================================================="""

    while True:
        print(menu)
        choice = input("  Choose an option (1-6): ").strip()

        if choice == "1":
            print_catalog(catalog)

        elif choice == "2":
            title = input("  Movie title: ").strip()
            movie = find_movie(catalog, keys, title)
            if movie:
                genres = ", ".join(movie["genres"])
                print(f"\n  Found: {movie['title']} ({movie['year']}) "
                      f"- rating {movie['rating']} - {genres}\n")
            else:
                print("\n  Not found. Check the spelling (the full title is needed).\n")

        elif choice == "3":
            title = input("  Movie you like: ").strip()
            movie = find_movie(catalog, keys, title)
            if not movie:
                print("\n  Not in the catalog.\n")
            elif movie["title"] in liked:
                print("\n  Already in your liked list.\n")
            else:
                liked.append(movie["title"])
                print(f"\n  Added '{movie['title']}' to your liked list.\n")

        elif choice == "4":
            if liked:
                print("\n  Your liked movies:")
                for t in liked:
                    print(f"   - {t}")
                print()
            else:
                print("\n  You haven't liked any movies yet.\n")

        elif choice == "5":
            results = recommend(catalog, liked, n=5)
            print_recommendations(results)

        elif choice == "6":
            print("\n  Happy watching!\n")
            break

        else:
            print("\n  Please enter a number from 1 to 6.\n")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        # graceful exit on Ctrl-D / Ctrl-C instead of a raw traceback
        print("\n\n  Happy watching!\n")
