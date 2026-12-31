"""
SOLUTIONS: greedy and DP (try each one yourself first!)
    python week2_wed_greedy_dp.py --solution

Each solution has: the idea, WHY it works, what to SAY, and the cost.
"""

from collections import Counter
from functools import cmp_to_key


# =============================================================================
# GREEDY
# =============================================================================

def mad_scientist(have: str, want: str) -> int:
    """USACO Mad Scientist. Idea: count the separate RUNS of mismatched letters."""
    flips = 0
    in_run = False
    for h, w in zip(have, want):
        if h != w and not in_run:
            flips += 1                  # a new run starts here
        in_run = h != w
    return flips
# WHY: one flip can fix one whole run, and no flip can reduce the runs by more than one.
# SAY: "Each run of mismatches needs at least one flip, and one flip is enough for it."
# COST: O(n) time, O(1) space.


def max_profit(prices: list[int]) -> int:
    """LC 122, unlimited trades. Idea: take every upward step."""
    profit = 0
    for i in range(1, len(prices)):
        if prices[i] > prices[i - 1]:
            profit += prices[i] - prices[i - 1]
    return profit
# WHY: buying low and selling high = the sum of the daily steps in between, so collecting
#      every positive step can't miss anything. [1, 5, 9]: (5-1) + (9-5) = 9-1.
# LC 121 allows ONE trade, so there you track the lowest price so far instead.
# COST: O(n) time, O(1) space.


def can_jump(nums: list[int]) -> bool:
    """LC 55. Idea: track the furthest index you can reach."""
    reach = 0
    for i, jump_length in enumerate(nums):
        if i > reach:
            return False                # you can't even stand here
        reach = max(reach, i + jump_length)
    return True
# WHY: if you can reach i, you can reach everything before i. One number says it all.
# COST: O(n) time, O(1) space. The DP version is O(n^2).


def jump(nums: list[int]) -> int:
    """LC 45. Idea: BFS levels without a queue. Each jump covers a range of indices."""
    jumps = 0
    level_end = 0                       # last index reachable with `jumps` jumps
    furthest = 0                        # last index reachable with one more
    for i in range(len(nums) - 1):      # stop BEFORE the last index
        furthest = max(furthest, i + nums[i])
        if i == level_end:              # used up this range: must jump
            jumps += 1
            level_end = furthest
    return jumps
# WHY: after k jumps the reachable set is one range. Always extending it as far as
#      possible can't be beaten by any other choice.
# TRAP: looping to the last index adds one jump too many.
# COST: O(n) time, O(1) space.


def erase_overlap_intervals(intervals: list[list[int]]) -> int:
    """LC 435. Idea: sort by END, keep an interval if it starts after the last kept end."""
    kept = 0
    last_end = float("-inf")
    for start, end in sorted(intervals, key=lambda interval: interval[1]):
        if start >= last_end:           # touching is allowed: [1,2] and [2,3]
            kept += 1
            last_end = end
    return len(intervals) - kept
# WHY (exchange argument): the interval that ends first leaves the most room. Swap it into
#      any best answer in place of that answer's first interval, and nothing breaks.
# SORT BY WHAT?  Merge (LC 56): by START. Keep the most (LC 435, 452): by END.
# COST: O(n log n) time for the sort, O(n) space.


def can_complete_circuit(gas: list[int], cost: list[int]) -> int:
    """LC 134. Idea: if the tank goes negative at i, start again from i + 1."""
    if sum(gas) < sum(cost):
        return -1
    start = tank = 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0:
            start = i + 1               # no station in start..i can work
            tank = 0
    return start
# WHY: you reached every station between start and i with tank >= 0. Starting later, with
#      an empty tank, can only be worse, so skip them all.
# COST: O(n) time, O(1) space.


def partition_labels(s: str) -> list[int]:
    """LC 763. Idea: a part can't close until the last copy of every letter in it."""
    last = {ch: i for i, ch in enumerate(s)}
    sizes = []
    start = end = 0
    for i, ch in enumerate(s):
        end = max(end, last[ch])
        if i == end:                    # nothing in this part appears later
            sizes.append(end - start + 1)
            start = i + 1
    return sizes
# WHY: closing at the first legal moment leaves the most text for more parts.
# COST: O(n) time, O(1) space (at most 26 letters).


def two_city_sched_cost(costs: list[list[int]]) -> int:
    """LC 1029. Idea: sort by (cost A - cost B). First half goes to A, the rest to B."""
    costs = sorted(costs, key=lambda c: c[0] - c[1])
    half = len(costs) // 2
    return sum(c[0] for c in costs[:half]) + sum(c[1] for c in costs[half:])
# WHY: send everyone to B, then move half of them to A. Moving a person changes the total
#      by A - B, so move the people with the smallest A - B.
# TRAP: sorting by cost A alone fails, because it ignores what B would have cost.
# COST: O(n log n) time, O(n) space.


def least_interval(tasks: list[str], n: int) -> int:
    """LC 621. Idea: the most frequent task sets the frame; everything else fills gaps."""
    counts = Counter(tasks)
    most = max(counts.values())
    tied = sum(1 for count in counts.values() if count == most)
    return max(len(tasks), (most - 1) * (n + 1) + tied)
# WHY: AAABBB, n = 2 -> A B _ | A B _ | A B: (3-1) full blocks of n+1, then the tied ones.
#      If there are enough other tasks to fill every gap, nothing idles: len(tasks).
# COST: O(t) time for t tasks, O(1) space (at most 26 letters).


# =============================================================================
# DYNAMIC PROGRAMMING
# =============================================================================

def max_sub_array(nums: list[int]) -> int:
    """LC 53 Kadane. State: best sum ENDING at this index."""
    best = ending_here = nums[0]
    for num in nums[1:]:
        ending_here = max(num, ending_here + num)       # start fresh, or extend
        best = max(best, ending_here)
    return best
# TRAP: start from nums[0], not 0, or [-3, -1] returns 0 instead of -1.
# COST: O(n) time, O(1) space.


def coin_change(coins: list[int], amount: int) -> int:
    """LC 322. State: dp[a] = fewest coins that make amount a."""
    dp = [0] + [float("inf")] * amount
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a:
                dp[a] = min(dp[a], dp[a - coin] + 1)    # coin is the LAST coin used
    return dp[amount] if dp[amount] != float("inf") else -1
# WHY NOT GREEDY: coins [1, 3, 4], amount 6. Biggest first: 4+1+1 = 3 coins. Best: 3+3 = 2.
# COST: O(amount * coins) time, O(amount) space.


def word_break(s: str, word_dict: list[str]) -> bool:
    """LC 139. State: dp[i] = the first i letters can be split into words."""
    words = set(word_dict)
    dp = [True] + [False] * len(s)                      # empty prefix is fine
    for end in range(1, len(s) + 1):
        for start in range(end):
            if dp[start] and s[start:end] in words:     # s[start:end] is the LAST word
                dp[end] = True
                break
    return dp[len(s)]
# WHY NOT GREEDY: "aaab" with ["a", "aaa", "ab"]. Longest first takes "aaa", then "b" fails.
#      The answer is a + a + ab.
# COST: O(n^2) pairs, times O(n) to slice: O(n^3) time, O(n) space plus the word set.


def length_of_lis(nums: list[int]) -> int:
    """LC 300. State: dp[i] = longest increasing subsequence ENDING at i."""
    dp = [1] * len(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp, default=0)
# TRAP: the answer is max(dp), not dp[-1]. The best one can end anywhere.
# COST: O(n^2) time, O(n) space.
# FOLLOW-UP, O(n log n): keep tails[k] = smallest ending of a run of length k + 1, and
#      place each number with bisect_left (replace, or append if it's the biggest).


def longest_common_subsequence(text1: str, text2: str) -> int:
    """LC 1143. State: dp[i][j] = answer for the first i and first j letters."""
    rows, cols = len(text1), len(text2)
    dp = [[0] * (cols + 1) for _ in range(rows + 1)]
    for i in range(1, rows + 1):
        for j in range(1, cols + 1):
            if text1[i - 1] == text2[j - 1]:            # letter i lives at index i - 1
                dp[i][j] = dp[i - 1][j - 1] + 1         # match: diagonal + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[rows][cols]
# COMPARE LC 72 Edit Distance: there a match copies the diagonal with NO + 1, because
#      nothing was edited. Here a match IS the thing you're counting.
# COST: O(rows * cols) time and space. Two rows are enough for O(cols) space.


def can_partition(nums: list[int]) -> bool:
    """LC 416, 0/1 knapsack. State: dp[t] = some subset so far sums to t."""
    total = sum(nums)
    if total % 2:
        return False
    target = total // 2
    dp = [True] + [False] * target
    for num in nums:
        for t in range(target, num - 1, -1):            # BACKWARDS: use each number once
            dp[t] = dp[t] or dp[t - num]
    return dp[target]
# LOOP DIRECTION: backwards = each item once (LC 416). Forwards = reuse allowed (LC 322).
# COST: O(n * target) time, O(target) space.


# =============================================================================
# PART F: FROM THE YOUTUBE COURSE (all greedy)
# =============================================================================

def find_content_children(greed: list[int], sizes: list[int]) -> int:
    """LC 455. Idea: sort both; give each cookie to the least greedy child still waiting."""
    greed = sorted(greed)
    happy = 0
    for size in sorted(sizes):
        if happy < len(greed) and size >= greed[happy]:
            happy += 1
    return happy
# WHY: if a cookie is too small for the least greedy child left, it's too small for all.
# COST: O(g log g + s log s) time, O(g + s) space for the sorted copies.


def check_valid_string(s: str) -> bool:
    """LC 678. Idea: track the fewest and the most "(" that could still be open."""
    low = high = 0
    for ch in s:
        if ch == "(":
            low, high = low + 1, high + 1
        elif ch == ")":
            low, high = low - 1, high - 1
        else:                               # * is ")" for low, "(" for high
            low, high = low - 1, high + 1
        if high < 0:
            return False                    # too many ")" even if every * is "("
        low = max(low, 0)                   # never below 0: use that * as nothing instead
    return low == 0                         # can everything be closed?
# WHY: every count between low and high can be reached, so two numbers replace trying all
#      3 choices for every *.
# COST: O(n) time, O(1) space.


def is_n_straight_hand(hand: list[int], size: int) -> bool:
    """LC 846. Idea: the smallest card left must start a group, so build that group now."""
    if len(hand) % size != 0:
        return False
    counts = Counter(hand)
    for card in sorted(counts):
        groups = counts[card]               # this many groups must start here
        if groups > 0:
            for needed in range(card, card + size):
                if counts[needed] < groups:
                    return False
                counts[needed] -= groups
    return True
# WHY: nothing smaller is left, so the smallest card can't be in the middle of a group.
# COST: O(n log n + n * size) at worst, O(n) space.


def largest_number(nums: list[int]) -> str:
    """LC 179. Idea: put a before b if a + b reads bigger than b + a."""
    def compare(a: str, b: str) -> int:
        if a + b > b + a:
            return -1                       # a goes first
        return 1 if a + b < b + a else 0
    ordered = sorted(map(str, nums), key=cmp_to_key(compare))
    return "0" if ordered[0] == "0" else "".join(ordered)
# WHY: 3 before 30, because "330" > "303". Sorting the strings alone gets that wrong.
# TRAP: [0, 0] must return "0", not "00".
# COST: O(n log n) comparisons, each O(k) for k digits. O(n) space.


def merge_triplets(triplets: list[list[int]], target: list[int]) -> bool:
    """LC 1899. Idea: skip any triplet with a value above target, and merge all the rest."""
    found = [False, False, False]
    for triplet in triplets:
        if all(value <= goal for value, goal in zip(triplet, target)):
            for i in range(3):
                if triplet[i] == target[i]:
                    found[i] = True
    return all(found)
# WHY: merging keeps the larger value, so one value above target ruins it for good. The
#      safe triplets can never hurt, so use them all.
# COST: O(n) time, O(1) space.


# =============================================================================
# PART G: DEC 30 MOCK (LC 455 is in Part F above)
# =============================================================================

def balanced_string_split(s: str) -> int:
    """LC 1221. Idea: cut every time the R and L counts are equal."""
    pieces = balance = 0
    for char in s:
        balance += 1 if char == "R" else -1
        if balance == 0:
            pieces += 1
    return pieces
# WHY: what's left after a balanced piece is balanced too, so cutting early never hurts.
# COST: O(n) time, O(1) space.
