"""Check an order response against the independent business fixture.
Book: Chapter 8, section 8.2
Run: python lab.py ci
"""
import copy


def check(order):
    assert order["status"] == 200 and order["order_id"] == "O-17"
    assert order["total"] == 36
    # Add the line-by-line assertion here during section 8.2.


def verify():
    valid = dict(status=200, order_id="O-17", total=36,
                 lines=[dict(line=i, amount=i) for i in range(1, 9)])
    check(valid)
    for field, value in [("status", 503), ("total", 35),
                         ("lines", list(reversed(valid["lines"])))]:
        altered = copy.deepcopy(valid)
        altered[field] = value
        try:
            check(altered)
        except AssertionError:
            continue
        raise SystemExit(f"Contract missed changed {field}. No new build.")
    print("Contract: valid accepted; status, total and detail changes rejected.")


if __name__ == "__main__":
    verify()
