# redis-performance-toolkit

Empirical Redis performance validation toolkit built to assess production
readiness of a Redis cluster before it was placed in the critical path of
a latency-sensitive trading signal processing service.

---

## Problem Statement

Before Redis could be placed in the critical path of the trade-signal-api,
its performance under realistic load had to be empirically validated.
The key questions were: what is the throughput ceiling, what are the failure
modes, and what configuration gives optimal performance for a read-heavy
cache workload?

---

## Architecture

    signal_generator.py (load source)
            |
            v
    stress_test.py / connection_flood_test.py
            |
            v
    6-node Redis Cluster (Docker Compose)
    [redis-1:7001] [redis-2:7002] [redis-3:7003]
    [redis-4:7004] [redis-5:7005] [redis-6:7006]
            |
            v
    results/*.json (measurements)
            |
            v
    docs/production_risk_boundary.md (findings)

---

## Key Results

| Metric | Before | After |
|---|---|---|
| p50 write latency | 1.103ms | 0.127ms (9x reduction) |
| SET throughput | 1,016 req/s | 4,717 req/s (371% improvement) |
| Throughput ceiling | — | 99,601 req/s measured |
| Connection flood | ~1,800 simultaneous | Bounded pool — zero request loss |
| Slow query log entries | ~50 | 0 after tuning |

---

## How To Run

Prerequisites: Docker, Docker Compose, Python 3.12, redis-py

    git clone https://github.com/thejas-sre/redis-performance-toolkit.git
    cd redis-performance-toolkit
    pip install redis

Start the 6-node cluster:

    docker compose -f cluster/docker-compose.yml up -d
    sleep 10

Run baseline benchmark:

    python benchmarks/stress_test.py --label baseline

Apply tuned config and run again:

    docker compose -f cluster/docker-compose.yml down
    cp configs/tuned.conf cluster/redis-node.conf
    docker compose -f cluster/docker-compose.yml up -d
    sleep 10
    python benchmarks/stress_test.py --label tuned

Test connection flood and fix:

    python benchmarks/connection_flood_test.py

Run health check:

    python toolkit/health_check.py

---

## What This Project Demonstrates

- Systematic benchmarking methodology — one parameter changed per test run
- Diagnosis and resolution of connection flooding at approximately 1,800 simultaneous connections
- 9x p50 write latency reduction through appendfsync tuning
- 371% SET throughput improvement across 14 configuration parameters
- Null results documented alongside positive results
- Production-risk boundary document identifying untested failure modes
- Idempotent restore toolkit with DEL-before-write and millisecond TTL preservation

---

## The Key Finding: appendfsync

The single highest-impact change was appendfsync: always to everysec.

- always: Redis calls fsync() after every write command — every SET pays full I/O penalty
- everysec: fsync() called once per second — penalty amortised across all writes

Result: 9x p50 latency reduction. Tradeoff: up to one second of data loss on
catastrophic failure. Acceptable for a cache layer where Redis is not the system of record.

---

## Null Results

Four parameters tested had no measurable impact:
tcp-keepalive, list-max-ziplist-size, hash-max-ziplist-entries, timeout.

Full documentation in results/null_results.json.
Knowing what does NOT work is as valuable as knowing what does.

---

## Compliance Considerations

- docs/production_risk_boundary.md explicitly documents every untested failure mode
- All benchmark results include hardware specifications — findings are not portable without validation
- Null results are documented to prevent future engineers from repeating the same experiments

---

## Related Project

This toolkit validates the Redis cache layer for:
trade-signal-api — https://github.com/thejas-sre/trade-signal-api
