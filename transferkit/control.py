"""Apply one approved plan inside a writer transaction.
Book: Chapter 12, section 12.5
Run: python opspilot.pyz status
"""
import json
import uuid
from session import clock, digest, event, history, state, save
from policy import allowed


def change(db, args) -> None:
    values = state(db)
    if args.action == "plan":
        if values["route"] != "C":
            raise ValueError("No change required")
        plan = dict(id=uuid.uuid4().hex[:12], source="C", target="S",
                    generation=values["generation"], version=values["version"], expires=clock()+300)
        print(json.dumps(plan), "writes", values["writes"])
        if not args.dry_run:
            db.execute("INSERT INTO plans VALUES (?, ?, 'new')", (plan["id"], json.dumps(plan)))
            event(db, "plan", plan=plan)
        return
    row = db.execute("SELECT body,status FROM plans WHERE id=?", (args.plan,)).fetchone()
    if not row:
        raise ValueError("Unknown plan")
    plan, status = json.loads(row[0]), row[1]
    if args.action in ("approve", "reject"):
        if status != "new":
            raise ValueError("Already decided")
        db.execute("UPDATE plans SET status=? WHERE id=?", (args.action, args.plan))
        event(db, args.action, id=args.plan, binding=digest(plan))
        print(args.action, args.plan, "writes", values["writes"])
        return
    approvals = [r["binding"] for r in history(db)
                 if r["event"] == "approve" and r["id"] == args.plan]
    if approvals and approvals != [digest(plan)]:
        raise ValueError("Plan changed")
    if status == "done":
        print("Already applied", args.plan, "writes", values["writes"])
        return
    now = clock()
    if not approvals or status != "approve" or not allowed(plan, values, now):
        event(db, "blocked", id=args.plan, writes=values["writes"])
        print("Blocked", args.plan, "writes", values["writes"])
        return
    values.update(route="S", generation=values["generation"]+1, writes=values["writes"]+1)
    save(db, values)
    db.execute("UPDATE plans SET status='done' WHERE id=?", (args.plan,))
    event(db, "apply", id=args.plan, binding=digest(plan), checked=now, writes=values["writes"])
    print("Applied", args.plan, "writes", values["writes"])
