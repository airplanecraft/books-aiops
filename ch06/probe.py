"""Drive the isolated tools and print the observations as JSON.
Book: Chapter 6, section 6.3
Run: python probe.py
"""
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from urllib.request import Request, urlopen

receiver = "http://receiver:8080"
manager = "http://manager:9093/api/v2"
prom = "http://prometheus:9090/api/v1"
observations = {}


def fetch(url: str, data: object = None):
    body = None if data is None else json.dumps(data).encode()
    request = Request(url, data=body, headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=5) as response:
        raw = response.read()
    return json.loads(raw) if raw else None


def now(offset: int = 0) -> str:
    return (datetime.now(timezone.utc) + timedelta(seconds=offset)).isoformat()


def sample(label: str) -> None:
    observations[label] = {"at": now(), "alerts": fetch(manager + "/alerts"),
                           "deliveries": fetch(receiver + "/records")}


def inject(names: list[str], region: str) -> None:
    fetch(manager + "/alerts", [{"labels": {"alertname": name, "region": region},
          "startsAt": now(), "endsAt": now(75)} for name in names])


def rule_trial() -> None:
    for _ in range(45):
        targets = fetch(prom + "/targets")["data"]["activeTargets"]
        destinations = fetch(prom + "/alertmanagers")["data"]["activeAlertmanagers"]
        if targets and targets[0]["health"] == "up" and destinations:
            break
        time.sleep(1)
    else:
        raise RuntimeError("Check target health and manager discovery.")
    timeline = []
    for value, duration in [(0, 2), (18, 2), (0, 3), (18, 17), (0, 3)]:
        fetch(receiver + "/depth", value)
        for _ in range(duration):
            time.sleep(1)
            rules = fetch(prom + "/rules")["data"]["groups"][0]["rules"]
            rule, slow = rules
            timeline.append({"at": rule["lastEvaluation"], "input": value, "state": rule["state"],
                             "slow": slow["state"]})
    assert any(row["slow"] == "firing" for row in timeline), timeline
    observations["timeline"] = timeline


def notification_trial() -> None:
    inject(["Lag", "Age"], "east")
    inject(["BrokerDown", "Retry"], "west")
    inject(["Maintenance"], "north")
    time.sleep(3)
    sample("before")
    silence = {"matchers": [{"name": "region", "value": "north", "isRegex": False,
                             "isEqual": True}], "startsAt": now(), "endsAt": now(14),
               "createdBy": "local-lab", "comment": "scheduled rehearsal"}
    silence_id = fetch(manager + "/silences", silence)["silenceID"]
    time.sleep(8)
    sample("during")
    time.sleep(12)
    sample("after")
    observations["silence"] = fetch(manager + "/silence/" + silence_id)


if __name__ == "__main__":
    if sys.argv[1] == "full":
        rule_trial()
        notification_trial()
    else:
        inject(["Lag", "Age"], "east")
        time.sleep(3)
        sample("split")
    print(json.dumps(observations))
