"""
WEEK 2 WEDNESDAY, EVENING TRAIN: SLIDING WINDOW (offline, about 35 min)
Run it with: python week2_wed_sliding.py

  1. Read the notes (5 min)
  2. LC 3   Longest Substring Without Repeating Characters (15 min)
  3. LC 438 Find All Anagrams in a String (15 min)
  4. LC 424 Longest Repeating Character Replacement (only if there's time; else Thursday)

NOTES
  Use it for "longest / shortest / count of a CONTIGUOUS run that satisfies a rule".
  It needs a rule where growing can only break it and shrinking can only fix it. That's
  why LC 560 with negatives needs prefix sums instead (Monday's miss).

  VARIABLE window (LC 3, 424)                FIXED window (LC 438)
    for right in range(len(s)):                for right in range(len(s)):
        add s[right]                               add s[right]
        while the window breaks the rule:          if right >= size:
            remove s[left]; left += 1                  remove s[right - size]
        best = max(best, right - left + 1)         if the window matches: record its start

  Window length is right - left + 1.  Start of a fixed window is right - size + 1.
  Why O(n) and not O(n^2): left only moves forward, so each character is added once and
  removed at most once, even with the while loop inside the for loop.

  LC 3    Rule: no repeats. Keep a set (or last index seen).
  LC 438  Compare two letter counts. Delete a key when its count hits 0, or the two
          dicts won't be equal ({"a": 1, "b": 0} != {"a": 1}). Counter ignores the zeros.
  LC 424  Rule: (window length - count of the most common letter) <= k. The rest of the
          window is what you'd have to replace.
"""


def length_of_longest_substring(s: str) -> int:
    """LC 3"""
    raise NotImplementedError


def find_anagrams(s: str, p: str) -> list[int]:
    """LC 438: start indices of every anagram of p in s."""
    raise NotImplementedError


def character_replacement(s: str, k: int) -> int:
    """LC 424: longest run of one letter after replacing at most k letters."""
    raise NotImplementedError


# S1. Time and space of LC 3, and why isn't the nested while loop O(n^2)?
#
# S2. Why can LC 438 use a fixed window while LC 3 can't?
#
# S3. (Monday's miss) Why does a sliding window fail on LC 560 with negatives?


# =============================================================================
# TESTS (don't edit)
# =============================================================================

def test_lc3():
    assert length_of_longest_substring("abcabcbb") == 3
    assert length_of_longest_substring("bbbbb") == 1
    assert length_of_longest_substring("pwwkew") == 3
    assert length_of_longest_substring("") == 0
    assert length_of_longest_substring("abba") == 2
    assert length_of_longest_substring("dvdf") == 3


def test_lc438():
    assert find_anagrams("cbaebabacd", "abc") == [0, 6]
    assert find_anagrams("abab", "ab") == [0, 1, 2]
    assert find_anagrams("a", "ab") == []
    assert find_anagrams("aaaa", "aa") == [0, 1, 2]


def test_lc424():
    assert character_replacement("ABAB", 2) == 4
    assert character_replacement("AABABBA", 1) == 4
    assert character_replacement("AAAA", 0) == 4
    assert character_replacement("ABCDE", 1) == 2


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if not name.startswith("test_"):
            continue
        try:
            fn()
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
S1. O(n) time: left never moves back, so each character enters and leaves the window at
    most once (2n steps in total). Space O(min(n, alphabet)) for the set.
S2. An anagram of p always has exactly len(p) letters, so the size is known up front.
    In LC 3 the size is the answer you're looking for.
S3. With negatives, adding a number can make the sum smaller, so "too big, so shrink" is
    no longer always the right move. Use prefix sums: look up prefix - k, seed {0: 1}.
"""
