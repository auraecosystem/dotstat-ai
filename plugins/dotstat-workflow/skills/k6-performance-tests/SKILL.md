---
name: k6-performance-tests
description: Run the .Stat Suite k6 performance tests (PerformanceTests/ in dotstatsuite-quality-assurance) locally, against a dotstatsuite-docker-compose demo stack, using k6 in Docker. Covers only the generic (nsi-ws/transfer-service/get-data) suite and the Data Explorer suite — never the OECD 1h traffic-replay suite (crs-test-*.js, oecd/). Always targets the demo's HPR dataspace (dataspace ID `demo-hpr`) through the Kong API gateway (never nsi-ws's own port directly) so requests route to nsi-ws or get-data exactly like real traffic. Structure imports and the initial data load always run as smoke-only (the data load uses a minimal, deduplicated seed file, not the full format-benchmark list) and the data load always follows structure import; data export lets the user choose smoke/load/stress/spike/soak. While the (backgrounded, multi-minute) initial data load is in flight, periodically polls transfer-service's `status/requests` API and reports per-file progress rather than waiting silently. Data-export runs always report three tables — non-paginated and paginated data queries (format × size, with avg/median/p95) and structures (per structure type, avg/median/p95) — instead of a bare pass/fail. Use when asked to run k6 perf tests locally, smoke/load/stress/spike/soak-test data export, or performance-test a local demo stack.
---

# Run k6 performance tests locally (Generic + Data Explorer)

## Scope — read this first

`dotstatsuite-quality-assurance/PerformanceTests/` actually holds **three** suites. This
skill only ever runs the first two:

1. **Generic** — root-level scripts: `smoke-test-structure-imports.js`,
   `smoke-test-data-imports.js`, `{smoke,load,stress,spike,soak}-test-exports.js`.
2. **Data Explorer** — `data-explorer/{smoke,load,stress,spike,soak}-test-exports.js`.
   (Data Explorer has no import scripts of its own — imports go through the same
   nsi-ws/transfer-service regardless of UI, so it reuses the generic import scripts.)

**Never run suite 3** — `crs-test-imports.js`, `crs-test-exports.js`, or anything under
`oecd/` (the OECD 1h traffic-replay for disseminate_final/tiva/crs). If the user asks for
that, say it's out of scope for this skill and stop.

## Always targets the HPR dataspace, through Kong — never nsi-ws directly

This skill always runs against the demo's **`hpr`** dataspace, never `design` or
`release`. Reason: the demo's `nsiws-demo-hpr` is the dataspace the team configures for
performance/big-data runs (e.g. `applyContentConstraintsOnDataQueries` disabled in the
`k6-bigdata-dotnet.yml` override), so it's the right target for performance testing
rather than the functional-test dataspaces. Don't ask the user which dataspace to use —
just use `hpr`. Only deviate if the user explicitly names a different dataspace.

**Never call nsi-ws directly on its container port (e.g. `http://localhost:82`).** Always
go through the **Kong API gateway** (`http://localhost:8000`), which inspects each
request's path and `Accept` header and routes it to either nsi-ws or get-data —
mirroring how real traffic actually reaches these services and exercising get-data
(`dotstatsuite-core-getdata`, the service this repo builds) instead of silently
bypassing it:

- `Accept: application/vnd.sdmx.data+json` or `+csv` on `/rest/data/...`, and
  `Accept` starting with `application/vnd.sdmx.structure+json` on
  `/rest/availableconstraint/...` → routed to **get-data**.
- Everything else (structure queries/imports, XML data queries, and the handful of
  `/rest/data/...` query shapes get-data doesn't support yet) → routed to **nsi-ws**.

Verified directly against a running demo stack: `curl -H "Accept:
application/vnd.sdmx.data+json" http://localhost:8000/hpr/rest/data/...` comes back with
response header `Server: dotstatsuite-core-getdata`; the same query with `Accept:
application/vnd.sdmx.genericdata+xml`, or any `/rest/dataflow/...` structure query, comes
back `Server: dotstatsuite-core-nsi`.

There are two related but distinct names — don't confuse them:
- **`hpr`** — the URL path segment Kong matches on (`/hpr/rest/...`).
- **`demo-hpr`** — the actual dataspace ID configured in docker-compose (nsi-ws's
  `mappingStore__Id__Default`, transfer-service's `SpacesInternal__2__Id`, get-data's
  `DataSpaces__0__Id`). Kong's `X-DataSpace` header (added automatically for the
  get-data-bound requests) carries `demo-hpr`, not `hpr`. Anywhere a script needs the
  dataspace **name** rather than the gateway URL path (i.e.
  `TRANSFER_SERVICE_DATASPACE`, sent directly to transfer-service, which isn't behind
  Kong at all — see Step 2), it must be `demo-hpr`.

## Prerequisites

1. A sibling checkout of `dotstatsuite-quality-assurance` (this skill reads
   `PerformanceTests/` from it) and, if you need to start the stack, of
   `dotstatsuite-docker-compose`.
2. Docker Desktop running. The tests use the **`grafana/k6`** image, not the
   `loadimpact/k6` image named in `PerformanceTests/README.md` — see "Gotchas" below for
   why.
3. The `dotstatsuite-docker-compose/demo` stack up and healthy, **HPR dataspace, through
   Kong**:
   - Kong → nsi-ws (hpr dataspace): `http://localhost:8000/hpr/health` → 200
   - transfer-service (direct — not behind Kong): `http://localhost:93/health` → 200
   Check both with `curl`. `hpr` is one of the three dataspaces the standard
   `./start.sh` / `./start-sqlserver.sh` already brings up (design, release, hpr all
   reachable through Kong on port `8000`, at `/design`, `/release`, `/hpr`) — no special
   compose override is required just to target it. If either endpoint isn't healthy, tell
   the user and offer to run `./start.sh` (or `./start-sqlserver.sh`) from
   `dotstatsuite-docker-compose/demo` — **confirm before starting it**, since it brings up
   ~15 containers and can take several minutes.
   - The demo's default `.env` has `AUTH_ENABLED=false`, so no Keycloak
     `USERNAME`/`PASSWORD`/`KEYCLOAK_AT_URL` is needed for a stock local run. Only ask
     about those if the user says auth is enabled on their stack.
   - If the user wants the big-data-scale HPR setup (bigger SQL volume, content
     constraints disabled), that's the separate `demo/k6-bigdata-dotnet.yml` compose
     override — mention it as an option, don't apply it automatically.
4. Run order matters the first time on a fresh stack: **structure import → initial data
   load → data export**. Export test cases query datasets that the import tests load; if
   the stack was already seeded in a previous run, importing again is harmless (idempotent
   enough for local dev) but not required — it's fine to run just "Data export" alone if
   the user says the stack is already seeded.
5. The initial data load uses `Resources/initial-data-load.json`, **not** the default
   `Resources/test-cases-data-imports-all_files.json` that `smoke-test-data-imports.js`
   normally reads. The default file deliberately imports the *same* underlying dataset
   two or three times over, in different formats (e.g. `PT-DF_WPI` as csv, then again as
   xml, then again via an `sdmxSource` URL of that same xml) — that duplication exists to
   benchmark format-specific import overhead, which is not the goal here. Passing
   `TEST_CASES_FILE=./Resources/initial-data-load.json` (see Step 3) uses the pruned,
   one-file-per-dataset list instead, so seeding a fresh stack doesn't waste time
   re-importing identical content 2-3x. Genuinely distinct files that just happen to
   share a dataflow (e.g. the `EO_LIVE` multi-part csvs, or `ABS_REGIONAL_ASGS2016`'s two
   parts) are **not** duplicates — they're kept, since together they make up that
   dataflow's full dataset.

## Step 1 — Ask what to run

Use `AskUserQuestion` with:

- **Q1 (multiSelect)** — "Which suite(s) do you want to run?"
  Options: `Generic (nsi-ws / transfer-service / get-data)`, `Data Explorer`.
- **Q2 (multiSelect)** — "Which test cases should run this time?"
  Options: `Structure imports (smoke only)`, `Initial data load (smoke only)`, `Data export`.
  Structure/data imports have no variant choice — they always run as smoke, so don't ask
  about that.
  **`Initial data load` always implies `Structure imports` too, even if the user only
  ticks the data-load box.** Data import needs the matching structures to already exist,
  so if the user selects `Initial data load` without `Structure imports`, silently run
  structure import first anyway (mention that you're doing so) — never run the data load
  step without structure import immediately preceding it.

If **Data export** was selected in Q2, ask a second, follow-up `AskUserQuestion` call
(now that you know it's needed):

- **Q3 (multiSelect)** — "Which data export test types? (all are short except soak)"
  Options: `Smoke (~20s–2 min)`, `Load (~15 min)`, `Stress (~15 min)`, `Spike (~9 min)`.
- **Q4 (single-select)** — "Also run the soak test? It's long-running (~54 min) and
  holds load for ~50 min straight."
  Options: `No (Recommended)`, `Yes`.

Don't ask about the dataspace — it's always `hpr` (see above).

De-duplicate before executing: **structure-import smoke** and **the initial data load**
are the exact same script (+ file, for the data load) for both suites — if both Generic
and Data Explorer are selected alongside those test cases, run each of those two only
**once**, not once per suite. Data export scripts genuinely differ per suite, so those do
run once per suite.

## Step 2 — Target (fixed, no need to ask)

| Env var                       | Value                          | Meaning                              |
|--------------------------------|---------------------------------|----------------------------------------|
| `NSIWS_HOSTNAME`               | `http://127.0.0.1:8000/hpr`    | **Kong gateway**, hpr path prefix — despite the variable's name, this must be Kong, not nsi-ws's own port; Kong routes each request on to nsi-ws or get-data (see above) |
| `TRANSFER_SERVICE_HOSTNAME`    | `http://127.0.0.1:93`          | transfer-service, called directly — Kong has no route for it |
| `TRANSFER_SERVICE_DATASPACE`   | `demo-hpr`                      | the dataspace **ID** (not the `hpr` URL segment) — must match transfer-service's `SpacesInternal__2__Id: demo-hpr` |

## Step 3 — Execute

Working directory for all runs: `dotstatsuite-quality-assurance/PerformanceTests`. All
`open()`/relative-import paths in the scripts are relative to this folder.

### Command template

```bash
cd <path-to>/dotstatsuite-quality-assurance/PerformanceTests
PT_WIN="$(pwd -W)"   # Windows-style path, needed for the Docker Desktop volume mount

MSYS_NO_PATHCONV=1 docker run --rm --network="host" \
  -v "$PT_WIN:/home/k6/PerformanceTests/" \
  -w /home/k6/PerformanceTests \
  -e NSIWS_HOSTNAME="http://127.0.0.1:8000/hpr" \
  -e TRANSFER_SERVICE_HOSTNAME="http://127.0.0.1:93" \
  -e TRANSFER_SERVICE_DATASPACE="demo-hpr" \
  grafana/k6 run <script-path-relative-to-PerformanceTests>
```

Run the script **by file path**, not by piping through stdin (`k6 run - < script.js`) —
see "Gotchas" for why stdin breaks the Data Explorer scripts entirely.

**The initial data load run needs one extra env var**, added to the template above:

```bash
  -e TEST_CASES_FILE="./Resources/initial-data-load.json" \
```

Only add this for the `smoke-test-data-imports.js` run. Every other script (structure
import, all data-export variants) uses its own script-level default test-cases file —
don't set `TEST_CASES_FILE` for those.

### Progress reporting during the initial data load

The initial data load runs as a single VU working through 17 seed files sequentially
(some — `EO_LIVE`, `ABS_REGIONAL_ASGS2016` — take several minutes each), so it's always
launched with `run_in_background: true` (see Timeouts below) and k6's own stdout gives no
interim per-file feedback until the whole run ends. While it's in flight, report progress
periodically from **transfer-service's own status API** instead of waiting silently for
the background-task notification:

1. **Before launching** the run, note the current UTC time (or call the endpoint below
   once) as a baseline — later polls need it to tell this run's transactions apart from
   anything already submitted in the last 24h.
2. **Poll** every few minutes (e.g. every time you'd otherwise just check whether the
   background task finished — don't busy-loop tighter than that):
   ```bash
   curl -s -X POST "http://127.0.0.1:93/1.2/status/requests" \
     -H "Accept: application/json" \
     --data-urlencode "dataspace=demo-hpr" \
     --data-urlencode "withLogs=false"
   ```
   This is `POST {TRANSFER_SERVICE_HOSTNAME}/1.2/status/requests` — the list endpoint,
   distinct from the single-ID `status/request` the k6 script itself polls internally.
   Add `Authorization: Bearer <token>` only if the stack has auth enabled (see
   Prerequisites). It returns a JSON array of transactions: `requestId`, `sourceData`
   (the imported file name), `executionStatus`
   (`Queued`/`InProgress`/`Completed`/`TimedOut`/`Canceled`), `outcome`
   (`Success`/`Warning`/`Error`/`None`), `submissionTime`/`executionStart`/`executionEnd`.
   It defaults to the last 24h if no `submissionStart`/`submissionEnd` is given — filter
   to rows at/after your baseline and sort by `requestId` to isolate this run's rows from
   older activity.
3. **Report a short table, not the raw JSON** — file, status, duration
   (`executionEnd - executionStart` when both are set) — plus a one-line summary, e.g.
   "9 of 17 completed, 0 failed, currently importing
   `PT-EO_LIVE-1.0-1_million_4.csv.zip`".
4. Keep polling until either the backgrounded k6 run's own completion notification fires,
   or every one of this run's 17 transactions has reached a terminal `executionStatus`.
   Then move on to Step 4 for the actual pass/fail verdict — that still comes from k6's
   own output (`checks`, `data_import_completed`, thresholds), not from this status feed.

### Script matrix

| Test case                          | Generic script                     | Data Explorer script                          |
|-------------------------------------|-------------------------------------|------------------------------------------------|
| Structure import (smoke, always)    | `smoke-test-structure-imports.js`  | *(same script — run once)*                     |
| Initial data load (smoke, always)   | `smoke-test-data-imports.js` + `TEST_CASES_FILE=./Resources/initial-data-load.json` | *(same script/file — run once)* |
| Data export — smoke                 | `smoke-test-exports.js`            | `data-explorer/smoke-test-exports.js`          |
| Data export — load                  | `load-test-exports.js`             | `data-explorer/load-test-exports.js`           |
| Data export — stress                | `stress-test-exports.js`           | `data-explorer/stress-test-exports.js`         |
| Data export — spike                 | `spike-test-exports.js`            | `data-explorer/spike-test-exports.js`          |
| Data export — soak                  | `soak-test-exports.js`             | `data-explorer/soak-test-exports.js`           |

Execute in order: structure import → initial data load → data export (per suite), for
whichever were selected.

### Timeouts — don't run long tests in the foreground

The Bash tool's foreground call caps at 10 minutes. Actual approximate durations (from
each script's `stages`):

- smoke: seconds up to ~2 min — fine in the foreground.
- spike: ~9 min — fine in the foreground with an explicit `timeout` close to the max.
- **load: ~15 min, stress: ~15 min, soak: ~54 min — always launch with
  `run_in_background: true`.** You'll get a completion notification; don't poll or sleep
  in a loop waiting for it.

## Step 4 — Report results

Don't dump the full raw k6 log back to the user.

**For data-export runs (smoke/load/stress/spike/soak, either suite), always report three
tables**, not just pass/fail. Source them from the run's `TOTAL RESULTS` section — not
`THRESHOLDS`, which only ever prints `avg`. `TOTAL RESULTS` prints the full five-number
summary per tag, shaped like:

```
{ group:::Query type data::Format csv::Size extraLarge_paginated }....: avg=24.54s min=1.67s med=19.04s max=59.99s p(90)=44.99s p(95)=59.99s
{ group:::Query type structure::Struc type dataflow }.................: avg=1.36s  min=...   med=...    max=...   p(90)=...    p(95)=...
```

1. **Non-paginated data queries** — columns `Format | Size | avg | median | p95`, one row
   per `Format × Size` combination present (csv/json/xml × extraSmall/small/medium/
   large/extraLarge) whose group name does **not** end in `_paginated`.
2. **Paginated data queries** — same columns, for the group names that **do** end in
   `_paginated` (strip the suffix for the `Size` column).
3. **Structures** — columns `Structure type | avg | median | p95`, one row per structure
   type present (`dataflow`, `datastructure`, `codelist`, etc.). Omit types with
   `avg=0s` (no test case in this run exercised them).

Alongside the three tables, still report:
- The `checks` line (pass rate) and `http_req_failed` rate/counts.
- Any `thresholds ... have been crossed` error lines, and which specific groups they
  named.
- One line per script run: pass/fail + duration.

Structure import and the initial data load don't have a format/size/structure
dimension — for those, keep reporting per "Progress reporting during the initial data
load" above (per-file table) plus the plain checks/thresholds pass-fail, not these three
tables.

If a run fails only because expected datasets aren't loaded yet (typical on a
freshly-started, unseeded stack), say so and suggest running the import steps first.

## Gotchas (why the commands above differ from `PerformanceTests/README.md`)

- **Use `grafana/k6`, not `loadimpact/k6`.** `loadimpact/k6` is the deprecated image
  named in the repo's own README; it still works but is frozen. `grafana/k6` is the
  actively maintained replacement — same CLI, different image internals.
- **`grafana/k6`'s default `WORKDIR` is `/home/k6`, not `/`.** The README's literal
  `-v ...:/Resources/` + `k6 run - < script.js` (stdin) pattern relies on `WORKDIR /`
  (true for the old `loadimpact/k6` image) so that `./Resources/...` resolves to
  `/Resources/...`. With `grafana/k6`, the same command silently 404s every relative
  `open()` call. Mounting the whole `PerformanceTests` folder and running the script by
  its real file path (with a matching `-w`) sidesteps this regardless of image.
- **The Data Explorer scripts cannot run via stdin at all**, on either image. They
  `import ... from '../Resources/utils.js'`; when a script is piped through stdin, k6 has
  no real file location to resolve `../` against and fails with *"couldn't be found on
  local disk"*. They need to be invoked as a real file inside the mounted folder.
- **Git Bash (MSYS) rewrites any argument that starts with a bare `/`.** `-w
  /home/k6/PerformanceTests` gets silently turned into `-w C:/Program Files/Git/home/k6/...`
  unless you set `MSYS_NO_PATHCONV=1` on the command. The volume mount itself
  (`HostPath:/ContainerPath` as one combined argument starting with a Windows drive
  letter) is not affected — only bare-slash args like `-w` are.
- **Only mount paths under a Docker-Desktop-shared drive.** `git bash`'s own `/tmp` lives
  inside the Git installation directory and is typically not shared with Docker Desktop
  — a volume mount from there silently mounts an empty directory. Always resolve the
  real Windows path with `pwd -W` from inside the actual repo checkout (e.g. under
  `C:\git\...` or `C:\Users\...`) before building the `-v` argument.

## Availability

This skill ships in the **`dotstat-workflow`** plugin from the **`dotstat-ai`**
marketplace (`dotstatsuite-ai-toolkit`). Install it once and it is available in **any**
repo — no symlink, no per-repo setup:

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install dotstat-workflow@dotstat-ai
```

Update later with `/plugin marketplace update dotstat-ai`.
