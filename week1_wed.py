"""Week 1, Wednesday: evening train practice (offline). Pattern: Two Pointers.

How to use:
1. Fill in Pattern, Approach and Complexity BEFORE coding.
2. Write the function.
3. Run:  python3 week1_wed.py
4. At home, submit on LeetCode: 167, 11, 15. (LC 42 goes to Saturday's timed set.)

Time box: 167 = 10 min, 11 = 20 min, 15 = 30 min.
"""


# ---------------------------------------------------------------------------
# LC 167 - Two Sum II (sorted input) - warm-up
# The list is sorted in non-decreasing order. Return the 1-based indices
# [i, j] with i < j of the two numbers that add up to target. Exactly one
# answer exists. Use O(1) extra space (no hash map this time).
#
# Target: O(n) time, O(1) space.
# Pattern: Two pointers from opposite ends (sorted input)
# Approach: l = 0, r = len(nums) - 1. While l < r, s = nums[l] + nums[r].
#   s == target: return [l + 1, r + 1] (1-based).
#   s < target: l += 1, since nums[l] is too small even with the largest partner left.
#   s > target: r -= 1, since nums[r] is too big even with the smallest partner left.
# Complexity (time, space): TC O(n), since each step moves one pointer, at most n - 1 steps. SC O(1): just two indices.
# ---------------------------------------------------------------------------
def two_sum_sorted(nums: list[int], target: int) -> list[int]:
    l = 0
    r = len(nums) - 1

    while l < r:
        current_sum = nums[l] + nums[r]

        if current_sum == target:
            return [l + 1, r + 1]
        elif current_sum < target:
            l += 1
        else:
            r -= 1

    return [-1, -1]


def test_two_sum_sorted():
    assert two_sum_sorted([2, 3, 7, 11], 10) == [2, 3]
    assert two_sum_sorted([-3, -1, 0, 4], -4) == [1, 2]
    assert two_sum_sorted([5, 5], 10) == [1, 2]
    assert two_sum_sorted([1, 2, 6, 9, 14], 11) == [2, 4]


# ---------------------------------------------------------------------------
# LC 11 - Container With Most Water
# heights[i] is the height of a vertical line at position i. Pick two lines
# i < j. The water they hold is (j - i) * min(heights[i], heights[j]).
# Return the largest amount any pair can hold.
#
# Target: O(n) time, O(1) space.
# Pattern: Two pointers from opposite ends (greedy: discard the shorter line)
# Approach: left = 0, right = len(heights) - 1, best = 0. While left < right:
#   area = (right - left) * min(heights[left], heights[right]); best = max(best, area).
#   Move the pointer at the shorter line inward (on a tie, move either).
# Why it's safe to move the pointer you move: the shorter line caps the height of
#   every container it's part of. Pairing it with any line closer in gives less
#   width and no more height, so it can never beat the area just measured. Discard it.
#   Moving the taller line instead can't help: width shrinks, height stays capped.
# Complexity (time, space): TC O(n), since each step discards one line (n - 1 steps).
#   SC O(1), two indices and a running max.
#   What to say: I start with the widest container and move inward. The area is
#       limited by the shorter line, and any other container using that line would be
#       narrower and no taller, so I can discard it and move that pointer. Each step
#       drops one line, so it's O(n) time and O(1) space.
# ---------------------------------------------------------------------------
def max_area(heights: list[int]) -> int:
    left = 0
    right = len(heights) - 1
    best = 0

    while left < right:
        area = (right - left) * min(heights[left], heights[right])
        best = max(best, area)

        if heights[left] < heights[right]:
            left += 1
        else:
            right -= 1

    return best


def test_max_area():
    assert max_area([2, 1, 4, 3]) == 6
    assert max_area([1, 1]) == 1
    assert max_area([5, 2, 6, 2, 5]) == 20
    assert max_area([3, 9, 3, 4, 7, 2, 12, 6]) == 45


# ---------------------------------------------------------------------------
# LC 15 - 3Sum
# Return every unique triplet [a, b, c] from nums with a + b + c == 0.
# No duplicate triplets in the answer. Triplets and their order don't matter.
#
# Target: O(n^2) time.
# Pattern: Sort + two pointers (fix one number, then Two Sum II on the rest)
# Approach: Sort nums. For i up to n - 3:
#   skip if i > 0 and nums[i] == nums[i - 1] (same first number, same triplets);
#   break if nums[i] > 0 (everything after it is positive, so no sum hits 0).
#   j = i + 1, k = n - 1. While j < k, s = nums[i] + nums[j] + nums[k]:
#       s < 0: j += 1 (need a bigger sum). s > 0: k -= 1 (need a smaller sum).
#       s == 0: record it, step j past copies of nums[j] and k past copies of
#       nums[k], then move both inward.
# How you skip duplicates: after sorting, equal values sit next to each other,
#   so skip a repeated nums[i], and after a match skip repeats at j and at k.
#   i > 0 matters because nums[-1] wraps to the last element in Python.
# Edge case: fewer than 3 numbers returns [] (the loop range is empty).
# Complexity (time, space): TC O(n^2): O(n log n) to sort, plus n passes of O(n).
#   O(1) extra space besides the output (Python's sort itself can use O(n)).
# ---------------------------------------------------------------------------
def three_sum(nums: list[int]) -> list[list[int]]:
    n = len(nums)
    if n < 3:
        return []

    nums.sort()
    result = []

    for i in range(n - 2):
        if i > 0 and nums[i] == nums[i - 1]:
            continue
        if nums[i] > 0:
            break

        j = i + 1
        k = n - 1

        while j < k:
            current_sum = nums[i] + nums[j] + nums[k]

            if current_sum < 0:
                j += 1
            elif current_sum > 0:
                k -= 1
            else:
                result.append([nums[i], nums[j], nums[k]])
                while j < k and nums[j] == nums[j + 1]:
                    j += 1
                while j < k and nums[k] == nums[k - 1]:
                    k -= 1
                j += 1
                k -= 1

    return result

def _norm(triplets):
    return sorted(sorted(t) for t in triplets)


def test_three_sum():
    assert _norm(three_sum([-2, 0, 1, 1, 2])) == [[-2, 0, 2], [-2, 1, 1]]
    assert _norm(three_sum([0, 0, 0, 0])) == [[0, 0, 0]]
    assert _norm(three_sum([1, 2, 3])) == []
    assert _norm(three_sum([-1, -1, 2, -4, 3, 1])) == [[-4, 1, 3], [-1, -1, 2]]
    assert _norm(three_sum([-1, 0, 1])) == [[-1, 0, 1]]          # last valid i (off-by-one check)
    assert _norm(three_sum([-5, -1, 0, 1])) == [[-1, 0, 1]]      # triplet made of the last three numbers


# ---------------------------------------------------------------------------
# LC 42 - Trapping Rain Water
# heights[i] is the height of a bar of width 1. After rain, how much water
# is trapped between the bars in total?
#
# Target: O(n) time, O(1) space.
# Pattern: Two pointers from both ends, tracking the tallest bar seen from each side
# Approach: left = 0, right = n - 1, left_max = right_max = 0, total = 0.
#   While left < right:
#       If heights[left] < heights[right], the left side is the limit:
#           if heights[left] <= left_max, add left_max - heights[left] to total;
#           else update left_max = heights[left]. Then left += 1.
#       Else, do the same on the right side with right_max; then right -= 1.
#   Return total.
# Why it's safe: water at i = min(tallest bar on its left, tallest on its right) - heights[i].
#   When heights[left] < heights[right], the right side already has a bar at least
#   heights[right] tall, so the smaller bound for `left` is left_max, which we know
#   exactly. We can finalize the water at `left` without seeing the rest of the array.
# Complexity (time, space): O(n) time (one pass, each bar visited once); O(1) space (four variables).
# ---------------------------------------------------------------------------
def trap(heights: list[int]) -> int:
    left = 0
    right = len(heights) - 1
    left_max = 0
    right_max = 0
    total = 0

    while left < right:
        if heights[left] < heights[right]:
            if heights[left] < left_max:
                total += left_max - heights[left]
            else:
                left_max = heights[left]
            left += 1
        else:
            if heights[right] < right_max:
                total += right_max - heights[right]
            else:
                right_max = heights[right]
            right -= 1

    return total

def test_trap():
    assert trap([3, 0, 2, 0, 4]) == 7
    assert trap([2, 0, 2]) == 2
    assert trap([1, 2, 3]) == 0
    assert trap([5, 1, 3, 0, 2, 6]) == 14


if __name__ == "__main__":
    for test in [test_two_sum_sorted, test_max_area, test_three_sum, test_trap]:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except Exception as e:
            print(f"FAIL  {test.__name__}: {type(e).__name__} {e}")
