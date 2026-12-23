"""Compare search error fractions for two local workers.
Book: Chapter 3, section 3.5
Run: python ch03/search.py
"""
import argparse
from contextlib import ExitStack
from http.server import HTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen

from metrics import Handler


class QuietHandler(Handler):
    def log_message(self, format: str, *args: object) -> None:
        pass


def probe(ok: int, errors: int) -> tuple[int, int]:
    with HTTPServer(("127.0.0.1", 0), QuietHandler) as server, ExitStack() as stack:
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        worker.start()
        stack.callback(worker.join)
        stack.callback(server.shutdown)
        failures = 0
        for result in ["ok"] * ok + ["error"] * errors:
            url = f"http://127.0.0.1:{server.server_port}/work?result={result}"
            try:
                with urlopen(url, timeout=3) as response:
                    response.read()
            except HTTPError as response:
                if response.code != 503:
                    raise
                failures += 1
        return failures, ok + errors


# region: pooled
def pooled(rows: list[tuple[int, int]]) -> float | None:
    total = sum(requests for errors, requests in rows)
    if total == 0:
        return None
    return sum(errors for errors, requests in rows) / total
# endregion


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--west-ok", type=int, default=98)
    parser.add_argument("--east-ok", type=int, default=1)
    args = parser.parse_args()
    if min(args.west_ok, args.east_ok) < 0:
        parser.error("Request counts must be nonnegative.")
    rows = [probe(args.west_ok, 2), probe(args.east_ok, 1)]
    for instance, (errors, requests) in zip(("west", "east"), rows):
        print(f"search {instance}: errors={errors} total={requests}")
    print(f"pooled={pooled(rows):.2%}")
    print(f"unweighted={sum(errors / total for errors, total in rows) / len(rows):.2%}")


if __name__ == "__main__":
    main()
