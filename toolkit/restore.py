"""
Redis Idempotent Restore Script
Restores keys from a backup using DEL-before-write pattern.
This prevents silent data accumulation if restore is run multiple times.
TTL is preserved using PTTL/PEXPIRE for millisecond precision.
"""

import redis
import json
import time
from datetime import datetime


def restore(
    source_host: str = "localhost",
    source_port: int = 7001,
    target_host: str = "localhost",
    target_port: int = 7002,
    key_pattern: str = "*"
):
    source = redis.Redis(host=source_host, port=source_port, decode_responses=False)
    target = redis.Redis(host=target_host, port=target_port, decode_responses=False)

    keys = source.keys(key_pattern)
    print(f"Found {len(keys)} keys matching pattern '{key_pattern}'")

    restored = 0
    skipped = 0
    errors = 0

    for key in keys:
        try:
            # Get TTL before migration (millisecond precision)
            pttl = source.pttl(key)

            # DEL-before-write — prevents silent data accumulation (idempotent)
            target.delete(key)

            # DUMP/RESTORE preserves internal Redis encoding
            dump = source.dump(key)
            if dump is None:
                skipped += 1
                continue

            # Restore with original TTL or no expiry if key is persistent
            ttl_ms = max(pttl, 0) if pttl > 0 else 0
            target.restore(key, ttl_ms, dump)
            restored += 1

        except Exception as e:
            print(f"Error restoring key {key}: {e}")
            errors += 1

    result = {
        "timestamp": datetime.utcnow().isoformat(),
        "keys_found": len(keys),
        "restored": restored,
        "skipped": skipped,
        "errors": errors,
        "pattern": key_pattern
    }

    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    restore()
