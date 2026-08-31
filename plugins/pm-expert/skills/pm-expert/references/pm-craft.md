# PM craft, mapped onto .Stat Suite artefacts

General product-management technique is only useful here insofar as it lands in *this* team's
artefacts: a GitLab work item, a label set, a milestone, a changelog line. This file is the craft
layer; [[dotstat-product-process]], [[dotstat-label-taxonomy]],
[[dotstat-roadmap-and-releases]] and [[dotstat-product-landscape]] are the ground truth it maps
onto.

---

## 1. The team's own story format — use it, don't import another

The `enhancement.md` issue template (in `dotstatsuite-quality-assurance/.gitlab/issue_templates/`)
defines the house format. It is a standard user story plus a functional-specification section:

```markdown
**As** [your first name, or a generic user persona (the "who")],
**I want** [explain what you want to do with the product (the "what")],
**So that** [explain the business benefit (the "why")].

### Functional specifications
[Describe in details the user experience: …]

### Inputs
[Attach all mockups, sketches, test files … or link to live experiences]

### Organisation using the .Stat Suite
[What is the organisation using the .Stat Suite?]
```

Two things to notice:

- **The "As" slot explicitly accepts a persona — use a named one.** For **Data Explorer /
  data-consumer** work there are three *researched* personas: **Juliette** (student, casual user),
  **Randy** (policy analyst / journalist) and **Marie** (data scientist, API-first) —
  [[dotstat-product-landscape]] §2b. For **DLM** work there is no researched set, only the
  overview's role list (statistician, methodology adviser, release officer, data reporter…) —
  [[dotstat-product-landscape]] §3; name the role, but don't claim research behind it. Because the
  DLM's central problem is diverging skill levels, an unnamed persona leaves the requirement
  genuinely ambiguous.
- **"Organisation using the .Stat Suite" is not bureaucratic filler.** It's what makes demand
  breadth countable later, and it's what the requester label is derived from.

The template's **Functional specifications** prompts are, in effect, the team's requirements
checklist. A feature spec should have an answer (or an explicit "n/a") for each:

steps/actions the user takes · inputs the user provides · what the user sees at each step ·
specific UI elements · feedback or confirmation on completion · error scenarios and edge cases ·
interaction with existing functionality · performance considerations · permissions or user roles ·
accessibility requirements.

The `support and bug.md` template is the bug equivalent: **Summary · Steps to reproduce and live
example** (with logs, screenshots, test files, links to actual behaviour, healthcheck JSON
responses) **· Expected behaviour · .Stat Suite version · Organisation**.

---

## 2. Acceptance criteria — the thing the PO DoD actually depends on

The PM/PO owns user acceptance at `s::qa` on every ticket (see [[dotstat-product-process]] §2). AC
written at review time is what makes that step cheap; AC improvised at test time is what makes it
expensive and contested.

Good AC for this product:

- **Observable and testable in the QA environment.** "The download is fast" is not AC; "a CSV
  download of a 100k-observation selection starts streaming within 3 s" is.
- **Written per scenario, not per component.** Given / When / Then works well and matches how
  the QA step is actually performed.
- **Include the negative and edge cases the template asks about** — error states, empty results,
  permission-denied, unsupported format. These are where QA bugs (`t::QA bug`) actually come from.
- **State the data space and the data state where it matters** (test vs disseminated, embargoed,
  point-in-time) — a .Stat-specific hazard that generic AC advice will miss.
- **Name the accessibility expectation** for DE work, since high web accessibility is a stated
  product quality and `wcag` is a tracked concern.

Checklist for whether a ticket is ready to leave PM review (`s::review` → onwards):

- [ ] Bug: clear enough to **identify and reproduce** (the literal PO DoD).
- [ ] Feature: **functional or non-functional requirements** clearly detailed (the literal PO DoD).
- [ ] Feature: **functional specifications** described (the PO "Implement" DoD).
- [ ] A **priority indication** is set — required for *all* types by the PO "Implement" DoD.
- [ ] Persona named, benefit stated, organisation recorded.
- [ ] AC that someone other than the author could execute in the QA environment.
- [ ] Correct board label, `t::`, `s::`, requester label.
- [ ] Compatibility impact considered (`SemVer::major`?).

---

## 3. Prioritisation — the order of precedence

**There is a real order, and it is not "read the signals and judge".** Across the full SDLC, work
is prioritised in three tiers:

> ### 1. Support → 2. blocking Bugs → 3. MLG priorities

| Tier | What it is | Why it comes first |
|---|---|---|
| **1. Support** | `t::support` — questions, perceived slowness, misused features, anything a member organisation is stuck on. Explicitly *not* bugs. | Organisations are running production instances. Keeping them unblocked and answered precedes everything else — including the roadmap. |
| **2. Blocking bugs** | `t::bug` **that meets the release policy's blocking test**: severe risk to the stability, security, reliability or usability of the production system — i.e. to continuity of operations. | It is a defined policy test, not a severity feeling. Meeting it triggers the `Hotfix` path; not meeting it does not. |
| **3. MLG priorities** | `MLG` — the **priority roadmap**, voted by the SIS-CC Management Level Group each year or every two years. | This is the consortium's committed strategic direction. It outranks everything below, and it is not the team's to re-rank. |

Everything else — non-blocking bugs, enhancements, features, refactoring, the `wish list` — sits
**below** all three and is ordered on the evidence in §3b.

Three consequences worth stating explicitly in a recommendation:

- **Roadmap work yields to support and blocking bugs, not the other way round.** An MLG item
  slipping because support load was heavy is the process working as designed, not a failure —
  say so plainly rather than apologising for it.
- **"Blocking" is a test, not an adjective.** Apply the four criteria before promoting a bug into
  tier 2. A serious-but-not-blocking bug belongs below the MLG roadmap.
- **`MLG` is the roadmap, not a flag on a ticket.** When someone asks "what's on the roadmap?",
  the `MLG`-labelled set is the answer. Treat re-ranking it as out of scope; surface tensions to
  the PM team instead of resolving them yourself.

### 3b. Evidence for ordering within a tier — and for arguing into the roadmap

Below the three tiers, and when shaping what should be *proposed* for the next MLG vote, these are
the signals available. Say which ones you used:

| Signal | Where it comes from | How it counts |
|---|---|---|
| **Demand breadth** | Count of distinct `<ORG> request` labels across related tickets | The strongest evidence available below the tier order, and the consortium's own logic. Countable — this is what an MLG proposal should be built on. |
| **Security severity** | `Sec. severity::critical` / `Sec. severity::high` | Escalates independently of the tiers. |
| **Explicit priority** | `P1`, `P2` | Direct, but sparsely applied. Refines within a tier. |
| **Year tags** | `2025`, `2026` | Planning horizon — often the MLG vote's period. |
| **Tier of demand** | `wish list` vs `s::scheduled backlog` | Where it already sits. |
| **Requester weight** | `OECD platform`, `OECD migration success`, `Eurostat` dependency | Context, not a trump card. |
| **User-side survey evidence** | The Data Explorer pop-up survey — [[dotstat-de-survey-evidence]] | Task success by segment, the failure census, and the user-written competitive backlog. The strongest *user* evidence, as demand breadth is the strongest *organisation* evidence. Quote the segment split, not the topline, and respect the guardrails in its §0. |

**Not used — ignore them:** the `gravity::1/2/3` labels and GitLab issue **weight**. Neither is
part of the process. Don't read, set, or cite them.

**Frameworks as thinking aids, not outputs.** RICE, WSJF, MoSCoW and cost-of-delay are fine for
*structuring* your reasoning, but never let a scoring table override the tier order above, and do
not hand the team a RICE table as if it were the house method — it isn't. Translate the conclusion
back into the team's own vocabulary: which tier, which milestone, which labels, and why.

**Always price in the receiving end.** The release policy is explicit that every release costs
member organisations QA effort. "Ship it sooner as a component release" and "bundle it into the
milestone" have genuinely different costs for deployers — that trade-off belongs in the
recommendation, not just in the team's own capacity maths.

---

## 4. Slicing and scoping

- **Slice along the user's job, not along the architecture.** A slice that requires both a
  `.NET/SQL` and a `JavaScript` pass is fine — but know that it will traverse the Dev workflow
  twice, and that this doubles the elapsed time. If a thin end-to-end slice can be confined to
  one stack, that is a real schedule advantage worth naming.
- **Separate the "define" from the "do".** For features, the PO "Implement" step (writing
  functional specifications) is genuine work with its own DoD. On a large feature, a
  specification ticket (`t::techn. design` for the technical side, or a PM ticket with a `pm::`
  activity label) ahead of the implementation ticket is legitimate, not overhead.
- **One ticket per repo for cross-repo work**, all cross-referenced.
- **Prefer the enhancement path where it's honest.** `t::enhancement` on an existing feature
  carries lighter specification obligations than `t::feature`; but don't relabel a genuinely new
  capability to dodge writing specs — the specs are what the QA step consumes.

---

## 5. Discovery

**The team has a defined discovery machine — read [[dotstat-user-research-cycle]] before
recommending any discovery activity.** It documents the User-Centred Design cycle (Research →
Concept → Design ⇄ Test ⇄ Develop, over a continuous Support/Measure/Comms band, owned by the UTF
— User research TaskForce) and the User feedback flow with its actual tool chain. The `pm::`
labels are that cycle expressed in GitLab.

Two consequences for how you write and argue:

- **Don't say "we should ask users."** The flow offers seven concrete forms — user survey
  (Microsoft Forms), feedback form, user interview (recorded, booked via Doodle, as "User testing"
  or "Meet us"), user testing, direct feedback, focus group, workshop. Name the one that fits, and
  say what it would settle.
- **Personas and journeys already have a supply chain, and the current set is named.** The three
  researched data-user personas are **Juliette** (student, casual), **Randy** (policy analyst /
  journalist) and **Marie** (data scientist, API-first) — see [[dotstat-product-landscape]] §2b.
  Personas are a PDF built from the Power-BI
  audience profile plus interview recordings; journeys and the user database complete the
  Research → Concept hand-off. Check what exists before inventing a persona in a ticket — and if
  the request implies a user nobody has researched, that gap is itself the finding.

Other evidence sources available here:

- The **Data Explorer pop-up survey** — two analysed waves of task success, satisfaction by
  segment, a failure census and a user-written competitive backlog:
  [[dotstat-de-survey-evidence]]. Read it before commissioning new discovery on the DE side; much
  of what teams reach for is already answered there.
- The **requester labels** (who asked, how often) — the demand-breadth signal.
- **Support tickets** (`t::support`) — misuse and confusion are discovery data, not noise.
- **Measure**: product dashboards, product analytics, user satisfaction, performance and usage
  metrics, plus Google Analytics feeding the KPIs.
- The **Monthly user feedback epic** in GitLab — the bridge where raw feedback becomes trackable
  work, and the answer to "where did this ticket come from?".
- The **API users survey** and **User personas** tickets in `dotstatsuite-documentation`, and the
  SIS-CC member community itself.
- **JTBD framing fits this product well** because the personas differ so widely in skill: the
  *job* ("get validated data disseminated on time") is stable across a methodology adviser and a
  statistical assistant; the *required guidance level* is not. Write the job once, then the
  guidance requirement per persona.
- **`t::Innovation Lab`** exists for "identifying promising ideas and experimenting with
  prototypes" — the sanctioned home for work that isn't yet a commitment.

---

## 6. Writing for the two audiences

[[dotstat-product-landscape]] §6 makes the distinction; it matters in every artefact:

| | **Implementers** (member organisations deploying the Suite) | **End users** (data users, statisticians) |
|---|---|---|
| Reads | flight planner, changelog, release notes, upgrade guidance, the newsletter | the product, the newsletter |
| Cares about | availability and approximate timing, breaking changes, upgrade cost, QA effort, maintenance window | can I find / understand / use the data; can I define / run / control my processes |
| Register | plain, dated where honest, explicit about compatibility and about what is *not* promised | benefit-first, jargon-free |

Release-note summary lines follow the changelog's register: **user-visible outcomes, one line
each, no ticket numbers, no component names** ("Added download extended options", "Resolved API
timeout"). Detail belongs in the per-component sections.

**The newsletter is the one artefact serving both audiences at once**, which is why it has its own
voice: warm and first-person plural, capability-first ("You can now…"), and translating every
technical change into what it means for users. The house example, on an internal refactor:

> "It sounds very 'technical' to many of you I guess, but what this means for users is: a simpler
> deletion flow with fewer backend calls; a reduced risk of deadlock errors from duplicate cleanup
> actions."

That translation is also the entry test: **if you cannot write the "what this means for users"
line, the item belongs in the changelog, not the newsletter.** The newsletter also credits
contributing organisations by name — the consortium model made visible. Full anatomy and drafting
process in the `release-communication` skill.

---

## 7. Anti-patterns to catch in review

- **Solution stated as requirement.** "Add a dropdown to the filter bar" with no job behind it.
  Ask for the "So that".
- **Unnamed persona on DLM work.** Ambiguous by construction — see §1.
- **No priority indication.** The PO "Implement" DoD requires one for *all* types; tickets
  routinely lack it.
- **AC that only the author can evaluate.** It will surface as a dispute at `s::qa`.
- **Missing board label.** Invisible to every team board.
- **Missing requester label** on an organisation's request — destroys the demand-breadth signal
  permanently, because nobody reconstructs it later.
- **Silent breaking change.** Compatibility impact not considered, so `SemVer::major` never gets
  applied and deployers are surprised.
- **A support ticket quietly re-typed as a bug** (or the reverse) without saying why.
- **Roadmap presented as a commitment.** The flight planner explicitly conditions timing on
  capacity and Community priorities, and says milestone contents can be reordered or delayed.
- **Duplicate of an existing wish-list item.** Both templates open by telling reporters to check
  the backlog first; PM review should actually do it.
- **"We need more user research"** with no instrument named. The team runs seven distinct ones
  with real tooling behind each — pick one and say what it would settle
  ([[dotstat-user-research-cycle]]).
- **Inventing a persona in the ticket** when a researched persona PDF exists, or asserting one
  that no research covers without flagging the gap.
- **Confusing UCD "Test" with `s::qa`.** The first validates a design with stakeholders,
  developers and users; the second is user acceptance against written criteria on implemented
  code. Different gates, different owners.
