"""Apply three proposed thresholds to the recorded O-42 duration.
Book: Chapter 1, section 1.4
Run: python solutions/ch01/boundary.py
"""
for threshold_ms in (99, 100, 101):
    print(f"100 >= {threshold_ms}: {100 >= threshold_ms}")
