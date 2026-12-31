"""
WEEK 2 WEDNESDAY: GREEDY AND DP, for tonight's 8 PM mock (offline)

    python week2_wed_greedy_dp.py              tests YOUR code below
    python week2_wed_greedy_dp.py --solution   tests week2_wed_greedy_dp_solution.py

TRAIN (60 min). Do the starred ones, in this order.
  Part A  Greedy or DP? Read it twice (7 min)
  Part B  Pattern table, skim (5 min)
  Part C  Greedy: Mad Scientist*, LC 122*, 55*, 435*, 134* (25 min)
  Part D  DP: LC 322*, 300*, 1143* (18 min)
  Part E  Quiz: name the approach (5 min)
  Part F  Five more from the YouTube course, for home or tomorrow
  Part G  The two problems from the Dec 30 mock, with the bug to remember
Stuck for 5 minutes? Read that ONE solution, close it, retype it.
"""

import sys

# =============================================================================
# PART A: GREEDY OR DP?
# =============================================================================
#
# GREEDY  Make the choice that looks best now and never undo it.
# DP      Try every choice, and remember the answers to smaller problems.
#
# ASK YOURSELF: "Can taking the best option now hurt me later?"
#     No, and I can say why  -> greedy
#     Yes, or I'm not sure   -> look for a counterexample; if you find one, use DP
#
# THREE COUNTEREXAMPLES TO KNOW
#     Coins [1, 3, 4], amount 6   biggest first: 4+1+1 = 3 coins, best: 3+3 = 2
#     House Robber [2, 3, 2]      biggest first: 3, best: 2+2 = 4
#     0/1 knapsack                best value per kilo can leave space you can't fill
#
# A PICTURE, from the YouTube course: greedy is eating a cake, biggest slice first, and
# only the leftover cake matters. DP is building with Lego from small finished pieces.
# CAREFUL: the course says words like "minimum" and "maximum" hint at greedy. They hint
# at DP just as often: LC 322 asks for the MINIMUM number of coins. Its cashier example
# works only because real money has friendly values (20, 10, 5...), not [1, 3, 4].
#
# CLUES
#     Greedy: intervals, "minimum number of ...", sort then scan, furthest reach,
#             "always possible to ...", n up to 10**5
#     DP:     "how many ways", "fewest/most" where choices affect each other, two
#             strings, "can you make exactly X", take-or-skip, n up to about 10**3
#
# HOW TO PROVE GREEDY OUT LOUD (pick one)
#     Exchange:    "Take any best answer. I can swap its first choice for mine without
#                  making it worse, so mine is also best."             (LC 435)
#     Stays ahead: "After every step, my choice is at least as far along as any other."
#                                                                      (LC 55, 45)
#
# THE DP RECIPE. Say all five before you code:
#     1. STATE       what does dp[i] mean, in one sentence?
#     2. CHOICE      what are the options for the LAST step?
#     3. BASE CASE   the smallest answer you know. (Your miss: dp[0] = 0 in LC 322.)
#     4. ORDER       which cells must be ready first?
#     5. ANSWER      dp[-1], or max(dp)? (LC 300 is max(dp).)
#
# IN THE MOCK: restate the problem -> one example -> brute force and its cost -> greedy or
# DP and WHY -> code -> trace the example -> cost -> edge cases.


# =============================================================================
# PART B: PATTERNS (from the two LeetCode posts you sent, in one table)
# =============================================================================
#
# GREEDY PATTERN            THE CHOICE                              PROBLEMS
# Intervals, keep most      sort by END, keep if it fits            435, 452
# Intervals, merge          sort by START, extend the last one      56, 57
# Intervals, count rooms    min-heap of end times                   253
# Furthest reach            track the furthest index                55, 45
# Restart when broken       tank < 0 -> start after here            134, 53 (Kadane)
# Take every gain           add each upward step                    122
# Sort and match            smallest that works / two ends          455, 881 (boats)
# Sort by difference        a - b, not a alone                      1029
# Sort by two keys          tallest first, then insert at index     406
# Last occurrence           close when nothing appears later        763
# Most frequent first       fill around the biggest count           621, 767
# Smallest card first       it can only START a group, so use it    846
# Compare a+b with b+a      sort by which order reads bigger        179
# Keep a low and a high     every count in between is possible      678
# Skip what can ruin it     combine everything else                 1899
# Heap of past options      take the best one when you're stuck     871
# Monotonic stack           pop while the new one is better         402, 316
#
# WATCH OUT: the "15 patterns" post files some problems under greedy that aren't:
#     1770 Multiplication Operations, 1531 String Compression II   -> DP
#     1593 Split Into Max Unique Substrings                        -> backtracking
#     1392 Longest Happy Prefix                                    -> KMP
#     787 Cheapest Flights Within K Stops                          -> Bellman-Ford (DP)
#
# DP FAMILY                 STATE                                   PROBLEMS
# Take or skip              best using items 0..i                   198, 213, 740
# Reuse items               fewest coins for amount a (forwards)    322, 518
# Use each item once        can I make sum t (BACKWARDS)            416, 494
# Ends here                 best answer ENDING at i                 300, 53
# Cut the prefix            first i letters work                    139, 91
# Two strings               first i letters, first j letters        1143, 72
# Grid                      best way to reach (r, c)                62, 64, 221


# =============================================================================
# PART C: GREEDY
# =============================================================================

# USACO "Mad Scientist" (the focus problem on the page you like). Two strings of equal
# length. One move flips every letter in one contiguous stretch (G <-> H).
# Fewest moves to turn `have` into `want`?   Example: GHHHGH -> GGHGGH takes 2.
def mad_scientist(have: str, want: str) -> int:                             # *
    raise NotImplementedError


# LC 122. Buy and sell as many times as you like, holding at most one share.
def max_profit(prices: list[int]) -> int:                                   # *
    raise NotImplementedError


# LC 55. nums[i] = the longest jump from i. Can you get from index 0 to the last?
def can_jump(nums: list[int]) -> bool:                                      # *
    reach = 0

    for i, jump in enumerate(nums):
        if i > reach:   # you can't even get to this index
            return False
        reach = max(reach, i+jump)
    return True


# LC 435. Fewest intervals to remove so that none overlap. Touching is fine.
def erase_overlap_intervals(intervals: list[list[int]]) -> int:             # *
    intervals.sort(key=lambda interval: interval[1])    # 1. earliest end first
    kept = 0
    last_end = float("-inf")
    for start, end in intervals:
        if start >= last_end:   # 2. doesn't overlap the last one kept
            kept += 1
            last_end = end
    return len(intervals) - kept    # 3. everything else removed


# LC 134. gas[i] = fuel at i, cost[i] = fuel to reach i + 1. Which start gets you all the
# way around the circle? -1 if none. If there's an answer, it's the only one.
def can_complete_circuit(gas: list[int], cost: list[int]) -> int:           # *
    raise NotImplementedError


# LC 45. Like LC 55, but return the FEWEST jumps. You can always reach the end.
def jump(nums: list[int]) -> int:
    jumps = 0
    range_end = 0   # last index you can reach with `jumps` jumps
    reach = 0   # last index you can reach with one more jump
    for i in range(len(nums)-1):
        reach = max(reach, i+nums[i])
        if i == range_end:  # this range is used up: must jump
            jumps += 1
            range_end = reach
    return jumps


# LC 763. Cut s into as many parts as possible, with each letter in only one part.
# Return the sizes.
def partition_labels(s: str) -> list[int]:
    raise NotImplementedError


# LC 1029. costs[i] = [price to fly to A, price to B]. Send exactly half to each city.
def two_city_sched_cost(costs: list[list[int]]) -> int:
    raise NotImplementedError


# LC 621. Same letters must be at least n slots apart. Fewest slots, idle ones included.
def least_interval(tasks: list[str], n: int) -> int:
    raise NotImplementedError


# =============================================================================
# PART D: DP (say the 5-step recipe first)
# =============================================================================

# LC 322. Fewest coins to make amount, or -1. Coins can be reused. From memory!
def coin_change(coins: list[int], amount: int) -> int:                      # *
    raise NotImplementedError


# LC 300. Length of the longest strictly increasing subsequence.
def length_of_lis(nums: list[int]) -> int:                                  # *
    raise NotImplementedError


# LC 1143. Length of the longest common subsequence of two strings.
def longest_common_subsequence(text1: str, text2: str) -> int:              # *
    raise NotImplementedError


# LC 53. Largest sum of a contiguous subarray (at least one number).
def max_sub_array(nums: list[int]) -> int:
    raise NotImplementedError


# LC 139. Can s be split into words from the list? Words can be reused.
def word_break(s: str, word_dict: list[str]) -> bool:
    raise NotImplementedError


# LC 416. Can nums be split into two groups with equal sums?
def can_partition(nums: list[int]) -> bool:
    raise NotImplementedError


# =============================================================================
# PART E: NAME THE APPROACH (greedy or DP, and the pattern; answers at the bottom)
# =============================================================================
#
# E1. One meeting room. Fit in as many meetings as possible. Greedy meeting rooms most
#
# E2. Each meeting also has a profit. Get the most profit from one room.
#
# E3. How many different ways can you make $5 from these coins?
#
# E4. A truck holds W kilos of sand, and you can take part of any pile. Most value?
#
# E5. The same truck, but each item is taken whole or left behind.
#
# E6. Fewest arrows to pop balloons that span ranges on a line.
#
# E7. Fewest edits to turn one word into another.
#
# E8. Remove k digits to leave the smallest number.


# =============================================================================
# PART F: FIVE MORE, from "Greedy Algorithms for Coding Interviews | Full Course"
# https://www.youtube.com/watch?v=Gl9u9LRXpMY   (2 h 15 min, code is in Java)
# =============================================================================
#
# WHERE EACH ONE IS IN THE VIDEO
#      2:57  Greedy vs DP          (watch this one first, 5 min)
#      8:28  LC 455 Assign Cookies            56:38  LC 179  Largest Number
#     17:03  LC 678 Valid Parenthesis String  1:09:35  LC 53   Maximum Subarray (Part D)
#     29:25  LC 134 Gas Station (Part C)      1:19:12  LC 1899 Merge Triplets
#     41:03  LC 846 Hand of Straights         1:30:02  LC 55, 45 Jump Game (Part C)
#                                             1:49:42  LC 763  Partition Labels (Part C)

# LC 455. greed[i] = smallest cookie child i accepts. One cookie each. Most happy children?
# (Asked in the Dec 30 mock. See Part G for the bug in my first version.)
def find_content_children(greed: list[int], sizes: list[int]) -> int:
    greed.sort()
    sizes.sort()
    content = 0                         # also the index of the next child to feed
    for size in sizes:
        if content < len(greed) and size >= greed[content]:
            content += 1                # only move to the next child once this one is fed
    return content


# LC 678. "(", ")" and "*", where * can be "(", ")" or nothing. Can s be valid?
def check_valid_string(s: str) -> bool:
    raise NotImplementedError


# LC 846. Can all the cards be split into groups of `size` consecutive numbers?
def is_n_straight_hand(hand: list[int], size: int) -> bool:
    raise NotImplementedError


# LC 179. Join the numbers in the order that makes the largest number. Return a string.
def largest_number(nums: list[int]) -> str:
    raise NotImplementedError


# LC 1899. Merging two triplets keeps the larger value in each position. Can you make
# target from some of them?
def merge_triplets(triplets: list[list[int]], target: list[int]) -> bool:
    raise NotImplementedError


# =============================================================================
# PART G: DEC 30 MOCK (both greedy)
# =============================================================================

# G1 = LC 1221 Split a String in Balanced Strings.
# s has as many L as R. Cut it into the most pieces so that every piece is balanced too.
#     "RLRRLLRLRL" -> RL | RRLL | RL | RL -> 4
def balanced_string_split(s: str) -> int:
    pieces = 0
    balance = 0                         # R count minus L count in the current piece
    for char in s:
        if char == "R":
            balance += 1
        else:
            balance -= 1
        if balance == 0:                # balanced here: cut right away
            pieces += 1
    return pieces
# WHY GREEDY: the whole string is balanced, so after cutting off a balanced piece the rest
#     is still balanced. Cutting early never hurts, and waiting only makes fewer pieces.
# COST: O(n) time, O(1) space.
#
#
# G2 = LC 455 Assign Cookies (the code is in Part F).
# MY FIRST VERSION, WRONG:
#     for c, g in zip(cookies, greed):
#         if c >= g:
#             content += 1
# It passes [3, 1, 2] with cookies [2, 1], but fails greed = [2], cookies = [1, 3]:
#     zip pairs 1 with 2, too small, then stops. It returns 0. Cookie 3 works, so it's 1.
# THE BUG: zip moves to the next child even when the cookie was too small.
# THE FIX: a small cookie is thrown away, but the CHILD stays. Loop over the cookies, and
#     only move to the next child after feeding this one.
# WHY GREEDY: if a cookie is too small for the least greedy child left, it's too small for
#     everyone left. If it fits, use it here and save the bigger ones.
# COST: O(g log g + c log c) time for the two sorts, O(g + c) space for Python's sort.
# REMEMBER: use zip only when both lists move together on every step. If one can move
#     without the other, you need two pointers.


# =============================================================================
# TESTS (don't edit)
# =============================================================================

TESTS = {
    "mad_scientist": [(("GHHHGHH", "HHGGGHH"), 2), (("GGGG", "GGGG"), 0),
                      (("GGGG", "HHHH"), 1), (("GHGH", "HHHH"), 2), (("", ""), 0)],
    "max_profit": [(([7, 1, 5, 3, 6, 4],), 7), (([1, 2, 3, 4, 5],), 4),
                   (([7, 6, 4, 3, 1],), 0), (([5],), 0)],
    "can_jump": [(([2, 3, 1, 1, 4],), True), (([3, 2, 1, 0, 4],), False),
                 (([0],), True), (([2, 0, 0],), True)],
    "erase_overlap_intervals": [(([[1, 2], [2, 3], [3, 4], [1, 3]],), 1),
                                (([[1, 2], [1, 2], [1, 2]],), 2),
                                (([[1, 2], [2, 3]],), 0),
                                (([[1, 100], [11, 22], [1, 11], [2, 12]],), 2)],
    "can_complete_circuit": [(([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]), 3),
                             (([2, 3, 4], [3, 4, 3]), -1), (([5], [4]), 0)],
    "jump": [(([2, 3, 1, 1, 4],), 2), (([2, 3, 0, 1, 4],), 2), (([0],), 0),
             (([1, 1, 1],), 2), (([5, 1, 1],), 1)],
    "partition_labels": [(("ababcbacadefegdehijhklij",), [9, 7, 8]),
                         (("eccbbbbdec",), [10]), (("abc",), [1, 1, 1])],
    "two_city_sched_cost": [(([[10, 20], [30, 200], [400, 50], [30, 20]],), 110),
                            (([[1, 100], [2, 3]],), 4)],
    "least_interval": [((list("AAABBB"), 2), 8), ((list("AAABBB"), 0), 6),
                       ((list("ACABDB"), 1), 6), ((["A"], 5), 1)],
    "coin_change": [(([1, 2, 5], 11), 3), (([2], 3), -1), (([1], 0), 0),
                    (([1, 3, 4], 6), 2)],
    "length_of_lis": [(([10, 9, 2, 5, 3, 7, 101, 18],), 4), (([7, 7, 7],), 1),
                      (([1, 5, 2],), 2), (([3],), 1)],
    "longest_common_subsequence": [(("abcde", "ace"), 3), (("abc", "def"), 0),
                                   (("abc", "abc"), 3), (("bl", "yby"), 1)],
    "max_sub_array": [(([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6), (([-3, -1],), -1),
                      (([5, 4, -1, 7, 8],), 23)],
    "word_break": [(("leetcode", ["leet", "code"]), True),
                   (("catsandog", ["cats", "dog", "sand", "and", "cat"]), False),
                   (("aaab", ["a", "aaa", "ab"]), True)],
    "can_partition": [(([1, 5, 11, 5],), True), (([1, 2, 3, 5],), False),
                      (([2, 2, 1, 1],), True), (([1],), False)],
    "find_content_children": [(([1, 2, 3], [1, 1]), 1), (([1, 2], [1, 2, 3]), 2),
                              (([5], []), 0), (([3, 1, 2], [2, 1]), 2),
                              (([2], [1, 3]), 1), (([2, 3], [1, 2, 3]), 2)],
    "balanced_string_split": [(("RLRRLLRLRL",), 4), (("RLRRRLLRLL",), 2),
                              (("LLLLRRRR",), 1), (("RL",), 1)],
    "check_valid_string": [(("()",), True), (("(*)",), True), (("(*))",), True),
                           (("*(",), False), ((")*",), False), (("",), True)],
    "is_n_straight_hand": [(([1, 2, 3, 6, 2, 3, 4, 7, 8], 3), True),
                           (([1, 2, 3, 4, 5], 4), False),
                           (([1, 2, 3, 5, 6, 8], 3), False), (([7], 1), True)],
    "largest_number": [(([10, 2],), "210"), (([3, 30, 34, 5, 9],), "9534330"),
                       (([0, 0],), "0"), (([3, 5, 10],), "5310")],
    "merge_triplets": [(([[2, 5, 3], [1, 8, 4], [1, 7, 5]], [2, 7, 5]), True),
                       (([[3, 4, 5], [4, 5, 6]], [3, 2, 5]), False),
                       (([[2, 5, 3], [2, 3, 4], [1, 2, 5], [5, 2, 3]], [5, 5, 5]), True)],
}


if __name__ == "__main__":
    functions = globals()
    if "--solution" in sys.argv:
        import week2_wed_greedy_dp_solution
        functions = vars(week2_wed_greedy_dp_solution)
    for name, cases in TESTS.items():
        try:
            for args, expected in cases:
                got = functions[name](*args)
                if got != expected:
                    print(f"FAIL  {name}{args}: expected {expected}, got {got}")
                    break
            else:
                print(f"PASS  {name}")
        except NotImplementedError:
            print(f"TODO  {name}")
        except Exception as e:
            print(f"FAIL  {name}: {type(e).__name__} {e}")


# =============================================================================
#
#                    ANSWERS BELOW. WRITE YOURS FIRST.
#
# =============================================================================
"""
E1. Greedy: sort by END time, keep each meeting that fits (LC 435's idea).
E2. DP: a long, high-profit meeting can beat several short ones, so finishing first isn't
    always best. Sort by end, then take or skip, with binary search (LC 1235).
E3. DP: "how many ways" (LC 518). Greedy only ever finds one way.
E4. Greedy: best value per kilo first. You can take part of a pile, so no space is wasted.
E5. DP: 0/1 knapsack. Taking the best ratio can leave space nothing fits.
E6. Greedy: sort by END and shoot at the end of the first balloon (LC 452).
E7. DP: two strings (LC 72).
E8. Greedy with a stack: pop a bigger digit when a smaller one arrives (LC 402).
"""
