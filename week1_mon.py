"""Week 1, Monday: evening train practice (offline).

How to use:
1. For each problem, fill in the Approach and Complexity comments BEFORE coding.
2. Write the function.
3. Run:  python3 week1_mon.py
4. Tonight at home, submit on LeetCode: 1, 49, 347 (and 692 if you got to it).

Time box: 15-20 minutes per problem. If you're stuck at 20, write down
where you got stuck and move on. That goes in your miss log.
"""


# ---------------------------------------------------------------------------
# LC 1 - Two Sum
# Given a list of integers and a target, return the indices of the two
# numbers that add up to the target. Exactly one answer exists, and you
# can't use the same index twice. Return the two indices in any order.
#
# Target: O(n) time.
# Pattern: Hash map, complement lookup (one pass)
# Approach: Map each number seen so far to its index. For each number, check
#   whether target - number is already in the map; if so, return both indices.
#   Check before storing, so one index is never used twice.
# Complexity (time, space): TC: O(n) time (one pass, O(1) dict lookups); O(n) space for the map.
# ---------------------------------------------------------------------------
def two_sum(nums: list[int], target: int) -> list[int]:
    n = len(nums)
    number_indices_map = {}

    for i, x in enumerate(nums):    # cleaner than range(len(nums)) and nums[i]
        diff = target - nums[i]
        if diff in number_indices_map:
            return [number_indices_map[diff], i]
        number_indices_map[nums[i]] = i

    return []   # explicit, instead of silently returning None

def test_two_sum():
    assert sorted(two_sum([4, 8, 1, 6], 10)) == [0, 3]
    assert sorted(two_sum([5, 5], 10)) == [0, 1]
    assert sorted(two_sum([3, -2, 7], 1)) == [0, 1]
    assert sorted(two_sum([1, 3, 4, 2], 6)) == [2, 3]


# ---------------------------------------------------------------------------
# LC 49 - Group Anagrams
# Given a list of strings, group together the strings that are anagrams of
# each other (same letters, same counts, any order). Return the groups in
# any order. Duplicates stay in their group.
#
# Target: O(n * k) or O(n * k log k), where k is the longest string.
# Pattern: Hash map grouping by a canonical key (a signature shared by all anagrams)
# Approach: Anagrams have identical letter counts, so the counts are the key.
#   For each word, count letters in a list of 26 (index = ord(ch) - ord('a')),
#   convert it to a tuple so it can be a dict key (lists aren't hashable),
#   and append the word to groups[key], where groups = defaultdict(list).
#   Return list(groups.values()).
#   If the alphabet weren't fixed: key = "".join(sorted(word)), O(k log k) per word.
# Complexity (time, space): TC O(n * k): every character is visited once, plus O(26) per key.
# SC O(n * k): the groups store every string once, plus up to n keys of 26 ints.
# ---------------------------------------------------------------------------

from collections import defaultdict

def group_anagrams(strs: list[str]) -> list[list[str]]:
    anagrams_map = defaultdict(list)

    for string in strs:
        character_counter = [0] * 26
        for char in string:
            character_counter[ord(char)-ord('a')] += 1
        character_counter_tuple = tuple(character_counter)
        anagrams_map[character_counter_tuple].append(string)
    print(type(anagrams_map.values()))  # <class 'dict_values'>: a live view of the dict, not a list
    print(type(list(anagrams_map.values())))    # <class 'list'>: a real list that matches the return type
    return list(anagrams_map.values())
    """
    If the interviewer asks why you convert it:
    .values() returns a dict_values view, not a list. It can't be indexed, it changes if the 
    dict changes, and it can't be serialized to JSON. The signature promises list[list[str]],
    so I wrap it in list() to return a standalone list that callers can index and store.
    """

def _norm(groups):
    return sorted(sorted(g) for g in groups)


def test_group_anagrams():
    words = ["listen", "silent", "enlist", "google", "gogole",
             "cat", "act", "tac", "dog"]
    assert _norm(group_anagrams(words)) == _norm([
        ["listen", "silent", "enlist"],
        ["google", "gogole"],
        ["cat", "act", "tac"],
        ["dog"],
    ])
    assert _norm(group_anagrams([""])) == [[""]]
    assert _norm(group_anagrams(["ab", "ba", "ab"])) == [["ab", "ab", "ba"]]


# ---------------------------------------------------------------------------
# LC 347 - Top K Frequent Elements
# Given a list of integers and k, return the k numbers that appear most
# often, in any order. The answer is guaranteed to be unique.
#
# Target: better than O(n log n). Can you get O(n log k)? O(n)?
# Pattern: Top-k with a size-k min-heap (count, then heap)
# Approach: Count each number with Counter. Push (count, num) tuples onto a
#   min-heap; whenever it holds more than k items, pop the smallest count, so
#   the heap always keeps most frequent seen so far. Any order is
#   allowed, so return the nums left in the heap.
# Complexity (time, space): TC O(n + u log k), u = unique numbers <= n, so O(n log k) worst case.
#   Space O(u + k) = O(n) worst case, for the counter and the heap.
# ---------------------------------------------------------------------------
from collections import Counter
from heapq import heappush, heappop

def top_k_frequent(nums: list[int], k: int) -> list[int]:
    heap = []
    counter = Counter(nums)

    if k <= 0:
        return []

    for num, count in counter.items():
        heappush(heap, (count, num))
        if len(heap) > k:
            heappop(heap)

    result = []

    while heap:
        _, num = heappop(heap)
        result.append(num)
    return result

def test_top_k_frequent():
    assert sorted(top_k_frequent([7, 7, 7, 3, 3, 9], 2)) == [3, 7]
    assert sorted(top_k_frequent([5], 1)) == [5]
    assert sorted(top_k_frequent([-1, -1, 2, 2, 2, 0], 2)) == [-1, 2]


# ---------------------------------------------------------------------------
# LC 692 - Top K Frequent Words (do this one only if you have time)
# Given a list of words and k, return the k most frequent words, ordered by
# frequency from highest to lowest. Words with the same frequency are
# ordered alphabetically.
#
# Target: O(n log k).
# Pattern:
# Approach:
# Complexity (time, space):
# ---------------------------------------------------------------------------
def top_k_words(words: list[str], k: int) -> list[str]:
    ...


def test_top_k_words():
    words = ["api", "db", "api", "kafka", "db", "api", "cache"]
    assert top_k_words(words, 2) == ["api", "db"]
    assert top_k_words(words, 3) == ["api", "db", "cache"]
    assert top_k_words(["b", "a", "c", "b", "a"], 2) == ["a", "b"]


if __name__ == "__main__":
    for test in [test_two_sum, test_group_anagrams,
                 test_top_k_frequent, test_top_k_words]:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except Exception as e:
            print(f"FAIL  {test.__name__}: {type(e).__name__} {e}")
