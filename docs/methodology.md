# Benchmarking Methodology

## Principle: One Parameter At A Time

Every configuration change was tested in isolation. For each parameter:

1. Reset to baseline configuration
2. Record baseline measurement (p50, p99, throughput)
3. Change exactly one parameter
4. Run identical 100,000 request workload
5. Record new measurement
6. Calculate delta
7. Document result — positive, negative, or null

This approach ensures that measured improvements are attributable
to a specific configuration change and not to interactions between
multiple simultaneous changes.

## Why Null Results Are Documented

In performance engineering, knowing what does NOT work is as valuable
as knowing what does. Null results prevent future engineers from
repeating the same experiments. They also define the boundary of
what configuration tuning can achieve — beyond which architectural
changes are required.

## The Key Finding: appendfsync

The single highest-impact change was appendfsync: always -> everysec.

- always: Redis calls fsync() after every write command
- everysec: Redis calls fsync() once per second

The fsync() system call blocks until the kernel write buffer is
flushed to disk. Under always mode, every SET command pays this
I/O penalty. Under everysec mode, the penalty is amortised across
all writes within a one-second window.

This produced a 9x p50 latency reduction and 371% SET throughput
improvement at the cost of up to one second of data loss on
catastrophic failure — an acceptable tradeoff for a cache layer
where Redis is not the system of record.

## The Connection Flood Finding

At approximately 1,800 simultaneous connections, Redis began
rejecting new connections. Root cause: each connection consumes
a file descriptor. The OS default file descriptor limit was reached.

Fix: bounded connection pool with max_connections=50 in the client.
Excess requests queue rather than open new connections.
Zero request loss was achieved with the bounded pool in place.
