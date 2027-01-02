"""
WEEK 2 SATURDAY, MOCK: DELIVERY HUB ROUTING, ATTEMPT 2 (60 minutes, 4 phases)
Done Jan 2, 2027 in the browser mock. First attempt: Dec 30, 2026 (week2_wed_router.py).

    python week2_sat_router_attempt2.py     runs the same 106 checks on the code below

The code at the bottom is what I had in the editor when the mock finished, unchanged.

=============================================================================
RESULT AND TIMES
=============================================================================
All four phases passed. Time used: 58:21 of 60:00.

    Phase                   Passed at   Time spent   Time box
    1. Hub registry         20:47       20:47        15
    2. Distance             30:48       10:01        10
    3. Dispatch             45:27       14:39        15
    4. Complete + report    58:21       12:54        10

This was NOT an unaided pass. I asked Claude "what's wrong?" nine times and had help in
every phase. The section WHERE CLAUDE HELPED says exactly what came from Claude.

=============================================================================
MISTAKES I MADE
=============================================================================
PHASE 1
  1. Compared strings to numbers. lat, lon and capacity came straight from split()
     with no int(), so `-90 <= lat` raised TypeError.
  2. Unquoted strings. I wrote `status not in (online, offline)` with bare names
     instead of "online" and "offline".
  3. Variable used as the dict key. `self.hubs[name][status] = ...` made a key
     called "offline" instead of updating "status".
  4. Division inside the f-string. `{load/capacity}` in one pair of braces computed
     0/7 and printed 0.0. It needs two pairs of braces with a literal / between them.
  5. Extra branch in STATUS. I had an `if 'status' in hub` fallback because ADD_HUB
     did not store status and load up front.

PHASE 2
  6. Helper called without self. _great_circle was inside the class but I called it
     as a bare function, and its definition had no self parameter.
  7. + where the formula multiplies. `cos(phi1) + cos(phi2) ...` made a > 1, so
     sqrt(1 - a) raised "math domain error".
  8. Wrong delta in the last term. I used sin(delta_phi/2) twice, so longitude was
     ignored (DISTANCE 0 0 0 180 returned 0).
  9. No rounding and no string. I returned the raw float. It needed
     int(distance + 0.5) and str().
 10. Not sure of the library. I had to ask whether math.radians and math.atan2 exist.

PHASE 3
 11. Wrong token count. DISPATCH <lat> <lon> is 3 tokens; I checked `!= 2`.
 12. Sorted distances as strings. _great_circle returned a string, so "1001" sorted
     before "556". This cost three failing tests at the very end.
 13. Comprehension inside an f-string. `{c[1] for c in candidates}` is a SyntaxError.
     The names need ",".join(...) first.
 14. Needed the plan spelled out. I asked whether "rounded distance" is the Phase 2
     value, and what was left to do after building the candidate list.

PHASE 4
 15. Called the dict. `self.hubs().keys()` instead of `self.hubs`.
 16. Indentation, twice. The sort, the EMPTY check and the return were first inside
     the `if`, then still inside the `for`, so REPORT returned after one hub.
 17. Returned a list. `return result` instead of ",".join(result).

=============================================================================
PATTERNS
=============================================================================
  * Types at the boundary (mistakes 1, 9, 12, 17). Four mistakes were about what type
    a value is when it enters or leaves a function. Habit to build: int() the moment I
    parse, keep numbers as numbers inside, str() only in the final return of execute().
  * Repeats from the Dec 30 attempt. Rounding needed help again (then math.floor(x)
    alone, now no rounding at all). SET_STATUS did not save the status correctly again
    (then not saved at all, now saved under the wrong key).
  * Fixed since Dec 30. Hubs are a dict of name -> hub instead of a set of names,
    `not in (...)` instead of `!= a or != b`, and the final `return "ERROR"` is there.
  * Time. Phase 1 ran about 6 minutes over its box, mostly on mistakes 1-5, and that
    used up the spare 10 minutes.

=============================================================================
WHAT WORKED: NAMING THINGS INSTEAD OF NESTING
=============================================================================
Where I pulled values into named variables, the code was easier to write and had fewer
bugs. Where I nested lookups, that is where the bugs were.

  Named (worked first time):
      In the DISPATCH candidate loop: `hub = self.hubs[name]` and `km = ...`, then
      hub["status"], hub["lat"], hub["lon"]. In REPORT: status, load and capacity
      are pulled out before they are used.

  Nested (where the mistakes were):
      `self.hubs[name][status]` in SET_STATUS used the wrong key and I could not see
      it inside the chain. On Dec 30 the same habit gave me `self.hubs['status']`.
      The pick step in DISPATCH below is still hard to read:

          if self.hubs[candidate[1]]["load"] < self.hubs[candidate[1]]["capacity"]:
              self.hubs[candidate[1]]["load"] += 1
              return f"{candidate[1]} {candidate[0]} {names_text}"

  The same lines with names:

          for km, name in candidates:
              hub = self.hubs[name]
              if hub["load"] >= hub["capacity"]:
                  continue
              hub["load"] += 1
              return f"{name} {km} {names_text}"

  Rule for next time: get the hub once (`hub = self.hubs[name]`), unpack tuples in the
  `for` line (`for km, name in candidates`), and never write candidate[1] or a
  three-level lookup.

=============================================================================
WHERE CLAUDE HELPED
=============================================================================
PHASE 1
  * Found the cause of the TypeError (mistake 1) and gave the int() unpacking line.
  * Pointed out mistakes 2 and 3 from the screen before I hit them.
  * Explained why STATUS printed 0.0 (mistakes 3, 4 and 5 together) and gave the fix:
    store "status" and "load" in ADD_HUB, set hubs[name]["status"], and the one-line
    STATUS return.
  Mine: the command parsing, the length checks, the ADD_HUB validation, the dict of hubs.

PHASE 2
  * Confirmed math.radians and math.atan2 exist and gave the line
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)).
  * Found mistakes 6, 7, 8 and 9. For 8, Claude worked out from the test output
    (853 instead of 3924) that delta_phi was used twice. Gave the corrected `a` line
    and int(distance + 0.5).
  Mine: the structure of _great_circle and the DISTANCE branch.

PHASE 3 (the most help)
  * Confirmed "rounded distance" is the Phase 2 value.
  * Wrote the candidate loop (the for loop with `continue`, km, append, sort). I asked
    for it as a manual loop and typed it in.
  * Listed what was left: range check, bare NONE, pick a hub, NONE <candidates>.
  * Gave the names loop and ",".join(names) after my f-string SyntaxError.
  * Caught mistake 11, and found mistake 12 from the wrong order in the test output.
    Told me the exact two lines to change (12 and 51).
  Mine: the range check and the pick loop (load < capacity, load += 1, the return).

PHASE 4
  * REPORT only: fixed self.hubs(), told me twice to dedent the lines after the loop,
    and to return ",".join(result).
  Mine: COMPLETE (no help), and the REPORT logic: the (load/capacity, name, load,
  capacity) tuple and the sort key (-x[0], x[1]).

=============================================================================
TO DO NEXT
=============================================================================
  * Redo this mock with no help and see how far I get in 60 minutes.
  * Drill from memory: haversine line `a`, int(x + 0.5), and int in / str out.
  * Write the pick step with names (see above).
"""

import math
class Router:
    def __init__(self):
        self.hubs = {}
    def _great_circle(self, lat1, lon1, lat2, lon2):
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        delta_phi = math.radians(lat2 - lat1)
        delta_lambda = math.radians(lon2 - lon1)
        a = math.sin(delta_phi/2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = 6371 * c
        return int(distance + 0.5)
    def execute(self, command: str) -> str:
        command_parts = command.split()
        command_parts_length = len(command_parts)

        if command_parts_length != 5 and command_parts_length != 3 and command_parts_length != 2 and command_parts_length != 1:
            return "ERROR"

        command_type = command_parts[0]

        if command_type == "ADD_HUB":
            if command_parts_length != 5:
                return "ERROR"
            name, lat, lon, capacity = command_parts[1], int(command_parts[2]), int(command_parts[3]), int(command_parts[4])
            if name in self.hubs:
                return "ERROR"
            if not (-90 <= lat <= 90) or not (-180 <= lon <= 180) or capacity <= 0:
                return "ERROR"
            self.hubs[name] = {"lat":lat, "lon":lon, "capacity":capacity, "load":0, "status":"online"}
            return "OK"
        elif command_type == "SET_STATUS":
            if command_parts_length != 3:
                return "ERROR"
            name, status = command_parts[1], command_parts[2]
            if name not in self.hubs or status not in ("online", "offline"):
                return "ERROR"
            self.hubs[name]['status'] = status
            return "OK"
        elif command_type == "STATUS":
            if command_parts_length != 2:
                return "ERROR"
            name = command_parts[1]
            if name not in self.hubs:
                return "ERROR"
            return f"{self.hubs[name]['status']} {self.hubs[name]['load']}/{self.hubs[name]['capacity']}"
        elif command_type == "DISTANCE":
            if command_parts_length != 5:
                return "ERROR"
            lat1, lon1, lat2, lon2 = int(command_parts[1]), int(command_parts[2]), int(command_parts[3]), int(command_parts[4])
            return str(self._great_circle(lat1, lon1, lat2, lon2))
        elif command_type == "DISPATCH":
            if command_parts_length != 3:
                return "ERROR"
            lat, lon = int(command_parts[1]), int(command_parts[2])
            if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
                return "ERROR"
            candidates = []
            for name in self.hubs:
                hub = self.hubs[name]
                if hub["status"] != "online":
                    continue

                km = self._great_circle(lat, lon, hub["lat"], hub["lon"])
                candidates.append((km, name))
            candidates.sort() # by km, then alphabetically
            if not candidates:
                return "NONE"
            names = []
            for candidate in candidates:
                names.append(candidate[1])
            names_text = ",".join(names)

            for candidate in candidates:
                if self.hubs[candidate[1]]["load"] < self.hubs[candidate[1]]["capacity"]:
                    self.hubs[candidate[1]]["load"] += 1
                    return f"{candidate[1]} {candidate[0]} {names_text}"
            return f"NONE {names_text}"
        elif command_type == "COMPLETE":
            if command_parts_length != 2:
                return "ERROR"
            name = command_parts[1]
            if name not in self.hubs or self.hubs[name]["load"] == 0:
                return "ERROR"
            self.hubs[name]["load"] -= 1
            return "OK"
        elif command_type == "REPORT":
            candidates = []
            for name in self.hubs:
                status = self.hubs[name]["status"]
                if status == "online":
                    load = self.hubs[name]["load"]
                    capacity = self.hubs[name]["capacity"]
                    candidates.append((load/capacity, name, load, capacity))
            candidates.sort(key=lambda x: (-x[0], x[1]))
            if not candidates:
                return "EMPTY"
            result = []
            for candidate in candidates:
                result.append(f"{candidate[1]}:{candidate[2]}/{candidate[3]}")
            return ",".join(result)
        return "ERROR"


if __name__ == "__main__":
    # Same 106 checks as the browser mock, taken from the first attempt's file.
    from week2_wed_router import CASES, run_phase

    for phase in CASES:
        passed, failures = run_phase(Router, phase)
        if failures:
            print(f"FAIL  Phase {phase}: {passed} passed, {len(failures)} failed")
            for message in failures[:5]:
                print(f"      {message}")
            break
        print(f"PASS  Phase {phase}: all {passed} checks")
    else:
        print("All four phases pass.")
