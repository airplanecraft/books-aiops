"""Compare independent shelf counts and the latency requirement.
Book: Chapter 1, section 1.5
Run: python solutions/ch01/inventory.py
"""
expected = {"A": 4, "B": 6}
observed = {"A": 5, "B": 5}
print(f"Content correct: {observed == expected}")
print(f"Latency alert: {45 >= 60}")
print("Cause unknown. Compare per-shelf source records with the response.")
print("A person approves. The executor rechecks before writing.")
