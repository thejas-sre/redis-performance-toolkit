"""
Redis Cluster Stress Test
Sends 100,000 mixed-workload requests to measure throughput ceiling
and p50/p99 latency under realistic trading signal load patterns.

Workload mix: 60% GET, 30% SET, 10% HGETALL
mirrors the read-heavy pattern of the trade-signal-api cache layer.
"""

import redis
import time
import random
import json
import statistics
import argparse
from datetime import datetime

REDIS_NODES = [
    {"host": "localhost", "port": 7001},
    {"host": "localhost", "port": 7002},
    {"host": "localhost", "port": 7003},
]

TOTAL_REQUESTS = 100_000
WORKLOAD_MIX = {"SET": 0.30, "GET": 0.60, "HGETALL": 0.10}


def get_client():
    startup_nodes = [
        redis.cluster.ClusterNode(n["host"], n["port"]) for n in REDIS_NODES
    ]
    return redis.RedisCluster(
        startup_nodes=startup_nodes,
        decode_responses=True,
        max_connections=50
    )


def run_benchmark(label: str = "benchmark"):
    client = get_client()
    latencies = []
    errors = 0
    start_time = time.time()

    print(f"Starting benchmark: {label} — {TOTAL_REQUESTS:,} requests")

    for i in range(TOTAL_REQUESTS):
        op = random.choices(
            ["SET", "GET", "HGETALL"],
            weights=[WORKLOAD_MIX["SET"], WORKLOAD_MIX["GET"], WORKLOAD_MIX["HGETALL"]]
        )[0]

        key = f"signal:{random.randint(1, 10000)}"
        t0 = time.perf_counter()

        try:
            if op == "SET":
                client.setex(key, 60, json.dumps({
                    "symbol": random.choice(["AAPL", "GOOGL", "INFY"]),
                    "action": random.choice(["BUY", "SELL"]),
                    "confidence": round(random.uniform(0.5, 0.99), 2)
                }))
            elif op == "GET":
                client.get(key)
            elif op == "HGETALL":
                client.hgetall(key)
        except Exception:
            errors += 1
            continue

        latency_ms = (time.perf_counter() - t0) * 1000
        latencies.append(latency_ms)

    total_time = time.time() - start_time
    successful = len(latencies)
    throughput = successful / total_time

    latencies.sort()
    p50 = statistics.median(latencies)
    p99 = latencies[int(len(latencies) * 0.99)]

    result = {
        "label": label,
        "timestamp": datetime.utcnow().isoformat(),
        "total_requests": TOTAL_REQUESTS,
        "successful": successful,
        "errors": errors,
        "total_time_seconds": round(total_time, 3),
        "throughput_req_per_sec": round(throughput, 2),
        "latency_p50_ms": round(p50, 3),
        "latency_p99_ms": round(p99, 3),
        "latency_min_ms": round(min(latencies), 3),
        "latency_max_ms": round(max(latencies), 3),
    }

    print(json.dumps(result, indent=2))

    output_file = f"results/{label}_results.json"
    with open(output_file, "w") as f:
        json.dump(result, f, indent=2)

    print(f"Results saved to {output_file}")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", default="benchmark", help="Label for this run")
    args = parser.parse_args()
    run_benchmark(label=args.label)
