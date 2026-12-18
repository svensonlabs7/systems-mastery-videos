# Keys, logins and encryption

Security basics, part one: who holds which key, and what a thief can read.

## First checks
- For auth errors: decode the token (header and claims only) and check expiry, audience, issuer and key id against what the server expects.
- Check clock skew on the machine that rejects or issues the token.
- For TLS errors: `openssl s_client -connect host:443 -servername host` and read the chain, expiry and hostname.
- Check where each secret lives and whether the one in use is the one you rotated.

## Topics

### 67. Secrets Management
Video: [067-secrets-management.mp4](../../../067-secrets-management/067-secrets-management.mp4) · Card: [067-secrets-management.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/067-secrets-management.md)

**How it fails (symptom → cause)**
- **Committed secret:** a key lands in git → it is public for good on a public repo, and still in history after deletion.
- **Scan after publish:** the leak scanner runs in CI after the push → the secret is already public when the check goes red.
- **Overshared secret:** every process or job gets every secret → one compromise exposes all of them.
- **Secret in logs or artifacts:** a debug line, an error message or an uploaded report contains the value → anyone who can read logs has it.
- **Untrusted code next to secrets:** a privileged CI trigger (`pull_request_target`) checks out and runs PR code → the PR author can read the secrets.
- **No rotation path:** changing a secret breaks every client at once → nobody rotates, even after a leak.

**What to look for in the code**
- Is every new secret kept out of git, code and logs? Look for: the value appears in a tracked file, a default, a log or error message, or a command-line argument.
- Is every publish step scanned before it publishes? Look for: that content is published with no secret scan first.
- Does each process or job get only the secrets it needs? Look for: it passes a secret that process does not use, or passes all of them as a group.
- Does a privileged CI job keep untrusted code away from secrets? Look for: it checks out or runs PR code, or interpolates PR-controlled text into a `run:` script, while secrets are available.
- Can the secret be rotated without an outage? Look for: only one value can be valid at a time.

### 68. IAM
Video: [068-iam.mp4](../../../068-iam/068-iam.mp4) · Card: [068-iam.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/068-iam.md)

**How it fails (symptom → cause)**
- **Over-broad permissions:** an identity is granted far more than its job needs (an admin token used for convenience), so a leak of it is catastrophic rather than contained (proof: 7/7 vs 1/7 actions on compromise).
- **Shared credentials:** one powerful token reused across workloads, so a compromise of the least-trusted workload grants the permissions of all of them, and the leak cannot be attributed.
- **Confused deputy:** a privileged component performs an action on behalf of an unprivileged caller without checking the caller was entitled to it (004-reverse-proxies.md, 005-api-gateways.md: "authenticated" is not "authorized").
- **Standing long-lived credentials:** broad, non-expiring tokens that are never rotated, so a past leak stays exploitable indefinitely (070-jwt-rotation.md, 067-secrets-management.md).
- **Privilege creep:** identities accumulate permissions over time and nothing removes the unused ones, so real privilege drifts far above need.
- **No separation of the untrusted workload:** untrusted code runs with a credential that can change production, instead of holding none and handing work to a trusted component.

**What to look for in the code**
- Is a new credential scoped to only the actions its workload needs? Look for: it grants broader permissions than the workload uses (an admin/global token where a scoped one does the job), enlarging the blast radius for no functional gain.
- Does each workload have its own identity rather than a shared one? Look for: it reuses one powerful shared credential across workloads, so one compromise grants all their access and leaks cannot be attributed.
- Does a privileged component verify the caller is authorized, not just authenticated? Look for: it performs the privileged action without checking the caller was entitled to it (confused deputy).
- Does untrusted code run without standing privilege? Look for: that code holds a credential that can change production state, rather than holding none and handing the privileged step to a trusted, audited component.

### 69. OAuth
Video: [069-oauth.mp4](../../../069-oauth/069-oauth.mp4) · Card: [069-oauth.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/069-oauth.md)

**How it fails (symptom → cause)**
- **Code interception without PKCE:** a malicious app or a leaky log sees the authorization code → it redeems the code first and gets the token.
- **Loose redirect matching:** the server accepts any redirect URI that starts with the registered host → codes are sent to `app.example.com.attacker.net`.
- **Implicit grant:** tokens are returned in the URL fragment → they leak through history, referrers and logs.
- **Over-scoped, long-lived bearer tokens:** a token with every scope and no expiry leaks once → full, lasting access.
- **Tokens in URLs or logs:** query strings and debug output keep tokens where others can read them.
- **No rotation path:** nobody knows every place a token is stored → after a leak it stays live while people search for where to change it.

**What to look for in the code**
- Does a new OAuth client use authorization code with PKCE (S256)? Look for: it uses the implicit or password grant, or the code flow without PKCE, or `plain` instead of `S256`.
- Are redirect URIs registered and matched exactly? Look for: matching uses prefixes, wildcards or patterns.
- Does each token carry only the scopes the job needs? Look for: it requests broad scopes the code never uses.
- Do tokens stay out of URLs, logs and client storage? Look for: a token is put in a query string, logged, or stored in browser storage readable by scripts.
- Is there a written way to rotate and revoke it? Look for: nothing records where it is stored and how to revoke and replace it.

### 70. JWT Rotation
Video: [070-jwt-rotation.mp4](../../../070-jwt-rotation/070-jwt-rotation.mp4) · Card: [070-jwt-rotation.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/070-jwt-rotation.md)

**How it fails (symptom → cause)**
- **Trusting `alg`:** the verifier reads the algorithm from the token → an unsigned `alg: none` token, or an HS256 token signed with the public RSA key, is accepted.
- **No audience check:** a valid token minted for another app at the same issuer → accepted here.
- **No expiry check, or very long `exp`:** a stolen token works for months.
- **Hard-coded single key:** rotation breaks every live token at the switch, so nobody rotates, even after a leak.
- **Trusting `kid`, `jku` or `x5u`:** `kid` is used as a file path or SQL value, or `jku` points to an attacker's key set → injection or a forged signature.
- **Caching keys forever:** the issuer rotates (Cloudflare Access rotates about every 6 weeks) and the verifier rejects every new token.

**What to look for in the code**
- Are accepted algorithms pinned? Look for: the algorithm list is missing, includes `none`, or is taken from the token's header.
- Are `iss`, `aud` and `exp` checked? Look for: any of the three is not validated against an expected value.
- Does key lookup survive rotation? Look for: the key is hard-coded or cached forever instead of selected by `kid` from the issuer's key set, refreshed on an unknown `kid`.
- Are header fields treated as untrusted? Look for: `kid` reaches a file path, query or command, or `jku`/`x5u` URLs are fetched without an allow-list.
- Can a new signing secret overlap the old one? Look for: only one key can be valid at a time.

### 71. TLS
Video: [071-tls.mp4](../../../071-tls/071-tls.mp4) · Card: [071-tls.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/071-tls.md)

**How it fails (symptom → cause)**
- **Verification turned off:** `verify=False`, `curl -k` or `CERT_NONE` "to make it work" → an expired, self-signed or wrong-host certificate is accepted, and a man-in-the-middle reads and changes everything.
- **Old protocol versions left on:** TLS 1.0 and 1.1 with CBC/SHA-1 suites → weaker crypto and downgrade exposure, and they fail compliance baselines.
- **No HSTS:** a browser's first `http://` request, or a downgrade on a hostile network, travels in plaintext before the redirect.
- **Secrets sent before the redirect:** a client misconfigured with `http://` sends its auth headers and body in cleartext, and the server's 301 comes too late.
- **Expired certificate:** renewal fails silently → every client breaks at once.
- **Plaintext hop off-box:** TLS ends at a proxy and travels on unencrypted across a network.

**What to look for in the code**
- Is certificate verification left on? Look for: it disables verification (`verify=False`, `-k`, `CERT_NONE`, `check_hostname=False`, `NODE_TLS_REJECT_UNAUTHORIZED=0`, `sslVerify false`).
- Does traffic leaving the machine use TLS? Look for: it uses `http://` or plaintext to anything other than loopback, or a hop inside an existing encrypted tunnel.
- Does a new public endpoint set modern TLS and HSTS? Look for: the configuration the diff itself controls allows TLS below 1.2, or omits HSTS for a browser-facing host it adds.
- Do clients send secrets only over HTTPS? Look for: the endpoint URL could be `http://`.

### 72. Encryption at Rest
Video: [072-encryption-at-rest.mp4](../../../072-encryption-at-rest/072-encryption-at-rest.mp4) · Card: [072-encryption-at-rest.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/072-encryption-at-rest.md)

**How it fails (symptom → cause)**
- **Unencrypted laptop or drive:** the machine is lost or stolen → every secret, token and log on it is readable offline.
- **Unencrypted backups:** the primary disk is encrypted but its backup is not → the backup leaks it all.
- **Key next to the data:** the decryption key is in the same database, bucket or config file → one breach yields both.
- **Mistaking at-rest for runtime protection:** "it's encrypted" while the attacker is already inside the running system → no protection at all.
- **Keeping what you do not need:** old logs, IPs and payloads kept forever → more to leak, with no use.

**What to look for in the code**
- Is new persistent storage encrypted at rest? Look for: encryption at rest is not enabled for it, or not inherited from an encrypted host disk.
- Is the key stored apart from the data? Look for: the key lives in the same store, file or repository as the encrypted data, or is hard-coded.
- Is the encryption authenticated and from a vetted library? Look for: it uses ECB, unauthenticated CBC or CTR without a MAC, a hand-rolled cipher, or a non-random IV or nonce.
- Is the data needed at all? Look for: there is no stated use for it, or no retention limit.

### 73. Encryption in Transit
Video: [073-encryption-in-transit.mp4](../../../073-encryption-in-transit/073-encryption-in-transit.mp4) · Card: [073-encryption-in-transit.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/073-encryption-in-transit.md)

**How it fails (symptom → cause)**
- **Plaintext on a shared network:** a token or password in an HTTP header or body is readable by anything on the path.
- **TLS terminated, then plaintext onward:** a proxy or load balancer decrypts and forwards over plaintext across a network.
- **"Internal" assumed safe:** service-to-service HTTP inside a VPC or cluster → a single compromised neighbour reads everything.
- **Metadata leak:** SNI, DNS and CONNECT lines reveal which hosts are contacted, even when content is encrypted.
- **Unencrypted fallback:** a client silently retries over plaintext when TLS fails.

**What to look for in the code**
- Is every hop that leaves the machine encrypted? Look for: data crosses a network other than loopback over plaintext (HTTP, raw TCP, unencrypted database or queue protocols).
- Where TLS terminates, is the onward hop protected? Look for: the decrypted traffic travels on across a network in plaintext.
- Is there no silent plaintext fallback? Look for: it falls back to plaintext on a TLS error instead of failing.
- Are secrets kept out of metadata? Look for: a secret or personal data appears where TLS does not encrypt it (hostnames, SNI, DNS queries).
