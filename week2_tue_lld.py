"""
WEEK 2 TUESDAY: LLD mock prep (offline train kit; run it with: python week2_tue_lld.py)

MORNING TRAIN (about 60 min)
  Part A  The top-down LLD framework, read it twice (5 min)
  Part B  7 review questions, write answers in comments (10 min)
  Part C  Parking lot on PAPER, top-down, no code yet (15 min)
  Part D  Parking lot in code, make the tests pass (30 min)

EVENING TRAIN (about 60 min, before the mock)
  Part E  LC 146 LRU Cache from memory, dict + doubly linked list (15 min)
  Part F  Vending machine on PAPER only: states and classes (15 min)
  Part G  Retype the mock opening script until it's automatic (5 min)
  Part I  Name the pattern: 13 scenarios (10 min)
  Then    Reread Part H's "confusable three" and your misses (10 min)

Part H (all 13 design patterns) is a cheat sheet: skim it in the morning
if you finish early, and reread it before the mock.
Answers to Parts B and I are at the very bottom.
"""

import threading
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


# =============================================================================
# PART A: THE TOP-DOWN LLD FRAMEWORK (say these steps out loud in the mock)
# =============================================================================
#
# 1. CLARIFY (3-5 min). Functional requirements: what must it do?
#    Out of scope: what won't you build? Ask about scale only if it changes
#    the design (one lot or many? multiple threads?).
# 2. CORE ENTITIES. Underline the nouns in the requirements: Vehicle, Spot,
#    Ticket, ParkingLot. Fixed sets of values become Enums (VehicleType).
# 3. RELATIONSHIPS. has-a = composition (ParkingLot HAS Spots).
#    is-a = inheritance (HourlyPricing IS A PricingStrategy).
#    Prefer composition; use inheritance for a true "is-a" with shared behavior.
# 4. PUBLIC API. The few methods a caller needs: park(), unpark(), available().
#    Say each one's inputs, outputs and errors.
# 5. KEY FLOWS. Walk one happy path and one failure: lot full, unknown ticket.
# 6. PATTERNS, only where they earn their place:
#      Strategy -> swap an algorithm (pricing, spot choice) without editing the class
#      State    -> behavior changes with state (vending machine, elevator)
#      Factory  -> create the right subclass from a type
#      Observer -> notify listeners (display boards, alerts)
#      Singleton -> say you'd avoid it; pass dependencies in instead (testable)
# 7. CONCURRENCY. Two callers at once: what's shared? Guard check-then-act
#    with a lock.
# 8. EXTENSIBILITY. Name one change and show it touches one class
#    (a new vehicle type, a new pricing rule).
# 9. CODE the core classes. Keep methods small; raise clear errors.


# =============================================================================
# PART B: REVIEW QUESTIONS (write your answer under each one)
# =============================================================================
#
# B1. (Missed Dec 27) When does a type hint need quotes, e.g. "Node | None"?
#
#     When it names a class that isn't defined yet at that point, usually a class
#     referring to itself, like next: "Node | None" inside Node.
#     Before 3.14: quote it, or use from __future__ import annotations.
#     From 3.14: annotations are evaluated lazily, so quotes aren't needed.
#
# B2. (Missed Dec 21) A @dataclass with eq=True can't go in a set. Why, and
#     what's the fix?
#
#     eq=True generates __eq__ from the fields, and Python sets __hash__ to None.
#     Equal objects must have equal hashes, and mutable fields could change the hash
#     while the object is in a set.
#     Fix: frozen=True, which makes it immutable and gives it a field-based hash.
#
# B3. (Missed Dec 27) LRU Cache: the dict finds the node in O(1). What makes
#     remove and move-to-front O(1)?
#
#     The doubly linked list. Each node has prev and next, so I can unlink it from the
#     middle without walking the list. Adding at the front is O(1) via head.next.
#     Dummy head and tail mean the LRU node is always tail.prev, with no edge-case checks.
#
# B4. Composition vs inheritance: give one example of each from a parking lot.
#
#     Composition (has-a): ParkingLot has Levels, and Levels have Spots. They belong to
#     the lot.
#     Inheritance (is a kind of): HourlyPricing is a PricingStrategy.
#     Vehicle types stay an Enum unless each type needs different behavior.
#
# B5. What problem does the Strategy pattern solve for parking-lot pricing?
#     Which SOLID principle is that?
#
#     Pricing rules change often, so I put them behind a PricingStrategy interface and
#     pass one into ParkingLot. Weekend pricing means adding a class, not editing the lot.
#     That's Open/Closed. ParkingLot depending on the abstraction is Dependency Inversion.
#
# B6. Two cars call park() at the same moment and both see one free spot.
#     What goes wrong, and what's the fix?
#
#     A check-then-act race: both threads see the spot free before either marks it taken,
#     so both get the same spot.
#     Fix: hold a lock around find-free-spot + mark-taken + issue-ticket, so it's one step
#     and the second caller sees the updated state.
#     Across servers: use a conditional database update instead.
#
# B7. How do you make an abstract class in Python, and what happens if you
#     instantiate it?
#
#     Subclass ABC and mark methods with @abstractmethod. Instantiating the abstract
#     class, or any subclass that hasn't implemented every abstract method, raises
#     TypeError. The check happens at instantiation, not when the class is defined.
#
#         class PricingStrategy(ABC):
#             @abstractmethod
#             def fee(self, vehicle_type, hours): ...
#
#         PricingStrategy()               # TypeError
#         class Broken(PricingStrategy):  # defining it is fine...
#             pass
#         Broken()                        # ...TypeError here: fee isn't implemented
#
#     Instantiating = creating an object. __new__ creates it, then __init__ initializes
#     it. For an abstract class, the creation step fails, so __init__ never runs.
#
# B0. (Monday's warm-up) What does 11 % -4 return?
#
#     -1. Quotient first: 11 // -4 = -3 (-2.75 floors toward negative infinity).
#     Multiply back: -3 * -4 = 12. Subtract: 11 - 12 = -1.
#     Check: signs differ, so 11 % 4 = 3, then 4 - 3 = 1, with k's sign -> -1.
#     Rule: r = a - k * floor(a / k), and the result takes k's sign.


# =============================================================================
# PART C: PARKING LOT ON PAPER (top-down, steps 1-8 of Part A, no code)
# =============================================================================
#
# Requirements for this practice (an interviewer would let you discover them):
#   - Spot types SMALL, COMPACT, LARGE, with a count of each.
#   - MOTORCYCLE fits any spot, CAR fits COMPACT or LARGE, TRUCK only LARGE.
#   - park() gives the SMALLEST spot that fits, or None if the lot is full.
#   - The same plate can't be parked twice (ValueError).
#   - unpark(ticket_id, hour) frees the spot and returns the fee.
#     An unknown or already-used ticket raises KeyError.
#   - Fee = rate for the vehicle type * hours, at least 1 hour.
#     Pricing must be swappable (pass it in).
#   - Hours are plain ints (0, 1, 2, ...) so tests are deterministic.
#
# On paper: entities, relationships, the API, one happy flow, one failure
# flow, where Strategy fits, and where a lock goes.
#
# C1. ENTITIES. Underline the nouns in the requirements. A noun with its own data or
#     behavior is a class, a fixed list of values is an Enum, and a single number is
#     just a field or a return value (so Fee isn't a class).
#
#     Enums:   VehicleType, SpotType
#     Classes: Vehicle (plate, type)          Spot (id, type, taken?)
#              Ticket (id, vehicle, spot, entry hour)
#              ParkingLot (spots, active tickets, pricing)
#              PricingStrategy (abstract) -> HourlyPricing (rates)
#
# C2. RELATIONSHIPS
#     ParkingLot has Spots                -> composition: it owns them
#     Ticket has a Vehicle                -> aggregation: it only refers to it
#     ParkingLot has a PricingStrategy    -> aggregation: passed in
#     HourlyPricing is a PricingStrategy  -> inheritance
#
# C3. PUBLIC API: inputs, output and errors for park, unpark, available.
#
#
# C4. ONE HAPPY FLOW, ONE FAILURE FLOW.
#
#
# C5. WHERE DOES THE LOCK GO, AND WHY?
#


# =============================================================================
# PART D: PARKING LOT IN CODE
# The tests use ONLY these names and signatures. Everything inside is yours:
# add Spot / Ticket classes, helpers, a lock, whatever your paper design says.
# =============================================================================

class VehicleType(Enum):
    MOTORCYCLE = "motorcycle"
    CAR = "car"
    TRUCK = "truck"


class SpotType(Enum):
    SMALL = "small"
    COMPACT = "compact"
    LARGE = "large"


@dataclass(frozen=True)
class Vehicle:
    plate: str
    type: VehicleType


class PricingStrategy(ABC):
    @abstractmethod
    def fee(self, vehicle_type: VehicleType, hours: int) -> int:
        ...


class HourlyPricing(PricingStrategy):
    """rate[vehicle_type] * hours, with hours at least 1."""

    def __init__(self, rates: dict[VehicleType, int]):
        raise NotImplementedError

    def fee(self, vehicle_type: VehicleType, hours: int) -> int:
        raise NotImplementedError


class ParkingLot:
    def __init__(self, spot_counts: dict[SpotType, int], pricing: PricingStrategy):
        raise NotImplementedError

    def park(self, vehicle: Vehicle, hour: int):
        """Return a ticket with .ticket_id and .spot_type, or None if full."""
        raise NotImplementedError

    def unpark(self, ticket_id: int, hour: int) -> int:
        """Free the spot and return the fee. Unknown ticket -> KeyError."""
        raise NotImplementedError

    def available(self, spot_type: SpotType) -> int:
        raise NotImplementedError


# =============================================================================
# PART E: LC 146 LRU CACHE FROM MEMORY (evening)
# Use a dict (key -> node) plus a doubly linked list with dummy head and tail.
# No OrderedDict: the interviewer wants to see the list.
# Most recent at the front; evict from the back.
# =============================================================================

class LRUCache:
    def __init__(self, capacity: int):
        raise NotImplementedError

    def get(self, key: int) -> int:
        raise NotImplementedError

    def put(self, key: int, value: int) -> None:
        raise NotImplementedError


# =============================================================================
# PART F: VENDING MACHINE ON PAPER ONLY (evening)
# =============================================================================
#
# Requirements: insert coins, select a product, dispense it and the change,
# refund before selecting. Products have a price and a stock count.
#
# On paper:
#   - The STATES (hint: idle, has money, dispensing, out of stock?) and which
#     actions are allowed in each. What happens on "select" with no money?
#   - The State pattern: one class per state with the same methods, and the
#     machine delegates to its current state. Why is that better than one
#     big if/elif on a status field?
#   - Classes: VendingMachine, Product, Inventory, the State classes.
#   - One flow: insert 2 coins -> select -> dispense -> change.
#   - Concurrency: one machine, one user at a time, so say why a lock is
#     less important here than in the parking lot.


# =============================================================================
# PART G: MOCK OPENING SCRIPT (retype it, then say it out loud)
# =============================================================================
#
# "Before I design anything, I'd like to clarify the requirements: what the
#  system must do, and what's out of scope. Then I'll pick out the core
#  entities, define how they relate, and sketch the public API. I'll walk
#  through one main flow and one failure case, call out any patterns and
#  concurrency issues as they come up, and then code the core classes.
#  I'll keep checking in with you as I go."


# =============================================================================
# PART H: DESIGN PATTERNS CHEAT SHEET (skim in the morning, reread before the mock)
# For each: what it's for -> when to say it in an LLD round -> a tiny Python shape.
# =============================================================================
#
# ---- CREATIONAL: how objects get made ----
#
# FACTORY: one place decides WHICH class to create from an input.
#   LLD: create EmailNotifier / SmsNotifier / PushNotifier from a config string.
#     NOTIFIERS = {"email": EmailNotifier, "sms": SmsNotifier}
#     def make_notifier(kind): return NOTIFIERS[kind]()
#
# ABSTRACT FACTORY: creates a FAMILY of related objects that must match.
#   LLD: a theme factory makes Button + Checkbox that are both Dark or both
#   Light; a cloud factory makes Storage + Queue for AWS or for GCP.
#     class UIFactory(ABC):   create_button(), create_checkbox()
#     class DarkFactory(UIFactory): ...  class LightFactory(UIFactory): ...
#
# SINGLETON: exactly one instance (config, connection pool, logger).
#   LLD: name it, then say you'd rather create one instance at startup and PASS
#   it in, because global state hides dependencies and makes tests hard.
#   In Python a module-level object is already a singleton. If you must:
#     class Config:
#         _instance = None
#         _lock = threading.Lock()
#         def __new__(cls):
#             with cls._lock:                     # thread-safe first creation
#                 if cls._instance is None:
#                     cls._instance = super().__new__(cls)
#             return cls._instance
#
# BUILDER: builds a complex object step by step, with many optional parts.
#   LLD: an HTTP request or SQL query with optional headers, filters, limits.
#     req = RequestBuilder("GET", url).header("A", "1").timeout(5).build()
#   Python note: say "for a few optional fields I'd use keyword arguments or
#   a dataclass with defaults; Builder pays off when construction has steps
#   or must be validated before build()".
#
# ---- BEHAVIORAL: how objects talk and decide ----
#
# OBSERVER: subjects notify subscribers when something happens.
#   LLD: display boards update when a spot frees up; price alerts; webhooks.
#     class SpotEvents:
#         def __init__(self): self._subs = []
#         def subscribe(self, fn): self._subs.append(fn)
#         def publish(self, event): [fn(event) for fn in self._subs]
#
# STRATEGY: swap an ALGORITHM chosen by the caller (your PricingStrategy).
#   LLD: pricing rules, spot-assignment rules, elevator scheduling, routing.
#
# COMMAND: a request becomes an OBJECT with execute() (and often undo()).
#   LLD: undo/redo in a text editor, queued jobs, elevator button presses.
#     class InsertText(Command):
#         def execute(self): doc.insert(pos, text)
#         def undo(self): doc.delete(pos, len(text))
#     history.append(cmd); cmd.execute()   ->   history.pop().undo()
#
# STATE: behavior changes with the object's own state; each state is a class.
#   LLD: vending machine, elevator (idle / moving up / moving down / maintenance),
#   order lifecycle. The machine delegates: self.state.insert_coin(self).
#   STRATEGY vs STATE: the CALLER picks a strategy and it doesn't change itself;
#   a state object SWITCHES the machine to the next state on its own.
#
# ---- STRUCTURAL: how objects are wrapped and combined ----
#
# ADAPTER: makes an incompatible interface fit the one you expect.
#   LLD: wrap the Stripe and PayPal SDKs so checkout only calls pay(amount).
#     class StripeAdapter(PaymentGateway):
#         def __init__(self, sdk): self.sdk = sdk
#         def pay(self, amount): self.sdk.create_charge(cents=amount * 100)
#
# DECORATOR: wraps an object with the SAME interface to ADD behavior
#   (logging, retries, caching), stackable.
#     class RetryingClient(HttpClient):
#         def __init__(self, inner): self.inner = inner
#         def get(self, url): ...retry around self.inner.get(url)...
#   Python's @decorator syntax wraps a FUNCTION the same way (your @retry).
#   Say both if asked.
#
# FACADE: one simple entry point over a complicated subsystem.
#   LLD: OrderService.checkout() calls Inventory, Payment and Shipping, so
#   callers don't need to know the steps.
#
# COMPOSITE: a tree where single items and groups share one interface.
#   LLD: a file system (File and Folder both have size(); a folder sums its
#   children), org charts, nested menus.
#     class Folder(Node):
#         def size(self): return sum(child.size() for child in self.children)
#
# PROXY: same interface, CONTROLS ACCESS to the real object:
#   lazy loading, caching, permission checks, rate limiting, remote calls.
#     class ImageProxy(Image):
#         def show(self):
#             if self._real is None: self._real = RealImage(self.path)  # lazy
#             self._real.show()
#
# THE CONFUSABLE THREE (interviewers ask this):
#   Adapter   -> CHANGES the interface to fit.
#   Decorator -> SAME interface, ADDS behavior.
#   Proxy     -> SAME interface, CONTROLS ACCESS (when, whether, how).
# AND: Factory picks one class; Abstract Factory makes a matching family;
#      Builder assembles one complex object step by step.


# =============================================================================
# PART I: NAME THE PATTERN (evening, if time; one line each, answers at bottom)
# =============================================================================
#
# I1.  A text editor needs undo and redo.
# I2.  Checkout expects pay(amount), but Stripe and PayPal SDKs use different
#      method names.
# I3.  Display boards must update every time a car parks or leaves.
# I4.  Folders hold files and other folders; you need the total size.
# I5.  Add retries and logging to an HTTP client without editing its class.
# I6.  An elevator behaves differently when idle, moving up, moving down, or
#      in maintenance.
# I7.  Build an HTTP request with many optional parts, validated at the end.
# I8.  One checkout() call coordinates inventory, payment and shipping.
# I9.  Load a huge image only when it's first shown, and check permissions first.
# I10. Create EmailNotifier, SmsNotifier or PushNotifier from a config string.
# I11. In dark mode, buttons, checkboxes and menus must all be the dark version.
# I12. The app needs one shared connection pool. (Name it AND say your caveat.)
# I13. Pricing can be hourly, flat or weekend, chosen when the lot is created.


# =============================================================================
# TESTS (don't edit below; answers at the very bottom)
# =============================================================================

RATES = {VehicleType.MOTORCYCLE: 1, VehicleType.CAR: 2, VehicleType.TRUCK: 5}


def _lot(small=1, compact=1, large=1, pricing=None):
    counts = {SpotType.SMALL: small, SpotType.COMPACT: compact, SpotType.LARGE: large}
    return ParkingLot(counts, pricing or HourlyPricing(RATES))


def test_hourly_pricing():
    p = HourlyPricing(RATES)
    assert p.fee(VehicleType.CAR, 3) == 6
    assert p.fee(VehicleType.TRUCK, 0) == 5      # at least 1 hour
    assert p.fee(VehicleType.MOTORCYCLE, 4) == 4


def test_smallest_spot_first():
    lot = _lot()
    t1 = lot.park(Vehicle("M1", VehicleType.MOTORCYCLE), 0)
    t2 = lot.park(Vehicle("C1", VehicleType.CAR), 0)
    t3 = lot.park(Vehicle("M2", VehicleType.MOTORCYCLE), 0)
    assert (t1.spot_type, t2.spot_type, t3.spot_type) == (
        SpotType.SMALL, SpotType.COMPACT, SpotType.LARGE)
    assert [lot.available(s) for s in SpotType] == [0, 0, 0]


def test_full_returns_none():
    lot = _lot(small=1, compact=0, large=0)
    assert lot.park(Vehicle("C1", VehicleType.CAR), 0) is None
    assert lot.park(Vehicle("T1", VehicleType.TRUCK), 0) is None
    assert lot.park(Vehicle("M1", VehicleType.MOTORCYCLE), 0).spot_type == SpotType.SMALL
    assert lot.park(Vehicle("M2", VehicleType.MOTORCYCLE), 0) is None


def test_unpark_fee_and_frees_spot():
    lot = _lot(small=0, compact=1, large=0)
    t = lot.park(Vehicle("C1", VehicleType.CAR), 2)
    assert lot.available(SpotType.COMPACT) == 0
    assert lot.unpark(t.ticket_id, 5) == 6           # 3 hours * 2
    assert lot.available(SpotType.COMPACT) == 1
    t2 = lot.park(Vehicle("C2", VehicleType.CAR), 7)
    assert t2.spot_type == SpotType.COMPACT
    assert lot.unpark(t2.ticket_id, 7) == 2          # at least 1 hour


def test_errors():
    lot = _lot()
    t = lot.park(Vehicle("C1", VehicleType.CAR), 0)
    try:
        lot.park(Vehicle("C1", VehicleType.CAR), 1)
        raise AssertionError("same plate parked twice")
    except ValueError:
        pass
    lot.unpark(t.ticket_id, 1)
    for bad in (t.ticket_id, 999):
        try:
            lot.unpark(bad, 2)
            raise AssertionError(f"unpark({bad}) should raise KeyError")
        except KeyError:
            pass
    assert lot.park(Vehicle("C1", VehicleType.CAR), 3) is not None   # plate free again


def test_pricing_is_swappable():
    class Flat(PricingStrategy):
        def fee(self, vehicle_type, hours):
            return 10

    lot = _lot(pricing=Flat())
    t = lot.park(Vehicle("T1", VehicleType.TRUCK), 0)
    assert lot.unpark(t.ticket_id, 9) == 10


def test_concurrent_parking():
    lot = _lot(small=0, compact=50, large=0)
    results = []

    def worker(i):
        results.append(lot.park(Vehicle(f"C{i}", VehicleType.CAR), 0))

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(80)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    parked = [r for r in results if r is not None]
    assert len(parked) == 50
    assert len({r.ticket_id for r in parked}) == 50
    assert lot.available(SpotType.COMPACT) == 0


def test_lru_cache():
    c = LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    assert c.get(1) == 1          # 1 is now most recent
    c.put(3, 3)                   # evicts 2
    assert c.get(2) == -1
    c.put(4, 4)                   # evicts 1
    assert c.get(1) == -1
    assert c.get(3) == 3
    assert c.get(4) == 4
    c.put(3, 30)                  # update moves 3 to the front
    c.put(5, 5)                   # evicts 4
    assert c.get(4) == -1
    assert c.get(3) == 30
    one = LRUCache(1)
    one.put(1, 1)
    one.put(2, 2)
    assert one.get(1) == -1 and one.get(2) == 2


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
B1. Only when the name isn't defined yet at that point, which mostly means a
    class referring to itself inside its own body: next: "Node | None" inside
    class Node. Outside the class, no quotes needed. Or put
    `from __future__ import annotations` at the top and skip quotes everywhere.

B2. eq=True without frozen=True sets __hash__ to None, because a mutable object
    whose fields change would change its hash and get lost in the set.
    Fix: @dataclass(frozen=True), which makes it immutable and hashable.
    (Vehicle above is frozen for exactly this reason.)

B3. The doubly linked list. With the node in hand (from the dict), unlinking
    it is prev.next = next; next.prev = prev, which is O(1), and adding at the
    front is O(1) with a dummy head. The dict alone can't track order; the list
    alone can't find a node fast. Together: O(1) get and put.

B4. Composition: ParkingLot HAS spots and tickets (it owns them, they don't
    make sense without it). Inheritance: HourlyPricing IS A PricingStrategy.
    Avoid "Car extends Vehicle" subclasses when an Enum type field is enough.

B5. Pricing rules change (hourly, flat, weekend rates) without editing
    ParkingLot: you pass in a different PricingStrategy. That's Open/Closed
    (open to extension, closed to modification), and it uses Dependency
    Inversion (ParkingLot depends on the abstract PricingStrategy).

B6. A race: both threads check "spot free" before either marks it taken, so
    both get the same spot (a check-then-act race). Fix: a threading.Lock
    around find-free-spot + mark-taken + issue-ticket, so it happens as one
    step. At bigger scale: one lock per spot type or per level, to reduce
    waiting.

B7. Subclass ABC and mark methods with @abstractmethod. Instantiating the
    abstract class (or a subclass that hasn't implemented every abstract
    method) raises TypeError.

B0. -1. 11 / -4 = -2.75, floor -> -3; -3 * -4 = 12; 11 - 12 = -1.
    Shortcut: 11 % 4 = 3, then 4 - 3 = 1, with k's sign -> -1.

I1. Command (each edit is an object with execute/undo, kept on a stack).
I2. Adapter.
I3. Observer.
I4. Composite.
I5. Decorator (same interface, added behavior).
I6. State.
I7. Builder.
I8. Facade.
I9. Proxy (lazy loading + access control).
I10. Factory.
I11. Abstract Factory (a matching family).
I12. Singleton, with the caveat: create one at startup and pass it in, since
     global state hides dependencies and makes testing hard; lock the first
     creation if you do make it a true singleton.
I13. Strategy.
"""
