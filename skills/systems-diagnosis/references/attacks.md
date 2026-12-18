# Common attacks

Security basics, part two: how strangers get in, and the habit that stops each one.

## First checks
- Browser blocked a call: read the console's CORS message and compare the request's Origin with the response's Access-Control-* headers (the preflight `OPTIONS` too).
- Find every place user input reaches SQL, HTML, a shell, a URL fetch or a CI expression, and check it is parameterised or escaped there.
- Group suspicious traffic by IP, path and user agent before blocking anything.

## Topics

### 74. WAF
Video: [074-waf.mp4](../../../074-waf/074-waf.mp4) · Card: [074-waf.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/074-waf.md)

**How it fails (symptom → cause)**
- **WAF instead of a fix:** the app stays vulnerable, and a rewritten payload (`'/**/OR/**/1=1--`, `$(curl ...)`) passes the signatures.
- **False positives on legitimate content:** a feature request that mentions `UNION ... SELECT`, `<script>`, `onclick=` or `../` is blocked, and the real user cannot do their job.
- **Blocking from day one, untuned:** an outage of legitimate traffic, after which someone disables the WAF entirely.
- **Inspecting the wrong layer:** encoded, compressed or JSON-nested payloads are not decoded the way the app decodes them, so the WAF and the app disagree.
- **Origin reachable around the WAF:** the app also answers on a direct IP or another hostname, and attackers skip the edge.

**What to look for in the code**
- Is the WAF a layer, not the fix? Look for: the underlying flaw in the app is not fixed or tracked.
- Do the rules fit the endpoint's legitimate payloads? Look for: its legitimate traffic contains code, SQL, HTML or paths, and the rules were not tested against real examples of it.
- Is a new rule rolled out in log mode first? Look for: it goes straight to blocking without a log or simulate period, or a recorded test against real traffic.
- Is the origin reachable only through the edge? Look for: the origin also answers directly (public IP, another hostname, an open port).

### 75. DDoS Protection
Video: [075-ddos-protection.mp4](../../../075-ddos-protection/075-ddos-protection.mp4) · Card: [075-ddos-protection.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/075-ddos-protection.md)

**How it fails (symptom → cause)**
- **Origin IP exposed:** a DNS record, an old A record, an email header or a direct port reveals the server's address → attackers skip the edge and hit the origin directly.
- **Slow-connection exhaustion:** clients send requests very slowly and hold every connection slot → real requests are refused, at almost no bandwidth cost to the attacker.
- **Timeouts alone are not enough:** if slow connections arrive faster than slots ÷ timeout, the slots stay full anyway (Little's Law).
- **Expensive endpoints:** one request triggers heavy work (a build, a report, an LLM call) → a modest request rate exhausts CPU, money or quota ("denial of wallet").
- **Autoscaling without a cap:** the service scales to absorb an attack and the bill becomes the outage.

**What to look for in the code**
- Is the origin reachable only through the edge? Look for: the origin answers on a public IP or hostname that bypasses the edge, or a DNS record exposes its address.
- Is the per-request cost bounded? Look for: there is no rate limit, concurrency limit or daily cap on how much work callers can start.
- Is connection holding bounded where no edge buffers? Look for: it has no read or header timeout and no connection limit.
- Does scaling have a cost ceiling? Look for: there is no maximum.

### 76. CORS
Video: [076-cors.mp4](../../../076-cors/076-cors.mp4) · Card: [076-cors.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/076-cors.md)

**How it fails (symptom → cause)**
- **Reflected origin with credentials:** the server copies the request's `Origin` into `Access-Control-Allow-Origin` and allows credentials → any website can read a logged-in user's data.
- **Wildcard on an internal or localhost service:** `Access-Control-Allow-Origin: *` on a service reachable only from the user's machine → any site the user visits reads it through their browser.
- **Loose origin matching:** a suffix, prefix or regex check accepts `trusted.com.evil.net` or `eviltrusted.com`.
- **`null` allowed:** sandboxed iframes and `file:` pages send `Origin: null`, which an attacker can produce at will.
- **Thinking CORS blocks the request:** simple GETs and POSTs still execute on the server → a side effect on GET happens even though the attacker cannot read the reply.
- **No Host check on a localhost service:** with DNS rebinding, an attacker's domain re-resolves to `127.0.0.1`, so its page becomes same-origin with the local service, and CORS no longer applies.

**What to look for in the code**
- Is new CORS justified by a browser caller on another origin? Look for: the callers are servers, bots or the page's own origin, or no cross-origin browser client is named.
- Is the allow-list exact? Look for: it reflects the request's `Origin`, uses `*` together with credentials, allows `null`, or matches origins by prefix, suffix or unanchored regex.
- Does a localhost or internal service stay unreadable from other sites? Look for: it sends permissive CORS, or accepts any `Host` header so that DNS rebinding can make another site same-origin with it.
- Do cross-origin-reachable routes avoid side effects on simple requests? Look for: the route changes state without an auth header that would force a preflight (see 077-csrf.md).

### 77. CSRF
Video: [077-csrf.mp4](../../../077-csrf/077-csrf.mp4) · Card: [077-csrf.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/077-csrf.md)

**How it fails (symptom → cause)**
- **Cookie session, no CSRF defence:** an attacker page auto-submits a form to `/transfer` → the browser attaches the session cookie → the transfer happens.
- **Relying on default SameSite:** the cookie has no `SameSite` attribute, and Chrome's "Lax-allowing-unsafe" rule still sends it on cross-site POSTs for two minutes after it is set → forged POSTs succeed right after login.
- **State change on GET:** `GET /delete?id=1` → a link or a top-level navigation from another site sends even `SameSite=Lax` cookies → the delete happens.
- **Permissive CORS:** `Access-Control-Allow-Origin: *` or a reflected origin, with credentials → cross-site scripts can send custom headers and read responses, which defeats the header defence.
- **Sibling subdomain:** a compromised `evil.example.com` is "same-site" with `app.example.com`, so SameSite does not stop it.

**What to look for in the code**
- Does a cookie-authenticated route that changes state check for CSRF? Look for: it has no CSRF token and no `Sec-Fetch-Site` or `Origin` check.
- Do GET routes stay free of side effects? Look for: it creates, changes or deletes anything, or starts paid work.
- Do session cookies set SameSite explicitly? Look for: `SameSite` is missing, or set to `None` without a stated cross-site need.
- Is CORS limited to trusted origins? Look for: it allows any origin, or reflects the request's origin, together with credentials or custom auth headers.

### 78. SQL Injection
Video: [078-sql-injection.mp4](../../../078-sql-injection/078-sql-injection.mp4) · Card: [078-sql-injection.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/078-sql-injection.md)

**How it fails (symptom → cause)**
- **String-built SQL:** `f"... WHERE name = '{name}'"` → input closes the quote and appends its own SQL: authentication bypass, `UNION` data theft, destructive statements.
- **Escaping instead of parameters:** a homemade escape misses one encoding or context → the injection gets through anyway.
- **Unparameterizable parts:** a table name or `ORDER BY` built from input → injection where parameters cannot reach.
- **Shell strings:** `subprocess.run(f"git log {branch}", shell=True)` → `; rm -rf` in the input runs.
- **Argument injection:** a value like `--output=/path` or `--upload-pack=cmd` passed as an argument → the program treats it as an option.
- **CI expression injection:** `run: echo "${{ github.base_ref }}"` → GitHub pastes the text into the script before bash runs, so a branch named `x$(cmd)` executes `cmd` in a job that may hold secrets.

**What to look for in the code**
- Are queries parameterized? Look for: any value from input is formatted or concatenated into the query text.
- Are unparameterizable parts taken from an allow-list? Look for: the input is used directly instead of being mapped from values defined in code.
- Are processes started with an argument list, not a shell string? Look for: it uses `shell=True`, `os.system`, `sh -c` or a backtick with any input-derived part.
- Can an input value become an option? Look for: the value could start with `-` and is passed with no `--` separator and no pattern that forbids it.
- Do CI scripts take event data through environment variables? Look for: it interpolates `${{ github.event.* }}`, `github.base_ref` or `github.head_ref` directly into the script text.

### 79. XSS
Video: [079-xss.mp4](../../../079-xss/079-xss.mp4) · Card: [079-xss.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/079-xss.md)

**How it fails (symptom → cause)**
- **`innerHTML` with data:** a task containing `<img src=x onerror=...>` is inserted as HTML → the script runs in the operator's browser.
- **Unchecked URL:** a link's `href` comes from data → `javascript:...` runs when clicked.
- **Wrong context:** data is escaped for HTML but placed in an attribute, a `<script>` block or CSS → it breaks out anyway.
- **Server-side templates with autoescape off:** a `|safe` filter or raw string concatenation into HTML → the same injection, rendered on the server.
- **No CSP:** a single slip in any of the above has nothing behind it.

**What to look for in the code**
- Does untrusted data reach the page only through text sinks? Look for: that data reaches `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write`, an inline handler, or an unescaped server template.
- Are URLs from data restricted to safe schemes? Look for: the scheme is not checked against an allow-list (`https:`, or relative).
- Is data encoded for the context it lands in? Look for: it uses HTML-text escaping (or none) in a different context.
- Does a new HTML page send a CSP? Look for: there is no `Content-Security-Policy` restricting `script-src`, and the page shows untrusted data.

### 80. SSRF
Video: [080-ssrf.mp4](../../../080-ssrf/080-ssrf.mp4) · Card: [080-ssrf.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/080-ssrf.md)

**How it fails (symptom → cause)**
- **User-supplied URL fetched as is:** `?url=http://169.254.169.254/...` → the server returns its own cloud credentials.
- **Deny-list bypass:** the code blocks the string "169.254.169.254" → `http://2852039166/` and `http://0xA9FEA9FE/` reach the same address.
- **DNS rebinding:** the host is checked when it resolves to a public IP, then re-resolves to an internal one at connect time.
- **Redirect follow:** an allowed URL answers `302` to an internal address, and the client follows it.
- **Filter on one path only:** egress rules cover forwarded traffic but not traffic to the host or VM the sandbox runs on → the sandbox reaches the host's own services.
- **Agent as the request maker:** a prompt-injected agent with open egress sends secrets or probes internal services.

**What to look for in the code**
- Does any request go to a destination built from untrusted input? Look for: the destination is not checked against an allow-list, or against resolved-IP checks when arbitrary hosts are a requirement.
- Is the check on the resolved IP, not the string? Look for: it matches strings or regexes against the URL instead of parsing and resolving it and checking the IP (private, loopback, link-local, metadata).
- Are redirects off, or re-checked? Look for: the client follows redirects without validating each hop.
- Does a sandbox or agent have egress limited at the network layer? Look for: its network reaches arbitrary hosts, or the egress rules leave the host or VM it runs on reachable.
- Do internal services listen only where they must? Look for: it binds to all interfaces when localhost would do.
