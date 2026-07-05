# Building a Movie Recommender From Two Classic Algorithms

Most "recommendation engine" tutorials reach straight for a machine-learning
library. I wanted to do the opposite: build a working command-line recommender
out of two algorithms you'd meet in any data-structures course — **binary
search** and a **max-heap** — and see how far the fundamentals carry you.

They carry you surprisingly far. Here's the whole thing.

## The problem, stated plainly

Given a catalog of movies and a handful the user says they like, return the five
they're most likely to enjoy next. That's it. No neural nets, no user database —
just a good ranking of what's already on the shelf.

Broken into pieces, the app needs to:

1. **Store** the catalog somewhere and load it.
2. **Find** a specific movie fast when the user names one.
3. **Rank** every candidate and hand back the best few.

Steps 2 and 3 are where the algorithms earn their place.

## Storing the data

The catalog lives in a JSON file — a list of records, each with a title, year,
genres, and rating:

```json
{"title": "Inception", "year": 2010, "genres": ["Sci-Fi", "Action", "Thriller"], "rating": 8.8}
```

Loading it is a three-line function. Keeping the data in a file (rather than
hard-coded) means the catalog can grow without touching a line of logic — the
program navigates to `data/movies.json` and reads it at startup.

## Finding a movie: binary search

When the user types a title to "like," we need its record. The lazy option is a
linear scan — walk the list, compare every title. That's O(n), and it's the kind
of thing that quietly gets slow as a catalog grows.

Instead: keep a title-sorted list and **binary search** it. The version I used
is the half-open one, where the right pointer starts *one past* the last index:

```python
def binary_search(sorted_list, target):
    left_pointer = 0
    right_pointer = len(sorted_list)          # one past the end

    while left_pointer < right_pointer:
        mid_idx = (left_pointer + right_pointer) // 2
        mid_val = sorted_list[mid_idx]
        if mid_val == target:
            return mid_idx
        if target < mid_val:
            right_pointer = mid_idx            # right is EXCLUSIVE
        if target > mid_val:
            left_pointer = mid_idx + 1         # left is INCLUSIVE
    return -1
```

The detail I like here is that the whole function is *determined* by one choice.
Because `right_pointer` is initialized to `len(sorted_list)`, the interval is
`[left, right)` — left inclusive, right exclusive. Every other line follows:

- The loop runs while `left < right`, because that's exactly when the interval
  is non-empty.
- On `target < mid_val`, we set `right_pointer = mid_idx` with **no** `-1`,
  because an exclusive right boundary already drops `mid` from the next round.
- On `target > mid_val`, we set `left_pointer = mid_idx + 1` **with** a `+1`,
  because an inclusive left boundary would otherwise re-check `mid` forever.

That asymmetry — `mid` on one side, `mid + 1` on the other — isn't arbitrary.
It's the boundary convention showing up in the code. It's also what guarantees
the search terminates: the interval strictly shrinks every iteration.

One trap worth flagging, because I fell into it on the first pass: it's easy to
binary-search a sorted list of *titles* to get an index, and then throw that
O(log n) away by linearly scanning the catalog to find the matching record. That
makes the whole lookup O(n) again. The fix is to sort the *records* themselves by
title, so the index binary search returns points straight at the record — no
second scan. Sorting on the lowercased title also buys case-insensitive lookups
for free, as long as you search with a lowercased target so the ordering lines up.

Lookups go from O(n) to a true **O(log n)**.

## Ranking recommendations: a max-heap

Now the interesting part. We have the user's liked movies; we want the top five
of everything else.

### Scoring

First, turn the likes into a **taste profile** — a weighted tally of genres,
where higher-rated favorites push harder:

```python
def build_profile(liked_movies):
    profile = {}
    for movie in liked_movies:
        weight = movie["rating"] / 10.0
        for genre in movie["genres"]:
            profile[genre] = profile.get(genre, 0.0) + weight
    return profile
```

Then score each candidate by summing the profile weights of its genres, nudged
by the candidate's own rating so a well-reviewed film edges ahead of a mediocre
one with the same genre match:

```python
def score_movie(movie, profile):
    genre_score = sum(profile.get(g, 0.0) for g in movie["genres"])
    return genre_score * (movie["rating"] / 10.0)
```

Like *Inception*, *Interstellar*, and *Arrival*, and the profile leans hard on
Sci-Fi / Drama / Thriller — so *Blade Runner 2049*, *The Martian*, and *Dune*
float to the top. The scoring is simple, and it produces recommendations that
feel right.

### Why a heap and not `sorted()`

Here's the design decision. Once every candidate has a score, I could just call
`sorted()` and slice the top five. That's O(n log n) and perfectly fine for 25
movies.

But it does *more work than the problem asks for*. Fully sorting arranges all n
items when we only ever look at five. A **max-heap** matches the shape of the
request: build it in O(n), then each `retrieve_max()` hands back the current best
in O(log n). Pulling the top *k* costs **O(n + k log n)** — and when *k* is a
small constant like 5, that's effectively linear regardless of catalog size.

The heap uses the 1-based convention: index 0 is a `None` placeholder, so parent
and child indices are clean arithmetic (`parent = idx // 2`, `left = idx * 2`,
`right = idx * 2 + 1`).

There are two ways to load a heap, and the difference is a real optimization.
Adding elements one at a time — `heap.add(x)` in a loop — is **O(n log n)**,
because each insert can sift all the way up. Instead, dump everything in and sift
*down* from the last parent up to the root:

```python
def build_heap(self, elements):
    self.heap_list = [None] + list(elements)
    self.count = len(elements)
    for idx in range(self.count // 2, 0, -1):
        self.heapify_down(idx)
```

That's **O(n)**, not O(n log n). The reason is that most nodes live near the
bottom of the tree and only sink a level or two; the work telescopes. We start
at `count // 2` because that's the last node that *has* a child — everything
past it is a leaf, and a leaf is already a valid heap of one.

So the recommender scores everything first, then builds the heap in one pass and
pulls the top five:

```python
scored = [(round(score, 4), title) for ...]   # tuples: score, then title
heap = MaxHeap()
heap.build_heap(scored)
results = [heap.retrieve_max() for _ in range(5)]
```

Storing `(score, title)` tuples is a small trick worth calling out: Python
compares tuples element by element, so the heap orders by score first and breaks
ties by title automatically — no custom comparator needed.

### The bug you only notice after the first removal

`retrieve_max()` has a subtlety that's easy to miss. Removing the root isn't just
"return index 1." You swap the last element up into the root, shrink the heap,
and then that new root is almost certainly in the wrong place — it was the
*smallest* corner of the heap a moment ago.

So removal has two halves. Read carefully, in order:

```python
def retrieve_max(self):
    if self.count == 0:
        return None
    max_val = self.heap_list[1]                    # save the max BEFORE overwriting
    self.heap_list[1] = self.heap_list[self.count] # move last element to root
    self.count -= 1                                # read last, THEN shrink
    self.heap_list.pop()
    self.heapify_down()                            # sink the new root into place
    return max_val
```

Two ordering constraints hide in those lines. `max_val` has to be grabbed
*before* index 1 is overwritten, or it's gone. And `self.heap_list[self.count]`
has to be read *before* `count` is decremented, or you copy the wrong element up.
Both are the same lesson: when your indices carry meaning, the order of
operations is part of the algorithm, not a formatting choice.

Then `heapify_down()` repairs the heap by sinking the misplaced root, always
swapping with the *larger* child so the max property is restored:

```python
def heapify_down(self):
    idx = 1
    while self.child_present(idx):
        larger = self.get_larger_child_idx(idx)
        if self.heap_list[idx] < self.heap_list[larger]:
            self.heap_list[idx], self.heap_list[larger] = \
                self.heap_list[larger], self.heap_list[idx]
        else:
            break
        idx = larger
```

Without this step, the heap ranks correctly *once* and then returns garbage.
The tell is easy to test for: pull every item and check the scores come out
non-increasing. They do.

## Version control

The project was built under Git in small, meaningful commits — data layer first,
then each algorithm, then the recommender, then the CLI — so the history reads
like the order the pieces were reasoned about. That's the version-control habit
worth keeping: commits as a narrative of decisions, not one giant "add
everything" dump.

## What I'd add next

- **A BST** over the catalog for range queries ("sci-fi movies rated above 8").
- **Collaborative filtering**, once there's more than one user's data to compare.
- **Fuzzy title matching** (substring or edit-distance), so a near-miss on a
  search still finds the movie. Search is already case-insensitive and
  whitespace-tolerant, but it still needs the full title.

But the point stands: two textbook algorithms, used where each actually fits —
binary search for the lookup, a heap for the top-N — are enough to build
something that genuinely works.
