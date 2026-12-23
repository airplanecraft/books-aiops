"""Run the local delivery exercise.
Book: Chapter 8, section 8.4
Run: python ch08/cli.py --help
"""
import argparse
import json
import time
from build import ci, init
from search import exercise
from pair import PAIR, SETTINGS, down, get, load, save, status, up


def dispatch():
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="cmd", required=True)
    subs.add_parser("repo").add_argument("action", choices=["init"])
    subs.add_parser("ci")
    subs.add_parser("search").add_argument("action", choices=["open", "inspect", "align", "reload", "rollback"])
    pair = subs.add_parser("pair")
    pair.add_argument("action", choices=["up", "down", "status", "ready", "shipping"])
    pair.add_argument("--row-check", choices=["on", "off"], default="off")
    pair.add_argument("--sql-ms", type=int, choices=range(0,501), metavar="0..500", default=8)
    pair.add_argument("--shipping-ms", "--ms", type=int, choices=range(0,1001), metavar="0..1000", default=0)
    pair.add_argument("--group", choices=["S", "C"], default="S")
    pair.add_argument("--state", choices=["on", "off"], default="on")
    subs.add_parser("route").add_argument("action", choices=["canary", "stable"])
    subs.add_parser("probe").add_argument("--sequence", type=int, default=4)
    args = parser.parse_args()
    if args.cmd == "search":
        return exercise(args.action)
    if args.cmd == "repo":
        return init()
    if args.cmd == "ci":
        return ci()
    if args.cmd == "pair":
        if args.action == "down":
            return down()
        if args.action == "up":
            return up(args)
    if not PAIR.exists():
        raise SystemExit("Run pair up first.")
    urls, cfg = load(PAIR), load(SETTINGS)
    if args.cmd == "pair" and args.action == "status":
        return status()
    if args.cmd == "probe":
        start = time.perf_counter()
        row = get(urls["router"] + "/order?sequence=" + str(args.sequence))
        row["elapsed_ms"] = round((time.perf_counter()-start)*1000, 2)
        print(json.dumps(row))
        return
    if args.cmd == "route":
        for group in (("S", "C") if args.action == "canary" else ("S",)):
            if get(urls[group] + "/ready")["status"] != 200:
                raise SystemExit(f"Refused: {group} not ready; route remains " + cfg["route"])
        cfg["route"] = args.action
    elif args.action == "ready":
        cfg["ready"][args.group] = args.state == "on"
    else:
        cfg["shipping_ms"] = args.shipping_ms
    save(SETTINGS, cfg)
    print(json.dumps(cfg))


if __name__ == "__main__":
    dispatch()
