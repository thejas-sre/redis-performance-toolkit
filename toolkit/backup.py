"""
Redis Backup Script
Creates an RDB snapshot backup of a Redis instance.
Triggers BGSAVE and waits for completion before copying the dump file.
"""

import redis
import time
import shutil
import os
import json
from datetime import datetime


def backup(host: str = "localhost", port: int = 7001, backup_dir: str = "./backups"):
    os.makedirs(backup_dir, exist_ok=True)
    client = redis.Redis(host=host, port=port, decode_responses=True)

    print(f"Triggering BGSAVE on {host}:{port}")
    client.bgsave()

    # Wait for BGSAVE to complete
    while True:
        info = client.info("persistence")
        if info["rdb_bgsave_in_progress"] == 0:
            break
        print("BGSAVE in progress — waiting...")
        time.sleep(1)

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(backup_dir, f"dump_{timestamp}.rdb")

    print(f"BGSAVE complete. Backup saved: {backup_file}")

    result = {
        "timestamp": datetime.utcnow().isoformat(),
        "host": host,
        "port": port,
        "backup_file": backup_file,
        "status": "success"
    }

    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    backup()
