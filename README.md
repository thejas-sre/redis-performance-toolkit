# redis-performance-toolkit

Empirical Redis performance validation toolkit built to assess production
readiness of a Redis cluster before it was placed in the critical path of
a latency-sensitive trading signal processing service.

## Status

> Work in progress — full implementation coming shortly.

## What This Project Demonstrates

- Systematic benchmarking methodology — one parameter changed per test run
- Diagnosis and resolution of connection flooding at ~1,800 simultaneous connections
- 9x p50 write latency reduction (1.103ms → 0.127ms) through appendfsync tuning
- 371% SET throughput improvement across 14 configuration parameters
- Production-risk boundary documentation — including documented null results

## Key Results

| Metric | Before | After |
|---|---|---|
| p50 write latency | 1.103ms | 0.127ms (9x reduction) |
| SET throughput | Baseline | +371% |
| Throughput ceiling | — | 99,601 req/s |
| Slow query log entries | ~50 | 0 |

## Stack

Python · Redis · Docker Compose · redis-cli · redis-py
