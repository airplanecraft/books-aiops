"""Record events and nested or asynchronous spans.
Book: Chapter 4, section 4.2
Run: python lab.py trace
"""
import asyncio
from datetime import datetime, timezone
import json
from time import perf_counter_ns

from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor
from opentelemetry.sdk.trace.sampling import ALWAYS_OFF, ALWAYS_ON


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def encode(span):
    ctx = span.context
    row = dict(name=span.name, trace_id=f"{ctx.trace_id:032x}", span_id=f"{ctx.span_id:016x}",
               parent=f"{span.parent.span_id:016x}" if span.parent else None,
               begin_ns=span.start_time, end_ns=span.end_time)
    return json.dumps(row) + "\n"


def provider(stream, sampled=True):
    owner = TracerProvider(sampler=ALWAYS_ON if sampled else ALWAYS_OFF)
    exporter = ConsoleSpanExporter(out=stream, formatter=encode)
    owner.add_span_processor(SimpleSpanProcessor(exporter))
    return owner


def event(rows, rid, action, **fields):
    rows.append(dict(time=now(), service="orders", version="v1", path="/orders",
                     request_id=rid, event=action, **fields))


async def log_pair():
    rows = []

    async def handle(rid, delay):
        event(rows, rid, "accepted")
        await asyncio.sleep(delay)
        event(rows, rid, "replied")

    await asyncio.gather(handle("r-A", .03), handle("r-B", .005))
    return rows


def nested(owner):
    tracer = owner.get_tracer("orders")
    # region: nested
    with tracer.start_as_current_span("order"):
        with tracer.start_as_current_span("validate"):
            assert sum([1, 2]) == 3
    # endregion


async def fanout(owner, missing, swap):
    tracer = owner.get_tracer("worker")
    origin = perf_counter_ns()
    rows = []

    def mark(name, action):
        rows.append(dict(task=name, event=action, ms=round((perf_counter_ns()-origin)/1e6, 3)))

    async def read(name, delay):
        with tracer.start_as_current_span(name):
            mark(name, "start")
            await asyncio.sleep(delay)
            if name != missing:
                mark(name, "end")

    with tracer.start_as_current_span("join"):
        mark("join", "start")
        await asyncio.gather(read("inventory", .045 if swap else .015),
                             read("address", .012 if swap else .040))
        mark("join", "end")
    return rows
