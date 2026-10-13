---
name: extend-postman-tests
description: Draft or extend Postman API test coverage for a .Stat Suite backend change, from a GitLab ticket URL — author requests and chai assertions directly in the committed Collection v3 YAML under dotstatsuite-quality-assurance/FunctionalTests/postman/, validate with postman collection lint plus a Postman CLI run against the local docker-compose demo, and open a coverage MR for the test owner's review. Can also produce a read-only coverage-gap report of what the suite does not test. Use when asked to add, extend, or draft Postman tests for a feature/fix, or to analyze Postman coverage gaps. NOT the full-suite regression runner, and NEVER for deriving expected values from what the service currently returns.
---

# Extend Postman tests (.Stat Suite)

Purpose: turn a backend feature/fix ticket into a **coverage merge request** on the
committed Postman suite — or, in report mode, tell the owner what the suite does not
cover. The suite lives in `dotstatsuite-quality-assurance/FunctionalTests/postman/`
(Collection v3 YAML, one file per request); its `README.md` there is the canonical
reference for layout, running, and caveats. Design & ownership model: work item 6 in
`dotstatsuite-ai-toolkit`.

## The rule that keeps this safe (read first)

**Never encode "whatever the service currently returns" as the expected value.**
Expected status codes, payloads and headers come from the ticket, the SDMX spec, or
the domain owner — a local run only confirms the test *executes*, it never defines
truth. If the ticket does not say what correct behaviour is, ask (or flag the gap in
the MR description) instead of asserting the observed response. A characterization
test of a bug enshrines the bug.

Every coverage MR is reviewed by the **test owner** (the PM team member who owns the
suite) for domain correctness. Open it as a **draft**, like every AI-produced MR.

## Inputs

- **Drafting mode** (default): a GitLab ticket URL for the feature/fix to cover.
- **Report mode**: the ask is a coverage-gap analysis, no ticket needed. Read-only —
  produce the report, change no files.

## Drafting mode — workflow

### 1. Understand what to cover

Read the ticket (and its MRs). Identify: which service and endpoint(s), which
request variations matter (formats, headers, parameters, auth states), and what the
*specified* correct responses are. Pick the target collection by subject — the
existing seven map by area (data management, data validation, referential metadata,
updatedAfter, availability, get-data-specific, extra use cases). Prefer adding a
folder to an existing collection; a brand-new collection additionally must be
registered in `POSTMAN_COLLECTIONS` in `ci-templates/postman.yaml`, or CI ignores it
(committed-but-unlisted is the supported state for non-gating tests, e.g. the
`deployed-instance login` helper).

### 2. Branch

In `dotstatsuite-quality-assurance` (no `develop` here):
`git fetch && git switch -c <ticketID>_<short_description> origin/master`.

### 3. Author the tests (plain YAML edits)

A folder per scenario, one `<Request name>.request.yaml` per request, folder
metadata in `.resources/definition.yaml`. Copy a neighbouring folder as the
template — the shape is:

```yaml
$kind: http-request
id: <uuid>                  # give new requests a fresh uuid (uuidgen)
url: "{{base_url_nsiws_reset}}rest/dataflow/AGENCY/DF_ID/1.0?references=all"
method: GET
headers:
  - key: Accept
    value: application/vnd.sdmx.structure+json;version=1.0
queryParams:
  - key: references
    value: all
scripts:
  - type: afterResponse
    code: |-
      pm.test("Status code is 200", function () {
          pm.response.to.have.status(200);
      });
    language: text/javascript
order: 1000                 # controls run order within the folder; space them out
```

Hard rules (each one is load-bearing; violating them breaks runs *silently* —
details in the suite `README.md`):

- **Names**: collection `name:` = folder name, never a leading dot; request names
  unique within their folder, ideally under ~64 chars (file names are derived and
  truncated). Keep the URL's query string and `queryParams` consistent.
- **Flow control**: `setNextRequest` targets must be a **unique request name** or
  the target's exact `id:` value. Never the owner-prefixed cloud UID
  (`2855601-<uuid>`); an unresolvable target silently **ends the run** and lint
  does not catch it. Follow the suite's on-failure pattern (jump to the same
  folder's cleanup chain).
- **Self-contained scenarios**: a folder uploads its own structures/data (transfer
  + NSI requests — copy the pattern), asserts, then deletes what it created. Reuse
  the environment variables (`base_url_nsiws_reset`/`_stable`,
  `base_url_transfer`, `keycloak.*`, dataspace ids); never hardcode hosts and
  never put secrets in a committed environment.
- **Kong-fronted**: requests go through the gateway URLs from the environment, so
  routing (get-data vs NSI) is exercised like production; don't bypass it.
- **Imports from the cloud workspace** (rare now): source the API JSON
  (`api.getpostman.com/collections/<uid>`), never a desktop-app export — exports
  strip the request ids. Convert with `postman collection migrate`.

### 4. Validate — in this order

1. `postman collection lint "collections/<collection>"` — must stay clean.
2. Bring up the compose demo (the `backend-local-test` skill has the stack
   lifecycle; `docker compose -f docker-compose-demo-dotnet.yml -f
   docker-compose-demo-keycloak.yml up --pull=always -d --wait` from
   `dotstatsuite-docker-compose/demo`, plus a get-data `/health` wait).
3. Run the **whole target collection** with the Postman CLI:
   `postman collection run "collections/<collection>" -e
   "environments/docker-compose.environment.yaml"` from
   `FunctionalTests/postman/`. The CLI cannot run a sub-folder path (verified: it
   hangs) — for folder-scoped iteration use the desktop app's Runner and its
   folder checkboxes, but the pre-MR proof is the full collection, green.
4. If the desktop app is available, glance at its **Issues** panel — it applies
   more checks than the CLI linter (e.g. URL ↔ `queryParams` sync,
   environment-file schema).
5. New assertions must have been seen **failing at least once** during
   development (wrong expectation, missing data — anything): an assertion that
   has never failed is not yet evidence it can.

### 5. Open the coverage MR

Use the `create-mr` skill conventions: one commit, message ending with the
**feature ticket's** URL; MR targets `master`, opened as a **draft** for the test
owner's review. The QA repo's MR pipeline (the review gate) runs the suite on the
changed files automatically — **against the `develop` service images**. When the
new tests depend on a service fix that is still in its own MR (the usual case for
a coverage MR drafted together with the fix), the gate stays red until that MR
merges unless the QA MR **pins the service build**: put

```
ci-images: get-data=<8-char short sha>
```

as the **first line** of the MR description (keys: `transfer`, `get-data`,
`auth`, `nsi`, `dbup`; images not listed stay `develop`). The tag is the short
SHA the service MR pipeline's `release-refs` job publishes to Docker Hub as
`siscc/<image>:<short-sha>` — automatic on an MR pipeline, **manual** on a plain
branch pipeline — so open the service MR first and wait for the tag before
creating the QA MR. Editing the description later does not start a pipeline:
re-run the MR pipeline after adding the line. Once the service MR is merged,
remove the pin and re-run the gate, so the MR is proven against what `master`
will run with (the mechanism of QA#178; see "My tests need a service fix that is
not merged yet" in the suite `README.md`). In the description: what is covered,
where the expected values come from (ticket / spec / owner), and anything
deliberately not covered.

The service MR has the mirror-image pin. Its own Postman jobs
(`mssql-postman-test`) run the suite of QA `master`, so when the coverage MR
changes an expected body, the service MR stays red until the coverage MR merges
— unless the service MR description carries

```
qa-tests-ref: <QA branch name>
```

near its top (a branch or tag name, not a SHA; the mechanism of QA#184). Its
jobs then clone the collections **and the fixtures** from that branch and print
`Postman suite: <branch>` next to `Service images:` in the trace. Add the line
to the service MR when you open it (or ask the developer to), re-run its
pipeline after editing the description, and drop it once the coverage MR is
merged. With both lines in place the two MRs are green before either merges,
whatever the merge order.

## Report mode — coverage-gap analysis

Read-only. Map the suite (collection/folder tree, request URLs and methods)
against the endpoint surface: get-data's `README.md` (data +
availableconstraint contracts), the transfer API (`/1.2` and `/2` routes), and
NSI-WS behaviours the suite intentionally exercises through Kong. Report, in
priority order: untested endpoints/parameters, untested auth states (anonymous vs
authorized — the getdata#105 lesson: the masked-404 slipped because no test covered
unauthorized reads through get-data), untested formats/headers, and known debt
(the ~138 dangling `setNextRequest` references listed in the migration MR). Output
is a prioritized list for the owner — no file changes, no MRs.

## Availability

Ships in the **`dotstat-workflow`** plugin (`dotstat-ai` marketplace,
`dotstatsuite-ai-toolkit`).

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install dotstat-workflow@dotstat-ai
```
