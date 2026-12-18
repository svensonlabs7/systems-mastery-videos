# Live connections

Pushing news to the browser, and the wires underneath.

## First checks
- `dig +short <host>` from the failing machine and from yours; compare with what you expect, and check the TTL.
- For dropped live connections: look for an idle timeout on a proxy, tunnel or load balancer (often 60 or 100 s) and whether the client reconnects.
- `curl -v` shows TLS, HTTP version and where the connection stalls.

## Topics

### 22. WebSockets
Video: [022-websockets.mp4](../../../022-websockets/022-websockets.mp4) · Card: [022-websockets.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/022-websockets.md)

**How it fails (symptom → cause)**
- **Cross-Site WebSocket Hijacking:** the server authenticates the handshake by cookie and does not check `Origin` → a page on another site opens a socket as the logged-in user and reads or sends data.
- **Dead connections never noticed:** a peer vanishes without a close (sleep, network change, half-open TCP), and no ping is sent → the server holds the connection, its memory and its subscriptions forever, and the client believes it is still connected.
- **Authorization only at connect:** permissions checked once; a long-lived socket keeps acting after logout, expiry or a role change.
- **Unbounded messages:** the default size limit is large (uvicorn allows 16 MiB) → one client can push huge frames or floods.
- **No resync on reconnect:** the client reconnects but misses messages sent meanwhile (unlike SSE, there is no built-in last-event ID).
- **Idle cut by intermediaries:** proxies and CDNs close quiet sockets unless something is sent periodically.

**What to look for in the code**
- Is the handshake's Origin checked against an allowlist? Look for: it accepts connections without comparing `Origin` with an explicit allowlist (CORS does not protect WebSockets).
- Are dead connections detected? Look for: pings are disabled, or the ping interval plus timeout exceeds the idle timeout of any proxy on the path, so half-open sockets are never closed.
- Is every message authorized and bounded? Look for: messages act with only the handshake's authorization, after the session may have expired, or there is no size limit below the server default and no rate limit.
- Does the client resynchronise after a reconnect? Look for: a reconnect resumes without fetching current state or replaying from a known position.
- Is two-way messaging needed? Look for: only the server sends (use SSE) or updates are infrequent (use polling).

### 23. Long Polling
Video: [023-long-polling.mp4](../../../023-long-polling/023-long-polling.mp4) · Card: [023-long-polling.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/023-long-polling.md)

**How it fails (symptom → cause)**
- **Blocking long poll in a thread pool:** the hold is a `time.sleep` loop in a sync handler → each waiting client occupies a worker thread (anyio's default pool is 40), and every other sync endpoint queues behind them.
- **Hold longer than an intermediary's timeout:** the proxy, load balancer or CDN closes the request first → clients see 504 or 524 errors instead of an empty answer.
- **Lost update between polls:** the client re-polls without saying what it last saw → a change that happened between responses is missed. Pass a version or cursor.
- **Cached responses:** an intermediary caches the long-poll answer → clients see stale data. Send `Cache-Control: no-cache`.
- **Connection limits:** several tabs each hold a long poll → the browser's per-host connection limit starves other requests.
- **Thundering re-poll:** a change wakes thousands of held requests at once, and they all re-poll together.

**What to look for in the code**
- Does the hold avoid tying up a thread? Look for: the wait is a blocking sleep or poll loop in a sync (`def`) handler or worker thread, instead of an async wait on an event or condition.
- Is the hold shorter than every intermediary's timeout? Look for: the hold is at or above the shortest timeout on the path (125 s at Cloudflare). RFC 6202's 30 s is the safe default.
- Can the client miss a change between polls? Look for: the request carries no version, cursor or last-seen ID, so a change made between responses can be skipped.
- Is caching disabled on the poll response? Look for: the response can be cached by an intermediary (no `Cache-Control: no-cache` or `no-store`).
- Is long polling needed at all? Look for: the clients are few and the existing poll interval's delay is acceptable for what they show.

### 24. Server-Sent Events
Video: [024-server-sent-events.mp4](../../../024-server-sent-events/024-server-sent-events.mp4) · Card: [024-server-sent-events.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/024-server-sent-events.md)

**How it fails (symptom → cause)**
- **No `id:` field:** a dropped connection (deploy, proxy idle timeout, network blip) loses every event sent while the client was away. `EventSource` reconnects, but the server cannot know what was missed.
- **Server ignores `Last-Event-ID`:** IDs are sent, but a reconnect starts from "now" anyway.
- **No keep-alives:** an idle stream is cut by a proxy, CDN or load balancer → constant reconnects, or 504 and 524 errors.
- **Buffering intermediary or compression:** events arrive in bursts or only at the end of the response.
- **Sync handler per stream:** each open stream occupies a worker thread (023-long-polling.md).
- **Connection limit over HTTP/1.1:** six tabs each open a stream, and the seventh request to the domain hangs.
- **Error status on reconnect:** a non-200 response or wrong content type fails the `EventSource` permanently, with no retry.

**What to look for in the code**
- Can a reconnecting client resume without gaps? Look for: events carry no `id:`, or the server does not resume from `Last-Event-ID` (within a stated replay window).
- Does the stream survive idle intermediaries? Look for: no comment or heartbeat is sent more often than the shortest idle timeout on the path (the spec suggests every 15 s; Cloudflare's limit is 125 s).
- Is the stream served without a thread per client? Look for: the generator blocks in a sync handler or thread instead of an async generator awaiting events.
- Are buffering and caching off? Look for: the response can be cached, compressed or buffered by the app or an intermediary (`Cache-Control: no-cache` missing, or compression applied to `text/event-stream`).
- Is SSE needed over polling? Look for: updates are infrequent and the existing poll delay is acceptable for what the client shows.

### 97. DNS
Video: [097-dns.mp4](../../../097-dns/097-dns.mp4) · Card: [097-dns.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/097-dns.md)

**How it fails (symptom → cause)**
- **Negative cache outlasts the fix:** a lookup for a name created moments later is cached as NXDOMAIN for the zone's negative TTL, so the new name stays unresolvable for up to that long even though it now exists (proof A).
- **Stale positive cache after a cutover:** an `A` record is flipped, but resolvers keep handing out the old IP until the TTL expires, so clients hit the dead origin for up to TTL seconds (proof B).
- **DNS is a hard dependency and a SPOF:** if resolution fails, every call by name fails even when the target IP is healthy; a resolver outage looks like a total outage.
- **Unfiltered DNS as an egress channel:** a network that blocks or proxies connections but lets DNS queries out leaves an out-of-band path — a lookup of `secret.attacker.example` reaches the attacker's authoritative server regardless of the connection allowlist (the DNS row in GAPS.md).
- **ndots and search-domain surprises:** a high `ndots` or a search list turns a bare name into several failed lookups before the real one, adding latency and load.
- **TTL ignored by an intermediary:** a load balancer or client that resolves once at startup and never again pins itself to an IP that later moves.

**What to look for in the code**
- Is a name's record changed without first lowering its TTL? Look for: the cutover expects an immediate switch but the current TTL is long and was not lowered ahead of time, so clients hit the old target for up to the TTL.
- Does new egress depend on DNS that the network policy allows but does not scope? Look for: arbitrary DNS lookups can leave while connections are allowlisted, so DNS is an unmonitored side channel.
- Is resolution failure handled distinctly from connection failure? Look for: a resolver failure is treated as a permanent error (or retried with no backoff), rather than a transient the caller can survive (011-timeouts.md, 012-retries.md).
- Is a long or zero DNS TTL chosen deliberately? Look for: the value is picked with no statement of the change-speed vs. query-load trade-off, or a zero TTL is used where no fast cutover is needed.

### 98. TCP vs UDP
Video: [098-tcp-vs-udp.mp4](../../../098-tcp-vs-udp/098-tcp-vs-udp.mp4) · Card: [098-tcp-vs-udp.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/098-tcp-vs-udp.md)

**How it fails (symptom → cause)**
- **Treating a TCP stream as messages:** reading one `recv()` and assuming it is one application message. Two messages coalesce, or one splits, and the parser corrupts or stalls (proof B). The fix is framing: a length prefix or a delimiter.
- **Partial reads/writes ignored:** assuming one `recv`/`send` moves the whole payload; a large message needs a loop until the expected length (or EOF).
- **UDP used where loss is intolerable:** a datagram is dropped and never retransmitted, so the receiver silently misses data and must detect the gap itself (proof A).
- **UDP reordering/duplication unhandled:** datagrams arrive in a different order or twice, and the app acts on stale or repeated data because it added no sequence numbers.
- **Datagram too large:** a UDP payload past the path MTU is fragmented (more loss risk) or dropped; TCP segments to the MSS automatically.
- **Head-of-line blocking on TCP:** one lost segment stalls every byte behind it in that connection, even bytes that already arrived, because the stream must stay in order. Multiplexing many logical streams onto one TCP connection shares that stall (099-http2-http3.md).

**What to look for in the code**
- Is a TCP byte stream framed before it is parsed as messages? Look for: it treats one `recv()` as one message, with no length prefix, delimiter or read-loop, so coalesced or split reads corrupt the parse.
- Does UDP code tolerate loss, reordering and duplication? Look for: correctness assumes every datagram arrives once and in order, with no sequence numbers, acks/retransmit, or idempotent handling.
- Is UDP chosen for a reason TCP cannot serve? Look for: the traffic is ordinary request/response that needs reliability, and UDP is used without a latency or custom-semantics reason — reimplementing TCP badly.
- Are partial reads and writes handled? Look for: it assumes a single `send`/`recv` transfers the whole payload.

### 99. HTTP/2 & HTTP/3
Video: [099-http2-http3.mp4](../../../099-http2-http3/099-http2-http3.mp4) · Card: [099-http2-http3.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/099-http2-http3.md)

**How it fails (symptom → cause)**
- **TCP HOL blocking under HTTP/2:** one dropped segment on a lossy link stalls every multiplexed stream on that connection until it is retransmitted, so one slow object delays unrelated ones (proof).
- **Too many streams or huge headers:** unbounded concurrent streams or large header sets exhaust server memory; HPACK/QPACK dynamic-table and `SETTINGS_MAX_CONCURRENT_STREAMS` limits exist for this, and ignoring them is a DoS vector (075-ddos-protection.md).
- **Assuming h3 is reachable:** UDP/443 is blocked or rate-limited on some networks, so HTTP/3 silently fails and clients must fall back to h2/TCP; a deployment that assumes h3 always works breaks there.
- **Protocol downgrade surprises:** a proxy or origin that only speaks HTTP/1.1 behind an h2/h3 edge means the edge-to-origin hop loses multiplexing; a header or body that the newer version allowed can break on the old hop.
- **Server push misused:** pushing assets the client already cached wastes bandwidth; push is deprecated in practice.
- **0-RTT replay:** QUIC/TLS 1.3 early data can be replayed, so it must carry only idempotent requests (014-idempotency.md).

**What to look for in the code**
- Does an edge/origin protocol mismatch lose a guarantee? Look for: the change relies on multiplexing, trailers, or header behaviour end-to-end that the origin hop (often HTTP/1.1) does not provide.
- Are concurrent streams and header sizes bounded? Look for: there is no limit on concurrent streams or header-list size, so a client can exhaust memory.
- Is there a fallback when HTTP/3 is unreachable? Look for: there is no h2/TCP fallback for networks that block or throttle UDP/443.
- Is early data (0-RTT) limited to idempotent requests? Look for: non-idempotent requests can be sent as early data, which can be replayed.
- Is h2/h3 justified for this traffic? Look for: the traffic is single-client, low-concurrency and on a near-lossless link, where HTTP/1.1 keep-alive suffices and the extra machinery buys nothing. · tripwire

### 100. gRPC
Video: [100-grpc.mp4](../../../100-grpc/100-grpc.mp4) · Card: [100-grpc.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/100-grpc.md)

**How it fails (symptom → cause)**
- **Reusing a field number:** a retired field's number is repurposed for a new field, so an old reader interprets new data as the old field — silent corruption, not an error (proof B). The rule is to add new numbers and `reserve` retired ones.
- **Incompatible type change:** changing a field's type (or `required`-ness in proto2) breaks the wire contract even if the number stays; the reader misreads the bytes.
- **Breaking the contract without regenerating:** server and clients drift because stubs were not regenerated from the new `.proto`, so a renamed method or message mismatches at runtime.
- **Browser/edge assumptions:** code assumes raw gRPC reaches a browser or passes a proxy that only understands HTTP/1.1, and calls fail (099: edge/origin protocol mismatch).
- **Streaming resource leaks:** long-lived streams without deadlines, flow control or cancellation pile up on the server (044-backpressure.md, 011-timeouts.md).
- **Opaque debugging:** binary frames mean you cannot inspect traffic with ordinary HTTP tools, so problems are harder to see without reflection/tooling.

**What to look for in the code**
- Does a `.proto` change keep wire compatibility? Look for: it reuses or renumbers an existing field, changes a field's type, or removes a field without reserving its number — any of which silently corrupts old readers.
- Are generated stubs regenerated and shipped with the contract change? Look for: server and clients are not regenerated from the same `.proto`, so the contract drifts at runtime.
- Do streams and calls have deadlines and cancellation? Look for: there is no deadline/timeout or cancellation path, so a slow or abandoned call holds server resources.
- Is gRPC justified for this caller and volume? Look for: the caller is a browser, the API is public/low-volume, or there is a single JSON endpoint — where REST/JSON is simpler and gRPC's tooling buys nothing. · tripwire
