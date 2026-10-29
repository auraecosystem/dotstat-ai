# The .Stat Suite label taxonomy — what to apply, and what each label commits you to

Labels are how this team routes, prioritises and reports. Getting them wrong is not cosmetic: a
missing board label makes a ticket **invisible to the team that must do the work**.

Descriptions below are quoted from the live GitLab label set on the `sis-cc` group and the
`sis-cc/.stat-suite` subgroup. ⚠️ **Label sets drift — including renames of existing labels.** The
two groups differ slightly (`OECD-PAC` and `UNData Portal` exist on the subgroup only), individual
projects can add their own, and names themselves change: `s:: scheduled backlog`,
`Sec. severity:: critical` and `Sec. severity:: high` were **renamed to drop their stray spaces**
and are now `s::scheduled backlog`, `Sec. severity::critical` and `Sec. severity::high`. A rename
silently breaks every saved query, board filter and script using the old string. **Verify against
the target project before applying** (see [[pm-sources-map]]); `glab issue create` errors out on a
label the project doesn't have.

Related: [[dotstat-product-process]] (the `s::` and `pm::` lifecycles in detail),
[[dotstat-roadmap-and-releases]] (`wish list`, `s::scheduled backlog`, milestones).

---

## The minimum viable label set

Every ticket needs, at minimum:

1. **A team-board label** — `.NET/SQL` or `JavaScript` (or both). **Required.** The team kanban
   boards are filtered on these; without one the ticket appears on **no** board and will be
   missed. Pick by the code that must change, not by where the problem was noticed.
2. **A `t::` type** — drives the template, the expectations, and the Wish List board column.
3. **An `s::` status** — where it is in the production cycle.
4. **`product-management`** if the PM team owns it (the templates add this automatically).

Everything else is additive context. Scoped families (`t::`, `s::`, `pm::`, `SemVer::`,
`Sec. severity::`) allow **one value each** — GitLab enforces this.

---

## Routing — technology / team

| Label | Description |
|---|---|
| `.NET/SQL` | "Issue related to .NET/SQL technology" — backend: CORE, NSI, transfer, auth-management |
| `JavaScript` | "Issue related to JavaScript technology" — Data Explorer, Data Viewer, DLM, search, share, urlShortener, config, proxy |

Cross-stack work carries **both**, and per the Issue process runs the Dev workflow twice —
`.NET/SQL` first, then JavaScript — before final release.

---

## `t::` — type

| Label | Description |
|---|---|
| `t::feature` | "Ticket represents a new feature that is to be defined and implemented" |
| `t::enhancement` | "Ticket represents work for the enhancement of (an) existing feature(s)" |
| `t::bug` | "Refers to a bug in the source code or a maintained application or deployed environment" |
| `t::QA bug` | "Refers to a bug found during the test phase and BEFORE the code release" |
| `t::support` | "Refers to a reported issue that IS NOT a bug, e.g. question, slowness or misused feature" |
| `t::documentation` | "Ticket represents a specific task on documentation" |
| `t::refactoring` | "A significant part of the ticket, or all of it, is related to refactoring" |
| `t::techn. design` | "Ticket represents a specific task on technical design" |
| `t::DevSecOps` | "Ticket represents a specific task on DevSecOps environments" |
| `t::Innovation Lab` | "Ticket for identifying promising ideas and experimenting with prototypes" |

**PM-relevant distinctions:**

- `t::bug` vs `t::QA bug` — the second is found *before* release, in the test phase. It does not
  count as a production defect and should not be reported as one. The test is **where the
  defect reproduces, not who found it**: one that also shows in a released version is a
  `t::bug` even when the development team finds it on `develop`; one introduced on `develop`
  and not yet released is a `t::QA bug`. When it is unclear whether something is broken or
  merely missing, the enhancement side is preferred unless data is wrong or lost, a documented
  request errors, a released behaviour regressed, or the README / docs / a closed ticket's
  acceptance criteria promised it.
- `t::support` vs `t::bug` — support is explicitly *not* a bug: a question, perceived slowness,
  or a misused feature. Re-typing a support ticket to `t::bug` is a real decision (it enters the
  defect record and the maintenance policy); make it deliberately.
- `t::feature` vs `t::enhancement` — new capability vs improving one that exists. This drives the
  PO "Implement" DoD: a **feature** requires written functional specifications; an enhancement
  usually rides on the existing ones.

Note the exact spelling **`t::techn. design`** (abbreviated, with the full stop).

---

## `s::` — workflow status

`s::scheduled backlog` → `s::review` → `s::implement` → `s::peer-review` → `s::qa` →
`s::release`. Full semantics, ownership and the common `s::review` mis-set in
[[dotstat-product-process]].

Flow interrupts: **`RED BIN`** (a problem with the ticket itself — stop and resolve) and
**`on hold`** ("due to an external dependency on the project").

---

## `pm::` — product-management activity

`pm::Understand the users` → `pm::Design solutions` → `pm::Test and Iterate` → `pm::Manage` →
`pm::5.Release and Communicate` → `pm::6.Monitor and Improve`, plus the PM queue pair
`pm::to-do` / `pm::in-progress`. This is the **User-Centred Design cycle as labels** — see
[[dotstat-user-research-cycle]] §3. Full descriptions and the board mapping in
[[dotstat-product-process]] §4. ⚠️ Only steps 5 and 6 are numbered; `pm::1.…`–`pm::4.…` do
**not** exist.

`product-management` — "Ticket is attributed to product management team."
`ui design` — "Ticket is attributed to UI design team."

---

## Priority and demand signals

**The order of precedence is fixed: Support → blocking Bugs → MLG priorities**, with everything
else below all three. Full reasoning in [[pm-craft]] §3 — read it before making any prioritisation
argument. The labels below express that order and refine within it; there is no single priority
field.

| Label | Description | How to read it |
|---|---|---|
| `t::support` | "Refers to a reported issue that IS NOT a bug…" | **Tier 1** — comes before everything, including the roadmap |
| `t::bug` + the blocking test | see [[dotstat-roadmap-and-releases]] | **Tier 2** *only if* it meets the policy's blocking definition |
| `MLG` | "Prioritisation assignment for the SIS-CC Management Level Group (MLG)" | **Tier 3 — the priority roadmap.** The set of priorities voted by the SIS-CC Management Level Group each year or every two years. Not the team's to re-rank: surface it, don't reorder it |
| `P1` | "Priority 1" | Explicit top priority — refines *within* a tier |
| `P2` | "Priority 2" | Explicit second tier — refines *within* a tier |
| `wish list` | "Wish list of feature requests and enhancements" | The unscheduled demand pool |
| `s::scheduled backlog` | "represents short-term release strategy" | Committed to the near-term plan |
| `2025`, `2026` | *(no description)* | Year-planning tags |
| `Beta` | *(no description)* | |
| `Hotfix` | "fixing a critical bug in production (master branch)" | Bypasses the normal cadence |
| `Sec. severity::critical` / `Sec. severity::high` | "Security severity: critical / high" | Escalates independently of the tier order |
| `security` | "Dotstat security related issues" | |

**Two label families are not used and must be ignored:** `gravity::1` / `::2` / `::3`, and GitLab
issue **weight**. Don't read them, don't set them, and don't include them in a prioritisation
argument — see [[dotstat-roadmap-and-releases]] on the leftover `weight_desc` sort in the
documented wish-list URL.

**Below the three tiers, the strongest evidence is demand breadth** — how many member
organisations have asked for the same thing. It is also what an `MLG` roadmap proposal should be
built on. See the requester labels below.

---

## Requester / stakeholder labels

Each identifies the organisation behind a request. They drive the **"Support by siscc members"**
board (`9342444`) and are the raw material for demand analysis.

`ABS request` (Australian Bureau of Statistics) · `BFS request` (Swiss Federal Statistical
Office) · `CBS request` (Statistics Netherlands) · `ECFIN request` (European Commission, Economic
and Financial Affairs) · `FAO request` (Food and Agriculture Organization) · `FCSC request`
(Federal Competitiveness and Statistics Centre) · `ILO request` (International Labour
Organization) · `INE request` (National Statistics Institute of Chile) · `INS_TN request`
(Statistics Tunisia) · `NBB request` (National Bank of Belgium) · `OECD request` (OECD) ·
`SNZ request` (Stats NZ) · `SPC request` (Pacific Community) · `STATCAN request` (Statistics
Canada) · `STATEC request` (Luxembourg) · `UKDS request` (UK Data Service) · `UNICEF request` ·
`WB request` (World Bank)

Related but distinct:

- `Eurostat` — "The ticket requires an interaction with Eurostat" (a **dependency**, not a
  request; .Stat CORE builds on Eurostat's NSI Web Service).
- `OECD platform` — "Requests involving the maintenance team of the OECD .Stat Suite platform".
- `OECD migration success` — "Tickets flagged as part of the OECD migration to .Stat Suite
  success plan".
- `ECO data platform` — "Request from OECD-ECO".
- `OECD-PAC` — OECD Public Affairs and Communications *(subgroup only)*.
- `UNData Portal` *(subgroup only)*, `redpelicans` — "forfeit for redpelicans" (a supplier).

---

## Domain / quality context

| Label | Description |
|---|---|
| `sdmx` | "A significant part of the ticket is related to SDMX" |
| `SDMX 3.0` | "refers to a dependency with the SDMX standard version 3.0" |
| `nsiws-V10 compatibility` | "Issue related to a feature that will require extra work to make it compatible with the Eurostat nsi-ws version 9" |
| `legacy` | "A significant part of the ticket is related to legacy implementations" |
| `wcag` | "A significant part of the ticket is related to Web Content Accessibility Guidelines" |
| `User Research` | "Involves work for building a highly user focused product" |
| `AI` | "Issue aiming at delivering an AI-related output (e.g. a file instruction, an agent, a skill)" |
| `Kubernetes/Config` | *(no description)* |
| `unit test`, `search` | *(no description)* |
| `SemVer::major` | "Major change including non-backward compatibility or mandatory update of a service/app/config once released" |
| `SemVer::minor` | "Minor change with no impact on compatibility once released" |

**`SemVer::major` is a PM decision with a cost attached.** It signals non-backward compatibility
or a mandatory update for every deploying organisation — see the release policy in
[[dotstat-roadmap-and-releases]]. Apply it consciously and say so in the ticket.

Legacy/dormant: `wished by Nov 2019`, `wished by Mar 2020`, `wished by Jun 2020` — historical
wish-list cohorts. Don't apply them to new work.

---

## Applying labels — the checklist

1. Board label (`.NET/SQL` / `JavaScript`) — **never skip**.
2. One `t::`, one `s::`.
3. `product-management` if PM-owned; a `pm::` activity if it is PM work rather than delivery work.
4. Requester label if the request came from a member organisation — this is what makes demand
   analysis possible later.
5. Domain context (`sdmx`, `wcag`, `security`, `legacy`, …) where a significant part of the
   ticket is about it.
6. `SemVer::major` if it breaks compatibility or forces an update.
7. Verify each label exists on the target project first.
