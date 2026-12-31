"""
WEEK 2 THURSDAY: GREEDY PROBLEM SET WITH PROOFS (from the Dec 30 mock)

    python week2_thu_greedy_proofs.py      runs the tests for every solved problem

Ten greedy problems, easy to hard. For each one: the code, the proof, and what I
got wrong on the way. This file is for sharing with my mentor for review.

PROGRESS
  Easy
    [x] 1. Shortest total waiting time (CLRS 16-2)    exchange argument
    [x] 2. Fewest banknotes (Codeforces 996A)          exchange, then forced choice
    [x] 3. Assign apartments (CSES Apartments)         exchange argument
    [~] 4. Fractional knapsack                        exchange argument (code done, proof to write)
  Medium
    [ ] 5. Fewest base stations
    [ ] 6. Smallest maximum lateness
    [ ] 7. Unit jobs with deadlines
  Hard
    [ ] 8. Movie festival with k friends
    [ ] 9. Drink the most potions
    [ ] 10. Two machines in a row
  From the mock itself
    [x] LC 1221. Balanced string split                 upper bound (forced choice)
    [x] LC 455. Assign cookies                         exchange argument

WHICH PROOF TO USE
    Exchange argument   the answer is an ordering or a pairing. Take a best answer
                        that differs from greedy, swap two items toward greedy, and
                        show the cost does not get worse.
    Greedy stays ahead  the answer is built pick by pick. Show that after every pick
                        greedy is at least as far along as any other answer.
    Forced choice       there is only one sensible move at each step.
"""

import math

# =============================================================================
# 1. SHORTEST TOTAL WAITING TIME (Easy, CLRS scheduling problem 16-2)
# =============================================================================
#
# One clerk serves customers one after another. durations[i] is how long customer
# i takes, and each customer waits until everyone before them is done. Choose the
# order and return the smallest possible sum of all waiting times.
#
#     min_total_waiting([3, 2, 1]) -> 4
#     Serve in the order 1, 2, 3. The waits are 0, 1 and 1 + 2 = 3.
#
# NOTE FOR MY MENTOR
#     I needed help on this one. I did the sort on my own, but I needed help to see
#     why the example gives 4, to fix the bug in my loop, and to write the proof
#     (I was taught the exchange argument and then typed it out myself).
#
# WHAT I GOT WRONG FIRST
#     - A wait does not include the customer's own service time. Counting it gives
#       10 (1 + 3 + 6) instead of 4.
#     - I wrote `result += result + durations[i]`, one variable doing two jobs (the
#       clock and the total). It returned 11. The fix is two variables: add `elapsed`
#       to `result` first, then add the duration to `elapsed`.
#
"""
Proof that shortest-first is optimal: exchange argument.

Claim: serving customers in ascending order of duration gives the smallest total
waiting time.

1. Assume an optimal order O that is not sorted. Then O has two customers next to
each other, a then b, with a > b. If no such adjacent pair existed, O would already
be sorted.

2. Swap just those two. Let T be the time elapsed before the pair.
Before the swap (a, b): the waits are T and T + a.
After the swap (b, a): the waits are T and T + b.

3. Nobody else is affected.
Customers before the pair: nothing ahead of them changed.
Customers after the pair: they still wait through a + b, which is the same in either
order.

4. Change in total = new - old = (T + b) - (T + a) = b - a < 0, because a > b. The
swapped order is strictly better, which contradicts O being optimal.

So an optimal order never has a longer customer directly before a shorter one, which
means it is sorted ascending. Swapping two equal durations changes the total by 0, so
ties do not matter.

Time: O(n log n) for the sort. Space: O(n) for the sort in Python, O(1) besides that.
"""


def min_total_waiting(durations: list[int]) -> int:
    durations.sort()
    result = 0
    elapsed = 0    # time before the current customer starts

    for d in durations:
        result += elapsed    # this customer waited for everyone before them
        elapsed += d    # then they get served
    return result


# =============================================================================
# 2. FEWEST BANKNOTES (Easy, Codeforces 996A, Hit the Lottery)
# =============================================================================
#
# A bank has unlimited notes worth 100, 20, 10, 5 and 1. Return the fewest notes
# that add up to exactly amount. Limits: 0 <= amount <= 10**9.
#
#     fewest_notes(125) -> 3        100 + 20 + 5
#
# NOTE FOR MY MENTOR
#     I needed help on this one too. My first instinct was DP, and I needed help to
#     see why greedy is safe here. I found the trade for each note myself, but I
#     needed help with the forced step (what the 99 means) and with the bug below.
#
# WHAT I GOT WRONG FIRST
#     - I wrote `amount -= amount // note`, which subtracts the NUMBER of notes, not
#       the money they are worth. 125 returned 125. The fix is `count * note`.
#     - I said the limit for 5 notes is 2. Two is the first count that is NOT
#       allowed, so the limit is 1 (always one less than the number you trade in).
#     - I said the limit for 20 notes is amount // note. That is what the code
#       computes, not a limit. The limit comes from a trade: five 20s make one 100.
#     - I said the limits add up to 99 and "that is the best answer". 99 is the most
#       money the notes below 100 can hold, which is what forces the 100 notes.
#
"""
Proof that biggest-first is optimal: exchange argument, then forced choice.

Claim: take the biggest notes first and then go to the smallest to get the fewest
number of notes.

Part 1, the limits (exchange). In any best answer:
The maximum number of 1 notes is 4 because 5 ones make a 5 so we could just use one
5 note.
The maximum number of 5 notes is 1 because 2 fives make a 10 so we could just use one
10 note.
The maximum number of 10 notes is 1 because 2 tens make a 20 so we could just use one
20 note.
The maximum number of 20 notes is 4 because 5 twenties make one hundred so we could
just use one 100 note.
Each trade keeps the amount the same and uses fewer notes, so a best answer never
goes over these limits.

Part 2, the forced choice.
Adding up the limits gives 80 + 10 + 5 + 4 = 99, so the notes below 100 can hold at
most 99. That forces the number of 100 notes to be amount // 100. With one fewer, the
smaller notes would have to cover 100 or more, and they can't. With one more, the sum
goes over the amount.
The same step repeats going down, on what is left each time:
    notes below 20 hold at most 10 + 5 + 4 = 19, so the 20 notes are forced
    notes below 10 hold at most 5 + 4 = 9, so the 10 notes are forced
    notes below 5 hold at most 4, so the 5 notes are forced, and the rest is 1 notes
So every best answer has exactly the counts greedy takes.

Why greedy is safe here: each note divides evenly into the next bigger one (1, 5, 10,
20, 100), so smaller notes can always be traded up. It is not safe for any notes:
with [1, 3, 4] and amount 6, greedy takes 4 + 1 + 1 (3 notes) but 3 + 3 is 2 notes.

Why greedy and not DP: DP (LC 322 Coin Change) is correct for any notes, but it needs
an array of size amount and about amount * 5 steps. Amount goes up to 10**9, so that
is too slow and too big. Greedy takes 5 steps for any amount.

TC: O(1) because there are exactly 5 note denominations.
SC: O(1) because no additional data structures are used.
"""


def fewest_notes(amount: int) -> int:
    total_notes = 0

    for note in [100, 20, 10, 5, 1]:
        if amount >= note:
            count = amount // note
            total_notes += count
            amount -= count * note
    return total_notes


# =============================================================================
# 3. ASSIGN APARTMENTS (Easy, CSES Apartments)
# =============================================================================
#
# Each applicant wants an apartment of a certain size and accepts any size that
# differs from it by at most tolerance. Each applicant gets at most one apartment,
# and each apartment goes to at most one applicant. Return the largest number of
# applicants who can get one.
#
#     assign_apartments([60, 45, 80, 60], [30, 60, 75], 5) -> 2
#
# NOTE FOR MY MENTOR
#     I wrote the code for this one myself and it passed first time. I saw it was
#     like Assign Cookies (sort both, two pointers). I needed a hint to see that a
#     mismatch goes two ways here (too small or too big), and I needed help with
#     the exchange argument for the "fits" case.
#
# WHAT I GOT WRONG FIRST
#     - I only had the too-small case (move the apartment). When the apartment is
#       too big, move the applicant: wanted [45, 60], sizes [60], tolerance 5.
#     - My first proof said later applicants "are not going to want this size".
#       Not true: 60 and 62 both accept a 60 with tolerance 5. That overlap is why
#       the proof needs a swap.
#     - Swapping s from b to a keeps the count because a fits s, not because b does.
#     - For "b fits t" I treated tolerance as something that could change. It is
#       fixed. The proof is two chains: t >= s >= b - tolerance, and
#       t <= a + tolerance <= b + tolerance.
#
"""
Proof that the sorted two-pointer greedy is optimal: exchange argument.

Claim: sort both lists. Look at the smallest remaining applicant a and the smallest
remaining apartment s. Each of the three moves the code makes is safe.

1. s is too small for a (s < a - tolerance). Every later applicant wants at least as
much as a, so nobody can use s. Dropping s loses nothing.

2. s is too big for a (s > a + tolerance). Every later apartment is at least as big
as s, so a can't get any apartment. Skipping a loses nothing.

3. s fits a. Greedy pairs them. Take any best answer and look at what it did:
    - It paired a with s: same as greedy.
    - It left both unused: pairing them adds a match, so it was not a best answer.
    - It gave s to another applicant b and left a with nothing: take s from b and
      give it to a. b loses a match and a gains one, so the count is the same.
    - It gave a another apartment t and left s unused: move a to s. Same count.
    - It paired a with t and b with s: swap to a with s and b with t. a fits s
      already. b fits t because
          t >= s >= b - tolerance      (t is at least s, and b fits s)
          t <= a + tolerance <= b + tolerance      (a fits t, and a <= b)
      Same count.
In every case there is a best answer that pairs a with s, so greedy's move is safe.
Then the same argument repeats on the applicants and apartments that are left.

TC: O(n log n + m log m) where n is the number of elements in the wanted list and m
is the number of elements in the sizes list. The two-pointer pass is O(n + m) because
each step moves at least one pointer, so the sort dominates.
SC: O(1), only using pointers for state tracking and no additional data structures.
This excludes Python's Timsort, which in the worst case is O(max(n, m)) space.
"""


def assign_apartments(wanted: list[int], sizes: list[int], tolerance: int) -> int:
    satisfied = 0
    wanted.sort()
    sizes.sort()
    size_ptr = 0
    wanted_ptr = 0

    while size_ptr < len(sizes) and wanted_ptr < len(wanted):
        if sizes[size_ptr] < wanted[wanted_ptr] - tolerance:
            size_ptr += 1
        elif sizes[size_ptr] > wanted[wanted_ptr] + tolerance:
            wanted_ptr += 1
        else:
            satisfied += 1
            size_ptr += 1
            wanted_ptr += 1
    return satisfied


# =============================================================================
# 4. FRACTIONAL KNAPSACK (Easy, CLRS section 16.2)
# =============================================================================
#
# items[i] = [value, weight]. You may take any part of an item, and a part is worth
# the same share of its value. The bag holds at most capacity. Return the largest
# total value, rounded down to a whole number.
# Limits: 0 <= items <= 10^4, 1 <= value, weight <= 10^4, 0 <= capacity <= 10^8.
#
#     fractional_knapsack([[60, 10], [100, 20], [120, 30]], 50) -> 240
#     Rates are 6, 5 and 4 per unit. Take all of the first two (160), then 20 of
#     the 30 units of the third (120 * 20 / 30 = 80).
#
# WHY NOT DP
#     DP is for 0/1 knapsack (take or leave). Its table is O(n * capacity), which is
#     10^12 here, and it cannot represent a part of an item: it gives 220 on the
#     example, not 240. Once items can be cut there is no wasted space, so every
#     unit of the bag just goes to the best rate available.
#
# WHAT I GOT WRONG FIRST
#     - I was not sure what to sort by. It is value / weight, highest first. Sorting
#       by value alone fails: [100, 100] and [60, 10] with capacity 10.
#     - I wrote `minimum = value * min(weight, capacity)` and used it both as the
#       value added and as the weight removed from capacity (capacity went negative).
#       One variable was doing two jobs again, as in problem 1. The fix is two
#       variables: `taken` is a weight, `value_of_part` is a value.
#     - I then subtracted the whole `weight` from capacity instead of `taken`.
#     - I gave the time as O(n) and left out the sort. It is O(n log n).
#
# PROOF: exchange argument, to write next.
#
# Time: O(n log n) for the sort. Space: O(1) extra, apart from the sort.
#


def fractional_knapsack(items: list[list[int]], capacity: int) -> int:
    items.sort(key=lambda item: item[0] / item[1], reverse=True)
    total = 0
    for value, weight in items:
        taken = min(weight, capacity)    # a weight: the item or the bag runs out
        value_of_part = value * taken / weight    # the share of the item's value
        total += value_of_part
        capacity -= taken
    return math.floor(total)


# =============================================================================
# LC 1221. BALANCED STRING SPLIT (Easy, from the Dec 30 mock)
# =============================================================================
#
# s is balanced: it has as many L as R. Cut it into the largest number of pieces
# so that every piece is balanced too, and return that number.
# Limits: 2 <= len(s) <= 1000, s contains only L and R.
#
#     balanced_string_split("RLRRLLRLRL") -> 4
#     The pieces are RL, RRLL, RL, RL.
#
# PROOF TYPE
#     Direct proof by an upper bound: no split can cut more often than greedy, and
#     greedy's own split is valid. There is nothing to swap, so it is not an
#     exchange argument.
#
"""
Claim: cutting every time the running count returns to 0 gives the largest
number of balanced pieces.

Proof (every cut point is forced to be a zero point):
Let count = (number of R) - (number of L) in the prefix read so far.
Call a position a "zero point" if count == 0 there.

1. Any valid split can only cut at zero points.
Everything before a cut is a run of whole balanced pieces, so that prefix has as
many R as L, so count == 0 at the cut.

2. Greedy cuts at every zero point, so no split has more cuts than greedy.
Any other valid split uses a subset of the same cut points.

3. Greedy's pieces are balanced.
A piece sits between two zero points in a row. Its R minus L is 0 - 0 = 0, so it
has as many R as L.

By 2 greedy has the most pieces possible, and by 3 its split is valid.

Time: O(n), one pass. Space: O(1).
"""


def balanced_string_split(s: str) -> int:
    ans = 0
    r_count = 0    # R minus L in the prefix read so far

    for char in s:
        if char == "R":
            r_count += 1
        elif char == "L":
            r_count -= 1
        if r_count == 0:    # a zero point: cut here
            ans += 1
    return ans


# =============================================================================
# LC 455. ASSIGN COOKIES (Easy, from the Dec 30 mock)
# =============================================================================
#
# Each child i is content with a cookie of size at least greed[i]. Each child gets
# at most one cookie. Return the largest number of content children.
#
#     assign_cookies([3, 1, 2], [2, 1]) -> 2
#     Sorted: greed [1, 2, 3], cookies [1, 2]. Cookie 1 feeds child 1, cookie 2
#     feeds child 2.
#
# WHAT I GOT WRONG FIRST
#     - I paired the sorted lists with `zip(cookies, greed)`. zip moves to the next
#       child even when the cookie was too small, so that child never gets another
#       try. greed [2], cookies [1, 3] gave 0 instead of 1. The fix: loop over the
#       cookies and move to the next child only after feeding the current one.
#     - I planned to prove it like problem 1, by showing a swap "gives < 0". Here
#       there is no strict improvement. The swap only shows that the number of
#       content children does not drop.
#
"""
Claim: sort both lists; give each child, least greedy first, the smallest
cookie that satisfies them. This gives the largest number of content children.

Proof (exchange argument):
Let g = the least greedy child, c = the smallest cookie with c >= g.
Greedy gives c to g.

0. Cookies smaller than g fit nobody (g is the least greedy), so skipping them
loses nothing. If no cookie fits g, no cookie fits anyone: answer 0.

1. Take any optimal assignment OPT that does not give c to g. Cases:
    a. g has a cookie c' and c went to another child g'.
       Swap them. c >= g by choice of c. c' >= c (c is the smallest that fits g)
       and c >= g', so c' >= g'. Both still content.
    b. g has a cookie c', and c is unused.
       Give g the cookie c instead. g still content.
    c. g has no cookie, and c went to another child g'.
       Give c to g instead. One content child replaces another.
    d. g has no cookie, and c is unused.
       Give c to g: count goes up by 1, so OPT was not optimal. Impossible.

2. In a-c the count stays the same and no other child's cookie changes.
So some optimal assignment gives c to g, the same first move as greedy.

3. Remove g and c. What is left is the same problem on fewer children and cookies,
so repeat the argument (induction). Greedy matches an optimal assignment on every
step, so greedy is optimal.

Time: O(n log n + m log m), n = len(greed), m = len(cookies); the two sorts
dominate, the pass after is O(n + m).
Space: O(1) extra, apart from the sort (Timsort can use O(n)).
"""


def assign_cookies(greed: list[int], cookies: list[int]) -> int:
    greed.sort()
    cookies.sort()
    content = 0    # children fed so far, and the index of the next child to feed

    for c in cookies:
        if content < len(greed) and c >= greed[content]:
            content += 1    # this cookie feeds the least greedy unfed child
    return content


# =============================================================================
# TESTS
# =============================================================================

TESTS = [
    (min_total_waiting, ([3, 2, 1],), 4),
    (min_total_waiting, ([5],), 0),
    (min_total_waiting, ([1, 2, 3],), 4),
    (min_total_waiting, ([2, 2, 2],), 6),
    (min_total_waiting, ([4, 1],), 1),
    (min_total_waiting, ([10000] * 3,), 30000),
    (fewest_notes, (125,), 3),
    (fewest_notes, (43,), 5),
    (fewest_notes, (0,), 0),
    (fewest_notes, (99,), 10),
    (fewest_notes, (100,), 1),
    (fewest_notes, (10**9,), 10**7),
    (assign_apartments, ([60, 45, 80, 60], [30, 60, 75], 5), 2),
    (assign_apartments, ([45, 60], [60], 5), 1),    # too big: move the applicant
    (assign_apartments, ([60, 62], [60, 61], 5), 2),
    (assign_apartments, ([10, 20], [100], 0), 0),
    (assign_apartments, ([], [50], 5), 0),
    (assign_apartments, ([50, 50, 50], [50], 0), 1),
    (fractional_knapsack, ([[60, 10], [100, 20], [120, 30]], 50), 240),
    (fractional_knapsack, ([[10, 3]], 2), 6),
    (fractional_knapsack, ([[5, 5]], 10), 5),
    (fractional_knapsack, ([], 7), 0),
    (fractional_knapsack, ([[9, 3]], 0), 0),
    (fractional_knapsack, ([[1, 1], [100, 60], [60, 30]], 50), 93),
    (balanced_string_split, ("RLRRLLRLRL",), 4),
    (balanced_string_split, ("RL",), 1),
    (balanced_string_split, ("LLLLRRRR",), 1),
    (balanced_string_split, ("RLRRRLLRLL",), 2),
    (balanced_string_split, ("LRLRLR",), 3),
    (assign_cookies, ([3, 1, 2], [2, 1]), 2),
    (assign_cookies, ([2], [1, 3]), 1),    # the case zip got wrong
    (assign_cookies, ([1, 2, 3], [1, 1]), 1),
    (assign_cookies, ([1, 2], [1, 2, 3]), 2),
    (assign_cookies, ([5], [1, 2]), 0),
    (assign_cookies, ([1, 2], []), 0),
]


def run_tests() -> None:
    passed = 0
    for func, args, expected in TESTS:
        shown = repr(args)[1:-2] if len(args) == 1 else repr(args)[1:-1]
        got = func(*[list(a) if isinstance(a, list) else a for a in args])
        ok = got == expected
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {func.__name__}({shown}) -> {got}"
              + ("" if ok else f", expected {expected}"))
    print(f"\n{passed} of {len(TESTS)} passed")


if __name__ == "__main__":
    run_tests()
