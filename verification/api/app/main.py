import os
from time import perf_counter

from fastapi import FastAPI, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = FastAPI(title="Portfolio Health API")
requests = Counter("portfolio_requests", "Completed HTTP requests", ["route", "method", "status"])
duration = Histogram("portfolio_request_duration_seconds", "HTTP request duration", ["route"])


@app.middleware("http")
async def measure(request: Request, call_next):
    start = perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        route = getattr(request.scope.get("route"), "path", "unmatched")
        method = request.method if request.method in {"GET", "HEAD", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"} else "OTHER"
        requests.labels(route, method, str(status)).inc()
        duration.labels(route).observe(perf_counter() - start)


@app.get("/")
def index():
    return {"service": os.getenv("SERVICE_NAME", "health-api")}


@app.get("/health")
@app.get("/ready")
def health():
    return {"status": "ok"}


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(), headers={"Content-Type": CONTENT_TYPE_LATEST})
