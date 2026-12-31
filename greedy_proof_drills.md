# Greedy proof drills (offline, for the train)

How to use this: cover the answers at the bottom. Write each proof on paper or in a
plain text file, then check. Say the "spoken version" out loud once per proof.

---

## Part 1. The recipe (5 minutes, write it from memory first)

### Which proof type?

| The answer is... | Use | One-line idea |
|---|---|---|
| an ordering or a pairing | Exchange argument | Take an optimal answer that differs from greedy, swap toward greedy, show it is not worse |
| built pick by pick (a count) | Greedy stays ahead | After every pick, greedy is at least as far along as any other answer |
| forced at every step | Upper bound / forced choice | Every valid answer can only use greedy's choices, and greedy uses all of them |

### Exchange argument in 5 lines

1. **Claim.** State exactly what greedy does (what it sorts by, what it picks).
2. **Assume.** Take an optimal answer OPT that differs from greedy.
3. **Find the difference.** Name the two items where OPT disagrees with greedy.
4. **Swap.** Change OPT toward greedy at that spot. Show two things:
   - still valid (nothing breaks, nobody else is affected)
   - not worse (the change is <= 0 for a cost, >= 0 for a value or a count)
5. **Finish.** Either "strictly better, so OPT was not optimal: contradiction", or
   "equally good, so repeat until OPT is greedy".

### Strict or not strict?

| Problem | Swap result | Ending |
|---|---|---|
| Shortest total waiting time | b - a < 0, strictly better | contradiction |
| Fractional knapsack | value goes up, strictly better | contradiction |
| Assign cookies | count stays the same | repeat (induction) |
| Smallest maximum lateness | max lateness does not go up | repeat (induction) |

This is the miss from this morning: cookies has no "< 0". Check the table before
you write the last line of a proof.

---

## Part 2. Rewrite from memory (20 minutes)

You already have these three in `week2_thu_greedy_proofs.py`. Close the file and write
each proof again, then compare.

1. Shortest total waiting time: adjacent pair a then b with a > b. What is T? What are
   the waits before and after? Who else is affected?
2. Assign cookies: who are g and c? Write the four cases a to d.
3. Balanced string split: what is a zero point? Why can every valid split only cut at
   zero points? Why are greedy's pieces balanced?

Two recall questions from this morning:

- Why must the prefix before any cut be balanced?
- Why is `content` both the count of fed children and the index of the next child?

---

## Part 3. New proofs, fill in the blanks (25 minutes)

### Drill 1. Fractional knapsack (you coded this today)

Claim: sort by value/weight, highest first; take each item whole while it fits, then a
fraction of the next one.

- Suppose OPT differs from greedy. Then there is an item a with a ______ rate that OPT
  did not take fully, and an item b with a ______ rate that OPT took some of.
- Swap: remove a small weight d of ______ and add the same weight d of ______.
- Weight in the bag changes by ______.
- Value changes by d x ( ______ - ______ ), which is ______ 0.
- So OPT was ______. Ending: ______.
- What if the two rates are equal?

### Drill 2. Fewest banknotes (notes 1, 5, 10, 20, 50, 100)

Claim: always take the largest note that fits.

- In any optimal answer, how many 1s can there be at most? Why?
- How many 5s at most? How many 10s at most?
- So the notes smaller than a note N always add up to ______ than N.
- Why does that force the largest note to be used whenever it fits?
- Give a note set where greedy fails, with the amount.

### Drill 3. Assign apartments (standard version)

Each applicant wants size a and accepts any apartment within k of it. Each apartment
goes to at most one applicant. Largest number of matches.

Greedy: sort both, two pointers on the smallest applicant a and smallest apartment b.

- If b < a - k: ______ (who can never use this apartment?)
- If b > a + k: ______ (which later apartments could this applicant use?)
- Otherwise: match them. Which proof from this morning does the exchange copy?

### Drill 4. Fewest base stations (standard version)

Houses at points on a line. A station covers every house within distance r. Fewest
stations to cover all houses.

Greedy: take the leftmost uncovered house p, put a station at p + r, skip everything it
covers, repeat.

- Which proof type? (The answer is a count built pick by pick.)
- Any answer must cover house p. Where can that station sit at the farthest right?
- So greedy's first station covers at least as far right as ______.
- State the "stays ahead" line for station number k.

### Drill 5. Smallest maximum lateness (standard version)

Jobs with a duration and a deadline, one machine. Lateness = finish time - deadline (0 if
early). Make the largest lateness as small as possible.

Greedy: sort by deadline, earliest first.

- Take an order with two adjacent jobs i then j where deadline_i > deadline_j. Swap them.
- Jobs before and after the pair: ______.
- Job j now finishes ______, so its lateness ______.
- Job i now finishes at time f, where f is the time ______ used to finish.
- New lateness of i is f - d_i. Compare it with the old lateness of j, f - d_j: ______.
- So the maximum ______. Strict or not strict?

---

## Answers

### Recall questions

- The prefix before a cut is made of whole balanced pieces that do not overlap. Each has
  as many R as L, so the sum does too.
- Children are fed in sorted order and none is skipped, so the fed children are exactly
  indexes 0 to k - 1 and the next one is index k.

### Drill 1. Fractional knapsack

Let rate = value / weight.

1. Assume OPT differs from greedy. Greedy fills the bag in rate order, so OPT must have
   left out some of an item a while taking some of an item b with rate_a > rate_b.
2. Swap: remove weight d of b and add weight d of a, where d is at most the unused part
   of a and at most the amount of b taken.
3. Still valid: the weight in the bag changes by 0.
4. Value changes by d x (rate_a - rate_b) > 0. Strictly better.
5. That contradicts OPT being optimal. So no optimal answer leaves out a better-rate
   item while holding a worse-rate one, which is exactly greedy.

Equal rates: the swap changes the value by 0, so ties can go in any order.

Why this fails for 0/1 knapsack: you cannot remove "weight d" of an item. Items are all
or nothing, so the swap may not fit, and space can be wasted.

Spoken version: "If an optimal answer skipped part of a better-rate item while holding a
worse-rate one, I trade the same weight from worse to better. Weight is unchanged and
value goes up, so it was not optimal."

Time O(n log n) for the sort, O(1) extra space apart from the sort.

### Drill 2. Fewest banknotes

- At most four 1s: five 1s can be replaced by one 5 (4 fewer notes).
- At most one 5: two 5s become one 10. At most one 10: two 10s become one 20.
- At most two 20s: three 20s become 50 + 10. And not two 20s with a 10: that is one 50.
  At most one 50: two 50s become one 100.
- So in an optimal answer the notes smaller than N add up to less than N. Notes below 5
  total at most 4. Below 10: at most 4 + 5 = 9. Below 20: at most 9 + 10 = 19. Below
  50: at most 20 + 20 + 5 + 4 = 49. Below 100: at most 49 + 50 = 99.
- If the amount left is at least N and the answer did not use N, the smaller notes would
  have to add up to at least N. They cannot, so N must be used. That is greedy's move.
- Greedy fails for notes 1, 3, 4 with amount 6: greedy gives 4 + 1 + 1 (3 notes), best
  is 3 + 3 (2 notes). There, two 3s cannot be replaced by fewer notes, so the bound
  breaks. For arbitrary notes use DP (LC 322 Coin Change).

Proof type: exchange (replace several small notes by one larger note).

### Drill 3. Assign apartments

- b < a - k: too small for the smallest applicant, so too small for everyone. Drop the
  apartment.
- b > a + k: too big for this applicant, and every later apartment is bigger. Drop the
  applicant.
- Otherwise match a with b. Same exchange as Assign cookies: if OPT gives a the
  apartment b' and gives b to a', swap. a with b fits by the check. a' with b' fits
  because b' <= a + k <= a' + k and b' >= b >= a' - k. The count stays the same, so
  repeat. Not strict.

### Drill 4. Fewest base stations

Greedy stays ahead.

- A station covering p must sit at most at p + r. Greedy puts it exactly there, so it
  covers at least as far right as any other answer's first station.
- Stays-ahead line: after k stations, greedy has covered at least as far right as the
  first k stations of any other answer (induction: the next uncovered house for greedy
  is no further left, and greedy again pushes its station as far right as allowed).
- So if another answer finishes with m stations, greedy has finished by m too.

### Drill 5. Smallest maximum lateness

- Jobs before and after the pair: unchanged. The pair takes the same total time.
- Job j now finishes earlier, so its lateness does not go up.
- Job i now finishes at f, the time j used to finish.
- New lateness of i is f - d_i < f - d_j, the old lateness of j, because d_i > d_j.
- So the maximum does not go up. Not strict: repeat swaps until the order is sorted by
  deadline, never making it worse.
