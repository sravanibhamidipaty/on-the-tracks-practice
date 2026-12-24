"""Week 1, Monday: hashing and Top K. Reference notes with runnable tests.

Run:  python3 week1_mon.py
Every approach below has its own tests, so these notes can't quietly be wrong.
Practice from memory happens in blank files and quizzes, not here.
"""
import heapq
import random
from collections import Counter, defaultdict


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
# Complexity (time, space): TC O(n) (one pass, O(1) dict lookups); SC O(n) for the map.
# ---------------------------------------------------------------------------
def two_sum(nums: list[int], target: int) -> list[int]:
    number_indices_map = {}

    for i, x in enumerate(nums):    # cleaner than range(len(nums)) and nums[i]
        diff = target - x
        if diff in number_indices_map:
            return [number_indices_map[diff], i]
        number_indices_map[x] = i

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
#   SC O(n * k): the groups store every string once, plus up to n keys of 26 ints.
# ---------------------------------------------------------------------------
def group_anagrams(strs: list[str]) -> list[list[str]]:
    anagrams_map = defaultdict(list)

    for string in strs:
        character_counter = [0] * 26
        for char in string:
            character_counter[ord(char) - ord('a')] += 1
        character_counter_tuple = tuple(character_counter)
        anagrams_map[character_counter_tuple].append(string)

    # type(anagrams_map.values())        -> <class 'dict_values'>: a live view of the dict, not a list
    # type(list(anagrams_map.values()))  -> <class 'list'>: a real list that matches the return type
    #
    # If the interviewer asks why you convert it:
    #   .values() returns a dict_values view, not a list. It can't be indexed, it changes
    #   if the dict changes, and it can't be serialized to JSON. The signature promises
    #   list[list[str]], so I wrap it in list() to return a standalone list that callers
    #   can index and store.
    return list(anagrams_map.values())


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
#   the heap always keeps the k most frequent seen so far. Any order is
#   allowed, so return the nums left in the heap.
# Complexity (time, space): TC O(n + u log k), u = unique numbers <= n, so O(n log k) worst case.
#   SC O(u + k) = O(n) worst case, for the counter and the heap.
# Other approaches: bucket sort O(n) guaranteed; quickselect O(n) average, O(n^2) worst.
# ---------------------------------------------------------------------------
def top_k_frequent(nums: list[int], k: int) -> list[int]:
    heap = []
    counter = Counter(nums)

    if k <= 0:
        return []

    for num, count in counter.items():
        heapq.heappush(heap, (count, num))
        if len(heap) > k:
            heapq.heappop(heap)     # evict the least frequent of the top k + 1

    result = []
    while heap:
        _, num = heapq.heappop(heap)
        result.append(num)
    return result


def top_k_frequent_bucket(nums: list[int], k: int) -> list[int]:
    # O(n) time and space: a count can be at most n, so index buckets by count.
    counter = Counter(nums)
    buckets = [[] for _ in range(len(nums) + 1)]    # NOT [[]] * (n + 1): that shares one list
    for num, count in counter.items():
        buckets[count].append(num)

    result = []
    for count in range(len(buckets) - 1, 0, -1):    # highest count first
        for num in buckets[count]:
            result.append(num)
            if len(result) == k:
                return result
    return result


def top_k_frequent_quickselect(nums: list[int], k: int) -> list[int]:
    # O(n) average, O(n^2) worst case. Sort the unique values by count only as far
    # as needed, so the top k end up at unique[n - k:].
    counter = Counter(nums)
    unique = list(counter)
    n = len(unique)
    target = n - k

    def partition(lo: int, hi: int) -> int:
        pivot_idx = random.randint(lo, hi)          # a random pivot avoids the worst case
        unique[pivot_idx], unique[hi] = unique[hi], unique[pivot_idx]
        pivot_count = counter[unique[hi]]
        store = lo
        for i in range(lo, hi):
            if counter[unique[i]] < pivot_count:    # lower counts go left
                unique[store], unique[i] = unique[i], unique[store]
                store += 1
        unique[store], unique[hi] = unique[hi], unique[store]
        return store                                # the pivot's final position

    lo = 0
    hi = n - 1
    while lo < hi:
        p = partition(lo, hi)
        if p == target:
            break
        elif p < target:
            lo = p + 1
        else:
            hi = p - 1

    return unique[target:]


def test_top_k_frequent():
    for fn in [top_k_frequent, top_k_frequent_bucket, top_k_frequent_quickselect]:
        assert sorted(fn([7, 7, 7, 3, 3, 9], 2)) == [3, 7], fn.__name__
        assert sorted(fn([5], 1)) == [5], fn.__name__
        assert sorted(fn([-1, -1, 2, 2, 2, 0], 2)) == [-1, 2], fn.__name__
        assert sorted(fn([1, 1, 1], 1)) == [1], fn.__name__


# ---------------------------------------------------------------------------
# LC 692 - Top K Frequent Words
# Given a list of words and k, return the k most frequent words, ordered by
# frequency from highest to lowest. Words with the same frequency are
# ordered alphabetically.
#
# Target: O(n log k).
# Pattern: Count, then top-k with a heap (alphabetical tie-break)
# Approach (default): Counter, then heapify (-count, word) pairs and pop k.
#   -count flips only the count, so on equal counts the word still compares
#   ascending: exactly the tie-break we need.
# Complexity (time, space): TC O(n + k log u), SC O(u), with u = unique words.
#   k log u <= u log k when k <= u, so this meets the O(n log k) follow-up.
# Other approaches: sort baseline O(n + u log u); size-k heap with custom __lt__,
#   O(n + u log k) with an O(k) heap, for streams or huge vocabularies;
#   heapq.nsmallest one-liner; bucket sort + trie for O(n) (theory only).
# Trap: a size-k min-heap of plain (count, word) evicts the alphabetically
#   SMALLER word on a tie, which is the one to keep.
# What to say: "I count, then heapify (-count, word) and pop k, which is
#   O(n + k log n). If memory must be O(k), I'd keep a size-k min-heap whose
#   __lt__ evicts the lower count first, or on a tie, the later word."
# ---------------------------------------------------------------------------
def top_k_words(words: list[str], k: int) -> list[str]:
    cnt = Counter(words)
    heap = [(-count, word) for word, count in cnt.items()]
    heapq.heapify(heap)                                                 # O(u)
    return [heapq.heappop(heap)[1] for _ in range(min(k, len(heap)))]  # O(k log u)


class WordEntry:
    def __init__(self, count: int, word: str):
        self.count = count
        self.word = word

    def __lt__(self, other: "WordEntry") -> bool:  # "less than" means "worse, evict first"
        if self.count != other.count:
            return self.count < other.count         # fewer occurrences is worse
        return self.word > other.word               # on a tie, the later word is worse


def top_k_words_size_k(words: list[str], k: int) -> list[str]:
    cnt = Counter(words)
    heap = []
    for word, count in cnt.items():
        heapq.heappush(heap, WordEntry(count, word))
        if len(heap) > k:
            heapq.heappop(heap)                     # evict the worst of the top k + 1
    return [e.word for e in sorted(heap, key=lambda e: (-e.count, e.word))]


def top_k_words_sort(words: list[str], k: int) -> list[str]:
    cnt = Counter(words)
    return sorted(cnt, key=lambda w: (-cnt[w], w))[:k]


def top_k_words_nsmallest(words: list[str], k: int) -> list[str]:
    cnt = Counter(words)
    return heapq.nsmallest(k, cnt, key=lambda w: (-cnt[w], w))


def test_top_k_words():
    for fn in [top_k_words, top_k_words_size_k, top_k_words_sort, top_k_words_nsmallest]:
        words = ["api", "db", "api", "kafka", "db", "api", "cache"]
        assert fn(words, 2) == ["api", "db"], fn.__name__
        assert fn(words, 3) == ["api", "db", "cache"], fn.__name__
        assert fn(["b", "a", "c", "b", "a"], 2) == ["a", "b"], fn.__name__


"""
TOP K FREQUENT: LC 347 (numbers, any order) / LC 692 (words, ordered, alphabetical ties)

Always count first with Counter: O(n). u = number of unique items.

1. Sort baseline (say it, don't code it):
   sorted(cnt, key=lambda x: (-cnt[x], x))[:k]                        O(n + u log u)

2. Heapify all, pop k (the LC 692 default):
   heap = [(-c, w) for w, c in cnt.items()]; heapify; pop k times.   O(n + k log u)
   -count flips only the count; the word stays ascending, which is the right tie-break.

3. Size-k min-heap (the LC 347 default; LC 692 when memory must be O(k)):
   push; pop if len > k. The root is the worst of the top k.   O(n + u log k), heap O(k)
   LC 692 needs __lt__: fewer counts is worse; on equal counts, the larger word is worse.
   TRAP: plain (count, word) tuples evict the smaller word on a tie, the one to keep.

4. Bucket sort (LC 347): buckets[count], read from the top.     O(n) guaranteed
   Build buckets with [[] for _ in range(n + 1)], NEVER [[]] * (n + 1).

5. Quickselect (LC 347): partition the unique values by count; target index n - k.
   O(n) on average, O(n^2) worst case; use a random pivot.

6. heapq.nsmallest(k, cnt, key=lambda w: (-cnt[w], w)): approach 3 in one line.

Which is faster? For small k, heapify-all wins on time; the size-k heap wins on
heap memory. Both need O(u) for the counts.
"""


if __name__ == "__main__":
    for test in [test_two_sum, test_group_anagrams,
                 test_top_k_frequent, test_top_k_words]:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except Exception as e:
            print(f"FAIL  {test.__name__}: {type(e).__name__} {e}")
