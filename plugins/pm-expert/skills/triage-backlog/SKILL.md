---
name: triage-backlog
description: >-
  Review a set of .Stat Suite tickets — a wish list, a label or board column, one organisation's
  requests, a stale queue, or a candidate milestone — and produce a defensible triage: clusters
  and duplicates, tickets that fail the PO Definition of Done, demand breadth per item counted
  from the requester labels, a prioritised recommendation, and a proposed milestone scope with the
  cost to deploying organisations stated. Reads live GitLab state with `glab` (paginated) rather
  than assuming. Use when asked to triage, groom, or prioritise a backlog, to decide what goes in
  the next milestone, to analyse demand across SIS-CC member organisations, or to clean up a stale
  queue. Advisory: it proposes label and milestone changes, it does not apply them.
---

# Triage a .Stat Suite backlog

Triage is a product judgement backed by countable evidence. This team has an unusually good
evidence source — requests are labelled by requesting organisation — so a triage here should never
be a vibe ranking.

**Ground yourself first:** invoke the **`pm-expert`** skill and read
`references/dotstat-label-taxonomy.md` (the priority signals) and
`references/dotstat-roadmap-and-releases.md` (tiers, milestones, release cost). Read
`references/dotstat-product-process.md` for the DoDs you're checking against.

---

## 0. Scope the triage

Establish what set you're triaging, and confirm it with the user if ambiguous:

- The **wish list** (`wish list` label) — unscheduled demand.
- The **scheduled backlog** (`s::scheduled backlog`) — the near-term plan.
- A **board column** — e.g. `pm::to-do`, `pm::Understand the users`, `s::review`.
- One **organisation's** requests — e.g. `OECD request`.
- A **milestone's** current contents.
- A **stale** set — the process says issues with very low activity after **12 months** should be
  closed.
- The **Monthly user feedback epic** — where raw user feedback becomes trackable work. Triaging it
  is how feedback turns into labelled, prioritised tickets; see the `pm-expert` skill's
  `dotstat-user-research-cycle.md`.

---

## 1. Pull the tickets — properly

```sh
# a label set across the whole group
glab api "groups/sis-cc/issues?labels=wish%20list&state=opened&per_page=100" 2>/dev/null

# a milestone's contents
glab api "groups/sis-cc/issues?milestone=<url-encoded-title>&per_page=100" 2>/dev/null

# one organisation
glab api "groups/sis-cc/issues?labels=OECD%20request&state=opened&per_page=100" 2>/dev/null

# stale: not updated in a year
glab api "groups/sis-cc/issues?state=opened&updated_before=<YYYY-MM-DD>&per_page=100" 2>/dev/null
```

⚠️ **Paginate.** A truncated first page has previously caused a release run to miss tickets.
Always `per_page=100`, and keep fetching while a page comes back full (`&page=2`, `3`, …). State
in your output how many tickets you actually examined.

⚠️ Redirect stderr before parsing — `glab` prints an update banner that breaks JSON parsers.

Capture per ticket: project, iid, title, labels, milestone, state, `updated_at`, and (where it
matters) the description and note count.

---

## 2. Cluster and dedupe

Group by the **user job**, not by the component or the wording. Several tickets from different
organisations describing the same underlying need is the single most important pattern to surface
— it is exactly the demand-breadth evidence that justifies prioritisation.

For each cluster report:

- The tickets in it (full URLs — bare `#N` autolinks to the wrong project across repos).
- The shared job, in one line.
- **Distinct requesting organisations**, counted.
- A recommendation: merge into a canonical ticket (moving the requester labels onto it — never
  lose them), keep separate but cross-link, or leave as is.

Genuine duplicates should be closed **onto** a canonical ticket, with the requester labels
transferred. Say this explicitly; a closed duplicate that silently drops an `<ORG> request` label
destroys evidence.

---

## 3. Check readiness against the DoD

Flag every ticket that cannot move forward as written:

| Problem | Signal | Recommendation |
|---|---|---|
| Missing board label | no `.NET/SQL` / `JavaScript` | **Invisible to every team board** — highest-value fix in any triage |
| No `t::` type | — | classify it |
| No priority indication | — | the PO "Implement" DoD requires one for *all* types |
| Bug not reproducible | no steps / no version / no environment | back to the reporter, or `RED BIN` |
| Feature without functional specifications | — | PM "Implement" work is owed before Dev review |
| Missing requester label on an org request | body names an organisation, no `<ORG> request` label | add it — the evidence is lost otherwise |
| `s::review` with an open MR | — | mislabelled; `s::review` is pre-implementation, code review is `s::peer-review` |
| Blocked | external dependency | `on hold`; a problem with the ticket itself is `RED BIN` |
| Stale >12 months, low activity | `updated_at` | propose closing (re-openable) |

---

## 4. Prioritise — and show the evidence

**Start from the order of precedence, not from a scoring exercise.** Across the SDLC the order is
fixed ([[pm-craft]] §3 in the `pm-expert` skill):

> **1. Support** (`t::support`) → **2. blocking Bugs** → **3. MLG priorities** → everything else

So the first pass is a **bucketing** pass, not a ranking one:

1. **Support** — pull every `t::support` out first. It precedes everything, including the roadmap.
2. **Blocking bugs** — for each `t::bug`, apply the release policy's test: severe risk to the
   **stability, security, reliability or usability of the production system**, i.e. to continuity
   of operations. It is a defined test, not a severity feeling. Met on a maintained release → the
   `Hotfix` path, not a backlog slot. Not met → the bug drops **below** the MLG roadmap.
3. **MLG** — the priority roadmap, voted by the SIS-CC Management Level Group each year or every
   two years. **Surface it; never re-rank it.** If MLG items can't fit alongside tiers 1 and 2,
   report the tension for the PM team to take to governance — that's the finding, not a problem
   for you to solve by reordering.
4. **Everything else** — non-blocking bugs, enhancements, features, refactoring, wish list.

Then, **within** a tier (and when identifying what deserves a place in the next MLG vote), rank on
the evidence and **say which signals you used**:

- **Demand breadth** — distinct member organisations requesting it. Countable, the consortium's
  own logic, and the right basis for an MLG proposal. Where the evidence is user feedback rather
  than an organisation's request, say which instrument produced it — survey, feedback form,
  interview, usability test — because a recorded one-on-one is depth from a doubly self-selected
  pool, not representative sampling, and shouldn't be presented as breadth.
- **User-side survey evidence** — the Data Explorer pop-up survey (the `pm-expert` skill's
  `dotstat-de-survey-evidence.md`): task success by segment, the failure census, and the
  user-written competitive backlog. Two rules when citing it: **quote the segment split, not the
  topline** (statisticians fail on workflow, policy on discovery — one lever will not lift both),
  and **never read "couldn't find the data" as a coverage gap** — the census shows most such
  reports are migration, selection-limit or reliability problems where the data already exists.
- **Security severity** — `Sec. severity::critical` / `Sec. severity::high` escalate independently.
- **Explicit priority** — `P1`, `P2`.
- **Planning horizon** — `2025` / `2026` tags, often the MLG vote's period.
- **Current tier** — `wish list` vs `s::scheduled backlog`.

**Ignore issue weight.** The documented wish-list link sorts by `weight_desc`, but weight is no
longer used in this process. Don't rank on it, don't report it, and don't describe the wish list
as weight-ordered — rank on the signals above.

**Ignore `gravity::1/2/3` too.** Like weight, it is not used in this process — don't rank on it,
don't report it, don't set it.

Frameworks (RICE, WSJF, cost of delay) are fine for structuring your own reasoning. Translate the
result into the team's vocabulary — tier, milestone, labels — rather than presenting a scoring
table as house method.

---

## 5. Propose milestone scope

If the triage feeds a milestone decision:

- Read the live milestone list; **don't guess a codename**. The next milestone often exists as a
  bare letter until named.

  ```sh
  glab api "groups/sis-cc/milestones?per_page=60&state=active" 2>/dev/null
  ```

- Milestones are **per stack** — `dotstatsuiteJS@…` and `dotstatsuiteNET@…` are separate releases.
  A cross-stack ticket traverses the Dev workflow twice (.NET/SQL then JavaScript); it cannot land
  in a single stack's milestone in one pass. Say so rather than proposing it into both.
- **State the cost to the receiving end.** The release policy is explicit that every release costs
  member organisations QA effort. A recommendation to add scope, or to cut a component release
  loose ahead of the milestone, should name that trade-off.
- Distinguish "ships as a **component release** in days" from "ships in the **milestone** in
  months" — both are valid answers to "when", and requesters usually want the first.
- Note anything carrying `SemVer::major`: it forces a mandatory update or breaks compatibility for
  every deploying organisation, and belongs in the milestone narrative.

---

## 6. Output

Produce, in this order:

1. **Scope and coverage** — what you queried, how many tickets, over how many pages. Be honest
   about truncation.
2. **Clusters** — with distinct-organisation counts and merge/link recommendations.
3. **Not-ready tickets** — grouped by the fix needed, with the missing-board-label set first.
4. **Prioritised recommendation** — bucketed by the tier order (Support → blocking bugs → MLG →
   the rest), ranked within each tier, each with its evidence line. State explicitly if roadmap
   work is being displaced by tiers 1 and 2.
5. **Proposed milestone scope** (if applicable) — with the deployer-cost trade-off stated.
6. **Proposed label changes** — as an explicit list the user can review.
7. **What you couldn't verify.**

## Boundaries

**Advisory.** Propose label, milestone and closure changes; do not apply them. Relabelling and
closing other people's tickets notifies watchers and rewrites shared state — that needs a human
decision. Read-only `glab api` GETs are yours to run; writes are not.

## Availability

Ships in the **`pm-expert`** plugin (`dotstat-ai` marketplace, `dotstatsuite-ai-toolkit`).

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install pm-expert@dotstat-ai
```
