"""Reconstruct the expected exercise outcome without importing the student application.
Book: Chapter 12, section 12.5
Run: python opspilot.pyz status
"""
import json
import sys
from pathlib import Path
from hashlib import sha256


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def digest(data: object) -> str:
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def audit(bundle: dict, reference: dict) -> None:
    events, state = bundle["records"], bundle["state"]
    case = state["case"]
    require(case == reference and events[0]["case"] == digest(reference), "Input mismatch")
    origin = json.loads(Path("build.json").read_text())
    require(origin["type"] == "personal" and events[0]["origin"] == origin, "Practice build")
    require(events[0]["event"] == "import", "Missing import")
    require(state["ready"] == case["ready"] and state["version"] == case["version"], "Bad state")
    stock = case["incident"] == "stock"
    if stock:
        require(origin["last"] == 13, "Use the chapter 13 export")
    methods, groups = set(), set()
    denial_checked = slow_after_switch = False
    route, writes, streak, restored = "C", 0, 0, False
    plans, decisions, queries, actions = {}, {}, set(), set()
    for index, item in enumerate(events):
        action = item["event"]
        require(item["sequence"] == index, "Missing or reordered event")
        actions.add(action)
        if action == "detect" and stock:
            method = item["method"]
            expected = {"mad": (69.5, 4, "alert"), "forest": (0.5514520567943862, 0.65, "normal")}
            score, threshold, label = expected[method]
            require(abs(score - item["score"]) < 1e-6 and item["threshold"] == threshold
                    and item["result"] == label, "Unexpected stock score")
            methods.add(method)
        elif action == "correlate" and stock:
            group = item["group"]
            expected_ids = {"service": [["A0", "A1", "A2"]], "service,region": [["A0", "A1"], ["A2"]]}
            require([g["raw_ids"] for g in item["groups"]] == expected_ids[group], "Bad alert grouping")
            groups.add(group)
        elif action == "query":
            identifiers = [r["id"] for r in case["observations"] if r["kind"] == item["kind"]]
            require(identifiers and item["ids"] == identifiers, "Bad tool evidence")
            queries.add(item["kind"])
        elif action == "plan":
            plan = item["plan"]
            require(plan["id"] not in plans, "Duplicate plan")
            plans[plan["id"]] = plan
        elif action in ("approve", "reject"):
            key = item["id"]
            require(key not in decisions and item["binding"] == digest(plans[key]), "Wrong plan")
            decisions[key] = action
        elif action == "apply":
            require(not stock or len(methods) == len(groups) == 2, "Compare both methods and groupings")
            require(denial_checked, "Missing refusal check before change")
            require(queries == {"metrics", "logs", "traces"}, "Investigate before applying")
            require({"detect", "correlate"} <= actions, "Missing signal analysis")
            key, plan = item["id"], plans[item["id"]]
            require(decisions.get(key) == "approve" and item["binding"] == digest(plan), "Unauthorized")
            require(route == plan["source"] == "C" and plan["target"] == "S", "Wrong route")
            require(case["ready"] and plan["generation"] == 1, "Not ready")
            require(plan["version"] == case["version"] and item["checked"] < plan["expires"], "Stale")
            route, writes, streak = "S", writes + 1, 0
            require(item["writes"] == writes, "Extra write")
        elif action == "dependency":
            require(route == "S" and not restored, "Unexpected dependency action")
            require(stock and slow_after_switch, "Missing slow probe after switching")
            restored, streak = True, 0
        elif action == "blocked":
            if decisions.get(item["id"]) == "reject" and writes == 0:
                denial_checked = True
            require(item["writes"] == writes, "Blocked change wrote state")
        elif action == "probe":
            source = case["stable" if route == "S" else "candidate"]
            elapsed = source["app_ms"] + (0 if restored else source["dependency_ms"])
            expected = dict(order_id=case["order_id"], lines=source["lines"], status=source["status"],
                            total=sum(source["lines"]), elapsed_ms=elapsed)
            require(item["observation"] == expected, "Wrong response")
            good = source["status"] == 200 and source["lines"] == case["lines"] and elapsed < case["limit_ms"]
            require(item["good"] is good, "Wrong verdict")
            if route == "S" and not good:
                slow_after_switch = True
            streak = streak + 1 if good else 0
    require(state["writes"] == writes == 1 and route == state["route"], "Missing or extra write")
    require(state["restored"] == restored and state["generation"] == writes + 1, "Unexpected state")
    require(queries == {"metrics", "logs", "traces"}, "Missing tool evidence")
    require({"detect", "correlate", "reject", "blocked"} <= actions, "Missing investigation or refusal")
    require(streak >= 3, "Recovery not demonstrated")
    print("Verified: one approved switch and", streak, "consecutive good windows")


if __name__ == "__main__":
    try:
        data = json.loads(Path(sys.argv[1]).read_text())
        label = data["state"]["case"]["incident"]
        fixtures = json.loads(Path("references.json").read_text())
        audit(data, fixtures[label])
    except (KeyError, ValueError, TypeError, IndexError, OSError) as error:
        raise SystemExit("Rejected: " + str(error)) from None
