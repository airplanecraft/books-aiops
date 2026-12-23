"""Send one order across two local HTTP services.
Book: Chapter 4, section 4.3
Run: python lab.py http linked
"""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.request import Request, urlopen

from opentelemetry.trace import SpanKind
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator

from observe import event, now


@contextmanager
def serve(callback):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = callback(self.headers).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": .01})
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def trip(owner, connected):
    orders = owner.get_tracer("orders")
    shipping = owner.get_tracer("shipping")
    wire = TraceContextTextMapPropagator()
    rows = []
    result = {}

    def quote(headers):
        # region: extract
        carrier = {name.lower(): value for name, value in headers.items()}
        parent = wire.extract(carrier)
        with shipping.start_as_current_span(
            "quote", context=parent, kind=SpanKind.SERVER
        ) as child:
            result["received"] = carrier.get("traceparent")
            result["downstream"] = f"{child.get_span_context().trace_id:032x}"
        # endregion
        return "standard"

    with serve(quote) as shipping_url:
        def order(headers):
            with orders.start_as_current_span("order", kind=SpanKind.SERVER) as root:
                trace_id = f"{root.get_span_context().trace_id:032x}"
                event(rows, headers["X-Request-Id"], "accepted", trace_id=trace_id)
                with orders.start_as_current_span("get-quote", kind=SpanKind.CLIENT):
                    # region: inject
                    carrier = {}
                    if connected:
                        wire.inject(carrier)
                    request = Request(shipping_url + "/quote", headers=carrier)
                    with urlopen(request, timeout=5) as reply:
                        body = reply.read().decode()
                    # endregion
                event(rows, headers["X-Request-Id"], "replied", trace_id=trace_id)
            return body

        with serve(order) as orders_url:
            start = now()
            req = Request(orders_url + "/orders", headers={"X-Request-Id": "r-http"})
            with urlopen(req, timeout=5) as response:
                result["status"] = response.status
                response.read()
            end = now()
    result["window"] = dict(service="orders", version="v1", start=start, end=end,
                            timezone="UTC", responses=1)
    return rows, result
