---
name: backend-local-test
description: Spin up the .Stat Suite backend locally (dotstatsuite-docker-compose demo) and verify a specific getData / transfer / auth-management behaviour end-to-end against a real stack, using one small structure+data fixture from the QA repo — not the full test suite. A generic harness of reusable building blocks — bring the stack up on fresh develop images, get a test-admin token from keycloak, import a chosen structure (NSI /rest/structure) + data (transfer /1.2/import/sdmxFile), drive getData/transfer/auth requests, and swap a service image tag to a pre-change commit for a true before/after — that you compose per feature. It does NOT prescribe a fixed setup: you set up whatever state the feature under test needs (authorization rules, released/embargoed/PIT data, availability or content constraints, config toggles, multiple versions, …) and restore it after; auth-rule flipping is documented only as one example (what getData #105 happened to need). Use when asked to reproduce a backend bug locally, verify a backend fix/feature against a running stack, or produce a before/after for a change to getData/transfer/auth. NOT for running the full Postman regression suite via the Postman CLI (that is a separate, heavier tool) and NOT for k6 performance runs (use k6-performance-tests).
---

# Backend local test harness (targeted, single-fixture)

Stand up the real .Stat Suite backend locally and prove **one** getData / transfer / auth
behaviour end-to-end — the inner-loop tool for developing, verifying, or reproducing a
single backend change. It loads **one small fixture**, not a whole suite.

## Scope — read this first

- **This skill** = spin up + one small fixture + assert a specific behaviour + optional
  before/after image swap. Fast, surgical, `curl`-based.
- **NOT this skill:**
  - Full **Postman** regression suite → broad pre-merge/release coverage,
    **committed in the QA repo** under `FunctionalTests/postman/` (nine collections
    + environments, Collection v3 YAML; that folder's `README.md` is the canonical
    guide). Run it with the **Postman CLI** against this skill's compose stack the
    way CI does, one top-level folder at a time:
    `postman collection run "collections/<collection>" -e
    "environments/docker-compose.environment.yaml" -i <folder id> --bail` (the id
    is the `id:` line of the folder's `.resources/definition.yaml`; the folders
    are independent, so any subset works, and `--bail` stops the folder at its
    first failed assertion). For a before/after, swap the image tag with this
    skill's compose overrides and run the same folders twice. There is no separate
    suite-runner skill: a subset run is that one-liner. **Authoring** new coverage
    is the `extend-postman-tests` skill.
  - **k6 performance** runs → use the `k6-performance-tests` skill.
- If the user only wants a quick check and already has a stack running, skip the bring-up
  and jump to the token + query steps.

This skill is deliberately **generic**. It gives you a small set of reusable building
blocks — bring the stack up, get a token, load a fixture, drive a request, swap an image
for before/after, restore. **The setup a specific feature needs is not baked in** — you
compose whatever that feature requires from the building blocks and the demo's own
mechanisms. Auth-rule flipping (below) is just *one* example, because that is what the
getData #105 test happened to need; another feature will need something else entirely.

Ask the user (or infer from their request) up front:
1. **Which behaviour / service** (getData data, getData availableconstraint, a transfer
   import outcome, an auth rule effect, …).
2. **Which fixture** — default to a small one from
   `dotstatsuite-quality-assurance/FunctionalTests/Resources/` (see "Pick a fixture").
3. **What state must exist** for the feature to be exercised — and set exactly that up (see
   "Set up whatever state the feature needs"). Do not assume it is auth rules.
4. **Before/after?** If verifying a fix or reproducing a regression, plan the image swap
   (see "Before/after image swap"). If just checking current behaviour, one image is fine.

## The stack (shared lifecycle core)

Everything runs from `dotstatsuite-docker-compose/demo`. The demo `.env` is the source of
truth for ports/creds; the values below are its defaults (confirm against `.env` before
relying on them).

| Piece | Where | Notes |
|---|---|---|
| Compose files | `docker-compose-demo-keycloak.yml`, `docker-compose-demo-dotnet.yml` | bring both up; the JS front-end (`-js.yml`) is not needed for API tests |
| Keycloak | `http://localhost:8080`, realm `demo`, client `stat-suite` (public, direct-access grants) | token: `POST /realms/demo/protocol/openid-connect/token` |
| Test user | `test-admin` / `admin` | full admin (rule `admin` = permission 4095) |
| get-data | `http://localhost:2025` | `GET /health` for readiness/version; dataspaces `demo-hpr` (default), `demo-release`, `demo-design` |
| NSI (per dataspace) | `demo-design`→`:80`, `demo-release`→`:81`, `demo-hpr`→`:82` | structure import target |
| transfer | `http://localhost:93`, API `1.2` | data import + status |
| auth-management | `http://localhost:94`, API `1.1` | serves authorization rules to get-data |
| SQL Server | container `mssql`, `sa` / `My-Mssql-Pwd-123`, port `1434` | `CommonDb.dbo.AUTHORIZATIONRULES` holds auth rules |
| Kong gateway | `http://localhost:8000/<dataspace>/rest/...` | optional; only needed to test Kong routing. Hitting get-data on `:2025` directly bypasses routing entirely |

Pick **one** dataspace and use it consistently across structure import (its NSI port),
data import (transfer `dataspace` field), and get-data query (`X-DataSpace`). This doc uses
`demo-hpr` (matches `k6-performance-tests`). The Postman `docker-compose` environment uses
`demo-release`/`demo-design` — either is fine, just stay consistent.

### Bring it up (on FRESH develop images)

The user's cached `develop` images may predate the change under test. Always pull fresh
before bringing up:

```sh
cd dotstatsuite-docker-compose/demo
for img in get-data transfer auth-management dbup; do
  docker pull siscc/dotstatsuite-core-$img:develop
done
# get-data is siscc/dotstatsuite-core-get-data; the loop name maps to that repo image
docker compose -f docker-compose-demo-keycloak.yml up -d
docker compose -f docker-compose-demo-dotnet.yml up -d
```

Confirm the fixed build actually shipped and get-data is up:

```sh
# create date should be AFTER your merge commit's pipeline
docker image inspect siscc/dotstatsuite-core-get-data:develop --format '{{.Created}}'
# poll health; details.version = "<ver>+<commit>"
until curl -sf http://localhost:2025/health >/dev/null; do sleep 5; done
curl -s http://localhost:2025/health | python3 -c 'import sys,json;print(json.load(sys.stdin)["service"]["details"]["version"])'
```

Cross-check the reported `+<commit>` is an ancestor of your change (in the getData repo:
`git merge-base --is-ancestor <fix-commit> <reported-commit>`).

### Tear down / leave clean

Leave the environment as you found it. If you only flipped auth rules, **restore them**
(see below) rather than tearing the whole stack down — the user may want to keep it. Only
`docker compose ... down` if the user asks.

## Get a token (test-admin)

```sh
TOK=$(curl -s -X POST http://localhost:8080/realms/demo/protocol/openid-connect/token \
  -d grant_type=password -d client_id=stat-suite \
  -d username=test-admin -d password=admin | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')
```

## Pick a fixture

Small, self-contained structure+data pairs live under
`dotstatsuite-quality-assurance/FunctionalTests/Resources/<Case>/`. Good default:
`DimensionAtObservation/` — `OECD.SDD.SDPS:SNA_TABLE1(1.0)`, a full structure XML
(codelists + concept scheme + DSD + dataflow) plus a 27-row SDMX-CSV data file. Prefer a
folder whose data file actually carries observations (some `*_without_obs.csv` fixtures do
not) so an authorized baseline returns real data.

## Load the fixture

Structure import goes straight to the dataspace's NSI (MAAPI); data import goes through the
transfer service.

```sh
NSI=82   # demo-hpr; use 81 for demo-release, 80 for demo-design
DIR=dotstatsuite-quality-assurance/FunctionalTests/Resources/DimensionAtObservation

# 1) Structure -> NSI  (expect 201 Created)
curl -s -o /dev/null -w '%{http_code}\n' -X POST "http://localhost:$NSI/rest/structure" \
  -H "Authorization: Bearer $TOK" -H "Content-Type: application/xml" \
  --data-binary "@$DIR/OECD.SDD.SDPS-SNA_TABLE1-1.0-all.xml"

# 2) Data -> transfer  (multipart; returns {"success":true,"message":"...ID <n>..."})
RESP=$(curl -s -X POST "http://localhost:93/1.2/import/sdmxFile" \
  -H "Authorization: Bearer $TOK" -H "Accept: application/json" \
  -F "dataspace=demo-hpr" -F "sendEmail=0" \
  -F "file=@$DIR/OECD.SDD.SDPS-SNA_TABLE1-1.0.csv;type=text/csv")
ID=$(echo "$RESP" | python3 -c 'import sys,json,re;print(re.search(r"\d+",json.load(sys.stdin)["message"]).group())')

# 3) Poll status until executionStatus=Completed / outcome=Success
curl -s -X POST "http://localhost:93/1.2/status/request" \
  -H "Authorization: Bearer $TOK" -H "Accept: application/json" \
  -F "id=$ID" -F "dataspace=demo-hpr" | python3 -m json.tool
```

Notes: `sendEmail=0` because the demo has no SMTP. XML data files import the same way
(`type=text/xml`). Excel uses `/1.2/import/excel` with `eddFile` + `excelFile`.

## Set up whatever state the feature needs

**There is no fixed step here.** Different features need different preconditions — set up
exactly what the feature under test requires, using the demo's own mechanisms, and
**restore it afterwards** so the environment is left as found. Examples of what "state"
might mean (non-exhaustive):

- **Authorization rules** (e.g. getData #105) — add/remove rules in
  `CommonDb.dbo.AUTHORIZATIONRULES`; see the recipe below.
- **Release management / PIT / embargo** — import with a release date or mark a version
  point-in-time, then query with `X-Release: PIT`.
- **Availability / content constraints** — import a constraint so availableconstraint or a
  filtered data query has something to reflect.
- **Config toggles** — set the relevant `DataSpaces__…` / feature env var on the service in
  the compose file (or `docker compose … up -d --no-deps <svc>` after editing) and restart
  it.
- **Multiple versions / referential metadata / `updatedAfter` timing / specific data
  shapes** — load the fixtures and sequence the imports the feature depends on.

Whatever you change, know **which caches must be busted**: get-data caches SDMX structures
and (separately) authorization rules; auth-management caches rules; transfer/NSI have their
own. A `docker restart <service>` is the blunt, reliable reset.

### Example building block — flip authorization rules (what #105 needed)

get-data enforces the caller's permissions when `AUTH_ENABLED=true` (the demo default). The
anonymous/all read rule is `USERMASK='*', ISGROUP=0, DATASPACE='*', ARTEFACT*='*',
PERMISSION=3` (CanReadData | CanReadStructuralMetadata); `start.sh` seeds it and it persists
in the DB volume.

- **Authorized caller:** send the `test-admin` `Bearer $TOK` (rule `admin` = 4095), or keep
  the `*` rule and go anonymous.
- **Unauthorized caller:** remove the `*` rule **and** query anonymously (no token).

Change rules in `CommonDb` (matches how `start.sh` seeds), then **bust the rule caches** —
auth-management and get-data both cache rules — by restarting both:

```sh
SQL() { docker exec -i mssql /opt/mssql-tools18/bin/sqlcmd -C -S localhost -U sa -P 'My-Mssql-Pwd-123' -Q "$1"; }

# remove the anonymous read rule
SQL "DELETE FROM CommonDb.dbo.AUTHORIZATIONRULES WHERE USERMASK='*' AND ISGROUP=0 AND DATASPACE='*' AND ARTEFACTAGENCYID='*' AND ARTEFACTID='*' AND ARTEFACTVERSION='*';"
docker restart auth-service get-data >/dev/null   # refresh rule caches
until curl -sf http://localhost:2025/health >/dev/null; do sleep 5; done

# ... run the unauthorized query ...

# RESTORE it afterwards (idempotent), then refresh caches again
SQL "INSERT INTO CommonDb.dbo.AUTHORIZATIONRULES (USERMASK,ISGROUP,DATASPACE,ARTEFACTTYPE,ARTEFACTAGENCYID,ARTEFACTID,ARTEFACTVERSION,PERMISSION,EDITEDBY,EDITDATE) SELECT '*',0,'*',0,'*','*','*',3,'system',getdate() WHERE NOT EXISTS (SELECT 1 FROM CommonDb.dbo.AUTHORIZATIONRULES WHERE USERMASK='*' AND ISGROUP=0 AND DATASPACE='*' AND ARTEFACTTYPE=0 AND ARTEFACTAGENCYID='*' AND ARTEFACTID='*' AND ARTEFACTVERSION='*');"
docker restart auth-service get-data >/dev/null
```

The running auth-management API (`:94`, API `1.1`) can also manage rules if you prefer not
to touch SQL; direct SQL + restart is deterministic.

## Exercise and assert

Drive the request(s) the feature is about and check the response. The examples below are for
**getData**; for a **transfer** feature the "exercise" is the import itself (assert on the
`status/request` outcome/logs, then optionally read the data back through getData), and for
an **auth** feature it is a rule change reflected in a subsequent getData/transfer call.

Hit get-data **directly** on `:2025` (bypasses Kong — guarantees you're testing get-data,
not NSI). get-data only serves the SDMX data media types, so **always send the SDMX
`Accept`** (or a `format=` query param) and the **`X-DataSpace`** header:

```sh
# latest / omitted version
curl -s -D - -H 'Accept: application/vnd.sdmx.data+json' -H 'X-DataSpace: demo-hpr' \
  'http://localhost:2025/rest/data/OECD.SDD.SDPS,SNA_TABLE1/all' | head
# explicit version
curl -s -o /dev/null -w '%{http_code}\n' -H 'Accept: application/vnd.sdmx.data+json' -H 'X-DataSpace: demo-hpr' \
  'http://localhost:2025/rest/data/OECD.SDD.SDPS,SNA_TABLE1,1.0/all'
```

- `flowRef` with **two** parts (`AGENCY,ID`) or `,latest` → latest/omitted version;
  three parts → explicit version.
- availableconstraint: `Accept: application/vnd.sdmx.structure+json` on
  `/rest/availableconstraint/...`.
- To test **Kong routing** instead of a direct hit, go through the gateway
  (`http://localhost:8000/hpr/rest/data/...`) with the SDMX `Accept`; a browser-style
  `Accept: text/html` (or a missing `format`) deliberately routes to NSI, not get-data —
  useful to show the `Server:` header difference (`dotstatsuite-core-getdata` vs `...-nsi`).

## Before/after image swap

To prove a fix (or reproduce a regression) as a true before/after on the identical
stack/data/auth state, swap only the get-data image tag. Every CI build is published to
Docker Hub tagged by short commit SHA, so use the commit **before** the change:

```sh
# find the pre-change image tag (short SHA of the parent commit on develop)
curl -s 'https://hub.docker.com/v2/repositories/siscc/dotstatsuite-core-get-data/tags?page_size=25' \
  | python3 -c 'import sys,json;[print(t["name"],t["last_updated"]) for t in json.load(sys.stdin)["results"]]'

# run the BEFORE image (no deps, just get-data)
GET_DATA_IMAGE_TAG=<pre-change-sha> docker compose -f docker-compose-demo-dotnet.yml up -d --no-deps get-data
until curl -sf http://localhost:2025/health >/dev/null; do sleep 5; done
# ... run the same query, capture the "before" result ...

# swap back to the fixed image
GET_DATA_IMAGE_TAG=develop docker compose -f docker-compose-demo-dotnet.yml up -d --no-deps get-data
```

The same `${SERVICE}_IMAGE_TAG` override works for `transfer` and `auth` too.

## Worked example — getData #105 (masked 404 → 401)

The change this skill was distilled from. With `OECD.SDD.SDPS:SNA_TABLE1(1.0)` loaded in
`demo-hpr` and the anonymous `*` read rule removed, an **anonymous latest-version** query:

- **Before** (`get-data:e881de8`, token-forwarding without the fix):
  `404 "The dataFlow OECD.SDD.SDPS:SNA_TABLE1(latest) was not found in the SDMX registry."`
- **After** (`get-data:develop`, the fix): `401 Unauthorized`.
- Explicit version → `401` on both (that path was already correct).
- Authorized (`test-admin` token) or `*` rule present → `200` on both.
- The same unauthorized query routed to **NSI** (browser `Accept`) still `404`s — NSI keeps
  masking; get-data now returns 401.

## Availability

Ships in the **`dotstat-workflow`** plugin (`dotstat-ai` marketplace,
`dotstatsuite-ai-toolkit`).

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install dotstat-workflow@dotstat-ai
```
