"""
MaxHeap
=======
A max-heap using the 1-based indexing convention: index 0 holds a `None`
placeholder so that for any node at index `idx`:

    parent(idx) = idx // 2
    left(idx)   = idx * 2
    right(idx)  = idx * 2 + 1

`self.count` always points at the *actual last element*, which is why the
order of operations in `retrieve_max` matters (read before you shrink).

This is the heap from the Codecademy exercises (`heapify_up`, `retrieve_max`)
with `heapify_down` added so the heap stays valid after a removal, plus an
O(n) bottom-up `build_heap` for constructing a heap from a batch of elements.
"""


class MaxHeap:
    def __init__(self):
        self.heap_list = [None]
        self.count = 0

    # --- helper methods (index arithmetic) ---
    def parent_idx(self, idx):
        return idx // 2

    def left_child_idx(self, idx):
        return idx * 2

    def right_child_idx(self, idx):
        return idx * 2 + 1

    def child_present(self, idx):
        # a node has at least one child if its left child index is in range
        return self.left_child_idx(idx) <= self.count

    # --- insertion ---
    def add(self, element):
        self.count += 1
        self.heap_list.append(element)
        self.heapify_up()

    def heapify_up(self):
        idx = self.count
        while self.parent_idx(idx) > 0:
            child = self.heap_list[idx]
            parent = self.heap_list[self.parent_idx(idx)]
            if parent < child:
                self.heap_list[idx] = parent
                self.heap_list[self.parent_idx(idx)] = child
            idx = self.parent_idx(idx)

    # --- batch construction ---
    def build_heap(self, elements):
        """
        Build a valid max-heap from a list of elements in O(n).

        Adding n elements one at a time is O(n log n). Loading them all in and
        sifting down from the last parent up to the root is O(n): most nodes are
        near the bottom and sink at most a level or two, so the costs telescope.
        We start at index count // 2 because that's the last node that HAS a
        child -- everything past it is a leaf and is already a valid heap of one.
        """
        self.heap_list = [None] + list(elements)
        self.count = len(elements)
        for idx in range(self.count // 2, 0, -1):
            self.heapify_down(idx)
        return self

    # --- removal ---
    def retrieve_max(self):
        if self.count == 0:
            return None
        # read the last element BEFORE decrementing count, then rebalance
        max_val = self.heap_list[1]
        self.heap_list[1] = self.heap_list[self.count]
        self.count -= 1
        self.heap_list.pop()
        self.heapify_down()
        return max_val

    def heapify_down(self, idx=1):
        # sink the element at `idx` until the max-heap property holds below it
        while self.child_present(idx):
            larger_child_idx = self.get_larger_child_idx(idx)
            if self.heap_list[idx] < self.heap_list[larger_child_idx]:
                self.heap_list[idx], self.heap_list[larger_child_idx] = (
                    self.heap_list[larger_child_idx],
                    self.heap_list[idx],
                )
            else:
                # heap property satisfied, stop sinking
                break
            idx = larger_child_idx

    def get_larger_child_idx(self, idx):
        # if there is no right child, the only child is the left one
        if self.right_child_idx(idx) > self.count:
            return self.left_child_idx(idx)
        left = self.heap_list[self.left_child_idx(idx)]
        right = self.heap_list[self.right_child_idx(idx)]
        if left > right:
            return self.left_child_idx(idx)
        return self.right_child_idx(idx)
