# Movie Recommender (CLI)

A small command-line movie recommendation app in Python. It builds a taste
profile from movies you like, scores the rest of the catalog by genre overlap,
and ranks the best matches using a max-heap.

## What it demonstrates

- **Data structure** — the catalog is stored as JSON and loaded into a list of
  dicts; recommendations are ranked with a hand-built `MaxHeap`.
- **Search / sort algorithm** — `binary_search` (half-open interval) for O(log n)
  title lookup, and a `MaxHeap` for pulling the top-N recommendations.
- **Command line** — an interactive menu (`python3 main.py`).
- **Git** — version-controlled with incremental commits.

## Run it

```bash
python3 main.py
```

No dependencies beyond the Python 3 standard library.

## Project structure

```
movie-recommender/
├── data/
│   └── movies.json      # the movie catalog (data)
├── heap.py              # MaxHeap: heapify_up, retrieve_max, heapify_down
├── search.py            # binary_search (half-open [left, right))
├── recommender.py       # profile building, scoring, heap-based top-N
├── main.py              # CLI menu loop
├── README.md
└── BLOG.md              # technical write-up
```

## How the recommendation works

1. You mark a few movies as liked.
2. Their genres become a weighted taste profile (better-rated favorites count more).
3. Every unseen movie is scored by how well its genres match the profile,
   scaled by its own rating.
4. Scored movies go into the max-heap; `retrieve_max()` pulls the top 5.
