"""Grade changed scope using the chapter's response policy.
Book: Chapter 7, section 7.5
Run: python solutions/ch07/impact.py
"""
def severity(regions, blocked, users):
    if len(set(regions)) >= 2 and blocked:
        return "P1", "incident-lead"
    if users > 0:
        return "P2", "cache-oncall"
    return "P3", "cache-oncall"


print(severity(["west", "east"], True, 18))
print(severity(["west"], False, 0))
