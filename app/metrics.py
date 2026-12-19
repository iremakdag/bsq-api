from prometheus_client import Counter, Histogram

REQUESTS = Counter(
    "bsq_http_requests_total",
    "HTTP requests handled by the API",
    ["method", "path", "status"],
)

REQUEST_SECONDS = Histogram(
    "bsq_http_request_duration_seconds",
    "Time spent handling an HTTP request",
    ["method", "path"],
)

SOLVE_SECONDS = Histogram(
    "bsq_solve_duration_seconds",
    "Time the BSQ program needs to solve one map",
    buckets=(0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1, 2.5, 5, 10),
)
