"""
WEEK 2 THURSDAY: GREEDY PROBLEM SET WITH PROOFS (from the Dec 30 mock)

    python week2_thu_greedy_proofs.py      runs the tests for every solved problem

Ten greedy problems, easy to hard. For each one: the code, the proof, and what I
got wrong on the way. This file is for sharing with my mentor for review.

PROGRESS
  Easy
    [x] 1. Shortest total waiting time (CLRS 16-2)    exchange argument
    [ ] 2. Fewest banknotes
    [ ] 3. Assign apartments
    [ ] 4. Fractional knapsack
  Medium
    [ ] 5. Fewest base stations
    [ ] 6. Smallest maximum lateness
    [ ] 7. Unit jobs with deadlines
  Hard
    [ ] 8. Movie festival with k friends
    [ ] 9. Drink the most potions
    [ ] 10. Two machines in a row

WHICH PROOF TO USE
    Exchange argument   the answer is an ordering or a pairing. Take a best answer
                        that differs from greedy, swap two items toward greedy, and
                        show the cost does not get worse.
    Greedy stays ahead  the answer is built pick by pick. Show that after every pick
                        greedy is at least as far along as any other answer.
    Forced choice       there is only one sensible move at each step.
"""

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
# TESTS
# =============================================================================

TESTS = [
    (min_total_waiting, ([3, 2, 1],), 4),
    (min_total_waiting, ([5],), 0),
    (min_total_waiting, ([1, 2, 3],), 4),
    (min_total_waiting, ([2, 2, 2],), 6),
    (min_total_waiting, ([4, 1],), 1),
    (min_total_waiting, ([10000] * 3,), 30000),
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
