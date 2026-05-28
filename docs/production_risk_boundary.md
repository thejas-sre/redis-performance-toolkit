# Production Risk Boundary Document

## What Was Tested

- 100,000 mixed-workload requests (60% GET, 30% SET, 10% HGETALL)
- 6-node Redis cluster on bare-metal hardware (8-core CPU, 16GB RAM, SSD)
- 14 configuration parameters systematically varied one at a time
- Connection flood scenario up to 2,000 simultaneous connections
- Backup, restore, and live migration toolkit under isolated conditions

## What Was NOT Tested

The following scenarios were not covered in this validation and represent
assumptions that require further measurement before production deployment:

- **Bursty traffic patterns** — benchmark used steady-state load.
  Real trading platforms experience sudden spikes during market open/close.
- **Concurrent writes under failover** — no primary node failure was
  simulated during active write load. Split-brain behaviour is untested.
- **Live-write snapshot inconsistency** — BGSAVE was tested under idle
  conditions. Behaviour under concurrent high-throughput writes is unvalidated.
- **Network partition scenarios** — all nodes were on the same host.
  Cross-host network latency and partition tolerance are untested.
- **Memory pressure eviction behaviour** — workload stayed well below
  the 256MB maxmemory limit. Eviction policy behaviour under pressure is unvalidated.

## Validated Results Apply To

Results are valid for the specific hardware configuration tested.
Performance characteristics will differ on cloud instances, VMs,
or hardware with different storage I/O profiles (HDD vs SSD vs NVMe).

## Recommended Before Production

1. Run bursty load test simulating market open traffic pattern
2. Test failover behaviour under active write load
3. Validate on production-equivalent hardware if different from test environment
4. Establish alerting thresholds based on p99 latency from tuned_results.json
