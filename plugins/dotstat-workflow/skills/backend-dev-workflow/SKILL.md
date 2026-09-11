---
name: backend-dev-workflow
description: Take a .Stat Suite backend (.NET/SQL) ticket end-to-end, from a GitLab ticket URL through implementation, unit tests, local verification, and merge request — a thin orchestrator that walks the documented technical (Dev) Definition of Done and dispatches to the focused leaf skills (backend-local-test, create-mr, benchmark-writers, extend-postman-tests, and the committed Postman suite for broad regression) rather than re-implementing them. Use when asked to implement/work a backend ticket end-to-end, or to drive a getData/transfer/auth-management/data-access change from ticket to MR. NOT for JavaScript/front-end work, and NOT a replacement for the leaf skills — it sequences them. Input is just a GitLab ticket URL (like create-mr).
---

# Backend dev workflow (.NET/SQL, ticket → MR)

Orchestrates a backend change end-to-end for the .Stat Suite .NET/SQL services (getData,
transfer, auth-management, data-access, common, config, nsi-ws config). It is a **thin
checklist that dispatches to focused skills** — it does not re-implement them, and it does
not lower their bar.

**Input:** a GitLab **ticket URL** (same as `create-mr`). Ask for it first if not given.

## Source of truth — the documented Dev DoD

This skill encodes the public process; keep it consistent with:

- **Issue process & Definitions of Done** — https://sis-cc.gitlab.io/dotstatsuite-documentation/contribution/issue-process/
  (open → PO → Design → Dev .NET/SQL & JavaScript → peer-review → QA → release). Each step
  has a DoD that must be met before the next.
- **Development guidelines** (git-flow + MR conventions) — https://sis-cc.gitlab.io/dotstatsuite-documentation/contribution/development-guidelines/.
- **Backend contributing guide** — `dotstatsuite-quality-assurance/CONTRIBUTING.md`.
- Each repo's **path-scoped instructions** — `.github/instructions/*.instructions.md`
  (`csharp`, `testing`, `infrastructure`) and its `CLAUDE.md`.

## The workflow

Run these in order; stop and hand back to the user at any gate that fails.

### 1. Understand the ticket
Fetch the ticket (`glab issue view <url>`). Identify the **target repo(s)** (the code
target may differ from where it was filed), the change, and its acceptance criteria. If the
work is not yet scoped/ticketed, use **`create-ticket`** first.

### 2. Implement
Follow the repo's layering and conventions and its `.github/instructions/*.instructions.md`
(`csharp` for `*.cs`, `infrastructure` for CI/Docker, etc.) and `CLAUDE.md`. Keep changes
the smallest that fit the architecture; preserve project boundaries. For services that
support **both SQL Server and PostgreSQL**, make symmetric changes unless the task scopes to
one.

### 3. Unit tests
Add/adjust the **narrowest** relevant tests (per the `testing` instructions) and get the
repo **build + tests green**. Never proceed red. This is the core of the Dev DoD.

### 4. Local verification — pick depth by risk
Verify behaviour against a real stack, not just unit tests. Offer, and let the user choose:

- **`backend-local-test`** — targeted: spin up the demo backend, load one small fixture,
  set up exactly the state this change needs, drive the getData/transfer/auth request, and
  (for a fix/regression) do a before/after image swap. Right for most single-feature changes.
- **Full Postman suite** — broad regression across the API surface. Right for
  higher-risk or wide-blast-radius changes. The suite is committed in the QA repo
  (`FunctionalTests/postman/`, see its `README.md`); run each collection with the
  Postman CLI against the compose demo. (A dedicated runner skill with subset
  selection and before/after swaps is still future work.) When the change alters
  API behaviour, also consider a **coverage MR** via `extend-postman-tests`.
- **Both** — for risky changes: targeted proof + suite regression.
- **`benchmark-writers`** — additionally, for performance-sensitive getData CSV/JSON writer
  changes (before/after Mean/Allocated).
- **`k6-performance-tests`** — additionally, for changes that could affect throughput or
  latency beyond a single writer (query paths, caching, DB access): broad performance
  regression against the demo stack — the perf sibling of the Postman functional suite.

The four options form a matrix — functional vs performance, targeted vs broad:
`backend-local-test` / Postman suite (functional), `benchmark-writers` /
`k6-performance-tests` (performance). Scale to the change; a trivial fix may only need
`backend-local-test`, a broad refactor wants a suite.

### 5. Merge request
Use **`create-mr`**: branch off the remote default, one commit per concern ending with the
ticket URL, build/test, push, open the MR. For **cross-repo** changes, follow its in-house
NuGet ordering (producer prerelease → consumer bump), one MR per repo, all linked to the
ticket.

### 6. Hand off — the developer's author review comes first
The MRs from `create-mr` are **drafts**: the developer reviews the AI-produced diff in the
GitLab MR UI and **removes the Draft marker as their author sign-off** (fix anything they
flag in inline comments and push to the same branch first). Only after the MR(s) are marked
ready, move the ticket to `s::peer-review`; the later `s::qa` move belongs to the peer
reviewer per the issue process. Summarise — in the MR description and for the developer —
what was changed, how it was verified (which local checks ran and their result), and
anything skipped. If the fix changed what the ticket should say (root cause now known, the
symptom broader or narrower than filed), rewrite its title and description per
`create-ticket` §8 — symptom-first title, PM-readable first section, draft shown first.

## Guardrails

- **Thin orchestrator:** invoke the leaf skills; keep their logic in them. Do not duplicate
  or weaken their checks.
- Backend/.NET only — for JavaScript/front-end work this does not apply.
- **No AI attribution** anywhere; every commit/MR ends with the ticket URL — and that
  is the only ticket referenced in linkable form (neutralize mentions of other
  tickets; see `create-mr`).
- Honest reporting: if tests fail or a verification step was skipped, say so.

## Related skills

`create-ticket` (open the ticket) · `backend-local-test` (targeted local verification) ·
`benchmark-writers` + `k6-performance-tests` (perf, targeted/broad) · `extend-postman-tests`
(coverage MRs on the committed Postman suite) · `create-mr` (land the change) ·
`backend-release` (ship it, later) · committed Postman suite via the Postman CLI (broad regression).

## Availability

Ships in the **`dotstat-workflow`** plugin (`dotstat-ai` marketplace,
`dotstatsuite-ai-toolkit`).

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install dotstat-workflow@dotstat-ai
```
