"""
WEEK 2 WEDNESDAY, MOCK 1: DELIVERY HUB ROUTING (60 minutes, 4 phases)

    python week2_wed_router.py              tests YOUR code below
    python week2_wed_router.py --solution   tests week2_wed_router_solution.py

Same spec and same 106 checks as the browser mock. Like the mock, the tests stop at the
first phase that isn't finished. Don't read ahead: each phase's spec sits above the code.

TIME BOXES   Phase 1: 15   Phase 2: 10   Phase 3: 15   Phase 4: 10   Spare: 10
BUILD ORDER  Say it out loud before typing: entities -> who owns which rule -> execute().
             1. Hub with its fields   2. execute() with a command table   3. the handlers
STUCK > 10 MIN on one thing? Open the solution, read ONLY that part, close it, retype it.

GENERAL RULES
  Implement Router.execute(command) -> one output line.
  Tokens are separated by single spaces. All numbers are integers.
  Unknown command, or the wrong number of arguments -> ERROR
"""

import sys

# =============================================================================
# PHASE 1: HUB REGISTRY
#   ADD_HUB <name> <lat> <lon> <capacity>
#       OK, or ERROR if the name is taken, lat is outside [-90, 90], lon is outside
#       [-180, 180], or capacity <= 0. New hubs start online with load 0.
#   SET_STATUS <name> <online|offline>
#       OK, or ERROR if there's no such hub or the value is anything else.
#       Setting the status it already has is still OK.
#   STATUS <name>
#       "<online|offline> <load>/<capacity>", e.g. "online 0/7", or ERROR if no such hub.
#
# PHASE 2: DISTANCE
#   DISTANCE <lat1> <lon1> <lat2> <lon2>
#       Great-circle km, rounded to the nearest whole km (halves round UP). Radius 6371.
#         phi1, phi2 = lat1, lat2 in radians;  dphi, dlam = differences in radians
#         a = sin(dphi/2)**2 + cos(phi1) * cos(phi2) * sin(dlam/2)**2
#         distance = 6371 * 2 * atan2(sqrt(a), sqrt(1 - a))
#       DISTANCE 40 -74 34 -118 -> 3924
#
# PHASE 3: DISPATCH
#   DISPATCH <lat> <lon>
#       Candidates = all ONLINE hubs, by rounded distance (nearest first), ties by name.
#       The first candidate with load < capacity gets the order (load + 1).
#       Return "<hub> <km> <candidates>", candidates comma-separated, full hubs included.
#       Every candidate full -> "NONE <candidates>".  No hub online -> "NONE".
#       Coordinates out of range -> ERROR.
#
# PHASE 4: COMPLETE + REPORT
#   COMPLETE <name>
#       load - 1 and OK, or ERROR if no such hub or its load is already 0.
#       Works for offline hubs too.
#   REPORT
#       Every ONLINE hub as "<name>:<load>/<capacity>", comma-separated, by load/capacity
#       from highest to lowest, ties by name. Compare exactly: 1/2 and 2/4 tie.
#       No hub online -> EMPTY
# =============================================================================


class Router:
    def __init__(self):
        pass

    def execute(self, command: str) -> str:
        """Run one command line and return its output line."""
        raise NotImplementedError


# =============================================================================
# TESTS (the same checks as the browser mock; don't edit)
# =============================================================================

CASES = {
    1: {
        "register and validate": """
            ADD_HUB north 40 -74 2 => OK
            ADD_HUB south 34 -118 5 => OK
            ADD_HUB north 51 0 3 => ERROR
            ADD_HUB polar 91 0 10 => ERROR
            ADD_HUB polar2 -91 0 10 => ERROR
            ADD_HUB east 0 181 10 => ERROR
            ADD_HUB west 0 -181 10 => ERROR
            ADD_HUB empty 10 10 0 => ERROR
            ADD_HUB neg 10 10 -4 => ERROR
            ADD_HUB edge -90 180 1 => OK
            ADD_HUB edge2 90 -180 1 => OK""",
        "status and toggling": """
            ADD_HUB a 10 20 7 => OK
            STATUS a => online 0/7
            SET_STATUS a offline => OK
            STATUS a => offline 0/7
            SET_STATUS a online => OK
            STATUS a => online 0/7
            SET_STATUS a maybe => ERROR
            SET_STATUS ghost offline => ERROR
            STATUS ghost => ERROR
            SET_STATUS a offline => OK
            SET_STATUS a offline => OK
            STATUS a => offline 0/7""",
        "bad commands": """
            FLY a => ERROR
            ADD_HUB onlythree 1 2 => ERROR
            STATUS => ERROR
            SET_STATUS a => ERROR
            => ERROR""",
    },
    2: {
        "distances": """
            DISTANCE 0 0 0 0 => 0
            DISTANCE 40 -74 34 -118 => 3924
            DISTANCE 0 0 10 0 => 1112
            DISTANCE 51 0 48 2 => 363
            DISTANCE 35 139 -34 151 => 7773
            DISTANCE 90 0 -90 0 => 20015
            DISTANCE 0 0 0 180 => 20015
            DISTANCE 34 -118 40 -74 => 3924
            DISTANCE 19 73 1 104 => 3926
            DISTANCE -23 -46 -34 -58 => 1692""",
    },
    3: {
        "nearest with capacity": """
            ADD_HUB nyc 40 -74 2 => OK
            ADD_HUB la 34 -118 100 => OK
            DISPATCH 40 -74 => nyc 0 nyc,la
            DISPATCH 40 -74 => nyc 0 nyc,la
            DISPATCH 40 -74 => la 3924 nyc,la
            STATUS nyc => online 2/2
            STATUS la => online 1/100""",
        "offline hubs are skipped": """
            ADD_HUB a 0 0 5 => OK
            ADD_HUB b 0 10 5 => OK
            SET_STATUS a offline => OK
            DISPATCH 0 0 => b 1112 b
            SET_STATUS b offline => OK
            DISPATCH 0 0 => NONE
            SET_STATUS a online => OK
            DISPATCH 0 1 => a 111 a""",
        "tie-break by name": """
            ADD_HUB zed 0 10 1 => OK
            ADD_HUB alpha 0 -10 1 => OK
            ADD_HUB mid 10 0 1 => OK
            DISPATCH 0 0 => alpha 1112 alpha,mid,zed
            DISPATCH 0 0 => mid 1112 alpha,mid,zed
            DISPATCH 0 0 => zed 1112 alpha,mid,zed
            DISPATCH 0 0 => NONE alpha,mid,zed""",
        "no hubs and bad input": """
            DISPATCH 0 0 => NONE
            ADD_HUB a 0 0 1 => OK
            DISPATCH 95 0 => ERROR
            DISPATCH 0 -200 => ERROR
            DISPATCH 0 0 => a 0 a""",
    },
    4: {
        "complete frees capacity": """
            ADD_HUB a 0 0 1 => OK
            ADD_HUB b 0 20 3 => OK
            DISPATCH 0 0 => a 0 a,b
            DISPATCH 0 0 => b 2224 a,b
            COMPLETE a => OK
            DISPATCH 0 0 => a 0 a,b
            COMPLETE b => OK
            COMPLETE b => ERROR
            STATUS b => online 0/3""",
        "complete errors": """
            ADD_HUB a 0 0 2 => OK
            COMPLETE a => ERROR
            COMPLETE ghost => ERROR
            DISPATCH 1 1 => a 157 a
            SET_STATUS a offline => OK
            COMPLETE a => OK
            STATUS a => offline 0/2""",
        "utilization report": """
            REPORT => EMPTY
            ADD_HUB small 0 0 2 => OK
            ADD_HUB big 0 5 10 => OK
            ADD_HUB tiny 0 9 1 => OK
            REPORT => big:0/10,small:0/2,tiny:0/1
            DISPATCH 0 0 => small 0 small,big,tiny
            REPORT => small:1/2,big:0/10,tiny:0/1
            DISPATCH 0 9 => tiny 0 tiny,big,small
            DISPATCH 0 5 => big 0 big,tiny,small
            REPORT => tiny:1/1,small:1/2,big:1/10
            DISPATCH 0 0 => small 0 small,big,tiny
            SET_STATUS tiny offline => OK
            REPORT => small:2/2,big:1/10""",
        "report ties": """
            ADD_HUB b 0 0 4 => OK
            ADD_HUB a 10 0 2 => OK
            ADD_HUB c 20 0 6 => OK
            DISPATCH 0 0 => b 0 b,a,c
            DISPATCH 0 0 => b 0 b,a,c
            DISPATCH 10 0 => a 0 a,b,c
            DISPATCH 20 0 => c 0 c,a,b
            DISPATCH 20 0 => c 0 c,a,b
            DISPATCH 20 0 => c 0 c,a,b
            REPORT => a:1/2,b:2/4,c:3/6
            COMPLETE c => OK
            REPORT => a:1/2,b:2/4,c:2/6""",
    },
}


def run_phase(router_class, phase: int) -> tuple[int, list[str]]:
    """Return (checks passed, failure messages) for one phase."""
    passed, failures = 0, []
    for case_name, script in CASES[phase].items():
        router = router_class()
        for step, line in enumerate(script.strip().splitlines(), 1):
            command, _, expected = (part.strip() for part in line.partition("=>"))
            got = router.execute(command)
            if got == expected:
                passed += 1
            else:
                failures.append(f"{case_name} #{step}: {command or '(empty line)'}\n"
                                f"          expected {expected!r}\n          got      {got!r}")
    return passed, failures


if __name__ == "__main__":
    if "--solution" in sys.argv:
        from week2_wed_router_solution import Router
    for phase in CASES:
        try:
            passed, failures = run_phase(Router, phase)
        except NotImplementedError:
            print(f"TODO  Phase {phase}")
            break
        if failures:
            print(f"FAIL  Phase {phase}: {passed} passed, {len(failures)} failed")
            for message in failures[:5]:
                print(f"      {message}")
            break
        print(f"PASS  Phase {phase}: all {passed} checks")
    else:
        print("All four phases pass.")
