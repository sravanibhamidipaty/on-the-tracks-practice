"""
SOLUTION: Banking System (try the mock first!)
Paste this whole file into the browser mock, or run:
    python week2_wed_banking.py --solution

THE DESIGN IN ONE BREATH
  BankingSystem    the public methods. Coordinates the three classes below.
  Account          one account's balance and activity.
  PendingTransfers money on hold: create, look up, expire, cancel, redirect.
  BalanceHistory   "what was the balance at time t?"

PATTERNS AND SOLID, AND WHERE THEY EARN THEIR PLACE
  Facade     callers only see BankingSystem, never the classes behind it.
  Decorator  @refunds_first runs the expiry check before every public method. Phase 3
      adds one line above each method instead of editing its body. -> Open/Closed
  Single Responsibility  history, holds and accounts each have one reason to change.
  One door for money  _change_balance() is the ONLY place a balance changes, so the
      history can never disagree with the balance.

THE THREE IDEAS THAT MAKE IT SHORT
  1. A transfer is either in the pending dict or it isn't. Accepted, expired, cancelled
     and never-existed all look the same: not there -> False.
  2. Every transfer lasts the same time, so creation order IS expiry order. A dict keeps
     insertion order, so stop at the first one that hasn't expired. No heap needed.
  3. History belongs to the account ID, not the Account object. A merge writes None at
     that time, and re-creating the id just writes 0 after it.

COST (A = accounts, P = pending transfers, E = history entries for one account)
  deposit, pay, transfer, accept: O(1), plus refunds, and each transfer expires once.
  top_activity: O(A log A).  merge_accounts: O(P).  get_balance: O(log E), binary search.

WHAT TO SAY BEFORE CODING
  "Every call first refunds expired transfers, so all later reads are correct. Pending
   transfers sit in a dict in creation order, which is also expiry order. All balance
   changes go through one method that also writes history, so get_balance is a binary
   search."

THE TWO TRAPS
  Expiry is at t + DAY + 1, not t + DAY: accepting at exactly t + DAY still works.
  Record a refund at the time it EXPIRED, not when you noticed it. Otherwise get_balance
  is wrong for the time in between.

FOLLOW-UPS
  Two pays at once?  Check-then-act race: both see enough money. Hold a lock around the
      check and the change. For a transfer, lock both accounts in id order (no deadlock).
  Must survive a restart?  Write each change to a database in one transaction, with an
      append-only ledger table. BalanceHistory is already shaped like one.
"""

from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
from functools import wraps

DAY = 86_400_000


@dataclass
class Account:
    account_id: str
    balance: int = 0
    activity: int = 0


@dataclass
class Transfer:
    transfer_id: str
    source_id: str
    target_id: str
    amount: int
    refund_at: int          # first millisecond when it can no longer be accepted


class PendingTransfers:
    """Transfers still on hold, oldest first."""

    def __init__(self):
        self._pending: dict[str, Transfer] = {}
        self._created = 0

    def create(self, timestamp: int, source_id: str, target_id: str, amount: int) -> str:
        self._created += 1
        transfer_id = f"transfer{self._created}"
        self._pending[transfer_id] = Transfer(
            transfer_id, source_id, target_id, amount, refund_at=timestamp + DAY + 1)
        return transfer_id

    def get(self, transfer_id: str) -> Transfer | None:
        return self._pending.get(transfer_id)

    def remove(self, transfer: Transfer) -> None:
        del self._pending[transfer.transfer_id]

    def remove_expired(self, timestamp: int) -> list[Transfer]:
        expired = []
        for transfer in self._pending.values():
            if transfer.refund_at > timestamp:
                break                               # everything after it is newer
            expired.append(transfer)
        for transfer in expired:
            self.remove(transfer)
        return expired

    def remove_for_merge(self, kept_id: str, removed_id: str) -> list[Transfer]:
        """Cancel what the merge cancels, and redirect the rest to the kept account."""
        cancelled = []
        for transfer in list(self._pending.values()):
            if transfer.source_id == removed_id:
                cancelled.append(transfer)
            elif transfer.target_id == removed_id:
                if transfer.source_id == kept_id:
                    cancelled.append(transfer)
                else:
                    transfer.target_id = kept_id
        for transfer in cancelled:
            self.remove(transfer)
        return cancelled


class BalanceHistory:
    """Per account id: (time, balance) in time order. A None balance means 'no account'."""

    def __init__(self):
        self._entries: dict[str, list[tuple[int, int | None]]] = defaultdict(list)

    def record(self, timestamp: int, account_id: str, balance: int | None) -> None:
        self._entries[account_id].append((timestamp, balance))

    def balance_at(self, account_id: str, time_at: int) -> int | None:
        entries = self._entries.get(account_id, [])     # .get so a read adds no key
        i = bisect_right(entries, time_at, key=lambda entry: entry[0])
        return entries[i - 1][1] if i > 0 else None


def refunds_first(method):
    """Refund expired transfers before running any public method."""
    @wraps(method)
    def wrapper(self, timestamp, *args, **kwargs):
        self._refund_expired(timestamp)
        return method(self, timestamp, *args, **kwargs)
    return wrapper


class BankingSystem:
    def __init__(self):
        self._accounts: dict[str, Account] = {}
        self._transfers = PendingTransfers()
        self._history = BalanceHistory()

    # ---- Phase 1: accounts ----
    @refunds_first
    def create_account(self, timestamp: int, account_id: str) -> bool:
        if account_id in self._accounts:
            return False
        self._accounts[account_id] = Account(account_id)
        self._history.record(timestamp, account_id, 0)
        return True

    @refunds_first
    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        account = self._accounts.get(account_id)
        if account is None:
            return None
        account.activity += amount
        return self._change_balance(timestamp, account, amount)

    @refunds_first
    def pay(self, timestamp: int, account_id: str, amount: int) -> int | None:
        account = self._accounts.get(account_id)
        if account is None or account.balance < amount:
            return None
        account.activity += amount
        return self._change_balance(timestamp, account, -amount)

    # ---- Phase 2: ranking ----
    @refunds_first
    def top_activity(self, timestamp: int, n: int) -> list[str]:
        ranked = sorted(self._accounts.values(), key=lambda a: (-a.activity, a.account_id))
        return [f"{a.account_id}({a.activity})" for a in ranked[:n]]

    # ---- Phase 3: transfers with expiry ----
    @refunds_first
    def transfer(self, timestamp: int, source_account_id: str, target_account_id: str,
                 amount: int) -> str | None:
        source = self._accounts.get(source_account_id)
        if (source is None or target_account_id not in self._accounts
                or source_account_id == target_account_id or source.balance < amount):
            return None
        self._change_balance(timestamp, source, -amount)        # held, not activity yet
        return self._transfers.create(timestamp, source_account_id, target_account_id, amount)

    @refunds_first
    def accept_transfer(self, timestamp: int, account_id: str, transfer_id: str) -> bool:
        transfer = self._transfers.get(transfer_id)
        if transfer is None or transfer.target_id != account_id:
            return False
        self._transfers.remove(transfer)
        source, target = self._accounts[transfer.source_id], self._accounts[account_id]
        source.activity += transfer.amount
        target.activity += transfer.amount
        self._change_balance(timestamp, target, transfer.amount)
        return True

    # ---- Phase 4: merge and history ----
    @refunds_first
    def merge_accounts(self, timestamp: int, account_id_1: str, account_id_2: str) -> bool:
        kept, removed = self._accounts.get(account_id_1), self._accounts.get(account_id_2)
        if kept is None or removed is None or kept is removed:
            return False
        for transfer in self._transfers.remove_for_merge(account_id_1, account_id_2):
            self._refund(timestamp, transfer)
        kept.activity += removed.activity
        self._change_balance(timestamp, kept, removed.balance)
        del self._accounts[account_id_2]
        self._history.record(timestamp, account_id_2, None)     # gone from now on
        return True

    @refunds_first
    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> int | None:
        return self._history.balance_at(account_id, time_at)

    # ---- helpers ----
    def _change_balance(self, timestamp: int, account: Account, delta: int) -> int:
        """The only place a balance changes, so the history always matches."""
        account.balance += delta
        self._history.record(timestamp, account.account_id, account.balance)
        return account.balance

    def _refund(self, timestamp: int, transfer: Transfer) -> None:
        self._change_balance(timestamp, self._accounts[transfer.source_id], transfer.amount)

    def _refund_expired(self, timestamp: int) -> None:
        for transfer in self._transfers.remove_expired(timestamp):
            self._refund(transfer.refund_at, transfer)          # when it expired, not now
