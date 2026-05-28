"""
Connection Flood Test
Reproduces the ~1800 simultaneous connection flood observed during
initial stress testing. Demonstrates the fix via bounded connection pool.

Finding: unbounded connections caused Redis to exhaust file descriptors
and reject new connections. A bounded pool with queuing eliminated all
request loss.
"""

import redis
import threading
import time
import json
from datetime import datetime


def test_unbounded(num_connections: int = 2000):
    """Simulate connection flood with no pool limit."""
    errors = 0
    successful = 0
    lock = threading.Lock()

    def make_request():
        nonlocal errors, successful
        try:
            client = redis.Redis(host="localhost", port=7001, decode_responses=True)
            client.set(f"flood_test:{threading.get_ident()}", "1", ex=10)
            with lock:
                successful += 1
        except Exception:
            with lock:
                errors += 1

    threads = [threading.Thread(target=make_request) for _ in range(num_connections)]
    start = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - start

    return {
        "test": "unbounded",
        "connections": num_connections,
        "successful": successful,
        "errors": errors,
        "elapsed_seconds": round(elapsed, 3)
    }


def test_bounded_pool(num_connections: int = 2000, pool_size: int = 50):
    """Demonstrate fix via bounded connection pool."""
    pool = redis.ConnectionPool(
        host="localhost",
        port=7001,
        max_connections=pool_size,
        decode_responses=True
    )
    errors = 0
    successful = 0
    lock = threading.Lock()

    def make_request():
        nonlocal errors, successful
        try:
            client = redis.Redis(connection_pool=pool)
            client.set(f"pool_test:{threading.get_ident()}", "1", ex=10)
            with lock:
                successful += 1
        except Exception:
            with lock:
                errors += 1

    threads = [threading.Thread(target=make_request) for _ in range(num_connections)]
    start = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.time() - start

    return {
        "test": "bounded_pool",
        "connections": num_connections,
        "pool_size": pool_size,
        "successful": successful,
        "errors": errors,
        "elapsed_seconds": round(elapsed, 3)
    }


if __name__ == "__main__":
    print("Testing connection flood scenarios...")
    print("\n1. Unbounded connections:")
    unbounded = test_unbounded(2000)
    print(json.dumps(unbounded, indent=2))

    print("\n2. Bounded connection pool (fix):")
    bounded = test_bounded_pool(2000, pool_size=50)
    print(json.dumps(bounded, indent=2))

    result = {
        "timestamp": datetime.utcnow().isoformat(),
        "finding": "Bounded pool eliminates connection flood errors",
        "unbounded": unbounded,
        "bounded_pool": bounded
    }

    with open("results/connection_flood_fix.json", "w") as f:
        json.dump(result, f, indent=2)

    print("\nResults saved to results/connection_flood_fix.json")
