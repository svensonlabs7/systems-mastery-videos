# Databases

Find rows fast, ask fewer questions, and split the data when it outgrows one machine.

## First checks
- Log or count queries per request; the same query repeated N times is an N+1.
- `EXPLAIN` the slow query and look for a full scan on a filtered or sorted column.
- Compare open connections with the pool size and the server's max; waits at checkout mean pool exhaustion or a leaked connection.
- Reads that miss a just-written row point at a replica lag, not a bug in the write.

## Topics

### 25. Database Indexing
Video: [025-database-indexing.mp4](../../../025-database-indexing/025-database-indexing.mp4) · Card: [025-database-indexing.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/025-database-indexing.md)

**How it fails (symptom → cause)**
- **Missing index on a hot lookup:** a query by an unindexed column scans the whole table → latency grows linearly with the data, and the database's CPU goes with it.
- **Wrong column order:** a composite index leads with a column the query does not constrain → the index is scanned or ignored.
- **Function on the column:** `WHERE lower(email) = ?`, implicit casts, `LIKE '%x'` → a full scan despite the index.
- **Too many indexes:** every insert and update maintains all of them → writes slow down (proof D: 6.7 times slower with four), and unused indexes waste space.
- **Blocking index build:** `CREATE INDEX` on a large live table without `CONCURRENTLY` → writes stop until the build ends (081-database-migrations.md).
- **Stale statistics:** the planner misjudges how selective a column is and picks a scan, or the wrong index.

**What to look for in the code**
- Is every new frequent lookup backed by an index? Look for: the column has no usable index and the query plan shows a full scan on a request path.
- Does the index match how the query uses it? Look for: the leading column is not constrained by the query, or the query wraps the column in a function or cast that the index does not cover.
- Is each new index worth its write cost? Look for: no query in the diff or codebase uses it, it duplicates the prefix of an existing index, or the table is write-heavy and the gain is not measured.
- Is the index built without blocking writes? Look for: it does not use a non-blocking build (`CREATE INDEX CONCURRENTLY` or the engine's equivalent) or a maintenance window.
- Is the scan actually slow? Look for: the data is small (hundreds of rows) and no measurement shows the scan matters.

### 26. Query Optimization
Video: [026-query-optimization.mp4](../../../026-query-optimization/026-query-optimization.mp4) · Card: [026-query-optimization.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/026-query-optimization.md)

**How it fails (symptom → cause)**
- **Deep `OFFSET` pagination:** page 50,000 reads and throws away a million rows on every request → latency grows with the page number, and concurrent inserts make pages skip or repeat.
- **Per-row subquery without an index:** a correlated subquery over an unindexed column runs one full scan per outer row → the cost is outer rows × table size.
- **Optimizing from syntax instead of the plan:** a "faster" rewrite produces the same plan, while the real cause (a missing index, stale statistics) stays.
- **Estimates far from actuals:** stale or missing statistics → the planner picks a nested loop over millions of rows, or the wrong index.
- **Over-fetching:** `SELECT *`, or every row of a table, when the caller shows twenty → wasted I/O, memory and transfer on every call.
- **Testing on toy data:** the plan on 100 rows (a scan, correctly) is not the plan on 10 million.

**What to look for in the code**
- Has the new hot query's plan been checked at realistic size? Look for: no plan or timing at realistic volume shows that it seeks (not scans) the large table.
- Is pagination keyset-based where pages can be deep? Look for: it uses `OFFSET` for pages that can go deep, or orders by a non-unique column with no tiebreaker.
- Does each per-row subquery or lookup hit an index? Look for: the inner lookup's column has no index, so each outer row scans the inner table.
- Does the query fetch only what the caller uses? Look for: it selects whole rows or all records when the caller uses a few columns or a page, on a table or result set that can grow large.
- Is the optimization measured? Look for: there is no before-and-after plan or timing showing a real gain on a path where latency matters.

### 27. N+1 Queries
Video: [027-n-plus-one-queries.mp4](../../../027-n-plus-one-queries/027-n-plus-one-queries.mp4) · Card: [027-n-plus-one-queries.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/027-n-plus-one-queries.md)

**How it fails (symptom → cause)**
- **Lazy load in a loop:** a template or serializer touches `run.events` for each of 100 runs → 101 queries, and the page's latency is 100 round trips.
- **Hidden in a helper:** a per-item function makes its own query or HTTP call, and a list endpoint calls it for each row.
- **Fine in tests, slow in production:** with a local SQLite or a mock, a round trip costs microseconds; over the network each costs milliseconds, multiplied by N.
- **Per-item API calls hit rate limits:** an N+1 against a third-party API (GitHub's 5,000 requests an hour) exhausts the quota as N grows.
- **Batch too large:** a single `IN` list of tens of thousands of keys hits parameter limits, or makes a huge query; batch in chunks (SQLAlchemy uses 500).
- **Caching masks it until it is cold:** a warm cache hides the N calls, and a restart or eviction brings them all back at once.

**What to look for in the code**
- Does a loop query or call per item? Look for: N can grow with the data and the related data is not fetched in bulk (`JOIN`, an `IN` batch, eager loading, or a list API).
- Is the query count per request bounded? Look for: the queries or remote calls it adds grow with the number of items returned, with no batching, caching or test asserting a constant count.
- Is a per-item remote call within its rate limit? Look for: at the expected N and refresh rate, the calls per hour approach the provider's limit.
- Does the cold path stay fast enough? Look for: a cold cache (restart, eviction) makes the request take longer than its caller's timeout or refresh interval.
- Is batching justified? Look for: N is small and bounded and the per-item lookups are local or cached.

### 28. Connection Pooling
Video: [028-connection-pooling.mp4](../../../028-connection-pooling/028-connection-pooling.mp4) · Card: [028-connection-pooling.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/028-connection-pooling.md)

**How it fails (symptom → cause)**
- **Connection leak:** a code path checks a connection out and never returns it (an exception before `close()`, a missing `with`) → the pool drains, and every later request waits out the timeout and fails.
- **Pool too big:** every app instance opens dozens of connections → the database hits `max_connections`, or thrashes context switching, and gets slower.
- **Pool too small with long holds:** connections are held across slow work (remote calls, user think time) → requests queue for a connection even though the database is idle.
- **Stale connections:** a firewall, load balancer or server idle timeout silently drops pooled connections → the first query on each fails, unless there is a pre-ping or recycle.
- **No wait timeout:** pool exhaustion blocks request threads forever, instead of failing fast.
- **Shared across fork:** a pool created before `fork()` lets parent and child use the same socket → corrupted protocol state.
- **New client per request:** `httpx.Client()` or a fresh engine created per call → every request pays the full handshake, which is the cost pooling exists to avoid.

**What to look for in the code**
- Is every checkout returned on every path? Look for: a connection is obtained without `with`, `try/finally` or a framework-managed scope that returns it even on exceptions.
- Is the pool sized and bounded against the server? Look for: pool size × instances can exceed the server's connection limit, or the checkout has no timeout.
- Are connections reused, not rebuilt per request? Look for: it creates a new HTTP client, database engine or session per call instead of reusing a long-lived one. Spawning a CLI per call at a few calls a minute, as the adapter does with `gh` to keep its token out of the process, is a deliberate exception.
- Are stale connections handled? Look for: there is no pre-ping, recycle or retry-on-disconnect.
- Is a connection held only for the query? Look for: the connection stays checked out across remote calls, sleeps or waits that do not need it.

### 29. Read Replicas
Video: [029-read-replicas.mp4](../../../029-read-replicas/029-read-replicas.mp4) · Card: [029-read-replicas.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/029-read-replicas.md)

**How it fails (symptom → cause)**
- **Time goes backwards:** round-robin routing across replicas with different lag → a client sees new data, then old data, then new again (proof A).
- **Two-part read from two points in time:** "which version is current" comes from one replica and "what are its results" from another → the answer pairs the new version with the old version's data (proof B).
- **Read-after-write to a replica:** a user's own change is missing on the next page (032-replication.md).
- **A lagging replica stays in rotation:** one replica falls minutes behind, and the load balancer keeps sending it traffic.
- **Writes routed to a replica by mistake:** they fail as read-only, or with a hand-rolled replica, diverge.
- **Replica used for decisions that need fresh data:** stock levels, permissions or uniqueness checks are read from a lagging copy.

**What to look for in the code**
- Does each read routed to a replica tolerate its staleness? Look for: the read feeds a decision that needs current data (an auth check, an inventory or uniqueness check, a state transition) and has no primary fallback or version check.
- Can a session see data go backwards? Look for: there is no sticky routing or minimum-version token, and the client can display or act on a newer then an older value.
- Are reads that belong together taken from one snapshot? Look for: they are separate requests that can be served at different points in time, with nothing checking they agree (a shared version, ID or SHA).
- Is lag monitored, and are lagging replicas removed? Look for: nothing takes a replica out of rotation when its lag exceeds the staleness the reads tolerate.
- Are replicas justified? Look for: there is no measured read bottleneck on the primary that query tuning or caching cannot fix.

### 30. Sharding
Video: [030-sharding.mp4](../../../030-sharding/030-sharding.mp4) · Card: [030-sharding.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/030-sharding.md)

**How it fails (symptom → cause)**
- **Hot shard from a monotonic key:** range-sharding on a timestamp or auto-increment ID → every new write lands on the last shard, and adding shards does not help (proof B).
- **Resharding with modulo:** `hash % N` → going from 4 to 5 shards moves 80% of the data (proof A), and the move itself becomes an outage risk.
- **Scatter-gather everywhere:** frequent queries do not include the shard key → every query hits every shard, and latency follows the slowest one.
- **Cross-shard transactions:** an operation spanning two shards loses atomicity, unless sagas or two-phase commit are added (see the distributed-transactions cards).
- **Low-cardinality key:** keying by country or status caps the number of usable shards, and the big values become hot spots.
- **Uneven tenants:** one huge tenant fills its shard while the others idle.

**What to look for in the code**
- Does the shard key spread writes? Look for: the key increases monotonically (time, sequence) and is range-mapped, or has low cardinality or a dominant value, with no hashing or compound key.
- Do the hot queries include the shard key? Look for: they lack the key, so each one fans out to every shard on a request path.
- Can shards be added without moving most data? Look for: it uses `hash % N` (or any mapping that remaps most keys when N changes) with no consistent hashing or directory.
- Does any operation span shards? Look for: it assumes atomicity across shards without a saga, outbox or two-phase protocol.
- Is sharding justified? Look for: no measurement shows a single node (vertically scaled, with replicas, caching and partitioning) cannot hold the data or the write rate. · tripwire

### 31. Partitioning
Video: [031-partitioning.mp4](../../../031-partitioning/031-partitioning.mp4) · Card: [031-partitioning.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/031-partitioning.md)

**How it fails (symptom → cause)**
- **Unbounded single table or file:** everything goes into one table or log → retention means slow bulk deletes (or none), and "recent" queries scan everything.
- **Hard cap instead of rotation:** a log that stops writing at a size limit keeps the oldest entries and drops the newest. Any "last 24 hours" view goes blind exactly when it is busy (proof B).
- **Partition key not in the queries:** every query scans every partition, which is slower than one table.
- **Too many tiny partitions:** planning time and memory grow with the partition count.
- **Uneven partitions:** one hot partition holds most writes, so partitioning by that key buys nothing.
- **Missing future partitions:** time partitions not created ahead of time → inserts fail at midnight on the 1st.

**What to look for in the code**
- Does growing time-ordered data have a retention mechanism that scales? Look for: there is no retention, or retention is a bulk delete over an unpartitioned store expected to become very large.
- Does a size cap drop the oldest, not the newest? Look for: reaching the bound stops new writes instead of rotating or expiring the oldest data.
- Do the hot queries filter on the partition key? Look for: the frequent queries do not constrain the key, so no partition can be skipped.
- Are future partitions created ahead of need? Look for: nothing creates the next period's partition before the first write needs it.
- Is partitioning justified by size? Look for: the table or log is small (well within memory) and a single store with an index or a simple rotation meets the need.

### 32. Replication
Video: [032-replication.mp4](../../../032-replication/032-replication.mp4) · Card: [032-replication.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/032-replication.md)

**How it fails (symptom → cause)**
- **Async failover loses acknowledged writes:** the leader dies with unshipped changes, a follower is promoted → writes the client was told succeeded are gone.
- **Stale read after write:** a user saves, the next page reads a lagging replica → their change "disappeared", or a check passes on old data.
- **Sync replication stalls writes:** the synchronous follower is slow or down → every commit waits, and the primary is effectively down, unless there is a quorum or a fallback.
- **Split brain:** two nodes both believe they are the leader after a partition → divergent writes (038-distributed-locks.md, 085-failover.md).
- **Lag grows unnoticed:** a follower falls minutes behind, and nothing alerts until a failover loses minutes of data.
- **Replica treated as a backup:** a bad write or `DROP` replicates instantly, so the copy is just as wrong.

**What to look for in the code**
- Is the durability guarantee stated for each write path? Look for: acknowledged writes can be lost on failover (async) for data the product treats as committed, with no sync commit or stated loss window.
- Does a read that must see a recent write go where it can? Look for: the read can return state from before the write and nothing checks a version or position, or waits for it.
- Is replication lag monitored? Look for: nothing alerts when lag exceeds what reads or failover can tolerate.
- Can a sync follower's failure stop writes? Look for: one follower's outage blocks all commits, with no quorum (`ANY n`) or documented fallback.
- Is replication justified? Look for: the data is small and rebuildable on one host, and a backup with a tested restore would meet the need.
