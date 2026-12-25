"""Week 1, Thursday: evening train practice (offline). Python group C + bucket sort.

How to use:
1. Write each function from what you learned this morning. No peeking.
2. Run:  python3 week1_thu.py
3. Time box: retry 15 min, chunks 10, flatten 10, bucket sort 20, climb_stairs 5.
"""
import functools
import types
from collections import Counter
from functools import cache
from itertools import islice


# ---------------------------------------------------------------------------
# 1. retry(times) - a decorator that takes an argument
# Call the wrapped function up to `times` attempts in total. If an attempt
# raises an exception, try again. If every attempt fails, re-raise the last
# exception. The decorated function must keep its original __name__.
#
# Why three nested functions? @retry(3) runs as retry(3)(func): the outer one takes
#   the setting, the middle takes the function, and the wrapper runs on each call.
# What does functools.wraps do here? Keeps func's __name__, docstring and signature
#   (via __wrapped__), so logs, pytest and FastAPI see the real function.
# ---------------------------------------------------------------------------
def retry(times: int):      # 1. the setting
    def decorator(func):    # 2. the function
        @functools.wraps(func)
        def wrapper(*args, **kwargs):   # 3. each call
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception:
                    if attempt == times - 1:    # this was the last attempt
                        raise   # re-raise the original error
                    # otherwise, do nothing: the loop moves on to the next attempt
        return wrapper
    return decorator

def test_retry():
    calls = {"n": 0}

    @retry(3)
    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise ValueError("not yet")
        return "ok"

    assert flaky() == "ok"
    assert calls["n"] == 3
    assert flaky.__name__ == "flaky"

    fails = {"n": 0}

    @retry(2)
    def always_fails():
        fails["n"] += 1
        raise ValueError("nope")

    try:
        always_fails()
        raise AssertionError("should have raised ValueError")
    except ValueError:
        pass
    assert fails["n"] == 2


# ---------------------------------------------------------------------------
# 2. chunks(iterable, n) - a generator
# Yield lists of n items at a time; the last list may be shorter. It must
# work on any iterable, including an iterator (so no len() or slicing).
#
# Why a generator instead of returning a list? It's lazy: only one chunk is in
#   memory at a time, and it works on any iterable, even an infinite stream.
# ---------------------------------------------------------------------------
def chunks(iterable, n: int):
    it = iter(iterable)
    while True:
        batch = list(islice(it, n))
        if not batch:
            return
        yield batch


def test_chunks():
    g = chunks([1, 2, 3, 4, 5], 2)
    assert isinstance(g, types.GeneratorType)
    assert list(g) == [[1, 2], [3, 4], [5]]
    assert list(chunks(iter(range(4)), 2)) == [[0, 1], [2, 3]]
    assert list(chunks([], 3)) == []


# ---------------------------------------------------------------------------
# 3. flatten(nested) - a recursive generator
# Yield every non-list item from an arbitrarily nested list, in order.
# Use `yield from`.
# ---------------------------------------------------------------------------
def flatten(nested: list):
    for x in nested:
        if isinstance(x, list):
            yield from flatten(x)
        else:
            yield x

def test_flatten():
    g = flatten([1, [2, [3, 4]], [], 5])
    assert isinstance(g, types.GeneratorType)
    assert list(g) == [1, 2, 3, 4, 5]
    assert list(flatten([])) == []
    assert list(flatten([[[7]]])) == [7]

"""
Complexity: O(N) time, where N is the total number of items, since each is visited once.
O(D) extra space for the recursion, where D is the deepest nesting level.

Follow-ups interviewers ask at mid-level:
1. Very deep nesting: Python's recursion limit is about 1,000, so 10,000 levels of nesting
raises a RecursionError. The fix is an explicit stack of iterators:

def flatten_iter(nested):
    stack = [iter(nested)]
    while stack:
        for x in stack[-1]:
            if isinstance(x, list):
                stack.append(iter(x))   # go deeper; resume the parent later
                break
            yield x
        else:   # same indentation as `for`; runs only if the loop finished without break
            stack.pop()

Each iterator remembers its position, so after a sublist finishes, the parent
continues where it left off.

2. Generalizing beyond lists: if you check for any iterable, exclude str and bytes. A one-character
string iterates into itself, so the recursion never ends.

3. LC 341 (Flatten Nested List Iterator) is the interview version of this problem, and it uses
the same stack-of-iterators idea.

Here's flatten_iter([1, [2, 3], 4]), where A = iter([1, [2, 3], 4]) and B = iter([2, 3]):
stack [A]   x = 1   yield 1
stack [A]   x = [2, 3] push B, break (else skipped)
stack [A,B] x = 2 yield 2
stack [A,B] x = 3 yield 3
stack [A,B] B empty no break, so else: pop B
stack [A]   x = 4 A resumes after [2,3]; yield 4
stack [A] A empty pop A; stack empty, done
output: 1, 2, 3, 4
"""

# ---------------------------------------------------------------------------
# 4. LC 347 - Top K Frequent Elements, bucket sort version, FROM MEMORY
# Reread the bucket sort solution this morning; write it here tonight.
#
# Target: O(n) time.
# Pattern: Bucket sort by frequency (counts are bounded by n)
# Approach: Count with Counter. Make len(nums) + 1 buckets, where buckets[c]
#   holds the numbers that appear c times. Walk the buckets from the highest
#   count down, adding numbers to result, and return as soon as len(result) == k.
# Complexity (time, space): O(n) time (count, bucket, scan); O(n) space for the counter and buckets.
# ---------------------------------------------------------------------------
def top_k_frequent_bucket(nums: list[int], k: int) -> list[int]:
    counter = Counter(nums)
    buckets = [[] for _ in range(len(nums) + 1)]

    for num, count in counter.items():
        buckets[count].append(num)

    result = []
    for i in range(len(buckets) - 1, 0, -1):
        result.extend(buckets[i])
        if len(result) >= k:
            return result[:k]
    return result

def test_top_k_frequent_bucket():
    assert sorted(top_k_frequent_bucket([7, 7, 7, 3, 3, 9], 2)) == [3, 7]
    assert sorted(top_k_frequent_bucket([5], 1)) == [5]
    assert sorted(top_k_frequent_bucket([-1, -1, 2, 2, 2, 0], 2)) == [-1, 2]
    assert sorted(top_k_frequent_bucket([1, 1, 1], 1)) == [1]


# ---------------------------------------------------------------------------
# 5. Bonus: LC 70 - Climbing Stairs, with @functools.cache
# You can climb 1 or 2 steps at a time. How many distinct ways to reach
# step n? Write it recursively and memoize it with one decorator line.
# ---------------------------------------------------------------------------
@cache
def climb_stairs(n: int) -> int:
    if n <= 2:
        return n
    return climb_stairs(n - 1) + climb_stairs(n - 2)

def test_climb_stairs():
    assert climb_stairs(1) == 1
    assert climb_stairs(2) == 2
    assert climb_stairs(5) == 8
    assert climb_stairs(40) == 165580141   # finishes instantly only if memoized

"""
Complexity: O(n) time, since each step is computed once; O(n) space for the cache
plus the recursion stack.

Follow-up: "Can you do it in O(1) space?" Each step needs only the previous two,
so keep two variables instead of a cache. No recursion, so no recursion limit:

def climb_stairs_bottom_up(n: int) -> int:
    if n <= 2:
        return n
    prev, curr = 1, 2                    # ways(1), ways(2)
    for _ in range(3, n + 1):
        prev, curr = curr, prev + curr   # slide the window forward
    return curr

What to say: "Ways to reach step n is ways(n - 1) plus ways(n - 2), because the
last move is either 1 or 2 steps. That's Fibonacci. Memoized recursion is O(n)
time and space; bottom-up with two variables is O(n) time and O(1) space and
avoids the recursion limit."
"""


if __name__ == "__main__":
    for test in [test_retry, test_chunks, test_flatten,
                 test_top_k_frequent_bucket, test_climb_stairs]:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except Exception as e:
            print(f"FAIL  {test.__name__}: {type(e).__name__} {e}")
