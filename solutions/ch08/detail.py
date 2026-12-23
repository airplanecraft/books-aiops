"""Compare every line with the expected order contract.
Book: Chapter 8, section 8.2
Run: python solutions/ch08/detail.py
"""
def check(order):
    # region: detail
    assert order["lines"] == [dict(line=i, amount=i) for i in range(1, 9)]
    # endregion


if __name__ == "__main__":
    rows = [dict(line=i, amount=i) for i in range(1, 9)]
    check({"lines": rows})
    rows[1]["amount"], rows[2]["amount"] = 3, 2
    try:
        check({"lines": rows})
    except AssertionError:
        print("Same total, different line amounts: rejected.")
    else:
        raise SystemExit("Expected rejection.")
