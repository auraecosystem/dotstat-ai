# .Stat Suite product process — the production cycle, the PO Definitions of Done, and the boards

The authoritative source is **Issue process and Definitions of Done (DoD)** —
https://sis-cc.gitlab.io/dotstatsuite-documentation/contribution/issue-process/
(local: `dotstatsuite-documentation/content/contribution/issue process.md`). Everything below
either quotes it or records the *operational* practice that the GitLab labels and boards
encode on top of it. Where the two differ, say so — don't silently harmonise them.

Related: [[dotstat-label-taxonomy]] (what each label means), [[dotstat-roadmap-and-releases]]
(where a ticket goes once it is ready), [[pm-craft]] (how to write the content the DoDs demand).

---

## 1. The production cycle

Every opened issue follows one agreed cycle, gated on "quality criteria and relevance assessed
by the Product Owner (PO) Team and the Technical (Dev) Team":

```
open → PO → Design (all features with UI impact)
          → Dev .NET/SQL (no UI impact, but .NET/SQL)
          → Dev JavaScript (no UI impact, no .NET/SQL)
Design → Dev .NET/SQL (with .NET/SQL) → Dev JavaScript (with JavaScript) → closed
PO → closed (rejected issues)
```

Steps are skipped where they don't apply (a bug does not go through Graphical Design). An issue
can loop through several iterations of PO → Design → Dev, and at any step can be **put on hold**
or **returned to an earlier step**. **A step's DoD must be met before the issue moves on.**

An issue with very low activity after **12 months** should be closed — re-opening is fine if
someone still wants to work on it.

> **PM consequence.** "Moving a ticket forward" is never just a label change: it is an assertion
> that the DoD of the stage you are leaving is met. When you advance a ticket, state which DoD
> you are claiming and why it holds.

---

## 2. The Product Owner workflow and its DoDs

The five workflow steps exist for every team; the PO Team only genuinely performs three.

| Step | What the PO Team does | **DoD** |
|---|---|---|
| **1. Review** | A PO member reviews the opened issue and checks it meets the minimal expected quality criteria. If anything is unclear, they contact the reporter (e.g. in comments) to clarify. | The issue is created and quality checked. **A bug** must be clear enough to *identify and reproduce* it. **A feature** must have a clear detail of the *functional or non-functional requirements*. |
| **2. Implement** | *Bug: skipped.* *Feature:* a PO member defines and describes the **functional specifications** based on the requirements. For **all** types: the PO Team sets a **priority indication**. | The issue is quality checked, prioritised, and (for a feature) functional specifications are described. |
| **3. Peer-review** | The PO Team reviews the issue **and its priority indication**. | The issue meets the PO quality criteria and is ready for Graphical Design (if relevant) or Dev Team review. |
| **4. Quality Assurance** | *Skipped at this stage* — but see below. | — |
| **5. Release** | *Skipped.* | — |

⚠️ **The PO Team's QA duty appears in the other teams' workflows, not its own.** In both the
Graphical Design workflow and the Technical (Dev) workflow, step 4 reads: *"The PO Team tests the
implementation in the quality-assurance environment"*, with DoD *"the issue is fully tested and
meets the **user acceptance criteria**"* (Dev) / *"the graphical design is validated and meets the
user acceptance criteria"* (Design). So the PM/PO owns **user acceptance** on every ticket that
reaches `s::qa` — that is the single largest recurring PM workload, and it is the reason
acceptance criteria must be written at step 2 rather than improvised at step 4.

The Dev step-4 DoD also requires that **"the feature is documented"**, and the Dev step-3
(peer-review) DoD that **"the code is documented"** — documentation is a gate, not a follow-up.

---

## 3. `s::` — the workflow-status labels

The `s::` family mirrors the production-cycle stages. It is scoped, so a ticket carries exactly
one at a time.

```
s::scheduled backlog  →  s::review  →  s::implement  →  s::peer-review  →  s::qa  →  s::release
```

| Label | Meaning (GitLab description, verbatim) | Who acts |
|---|---|---|
| `s::scheduled backlog` | "status=scheduled backlog represents short-term release strategy" | PM — see [[dotstat-roadmap-and-releases]] |
| `s::review` | "status=review. Ticket is to be or is being reviewed for comprehension and feasibility before implementation" | PM first, then Dev |
| `s::implement` | "status=implement. The ticket is to be or is being implemented" | PM (specs) or Dev (code) |
| `s::peer-review` | "status=peer-review. The implementation of the ticket is to be or is being peer-reviewed" | PO peer / Lead Dev |
| `s::qa` | "status=quality assurance. Implementation to be tested for quality before release" | **PM/PO** (user acceptance) |
| `s::release` | "status=release. Implementation is to be or is being released (in staging = pre-prod)" | Release manager |

⚠️ **`s::review` is the pre-implementation comprehension/feasibility stage, not code review.**
Code review is `s::peer-review`. This has been mis-set in practice; if you see a ticket with an
open MR sitting in `s::review`, that is a mistake worth flagging, not a signal.

All `s::` labels are written with no space after the `::`. (They previously carried stray spaces —
`s:: scheduled backlog`, `Sec. severity:: critical`, `Sec. severity:: high` — which have since been
renamed. Any older note, saved query, board filter or script using the spaced forms will no longer
match; verify against the live label set before relying on one.)

Two labels interrupt the flow rather than advancing it:

- **`RED BIN`** — "Ticket has a problem to solve (missing info, dependency, inadequate request,
  etc.). It triggers to stop the process flow and resolve the encountered problem before moving
  forward." This is the formal "blocked on a problem with the ticket itself" signal, and it is
  the right label when a PM review finds the request unworkable as written.
- **`on hold`** — "Ticket is on hold due to an external dependency on the project." Blocked on
  something outside the team (a partner, Eurostat, an SDMX standard change).

Prefer `RED BIN` for *our* problem and `on hold` for *someone else's*.

---

## 4. `pm::` — the product-management activity lifecycle

Separate from `s::` (where a ticket sits in the delivery pipeline), the `pm::` family records
**which product-management activity** a ticket represents. GitLab describes them as "Digital
product management activity" labels. They drive the **"PM - Activities (new)"** group board
(board id `9651710`), whose lists are, in order:

1. **`pm::Understand the users`** — "Build a deep understanding of user needs, goals, and pain
   points through data, feedback, and market trends to inform product decisions."
2. **`pm::Design solutions`** — "Generate creative ideas to solve the problem with the creation
   of tangible solutions to test with users."
3. **`pm::Test and Iterate`** — "Validate the design by gathering feedback and improving it."
4. **`pm::Manage`** — "PM activities part of the software delivery lifecycle (SDLC)."
5. **`pm::5.Release and Communicate`** — "Perform basic functional testing, ensure
   non-regressions, document updates, prepare communication materials, and publish reports for
   each release."

Plus one label that exists but is **not** a list on that board:

6. **`pm::6.Monitor and Improve`** — "Continuously optimize the product based on user feedback."

The order above is not a guess: these six activities are the team's **User-Centred Design cycle**
expressed as labels — Research → Concept/Design → Test → Develop → Comms → Measure. See
[[dotstat-user-research-cycle]] §3 for the stage-by-stage mapping.

⚠️ Only steps 5 and 6 carry a numeric prefix in the live label set. Never write `pm::1.…`–
`pm::4.…` — those labels **do not exist**. Use the exact strings above, and verify against the
live list before applying (see [[pm-sources-map]]).

**`pm::to-do` / `pm::in-progress`** are a different thing again: an unscoped-in-meaning pair used
as the PM's own queue *on the delivery boards*. They appear as lists on the ".NET/SQL
development" (`1200473`), "JavaScript development" (`1200479`) and "Accessibility Focus Group"
(`9616797`) boards, sitting **between** `s::scheduled backlog` and `s::review` — i.e. the PM's
staging area before a ticket is handed to the teams.

**`product-management`** — "Ticket is attributed to product management team." This is the
ownership label; the `pm::` activity labels describe *what kind* of PM work it is. The
`enhancement` and `support and bug` issue templates apply `~product-management` automatically.

---

## 5. The boards a PM actually works from

Group-level boards under `sis-cc` (and one under `sis-cc/.stat-suite`):

| Board | id | Lists | Use it for |
|---|---|---|---|
| **PM - Activities (new)** | `9651710` | the five `pm::` activity labels | Seeing PM work by activity, not by delivery stage |
| **.NET/SQL development** | `1200473` | `s::scheduled backlog`, `pm::to-do`, `pm::in-progress`, then `s::review` → `s::release` | Driving backend delivery |
| **JavaScript development** | `1200479` | same shape | Driving front-end delivery |
| **All development** | `834539` | `wish list`, `s::scheduled backlog`, `s::review` → `s::release` | The whole pipeline in one view (the "Kanban boards" the flight planner links) |
| **Wish List** | `9337422` | `t::enhancement`, `t::feature`, `t::documentation`, `t::DevSecOps`, `t::refactoring`, `t::Innovation Lab` | Grooming the unscheduled demand pool by type |
| **Support by siscc members** | `9342444` | one list per `<ORG> request` label | Seeing demand by member organisation |
| **Support** | `7521347` | `s::review` → `s::qa` | Support tickets in flight |
| **Accessibility Focus Group** | `9616797` | `pm::to-do`, `pm::in-progress`, `s::review` → `s::release` | The WCAG workstream |
| **Milestones** (`.stat-suite`) | `7061159` | milestone lists | The flight planner's milestone view |
| **Development** (`.stat-suite`) | `835786` | `wish list`, `s::` chain | Subgroup-scoped equivalent of "All development" |

Board URL shape: `https://gitlab.com/groups/sis-cc/-/boards/<id>` (and
`https://gitlab.com/groups/sis-cc/.stat-suite/-/boards/<id>` for the last two).

---

## 6. Filing: where issues are opened

Per **Report an issue**
(https://sis-cc.gitlab.io/dotstatsuite-documentation/contribution/report-an-issue/): open the
issue in a **specific .Stat Suite project** under
`https://gitlab.com/groups/sis-cc/.stat-suite/-/issues`, after checking it isn't already
recorded. "If you don't know to which specific service, tool or application to refer to, then go
for the simplest, e.g. *dotstatsuite-data-explorer*, *dotstatsuite-data-lifecycle-manager* or
*dotstatsuite-core-common*."

Issues are surfaced as **work items**; reference them by their `/-/work_items/<iid>` URL — that
is the URL commits and MRs must carry.

**Issue templates.** The templates are **defined once and applied across all sub-groups and
sub-projects of `sis-cc`** — so a reporter filing in any project gets the template dropdown the
docs describe. The canonical bodies live in
**`dotstatsuite-quality-assurance/.gitlab/issue_templates/`**: `Default.md`, `enhancement.md`,
`support and bug.md`, `documentation.md`, `refactoring.md`, `devops.md`, `Innovation Lab.md`.

Practical note for tooling: individual projects have no `.gitlab/issue_templates/` directory of
their own, so a repository-tree lookup on a specific project returns 404. That is inheritance
working, **not** a missing template — read the bodies from the QA repo. See [[pm-sources-map]].

The `enhancement.md` template ends with `/label ~t::feature ~product-management ~s::review`, and
`support and bug.md` with `/label ~t::support ~product-management ~s::review` — i.e. **every
templated ticket lands in the PM's review queue by default.** That is the front door.
