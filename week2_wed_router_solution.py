"""
SOLUTION: Delivery Hub Routing (try the mock first!)
Paste this whole file into the browser mock, or run:
    python week2_wed_router.py --solution

THE DESIGN IN ONE BREATH
  Router      text in, text out. Parses a line, calls the network, formats the answer.
  HubNetwork  the rules: who exists, who is nearest, who is busiest. No text in here.
  Hub         one hub's own state and limits (load can't pass capacity or go below 0).
  Location    a valid point on Earth. An invalid one can't be created.

PATTERNS AND SOLID, AND WHERE THEY EARN THEIR PLACE
  Command table (light Command pattern)  self._commands maps a name to its handler.
      Phases 2-4 only ADD a method and a table row; execute() never changes. -> Open/Closed
  Strategy  the distance function is passed into HubNetwork, so road distance or a test
      fake can replace haversine without editing the class. -> Dependency Inversion
      (One method, so a plain function is enough; an ABC would be extra typing.)
  Facade    Router is the one simple entry point over the classes behind it.
  Single Responsibility  parsing, routing rules and hub limits live in separate classes.

COST (H = number of hubs)
  DISPATCH and REPORT: O(H log H) time for the sort, O(H) space. Everything else: O(1).

WHAT TO SAY BEFORE CODING
  "I'll keep three things apart: Router parses text, HubNetwork holds the routing rules,
   and Hub guards its own limits. Commands live in a table, so each new phase adds a
   handler and one row. The distance function is passed in, so it can be swapped."

ASK THE INTERVIEWER
  Should DISTANCE reject out-of-range coordinates? The spec doesn't say. I return ERROR,
  the same as ADD_HUB and DISPATCH.

FOLLOW-UPS
  Two dispatches at once?  Check-then-act race: both see the last slot. Hold one lock
      around "find a hub with room" + "assign", so it's one atomic step.
  100,000 hubs?  Don't sort them all. Index hubs by map cell (geohash) and search nearby
      cells first. If the full candidate list isn't needed, min() is O(H).
"""

import math
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from fractions import Fraction

EARTH_RADIUS_KM = 6371


class HubStatus(Enum):
    ONLINE = "online"
    OFFLINE = "offline"


@dataclass(frozen=True)
class Location:
    lat: int
    lon: int

    def __post_init__(self):
        if not (-90 <= self.lat <= 90 and -180 <= self.lon <= 180):
            raise ValueError("coordinates out of range")


def haversine_km(a: Location, b: Location) -> int:
    phi1, phi2 = math.radians(a.lat), math.radians(b.lat)
    d_phi = math.radians(b.lat - a.lat)
    d_lambda = math.radians(b.lon - a.lon)
    h = (math.sin(d_phi / 2) ** 2
         + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2)
    h = min(1.0, h)                 # float error can land just above 1 -> sqrt(negative)
    km = EARTH_RADIUS_KM * 2 * math.atan2(math.sqrt(h), math.sqrt(1 - h))
    return math.floor(km + 0.5)     # halves round UP; round() sends 2.5 to 2


@dataclass
class Hub:
    name: str
    location: Location
    capacity: int
    load: int = 0
    status: HubStatus = HubStatus.ONLINE

    def __post_init__(self):
        if self.capacity <= 0:
            raise ValueError("capacity must be positive")

    @property
    def is_online(self) -> bool:
        return self.status is HubStatus.ONLINE

    @property
    def has_room(self) -> bool:
        return self.load < self.capacity

    @property
    def utilization(self) -> Fraction:
        return Fraction(self.load, self.capacity)       # exact: 1/2 == 2/4

    @property
    def usage(self) -> str:
        return f"{self.load}/{self.capacity}"

    def assign_order(self) -> None:
        if not self.has_room:
            raise ValueError("hub is full")
        self.load += 1

    def complete_order(self) -> None:
        if self.load == 0:
            raise ValueError("nothing to complete")
        self.load -= 1


class HubNetwork:
    """The routing rules. Knows nothing about command text."""

    def __init__(self, distance: Callable[[Location, Location], int] = haversine_km):
        self._hubs: dict[str, Hub] = {}
        self._distance = distance

    def add(self, hub: Hub) -> None:
        if hub.name in self._hubs:
            raise ValueError("name taken")
        self._hubs[hub.name] = hub

    def get(self, name: str) -> Hub:
        if name not in self._hubs:
            raise ValueError("no such hub")
        return self._hubs[name]

    def distance(self, a: Location, b: Location) -> int:
        return self._distance(a, b)

    def dispatch(self, order: Location) -> tuple[list[tuple[int, Hub]], tuple[int, Hub] | None]:
        """Return (every candidate nearest first, the one that took the order or None)."""
        ranked = [(self._distance(order, hub.location), hub) for hub in self._online()]
        ranked.sort(key=lambda pair: (pair[0], pair[1].name))
        chosen = next((pair for pair in ranked if pair[1].has_room), None)
        if chosen is not None:
            chosen[1].assign_order()
        return ranked, chosen

    def by_utilization(self) -> list[Hub]:
        return sorted(self._online(), key=lambda hub: (-hub.utilization, hub.name))

    def _online(self) -> list[Hub]:
        return [hub for hub in self._hubs.values() if hub.is_online]


class Router:
    """Text in, text out. Any ValueError below here becomes "ERROR"."""

    def __init__(self, network: HubNetwork | None = None):
        self._network = network or HubNetwork()
        self._commands = {              # name -> (number of arguments, handler)
            "ADD_HUB": (4, self._add_hub),
            "SET_STATUS": (2, self._set_status),
            "STATUS": (1, self._status),
            "DISTANCE": (4, self._distance),
            "DISPATCH": (2, self._dispatch),
            "COMPLETE": (1, self._complete),
            "REPORT": (0, self._report),
        }

    def execute(self, command: str) -> str:
        """Run one command line and return its output line."""
        name, *args = command.split(" ")
        if name not in self._commands:
            return "ERROR"
        arg_count, handler = self._commands[name]
        if len(args) != arg_count:
            return "ERROR"
        try:
            return handler(*args)
        except ValueError:
            return "ERROR"

    # ---- Phase 1: hub registry ----
    def _add_hub(self, name: str, lat: str, lon: str, capacity: str) -> str:
        self._network.add(Hub(name, Location(int(lat), int(lon)), int(capacity)))
        return "OK"

    def _set_status(self, name: str, status: str) -> str:
        self._network.get(name).status = HubStatus(status)      # HubStatus("maybe") -> ValueError
        return "OK"

    def _status(self, name: str) -> str:
        hub = self._network.get(name)
        return f"{hub.status.value} {hub.usage}"

    # ---- Phase 2: distance ----
    def _distance(self, lat1: str, lon1: str, lat2: str, lon2: str) -> str:
        start = Location(int(lat1), int(lon1))
        end = Location(int(lat2), int(lon2))
        return str(self._network.distance(start, end))

    # ---- Phase 3: dispatch ----
    def _dispatch(self, lat: str, lon: str) -> str:
        ranked, chosen = self._network.dispatch(Location(int(lat), int(lon)))
        if not ranked:
            return "NONE"
        names = ",".join(hub.name for _, hub in ranked)
        if chosen is None:
            return f"NONE {names}"
        km, hub = chosen
        return f"{hub.name} {km} {names}"

    # ---- Phase 4: completions and utilization ----
    def _complete(self, name: str) -> str:
        self._network.get(name).complete_order()
        return "OK"

    def _report(self) -> str:
        hubs = self._network.by_utilization()
        return ",".join(f"{hub.name}:{hub.usage}" for hub in hubs) or "EMPTY"
