# Changing without breaking

New data shapes and versions while old code is still running.

## First checks
- Check whether old and new code run at the same time (during a deploy, a rollback, or in a client you don't control) and both read the same data.
- Look for a migration that is not backward compatible with the code still running.
- Resolve dependencies fresh and diff the versions against the lockfile; an unpinned tool or library may have changed underneath you.
- Search for code that matches on human-readable error text or output from another tool.

## Topics

### 81. Database Migrations
Video: [081-database-migrations.mp4](../../../081-database-migrations/081-database-migrations.mp4) · Card: [081-database-migrations.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/081-database-migrations.md)

**How it fails (symptom → cause)**
- **Breaking change in one step:** a column is renamed or dropped while old code still runs or remains the rollback target → old code fails on every query.
- **Long lock:** a backfill or table rewrite in one transaction → the app's writes queue behind it and time out ("database is locked", lock-wait timeouts, a pile-up of connections).
- **Writes lost between backfill and switch:** the old version keeps writing only the old field after the backfill ran → rows the new code cannot read, unless the new code dual-writes and a final backfill runs after the last old instance stops.
- **Migration coupled to the deploy:** the schema change and the code that needs it ship together → no safe order, and no safe rollback.
- **Untested on real data:** the migration works on fixtures and fails on production's nulls, duplicates or size.
- **Implicit schema with no migration path:** a file or record format changes, existing copies are never updated, and the new field silently goes missing.

**What to look for in the code**
- Is each step compatible with the code on both sides? Look for: it is one step, and the previous version, still running or as the rollback target, would fail against the new shape.
- Is the backfill batched, and are locks bounded? Look for: it runs in one transaction over an unbounded number of rows, or takes an exclusive lock with no lock timeout, on a table the live app writes.
- Are writes made during the transition captured? Look for: there is no dual-write and no final backfill after the old version is gone.
- Is the contract step separate and gated? Look for: a deployed or rollback-target version still reads it.
- Do existing copies of an implicit schema get the new shape? Look for: nothing adds the field to existing copies, so the new code's writes or reads of it silently do nothing.

### 82. Schema Versioning
Video: [082-schema-versioning.mp4](../../../082-schema-versioning/082-schema-versioning.mp4) · Card: [082-schema-versioning.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/082-schema-versioning.md)

**How it fails (symptom → cause)**
- **Same name, new meaning or type:** a field keeps its name but changes type or unit → old records are misread silently (`NaN`, wrong dates, wrong amounts) or crash new code.
- **Strict reader:** unknown fields are rejected → every additive change by a producer breaks consumers (forward incompatibility).
- **Unknown fields dropped on rewrite:** an old reader rewrites a record without the new fields → data loss (see 055-rollbacks.md).
- **Required field added:** old producers do not send it → new consumers reject old messages (backward incompatibility).
- **No way to tell versions apart:** with no version marker, readers guess from the shape, which fails when two versions share a shape.
- **Wrong upgrade order:** producers start writing a new schema before consumers can read it.

**What to look for in the code**
- Does any existing field change type, unit or meaning? Look for: it keeps the field name while changing its type, unit or meaning, instead of adding a new field (or bumping a version that readers dispatch on).
- Do readers tolerate unknown and missing fields? Look for: it rejects unknown fields, or requires a field that older producers or records do not have.
- Is the upgrade order safe? Look for: the new format can reach a reader that cannot yet parse it.
- Is a removed field unused everywhere first? Look for: any consumer, including UI code, scripts or an external watcher, still reads it.
- Is a version field justified? Look for: one process writes and reads the data, every reader deploys with it, and the data is short-lived.

### 102. API Versioning
Video: [102-api-versioning.mp4](../../../102-api-versioning/102-api-versioning.mp4) · Card: [102-api-versioning.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/102-api-versioning.md)

**How it fails (symptom → cause)**
- **Silent breaking change:** a field is renamed or retyped in place → every client written against the old name breaks at once, often as `KeyError` or `undefined` instead of an error from the API.
- **The schema lives somewhere unexpected:** the response shape is derived from a template, a database column or a config file → an innocent-looking edit there is a breaking API change, and no API test notices.
- **Dead fields that look alive:** a field stays in the response with a placeholder value nobody updates → clients trust a constant (`queue depth 0`) as a live reading.
- **Versions never retired:** v1 to v5 are all maintained → the cost grows with every change, and fixes must be applied five times.
- **Version checks scattered through the code:** `if version < X` branches all over the handlers, instead of a single transformation layer.
- **No deprecation signal:** a version is removed without `Deprecation` or `Sunset` notice → clients learn of it from the outage.

**What to look for in the code**
- Is every change to a response or request additive? Look for: it renames, removes or retypes an existing field, or makes a parameter required, on an API with clients deployed separately, with no new version or transition period.
- Is the contract pinned by a test that reads the real source? Look for: the only test builds its own fixture of the shape, so an edit to the real source would pass.
- Does every field carry a live value? Look for: nothing writes it, so it always returns a placeholder.
- Is retirement announced? Look for: there was no deprecation notice or `Sunset` date first.
- Is a versioning scheme needed at all? Look for: every client ships in the same deploy as the API.

### 103. Semantic Versioning
Video: [103-semantic-versioning.mp4](../../../103-semantic-versioning/103-semantic-versioning.mp4) · Card: [103-semantic-versioning.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/103-semantic-versioning.md)

**How it fails (symptom → cause)**
- **Trusting `0.x` ranges:** `fastapi>=0.100` or no pin at all → a minor release that may break is installed silently.
- **Major bump picked up unpinned:** a dependency's 1.0 removes a deprecated API → code using it fails on the next fresh install.
- **Hyrum's Law:** code matches a tool's human-readable output or error text → a patch release rewords it, and the code takes the wrong branch, with no version signal.
- **Mutable tags:** `@v4` or `:latest` is moved by its publisher (or an attacker) → different code runs under the same name.
- **Accidental break in a minor or patch:** the publisher breaks SemVer → only a lock file, or a test that runs on update, protects you.
- **Pins never updated:** exact pins without an update routine → known-vulnerable versions stay for good.

**What to look for in the code**
- Is every new dependency pinned in a way that matches its stability? Look for: a `0.x` package or a tool whose output the code parses is given a range or no pin, or an image or action that receives secrets is referenced by a mutable tag from an untrusted publisher.
- Does the code depend on unversioned behaviour? Look for: a structured interface (JSON output, an exit code, an API) gives the same signal and is not used.
- Is a major-version bump handled deliberately? Look for: the changelog's breaking changes were not checked against the code's uses, or no test covers the code paths that use it.
- Is the version promise of what we publish kept? Look for: a breaking change ships without a major bump (or a new API version, see 102-api-versioning.md).
- Is version ceremony justified? Look for: nothing outside the repo depends on the version number.

### 108. Dependency Hell
Video: [108-dependency-hell.mp4](../../../108-dependency-hell/108-dependency-hell.mp4) · Card: [108-dependency-hell.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/108-dependency-hell.md)

**How it fails (symptom → cause)**
- **Diamond conflict:** a new pin on a shared package (an old `pydantic`, `httpx` or `litellm`) cannot coexist with what another dependency requires → the install fails, or worse, a looser tool installs a broken combination.
- **Transitive drift:** top-level pins are exact, but a sub-dependency publishes a new major version → the next fresh environment breaks with no change in the repo.
- **One environment for everything:** two programs with different runtime needs share an interpreter → one of them cannot be installed or upgraded.
- **Small-package sprawl:** a dependency is added for a few lines of code → more trust, more updates, more exposure (left-pad).
- **Upgrade debt:** pins are never moved → a large, risky jump later, often forced by a security fix.
- **Unreviewed new transitive dependencies:** an upgrade silently adds packages nobody chose.

**What to look for in the code**
- Is the full dependency tree locked? Look for: the new environment has only top-level pins and no lock file, constraints file or `exclude-newer` cutoff, or the change bypasses or does not update an existing lock.
- Does a new dependency earn its weight? Look for: the standard library or an existing dependency does the job in a few lines, or the package is unmaintained or pulls in a large transitive tree for a small use.
- Are programs with incompatible needs isolated? Look for: their Python versions or shared packages conflict, or the merge forces either to downgrade.
- Is the upgrade reviewed as a change? Look for: it bumps a major version, or adds new transitive packages, without the tests passing and the notable changes named in the PR.
- Is a mirror, vendoring or fork justified? Look for: a lock file with hashes meets the need.
