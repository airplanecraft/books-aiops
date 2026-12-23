"""Check the current local route against a bounded traffic-switch plan.
Book: Chapter 11, section 11.2
Run: python lab.py test
"""


# region: policy
def allowed(plan, state, now):
    """Accept only the approved C-to-S transition for the current deployment."""
    return (
        isinstance(plan, dict) and isinstance(state, dict)
        and isinstance(plan.get("id"), str) and bool(plan["id"])
        and plan.get("source") == state.get("route") == "C"
        and plan.get("target") == "S"
        and type(plan.get("generation")) is int
        and type(state.get("generation")) is int
        and plan["generation"] == state["generation"]
        and isinstance(plan.get("version"), str) and bool(plan["version"])
        and plan["version"] == state.get("version")
        and type(now) is int and type(plan.get("expires")) is int
        and now < plan["expires"]
        and state.get("ready") is True
    )
# endregion
