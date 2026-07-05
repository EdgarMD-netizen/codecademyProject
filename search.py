"""
Binary search
=============
The half-open `[left, right)` version: `right_pointer` starts at
`len(sorted_list)` (one past the last valid index), so the interval is
non-empty exactly when `left < right`.

Two asymmetric updates fall out of that convention:
    right_pointer = mid_idx        # right is EXCLUSIVE, so mid is already dropped
    left_pointer  = mid_idx + 1    # left is INCLUSIVE, so step past mid manually

Returns the index of `target`, or -1 if it isn't present.
"""


def binary_search(sorted_list, target):
    left_pointer = 0
    right_pointer = len(sorted_list)

    while left_pointer < right_pointer:
        mid_idx = (left_pointer + right_pointer) // 2
        mid_val = sorted_list[mid_idx]
        if mid_val == target:
            return mid_idx
        if target < mid_val:
            right_pointer = mid_idx
        if target > mid_val:
            left_pointer = mid_idx + 1

    return -1
