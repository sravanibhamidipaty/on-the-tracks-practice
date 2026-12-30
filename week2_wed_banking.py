"""
WEEK 2 WEDNESDAY, MOCK 2: BANKING SYSTEM (60 minutes, 4 phases)

    python week2_wed_banking.py              tests YOUR code below
    python week2_wed_banking.py --solution   tests week2_wed_banking_solution.py

Same spec and same checks as the browser mock. Like the mock, the tests stop at the first
phase that isn't finished. Don't read ahead: Phase 4 is easier if Phase 3 is clean.

TIME BOXES   Phase 1: 8   Phase 2: 5   Phase 3: 20   Phase 4: 22   Spare: 5
BUILD ORDER  Phases 1-2: Account + a dict. Phase 3: a dict of PENDING transfers, and
             refund expired ones before every call. Phase 4: history per account id.
STUCK > 10 MIN on one thing? Open the solution, read ONLY that part, close it, retype it.

GENERAL RULES
  Every method takes a timestamp (int, ms) first. Timestamps are unique and strictly
  increasing across calls. Amounts are non-negative ints.
"""

import sys

DAY = 86_400_000

# =============================================================================
# PHASE 1: ACCOUNTS
#   create_account -> True, or False if the id already exists. Starts at balance 0.
#   deposit        -> new balance, or None if there's no such account.
#   pay            -> new balance, or None if no such account or not enough money.
#
# PHASE 2: RANKING
#   top_activity(n) -> the top n accounts as "<id>(<activity>)".
#     Activity = sum of all SUCCESSFUL deposits and payments (300 in + 200 out = 500).
#     Sort by activity, highest first; ties by id, alphabetically.
#     Fewer than n accounts -> return them all.
#
# PHASE 3: TRANSFERS WITH EXPIRY
#   transfer -> "transfer<k>", where k counts only successful transfers.
#     The amount leaves the source right away and is held.
#     None if source == target, either account is missing, or not enough money.
#   accept_transfer -> True, and the money lands in the target.
#     False if no such transfer, already accepted, expired, or this isn't its target.
#   Created at t: still acceptable at exactly t + DAY. At t + DAY + 1 it has expired and
#     the money is back in the source. EVERY later call must see that refund.
#   Activity: a transfer counts only once ACCEPTED, and then for both accounts.
#
# PHASE 4: MERGE + HISTORY
#   merge_accounts(1, 2): merge account 2 INTO account 1.
#     False if the ids are equal or either account is missing. Otherwise True, and:
#       - pending transfers FROM 2 are cancelled: back to 2, and so into 1
#       - pending transfers from 1 TO 2 are cancelled: refunded to 1
#       - any other pending transfer TO 2 now goes to 1, which can accept it
#       - 1's balance and activity both grow by 2's
#       - 2 is gone; its id can be created again as a fresh account
#   get_balance(time_at) -> the balance at that time, AFTER any call made at that time.
#     None if the account didn't exist then (not created yet, or already merged away).
# =============================================================================


class BankingSystem:
    def __init__(self):
        pass

    def create_account(self, timestamp: int, account_id: str) -> bool:
        raise NotImplementedError

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        raise NotImplementedError

    def pay(self, timestamp: int, account_id: str, amount: int) -> int | None:
        raise NotImplementedError

    def top_activity(self, timestamp: int, n: int) -> list[str]:
        raise NotImplementedError

    def transfer(self, timestamp: int, source_account_id: str, target_account_id: str,
                 amount: int) -> str | None:
        raise NotImplementedError

    def accept_transfer(self, timestamp: int, account_id: str, transfer_id: str) -> bool:
        raise NotImplementedError

    def merge_accounts(self, timestamp: int, account_id_1: str, account_id_2: str) -> bool:
        raise NotImplementedError

    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> int | None:
        raise NotImplementedError


# =============================================================================
# TESTS (the same checks as the browser mock; don't edit)
# =============================================================================

def test_phase1(BankingSystem, check):
    b = BankingSystem()
    check("create acc1", b.create_account(1, "acc1"), True)
    check("duplicate acc1", b.create_account(2, "acc1"), False)
    check("create acc2", b.create_account(3, "acc2"), True)
    check("deposit to missing account", b.deposit(4, "ghost", 2700), None)
    check("deposit acc1", b.deposit(5, "acc1", 2700), 2700)
    check("pay with insufficient funds", b.pay(6, "acc1", 3000), None)
    check("pay acc1", b.pay(7, "acc1", 200), 2500)
    check("pay from missing account", b.pay(8, "ghost", 1), None)
    check("deposit acc2", b.deposit(9, "acc2", 500), 500)
    check("second deposit accumulates", b.deposit(10, "acc2", 250), 750)
    check("create beta", b.create_account(11, "beta"), True)
    b.deposit(12, "beta", 400)
    check("pay exact balance -> 0", b.pay(13, "beta", 400), 0)
    check("pay from empty account", b.pay(14, "beta", 1), None)


def test_phase2(BankingSystem, check):
    b = BankingSystem()
    b.create_account(1, "acc1"); b.create_account(2, "acc2")
    b.deposit(3, "acc1", 2700); b.pay(4, "acc1", 3000); b.pay(5, "acc1", 200)
    b.deposit(6, "acc2", 500)
    check("top 1", b.top_activity(7, 1), ["acc1(2900)"])
    check("n larger than account count", b.top_activity(8, 5), ["acc1(2900)", "acc2(500)"])
    b.create_account(9, "acc3")
    check("zero-activity account included", b.top_activity(10, 5),
          ["acc1(2900)", "acc2(500)", "acc3(0)"])
    b.create_account(11, "zeta"); b.create_account(12, "beta")
    b.deposit(13, "zeta", 400); b.deposit(14, "beta", 400); b.pay(15, "acc2", 100)
    check("ties broken alphabetically", b.top_activity(16, 4),
          ["acc1(2900)", "acc2(600)", "beta(400)", "zeta(400)"])
    b.pay(17, "beta", 400)
    check("failed pay adds no activity", b.pay(18, "beta", 1), None)
    check("payments count as activity", b.top_activity(19, 3),
          ["acc1(2900)", "beta(800)", "acc2(600)"])
    check("top 0", b.top_activity(20, 0), [])


def test_phase3(BankingSystem, check):
    b = BankingSystem()
    b.create_account(1, "a"); b.create_account(2, "b"); b.create_account(3, "c")
    check("deposit a", b.deposit(4, "a", 2000), 2000)
    check("insufficient funds", b.transfer(5, "a", "b", 5000), None)
    check("transfer to self", b.transfer(6, "a", "a", 10), None)
    check("missing target", b.transfer(7, "a", "ghost", 10), None)
    check("first transfer", b.transfer(8, "a", "b", 1500), "transfer1")
    check("money is held", b.deposit(9, "a", 100), 600)
    check("held money can't be re-spent", b.pay(10, "a", 700), None)
    check("wrong account accepts", b.accept_transfer(11, "a", "transfer1"), False)
    check("unknown transfer id", b.accept_transfer(12, "b", "transfer99"), False)
    check("accept", b.accept_transfer(13, "b", "transfer1"), True)
    check("target credited", b.deposit(14, "b", 0), 1500)
    check("double accept", b.accept_transfer(15, "b", "transfer1"), False)
    check("accepted transfer counts for both sides",
          b.top_activity(16, 3), ["a(3600)", "b(1500)", "c(0)"])
    check("ids skip failed transfers", b.transfer(20, "a", "c", 500), "transfer2")
    check("expired 1 ms after window", b.accept_transfer(21 + DAY, "c", "transfer2"), False)
    check("refund visible after expiry", b.deposit(22 + DAY, "a", 0), 600)
    check("pending/expired transfers add no activity",
          b.top_activity(23 + DAY, 3), ["a(3600)", "b(1500)", "c(0)"])
    check("third transfer", b.transfer(30 + DAY, "b", "c", 1000), "transfer3")
    check("accept exactly at the boundary",
          b.accept_transfer(30 + 2 * DAY, "c", "transfer3"), True)
    check("c balance", b.deposit(31 + 2 * DAY, "c", 0), 1000)
    b.transfer(40 + 2 * DAY, "b", "c", 200)
    check("refund lands with no call on b in between", b.pay(50 + 4 * DAY, "b", 500), 0)


def test_phase4(BankingSystem, check):
    b = BankingSystem()
    for i, a in enumerate(["a1", "a2", "a3"], 1):
        b.create_account(i, a)
    b.deposit(4, "a1", 2000); b.deposit(5, "a2", 2000); b.deposit(6, "a3", 2000)
    check("t1", b.transfer(7, "a1", "a3", 300), "transfer1")
    check("t2", b.transfer(8, "a1", "a2", 500), "transfer2")
    check("t3", b.transfer(9, "a2", "a3", 500), "transfer3")
    check("merge", b.merge_accounts(10, "a1", "a2"), True)
    check("merged balance", b.pay(11, "a1", 1000), 2700)
    check("merged-away account is gone", b.pay(12, "a2", 10), None)
    check("unrelated transfer still works", b.accept_transfer(13, "a3", "transfer1"), True)
    check("a1 -> a2 transfer cancelled", b.accept_transfer(14, "a2", "transfer2"), False)
    check("a2 -> a3 transfer cancelled", b.accept_transfer(15, "a3", "transfer3"), False)
    check("activity merged", b.top_activity(16, 3), ["a1(5300)", "a3(2300)"])
    check("balance before creation", b.get_balance(17, "a2", 1), None)
    check("balance at merge time", b.get_balance(18, "a2", 10), None)
    check("a2 history kept before merge", b.get_balance(19, "a2", 9), 1500)
    check("a1 at t=4", b.get_balance(20, "a1", 4), 2000)
    check("a1 at t=12", b.get_balance(21, "a1", 12), 2700)
    check("a1 between operations", b.get_balance(22, "a1", 8), 1200)
    check("merge with itself", b.merge_accounts(23, "a1", "a1"), False)
    check("merge missing account", b.merge_accounts(24, "a1", "a2"), False)
    b.create_account(30, "x"); b.create_account(31, "y")
    check("a3 -> y pending", b.transfer(33, "a3", "y", 100), "transfer4")
    check("merge y into x", b.merge_accounts(34, "x", "y"), True)
    check("incoming transfer redirected to x", b.accept_transfer(35, "x", "transfer4"), True)
    check("x balance", b.get_balance(36, "x", 35), 100)
    check("re-create merged id", b.create_account(37, "y"), True)
    check("old y gone at t=35", b.get_balance(38, "y", 35), None)
    check("new y exists", b.get_balance(39, "y", 37), 0)
    check("a3 -> x pending", b.transfer(40, "a3", "x", 1000), "transfer5")
    check("a3 during hold", b.get_balance(41 + DAY, "a3", 40 + DAY), 1200)
    check("a3 at the expiry instant", b.get_balance(42 + DAY, "a3", 41 + DAY), 2200)


PHASES = {1: test_phase1, 2: test_phase2, 3: test_phase3, 4: test_phase4}


if __name__ == "__main__":
    if "--solution" in sys.argv:
        from week2_wed_banking_solution import BankingSystem
    for phase, test in PHASES.items():
        passed, failures = 0, []

        def check(label, got, expected):
            global passed
            if got == expected:
                passed += 1
            else:
                failures.append(f"{label}\n          expected {expected!r}\n"
                                f"          got      {got!r}")

        try:
            test(BankingSystem, check)
        except NotImplementedError:
            print(f"TODO  Phase {phase}" + (f" ({passed} checks passed so far)" if passed else ""))
            break
        if failures:
            print(f"FAIL  Phase {phase}: {passed} passed, {len(failures)} failed")
            for message in failures[:5]:
                print(f"      {message}")
            break
        print(f"PASS  Phase {phase}: all {passed} checks")
    else:
        print("All four phases pass.")
