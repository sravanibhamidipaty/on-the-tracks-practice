"""
WEEK 2 MONDAY: modulo + prefix sums, plus last night's mock problems
(offline train kit; run it with: python week2_mon.py)

MORNING TRAIN (learn, about 60 min)
  Part A  Modulo notes, read slowly (10 min)
  Part B  12 predict-the-output drills: type your predictions, then run (10 min)
  Part C  Mock problem 1 from memory, plus mock questions M1-M6 (10 min)
  Part D  Prefix sums: LC 560, then LC 974 (30 min)

EVENING TRAIN (practice, about 60 min)
  Part E  LC 523, LC 1497 (20 min)
  Part F  Mock problem 2 clean, mock questions M7-M10, LC 213, LC 740 (30 min)
  Part G  Review of earlier misses (10 min)

Write your answers to the M and R questions as comments under each one.
Answers are at the very bottom. Scroll there only after you've written yours.
"""

import math
import random
from collections import Counter, defaultdict


# =============================================================================
# PART A: MODULO NOTES
# =============================================================================
#
# 1. In Python, a % k takes the sign of k. With k > 0 the result is in [0, k-1].
#        -7 % 3 == 2      because -7 == 3 * (-3) + 2
#    In Java, C++, JavaScript and Go, the result takes the sign of a.
#        -7 % 3 == -1     (Java)
#    Java fix:   ((a % k) + k) % k
#    Python fix: nothing, as long as k > 0.
#    WHAT TO SAY: "Python's % already returns a value in [0, k), so negative
#    numbers are handled. In Java I'd normalize with ((a % k) + k) % k."
#
# 2. // floors toward negative infinity, and it always matches %:
#        a == (a // k) * k + (a % k)
#        -7 // 2 == -4,  but  int(-7 / 2) == -3   (int() truncates toward 0)
#        divmod(-7, 3) == (-3, 2)
#        math.fmod(-7, 3) == -1.0                 (C-style: sign of a)
#
# 3. Precedence: % sits with * / //, ABOVE + and -.
#        a + b % k      means  a + (b % k)       -> write (a + b) % k
#        x % 10**9 + 7  means  (x % 10**9) + 7   -> use MOD = 10**9 + 7
#    Unary minus sits above %, but below **:
#        -num % k  means  (-num) % k
#        -2 ** 2   means  -(2 ** 2) == -4
#
# 4. Complement of remainder r (the r2 with (r + r2) % k == 0):
#        (-r) % k   or   (k - r) % k   or simply   -num % k
#    k - r alone is WRONG when r == 0: it gives k, which is never a remainder.
#
# 5. Why we can store remainders instead of whole sums:
#        (a + b) % k == ((a % k) + (b % k)) % k      (same for - and *)
#        (a - b) % k == 0   <=>   a % k == b % k      <-- the prefix-sum trick
#    pow(a, b, m) is fast modular exponentiation.
#
# 6. Ask the interviewer: k == 0 (ZeroDivisionError)? k < 0? negative nums?
#    Divisible by k is the same as divisible by abs(k), so k = abs(k) is safe.


# =============================================================================
# PART B: PREDICT THE OUTPUT
# Type each prediction as a string, exactly as Python would print it:
#   "2", "-1.0", "(-3, 2)", "[0, 1]", "True", or "ZeroDivisionError"
# =============================================================================

DRILLS = [
    "-7 % 3",
    "7 % -3",
    "-7 // 2",
    "int(-7 / 2)",
    "divmod(-7, 3)",
    "3 + 4 % 3",
    "-1 % 10**9 + 7",
    "-2 ** 2",
    "-2 % 5 == -(2 % 5)",
    "math.fmod(-7, 3)",
    "[x % 3 for x in [-3, -2, -1, 0, 1, 2]]",
    "5 % 0",
]

MY_ANSWERS = [
    "2",  # -7 % 3
    "-2",  # 7 % -3
    "-4",  # -7 // 2
    "-3",  # int(-7 / 2)
    "(-3, 2)",  # divmod(-7, 3)
    "4",  # 3 + 4 % 3
    "1000000006",  # -1 % 10**9 + 7
    "-4",  # -2 ** 2
    "False",  # -2 % 5 == -(2 % 5)
    "-1.0",  # math.fmod(-7, 3)
    "[0, 1, 2, 0, 1, 2]",  # [x % 3 for x in [-3, -2, -1, 0, 1, 2]]
    "ZeroDivisionError",  # 5 % 0
]


# =============================================================================
# PART C: MOCK PROBLEM 1 (from memory, no peeking at last night's pad)
# Count pairs (i, j) with i < j where (nums[i] + nums[j]) % k == 0.
# nums can be positive, negative or 0; -10**6 <= nums[i] <= 10**6.
# Source: HackerRank "Divisible Sum Pairs"; LC 1010 is the k = 60 version.
# Target: O(n) time, one pass, a counter of remainders seen so far.
# =============================================================================

def count_pairs_divisible(nums: list[int], k: int) -> int:
    pair_counter = {}   # pairs: NO seed
    result = 0

    for num in nums:
        result += pair_counter.get(-num % k, 0) # complement
        remainder = num % k
        pair_counter[remainder] = pair_counter.get(remainder, 0) + 1

    return result


# M1. Your pad's problem comment said: nums[i] + nums[j] % k == 0
#     What does Python actually compute there, and how do you fix it?
#     Python reads it as nums[i] + (nums[j] % k), because % binds tighter than +. The fix is (nums[i] + nums[j]) % k == 0.
# M2. Your pad listed 3 pairs for nums = [1, 2, 3, 4, 5], k = 2.
#     How many are there really? Which one was missing?
#     4 pairs: (1,3), (1,5), (2,4), (3,5). I missed (3,5). Check: 3 odd numbers give 3 pairs, 2 even give 1.
# M3. Is the "0 if remainder == 0 else ..." branch needed? Write the
#     complement in one expression.
#     Not needed. (k - r) % k already gives 0 when r is 0, because k % k is 0. In one expression:
#     complement = -num % k.
# M4. You wrote O(n) space. Give a tighter bound and say why.
#     O(min(n,k)). Remainders only take k values, 0 to k-1, and each number adds at most one new key, so the counter
#     has at most min(n,k) entries.
# M5. What should happen when k == 0? When k is negative?
#     k == 0: "divisible by 0" isn't defined. Ask first, then raise ValueError("k must be non-zero")
#     up front instead of letting num % 0 fail.
#     Negative k: divisible by k is the same as divisible by abs(k), so set k = abs(k). Python's % would
#     also work, since both remainders keep k's sign.


# =============================================================================
# PART D: PREFIX SUMS (Week 2 plan)
# =============================================================================
#
# THE PATTERN: sum(nums[i+1 .. j]) == prefix[j] - prefix[i]
# Walk once, keep a running prefix sum, and look up "the earlier prefix I need"
# in a hash map. Exactly like Two Sum, but on prefix sums.
# Seed the map with {0: 1}: the empty prefix, so subarrays starting at index 0
# get counted.
#
# RULES FROM TODAY
#   Pairs ADD (a + b): look up the missing piece. k - num, or -num % k. NO seed.
#   Subarrays SUBTRACT (prefix[j] - prefix[i]): look up prefix - k, or the SAME prefix % k.
#   Pair vs subarray = contiguity: a pair can skip elements, a subarray can't.
#   Seeds: "how many" -> {0: 1} (LC 560, 930, 1248, 974); "how long" -> {0: -1} (LC 523, 525).
#   Sliding window fails with negatives: the sum isn't monotonic, so you can't tell
#   whether to grow or shrink. It works for all-positive input (LC 209, 713).
#
# LC 560 Subarray Sum Equals K (count subarrays with sum == k)
#   Steps: prefix += num; answer += seen[prefix - k]; seen[prefix] += 1
#   Why not sliding window? Negatives break "grow right, shrink left".
#
# LC 974 Subarray Sums Divisible by K
#   (prefix[j] - prefix[i]) % k == 0  <=>  prefix[j] % k == prefix[i] % k
#   So count EQUAL remainders: answer += seen[prefix % k]; seen[prefix % k] += 1
#   Seed {0: 1} again.
#   Dry run: nums = [4, 5, 0, -2, -3, 1], k = 5
#     prefix:     4  9  9  7  4  5
#     prefix % 5: 4  4  4  2  4  0
#     added:      0  1  2  0  3  1   -> total 7
#   Java trap: a negative prefix gives a negative remainder, so normalize it.

def subarray_sum(nums: list[int], k: int) -> int:
    """LC 560"""
    prefix_map = {0:1}
    result = 0
    current_sum = 0

    for num in nums:
        current_sum += num
        result += prefix_map.get(current_sum-k, 0)
        prefix_map[current_sum] = prefix_map.get(current_sum, 0) + 1

    return result


def subarrays_div_by_k(nums: list[int], k: int) -> int:
    """LC 974"""
    remainder_map = {0: 1}
    current_sum = 0
    result = 0

    for num in nums:
        current_sum += num
        r = current_sum % k
        result += remainder_map.get(r, 0)   # SAME remainder
        remainder_map[r] = remainder_map.get(r, 0) + 1

    return result
# Space: O(min(n, k)), since remainders are 0..k-1 and each prefix adds at most one key.


# =============================================================================
# PART E: EVENING, MORE MODULO
# =============================================================================
#
# LC 523 Continuous Subarray Sum: is there a subarray of LENGTH >= 2 whose
#   sum is a multiple of k?
#   Store the FIRST index of each prefix remainder (never overwrite it).
#   Seed {0: -1}. When a remainder repeats at i: True if i - first[rem] >= 2.
#   Trap: [1, 0], k = 2 -> False (the only repeat is 1 apart).
#   Why never overwrite: the earliest index gives the longest subarray. Overwriting
#   breaks [5, 0, 0, 0], k = 3: every check is 1 apart, so it returns False.
#
# LC 1497 Check If Array Pairs Are Divisible by k: n is even; can EVERY
#   element be put in a pair whose sum is divisible by k?
#   Count remainders. count[0] must be even. For each r in 1..k-1,
#   count[r] must equal count[k - r]. If k is even, r == k // 2 pairs with
#   itself, so that count must be even.
#   Find the cases by mapping who pairs with whom, e.g. k = 6:
#     0<->0 (even), 1<->5 (match), 2<->4 (match), 3<->3 (even). Odd k has no middle.
#   Negatives are in the tests. (This is the problem where Java solutions
#   break without the normalize.)

def check_subarray_sum(nums: list[int], k: int) -> bool:
    """LC 523"""
    first = {0: -1}
    prefix = 0
    for j, num in enumerate(nums):
        prefix += num
        r = prefix % k
        if r in first:
            if j - first[r] >= 2:
                return True
        else:
            first[r] = j

    return False


def can_arrange(arr: list[int], k: int) -> bool:
    """LC 1497"""
    count = {}
    for num in arr:
        r = num % k
        count[r] = count.get(r, 0) + 1

    # 1. Multiples of k (remainder 0) can only pair with each other,
    #   so that bucket needs an even count.
    if count.get(0, 0) % 2 != 0:
        return False

    for r in range(1, k):
        if r == k - r:
            # 3. Middle bucket (only when k is even, r = k // 2):
            #    these pair with EACH OTHER, so the count must be even.
            if count.get(r, 0) % 2 != 0:
                return False
        elif count.get(r, 0) != count.get(k - r, 0):
            # 2. Every r needs a partner k - r, so the counts must match.
            return False

    return True


# =============================================================================
# PART F: MOCK PROBLEM 2 = LC 198 House Robber
# Two versions: O(1) space with prev1/prev2 (your pad; needs no special cases),
# or the dp array below (O(n) space), which you need to rebuild WHICH servers.
# dp array: the len == 1 guard is required (dp[1] reads caps[1]); len == 2 isn't.
# =============================================================================

def max_drain(caps: list[int]) -> int:
    if not caps:
        return 0
    if len(caps) == 1:
        return caps[0]

    n = len(caps)
    dp = [0] * n
    dp[0] = caps[0] # one server: drain it
    dp[1] = max(caps[0], caps[1])   # two servers: the bigger one

    for i in range(2, n):
        dp[i] = max(dp[i-1],    # skip server i
                    dp[i-2]+caps[i]) # drain i, so skip i - 1

    return dp[-1]

# M7. Say the recurrence out loud. What do prev1 and prev2 mean in words?
#
# M8. What if caps can contain negative numbers? Does your code still work?
#     The prev1/prev2 version does: it starts from 0 and skipping is always allowed,
#     so a negative server is never taken. This dp-array version does NOT: [-5]
#     returns -5 (best is 0, drain nothing). Fix: dp[0] = max(0, caps[0]),
#     dp[1] = max(dp[0], caps[1]), and return max(0, caps[0]) for one server.
# M9. (Asked at Goldman Sachs) Return WHICH servers to drain, not just the
#     total. What do you need to store, and how do you rebuild the choice?
#
# M10. Time and space of your loop? Of the version that returns the servers?

def max_drain_with_servers(caps: list[int]) -> tuple[int, list[int]]:
    """M9 follow-up (optional): return (total, sorted indices drained)."""
    if not caps:
        return 0, []
    if len(caps) == 1:
        return caps[0], [0]

    n = len(caps)
    dp = [0] * n
    dp[0] = caps[0]
    dp[1] = max(caps[0], caps[1])

    for i in range(2, n):
        dp[i] = max(dp[i-1], dp[i-2]+caps[i])

    servers = []
    i = n-1
    while i >= 0:
        if i >= 1 and dp[i] == dp[i-1]: # skipping i was as good
            i -= 1
        else:
            servers.append(i)
            i -= 2
    return dp[-1], servers[::-1]


# LC 213 House Robber II: the servers form a CIRCLE (first and last touch).
#   Hint: you can't take both ends, so run the line version twice.

def max_drain_circle(caps: list[int]) -> int:
    if len(caps) == 1:
        return caps[0]      # without this, [5] -> both slices empty -> 0
    return max(max_drain(caps[1:]),     # skip the first server
               max_drain(caps[:-1]))    # skip the last server


# LC 740 Delete and Earn (optional): taking value v deletes every v-1 and v+1.
#   Taking one v deletes all v-1 and v+1, so take EVERY copy: earns v * count[v].
#   Neighboring values conflict like neighboring servers -> House Robber over values.
#   Follow-up: values up to 10**9 but few of them -> sort distinct values; a gap > 1
#   means no conflict.

def delete_and_earn(nums: list[int]) -> int:
    if not nums:
        return 0
    count = Counter(nums)
    points = [v * count[v] for v in range(max(nums) + 1)]
    return max_drain(points)
# Time O(n + m), space O(m), where m = max(nums).


# =============================================================================
# PART G: REVIEW OF EARLIER MISSES
# =============================================================================

# Owed since Thursday: climb stairs taking 1, 2 OR 3 steps at a time.
def climb_stairs_123(n: int) -> int:
    if n <= 1:
        return 1
    if n == 2:
        return 2
    prev1 = 1
    prev2 = 1
    prev3 = 2
    for _ in range(3, n+1):
        best = prev1 + prev2 + prev3
        prev1 = prev2
        prev2 = prev3
        prev3 = best
    return prev3


# R1. BFS on an m x n grid: time and space, and WHY?
#     Time O(m*n): each cell is enqueued at most once (mark visited on PUSH), and each
#     does 4 neighbor checks. Space O(m*n): the visited set plus the queue, which can
#     hold every cell (multi-source BFS, e.g. every orange rotten at the start).
# R2. LC 56 Merge Intervals: the current start gets compared with what?
#     After sorting by start, I compare each start with the end of the last interval in my result,
#     since that one may have absorbed earlier intervals. If start <= that end, I extend it with max(ends).
#     Otherwise, I append a new interval.
# R3. LC 322 Coin Change: base case and recurrence?
#     dp[0] = 0 (amount 0 needs 0 coins); everything else starts at inf.
#     dp[a] = min(dp[a], dp[a - coin] + 1) for every coin <= a.
#     Return dp[amount] if it's not inf, else -1. O(amount * coins) time, O(amount) space.
# R4. LC 994 Rotting Oranges: why do ALL rotten oranges go in the queue
#     before the BFS starts?
#     They all spread at minute 0, at the same time. Multi-source BFS: BFS levels are
#     minutes, and each fresh orange is reached by its NEAREST rotten one, in one O(m*n)
#     pass. One source at a time breaks [2, 1, 1, 1, 2]: it says 3 minutes, but it's 2.


# =============================================================================
# TESTS (don't edit below; scroll to the bottom only for answers)
# =============================================================================

def _brute_pairs(nums, k):
    return sum(1 for i in range(len(nums)) for j in range(i + 1, len(nums))
               if (nums[i] + nums[j]) % k == 0)


def test_drills():
    blanks = 0
    wrong = []
    for expr, mine in zip(DRILLS, MY_ANSWERS):
        try:
            actual = repr(eval(expr))
        except Exception as e:
            actual = type(e).__name__
        if not mine.strip():
            blanks += 1
        elif mine.replace(" ", "") != actual.replace(" ", ""):
            wrong.append(f"{expr!r}: you said {mine}, Python says {actual}")
    if blanks:
        raise NotImplementedError
    assert not wrong, "\n      " + "\n      ".join(wrong)


def test_count_pairs_divisible():
    assert count_pairs_divisible([1, 2, 3, 3], 3) == 2
    assert count_pairs_divisible([1, 2, 3, 4, 5], 2) == 4
    assert count_pairs_divisible([-1, 1, -2, 2], 3) == 4
    assert count_pairs_divisible([], 5) == 0
    assert count_pairs_divisible([0, 0, 0], 7) == 3
    assert count_pairs_divisible([10**6, -10**6], 1) == 1
    rng = random.Random(7)
    for _ in range(300):
        nums = [rng.randint(-20, 20) for _ in range(rng.randint(0, 12))]
        k = rng.randint(1, 9)
        assert count_pairs_divisible(nums, k) == _brute_pairs(nums, k), (nums, k)


def test_subarray_sum():
    assert subarray_sum([1, 1, 1], 2) == 2
    assert subarray_sum([1, 2, 3], 3) == 2
    assert subarray_sum([1, -1, 0], 0) == 3
    assert subarray_sum([], 0) == 0


def test_subarrays_div_by_k():
    assert subarrays_div_by_k([4, 5, 0, -2, -3, 1], 5) == 7
    assert subarrays_div_by_k([5], 9) == 0
    assert subarrays_div_by_k([-1, 2, 9], 2) == 2


def test_check_subarray_sum():
    assert check_subarray_sum([23, 2, 4, 6, 7], 6) is True
    assert check_subarray_sum([23, 2, 6, 4, 7], 6) is True
    assert check_subarray_sum([23, 2, 6, 4, 7], 13) is False
    assert check_subarray_sum([5, 0, 0, 0], 3) is True
    assert check_subarray_sum([1, 0], 2) is False
    assert check_subarray_sum([0], 1) is False


def test_can_arrange():
    assert can_arrange([1, 2, 3, 4, 5, 10, 6, 7, 8, 9], 5) is True
    assert can_arrange([1, 2, 3, 4, 5, 6], 7) is True
    assert can_arrange([1, 2, 3, 4, 5, 6], 10) is False
    assert can_arrange([-1, 1, -2, 2, -3, 3, -4, 4], 3) is True
    assert can_arrange([-1, -1, -1, -1, 2, 2, -2, -2], 3) is False


def test_max_drain():
    assert max_drain([2, 7, 9, 3, 1]) == 12
    assert max_drain([5, 1, 1, 5]) == 10
    assert max_drain([]) == 0
    assert max_drain([4]) == 4
    assert max_drain([3, 8]) == 8


def test_max_drain_with_servers():
    for caps, best in [([2, 7, 9, 3, 1], 12), ([5, 1, 1, 5], 10),
                       ([], 0), ([4], 4), ([2, 1, 1, 2], 4)]:
        total, servers = max_drain_with_servers(caps)
        assert total == best, (caps, total)
        assert sum(caps[i] for i in servers) == best, (caps, servers)
        assert all(b - a >= 2 for a, b in zip(servers, servers[1:])), (caps, servers)


def test_max_drain_circle():
    assert max_drain_circle([2, 3, 2]) == 3
    assert max_drain_circle([1, 2, 3, 1]) == 4
    assert max_drain_circle([1, 2, 3]) == 3
    assert max_drain_circle([5]) == 5
    assert max_drain_circle([]) == 0


def test_delete_and_earn():
    assert delete_and_earn([3, 4, 2]) == 6
    assert delete_and_earn([2, 2, 3, 3, 3, 4]) == 9


def test_climb_stairs_123():
    assert [climb_stairs_123(n) for n in range(6)] == [1, 1, 2, 4, 7, 13]
    assert climb_stairs_123(10) == 274


if __name__ == "__main__":
    tests = [(name, fn) for name, fn in list(globals().items())
             if name.startswith("test_") and callable(fn)]
    for name, fn in tests:
        try:
            fn()
            print(f"PASS  {name}")
        except NotImplementedError:
            print(f"TODO  {name}")
        except AssertionError as e:
            print(f"FAIL  {name}: {e}")
        except Exception as e:
            print(f"FAIL  {name}: {type(e).__name__} {e}")


# =============================================================================
#
#
#
#                    ANSWERS BELOW. WRITE YOURS FIRST.
#
#
#
# =============================================================================
"""
M1. % binds tighter than +, so Python computes nums[i] + (nums[j] % k).
    Fix: (nums[i] + nums[j]) % k == 0. Interviewers notice this in the
    problem statement you write back to them.

M2. 4 pairs: (1, 3), (1, 5), (3, 5), (2, 4). (3, 5) was missing.
    Quick check: the 3 odd numbers give C(3, 2) = 3 pairs, the 2 even give 1.

M3. No. (k - r) % k already maps r == 0 to 0. Shortest: complement = -num % k.
    Fewer branches means fewer places for bugs.

M4. O(min(n, k)). Remainders only take values 0..k-1, so the map never has
    more than k keys, and never more than n either.

M5. k == 0: "divisible by 0" isn't defined and % raises ZeroDivisionError.
    Ask, then either raise ValueError or return 0. Negative k: divisible by k
    is the same as divisible by abs(k), so set k = abs(k) first.

M6. Java's % takes the sign of the dividend: -7 % 3 == -1, so -1 and 2 land
    in different buckets. Normalize: r = ((num % k) + k) % k.

M7. best[i] = max(best[i-1], best[i-2] + caps[i]): either skip server i
    (keep the best up to i-1) or drain it (best up to i-2, plus caps[i]).
    prev1 = best answer up to the previous server,
    prev2 = best answer up to the server before that.

M8. Yes. Skipping is always allowed, so best never drops below 0, and a
    negative server is simply never taken.

M9. Keep the full dp array (dp[i] = best using servers 0..i). Walk back from
    the end: if dp[i] == dp[i-1], server i wasn't taken, so i -= 1;
    otherwise take i and jump to i - 2. Reverse the list at the end.

M10. Loop: O(n) time, O(1) space. With servers: O(n) time, O(n) space for dp.

R1. O(m*n) time: every cell is enqueued at most once (mark it seen when you
    PUSH), and each does 4 neighbor checks: O(4mn) = O(mn).
    O(m*n) space: the seen set (or the grid marks) plus a queue that can hold
    up to O(mn) cells, for example in multi-source BFS.

R2. result[-1][1], the end of the LAST MERGED interval, not intervals[i-1][1].

R3. dp[0] = 0. dp[a] = min(dp[a - coin] + 1) over every coin <= a.
    Unreachable amounts stay inf, so return -1 for those.

R4. Every rotten orange spreads at the same minute. Putting all of them in
    the queue first (multi-source BFS) gives each fresh orange the minute of
    its NEAREST rotten one, in one O(mn) pass instead of one BFS per source.
"""
