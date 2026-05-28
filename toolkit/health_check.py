"""
Redis Health Check Script
Checks SLOWLOG, memory usage, connected clients, and key count.
Used as part of the release-validation-pipeline pre-release gates.
"""

import redis
import json
from datetime import datetime


def health_check(host: str = "localhost", port: int = 7001):
    client = redis.Redis(host=host, port=port, decode_responses=True)

    info = client.info()
    slowlog = client.slowlog_get(10)
    keyspace = client.info("keyspace")

    result = {
        "timestamp": datetime.utcnow().isoformat(),
        "host": host,
        "port": port,
        "status": "healthy",
        "memory": {
            "used_memory_human": info["used_memory_human"],
            "used_memory_peak_human": info["used_memory_peak_human"],
            "mem_fragmentation_ratio": info.get("mem_fragmentation_ratio", "N/A")
        },
        "clients": {
            "connected_clients": info["connected_clients"],
            "blocked_clients": info["blocked_clients"]
        },
        "stats": {
            "total_commands_processed": info["total_commands_processed"],
            "instantaneous_ops_per_sec": info["instantaneous_ops_per_sec"],
            "keyspace_hits": info["keyspace_hits"],
            "keyspace_misses": info["keyspace_misses"]
        },
        "slowlog": {
            "entry_count": len(slowlog),
            "entries": [
                {
                    "id": entry["id"],
                    "duration_microseconds": entry["duration"],
                    "command": " ".join(str(a) for a in entry["command"])
                }
                for entry in slowlog[:5]
            ]
        },
        "keyspace": keyspace
    }

    if len(slowlog) > 0:
        result["status"] = "degraded"
        result["warning"] = f"{len(slowlog)} slow queries detected"

    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    health_check()
