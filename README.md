# bsq-api

ESOF401 Software Deployment & Maintenance – Final Assignment
**Student:** Irem Akdag (20224043025), Software Engineering

A small web API around my BSQ program (42 Piscine "biggest square" in C).
The C code is unchanged. A Python FastAPI app runs the compiled `bsq` binary
and adds a REST API, JSON logs and Prometheus metrics. The project is packaged
with Docker, tested and built by GitHub Actions, and observed with
Prometheus, Grafana and Loki.

## Architecture

```
            push                      build -> test -> package
developer --------> GitHub  -------------------------------------> ghcr.io/iremakdag/bsq-api
                    Actions

docker compose up:

  curl / traffic.sh
         |
         v
  +-------------+   /metrics (pull, 15s)   +------------+      +-----------+
  |   bsq-api   | <----------------------- | Prometheus | ---> |           |
  | FastAPI + C |                          +------------+      |  Grafana  |
  +-------------+                                              | dashboard |
         | JSON logs (stdout)                                  |  + Explore|
         v                                                     |           |
  +-------------+   push   +------+                            |           |
  |    Alloy    | -------> | Loki | -------------------------> |           |
  +-------------+          +------+                            +-----------+
```

| Phase | Tool |
|---|---|
| Packaging | Docker (multi-stage) + Docker Compose |
| CI | GitHub Actions (+ image push to GitHub Container Registry) |
| Monitoring | Prometheus + Grafana (dashboard and alert rules) |
| Logging (bonus) | Grafana Loki + Grafana Alloy |

## Run it

Requirements: Docker with Docker Compose.

```bash
git clone https://github.com/iremakdag/bsq-api.git
cd bsq-api
cp .env.example .env
docker compose up -d --build
docker compose ps
```

`.env` only holds the Grafana admin password. Change `change-me` to your own
password. `.env` is in `.gitignore` and is never committed.

| Service | URL |
|---|---|
| API | http://localhost:8000 |
| API docs | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 (targets: `/targets`, alerts: `/alerts`) |
| Grafana | http://localhost:3000 (user `admin`, password from `.env`) |
| Loki | http://localhost:3100 |
| Alloy | http://localhost:12345 |

The Grafana data sources (Prometheus, Loki) and the dashboard
"BSQ API – Irem Akdag (20224043025)" are loaded from files on startup.

Stop everything:

```bash
docker compose down
```

## API

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | `{"status":"ok"}`, or 503 if the bsq binary is missing |
| GET | `/metrics` | Prometheus metrics |
| GET | `/generate?lines=&cols=&density=&seed=` | Makes a random valid map (max 1000x1000) |
| POST | `/solve` | Body is a map file, returns the biggest square as JSON |

```bash
curl -s localhost:8000/health
curl -s -X POST localhost:8000/solve --data-binary @maps/example.map
curl -s 'localhost:8000/generate?lines=10&cols=20&seed=1'
```

Error answers:

| Status | When | Log level |
|---|---|---|
| 422 | invalid map (`map error` from the C program) | warning |
| 413 | body larger than 2 MB | warning |
| 504 | solving takes longer than `BSQ_TIMEOUT_SECONDS` (10 s) | error |
| 500 | the C program crashed | error |

## Generate traffic

```bash
./scripts/traffic.sh
```

Runs about 8 minutes in two phases:

1. Normal traffic (200, 422, 404) and a slow 600x600 map every 3 rounds.
   After about 2 minutes the `BsqSlowSolve` alert fires.
2. The same traffic plus an 800x800 map every round, which times out (504).
   After about 1 minute the `BsqApiHighErrorRate` alert fires.

Shorter run: `NORMAL_SECONDS=60 ERROR_SECONDS=60 ./scripts/traffic.sh`

## Observability

**Metrics** (`/metrics`):
- `bsq_http_requests_total{method, path, status}`: request counter
- `bsq_http_request_duration_seconds`: request time histogram
- `bsq_solve_duration_seconds`: time of the C program per map

**Alert rules** (`prometheus/alert-rules.yml`):
- `BsqApiDown`: Prometheus cannot scrape the API for 1 minute
- `BsqApiHighErrorRate`: more than 5% of requests are 5xx for 1 minute
- `BsqSlowSolve`: p95 solve time is over 2 seconds for 2 minutes

**Logs** in Grafana → Explore → Loki:

```
{container="bsq-api"}
{container="bsq-api", level="error"}
{container="bsq-api"} |= "invalid map"
```

## Development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
make lint
make test
make run
```

## CI pipeline

`.github/workflows/ci.yml` runs on every push to `main`:

1. **build**: install dependencies, lint with ruff, compile the C program
2. **test**: run the 17 pytest tests
3. **package**: build the Docker image, smoke test `/health`, push to
   `ghcr.io/iremakdag/bsq-api` (tags: commit SHA and `latest`)

## Project structure

```
bsq/                  C program (unchanged)
app/                  FastAPI app, JSON logging, metrics
tests/                pytest tests
maps/                 example map and its solution
scripts/traffic.sh    traffic generator
Dockerfile            multi-stage build (gcc -> python slim, non-root user)
docker-compose.yml    api, prometheus, grafana, loki, alloy
prometheus/           scrape config and alert rules
grafana/              provisioned data sources and dashboard
alloy/                log collection config
.github/workflows/    CI pipeline
```

## About this project and AI use

The C program in bsq/ is my code from the 42 Piscine. I wrote it together with my teammate (16 November – 11 December 2026). The Piscine was a very intense, full-time 
period, so I could not be as active in this course as I wanted during those
weeks. For this final assignment I chose to continue with my own project
instead of an unknown example app, so that I understand every part of it.

I built the deployment and observability parts step by step in the last week,
working on them every day: Docker, Docker Compose, GitHub Actions, Prometheus,
Grafana, Loki and Alloy. I used an AI assistant (Claude) like a tutor: it
explained each tool and each config line and suggested example content. I wrote
every file into the project myself, ran each step on my own computer, read the
errors and fixed them, and committed my work in small steps (see the commit
history).

The Python web API in `app/` and the tests were written with the AI, so that my
C program could work as a web service. More details are in the report.