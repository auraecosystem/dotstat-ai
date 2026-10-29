---
name: shape-request
description: >-
  Turn a raw stakeholder request, idea, complaint or meeting note into a well-formed .Stat Suite
  work item — the right product and repo, the house user-story format, functional specifications
  answering the enhancement template's checklist, testable acceptance criteria, the correct
  `t::`/`s::`/board/requester label set, and a priority indication (which the PO Definition of
  Done requires for every type). Checks for duplicates in the existing backlog first. Produces the
  ticket content and hands the GitLab write to `dotstat-workflow`'s `create-ticket`. Use when
  asked to turn a request/idea/email/feedback into a ticket or epic, to write up a feature or
  enhancement properly, or to prepare something for the PM review queue. This is the PM-judgement
  front half; `create-ticket` is the mechanics.
---

# Shape a request into a .Stat Suite work item

A raw request is not a ticket. This skill does the product thinking — is it real, is it new, whose
job does it serve, what would "done" look like, how urgent is it — and emits a work item that can
pass PM review the first time.

**Ground yourself first:** invoke the **`pm-expert`** skill and read
`references/pm-craft.md` (the house story format and the AC checklist) plus
`references/dotstat-label-taxonomy.md`. Read `references/dotstat-product-landscape.md` when the
target repo or persona is unclear.

---

## 0. Inputs

Gather (infer what you can; ask only what you genuinely can't):

1. **The raw request** — the email, comment, meeting note, support thread, or one-line idea.
2. **Who asked** — which SIS-CC member organisation, and ideally which role. This drives the
   requester label and the persona, and it is the demand-breadth evidence that nobody
   reconstructs later.
3. **What triggered it now** — a blocked workflow, a failed deployment, a user complaint, a
   standards change. Urgency evidence.
4. **Which channel it arrived through** — feedback form, pop-up survey, OECD Contact Accounts,
   live testing, Twitter, a survey reply, or a one-on-one interview. This tells you how much
   weight the evidence carries: interview findings are depth from a doubly self-selected pool, not
   representative sampling. Feedback-driven items normally surface through the **Monthly user
   feedback epic** in GitLab — check whether this one is already captured there.

If the requester organisation is unknown, **ask** — it is the one input with no good default.

---

## 1. Is it already recorded?

Both issue templates open by telling reporters to check the backlog first; PM review is where that
actually happens. Search before writing:

```sh
glab api "groups/sis-cc/search?scope=issues&search=<key terms>" 2>/dev/null
glab api "groups/sis-cc/issues?labels=wish%20list&state=opened&per_page=100" 2>/dev/null
```

Try two or three vocabularies — reporters and the team name things differently (e.g. "filter" vs
"facet", "export" vs "download").

**If a duplicate exists:** don't open a second ticket. Instead propose (a) adding the new
requester's `<ORG> request` label to the existing ticket — this *increases the demand-breadth
signal*, which is the most valuable outcome available here — and (b) a comment recording the new
context. Say so explicitly; a strengthened existing ticket is a better result than a new one.

**If it's adjacent but distinct**, note the relationship — you'll cross-link it in the body.

---

## 2. Classify

| Decision | How to make it |
|---|---|
| **Type (`t::`)** | New capability → `t::feature`. Improving something that exists → `t::enhancement`. Broken → `t::bug` when it reproduces in a **released** version (whoever found it), `t::QA bug` when it exists only on `develop`, in the test phase. Broken *or* missing? It is a bug when data is wrong or lost, a documented request errors, a released behaviour regressed, or the README / documentation / a closed ticket's acceptance criteria promised the behaviour; otherwise prefer `t::enhancement` (`t::feature` for a new capability) — a gap against the SDMX standard the service never claimed to cover is a request, not a defect. Not broken but confusing/slow/misused → `t::support`. Docs → `t::documentation`. Unproven idea worth a prototype → `t::Innovation Lab`. |
| **Product & repo** | Per `dotstat-product-landscape.md` §5. If genuinely unclear, the Report-an-issue guidance says take the simplest relevant one (`dotstatsuite-data-explorer`, `dotstatsuite-data-lifecycle-manager`, `dotstatsuite-core-common`). Confirm with the user when ambiguous. |
| **Board label** | `.NET/SQL` or `JavaScript` (or both) — by the code that must change. **Never omit.** |
| **Cross-repo?** | One ticket per repo, all cross-referenced. |

⚠️ Don't relabel a genuinely new capability as `t::enhancement` to dodge writing functional
specifications — the specs are what the `s::qa` step consumes.

---

## 3. Write the body — the house format

Use the canonical template — `enhancement.md` for a feature/enhancement, `support and bug.md` for
a bug/support ticket. The templates apply across all `sis-cc` sub-groups and sub-projects, so the
one you fill in is the one the reporter would have seen. Read the real file rather than reciting
it from memory:

```sh
cat "dotstatsuite-quality-assurance/.gitlab/issue_templates/enhancement.md"
```

**For a feature or enhancement:**

```markdown
**As** <persona — a named DLM/DE persona, not "a user">,
**I want** <the capability, in the user's terms>,
**So that** <the business benefit>.

### Functional specifications
<the detailed user experience>

### Inputs
<mockups, sketches, test files, links to live examples elsewhere>

### Organisation using the .Stat Suite
<the requesting organisation>
```

Work through the template's own checklist in the functional-specifications section, answering or
explicitly marking n/a: steps the user takes · inputs they provide · what they see at each step ·
UI elements · feedback on completion · error scenarios and edge cases · interaction with existing
functionality · performance considerations · permissions/roles · accessibility requirements.

**Name the persona properly — and use the researched ones where they apply.**

For **Data Explorer / data-consumer** work, the team has three **researched** personas (work item
`dotstatsuite-documentation#203`, summarised in the `pm-expert` skill's
`dotstat-product-landscape.md` §2b). Use them by name:

| Persona | Who | Reach for them when the ticket touches… |
|---|---|---|
| **Juliette** | Student — casual user, once every 3 months; high tech, low statistical comprehension | first-run wayfinding, ease of operation, Excel/CSV download, playing with the data selection, chart/graph appearance, missing data, keeping a history |
| **Randy** | Policy analyst / journalist — recurrent; moderate tech, strong statistical reading | data provenance and source visibility, reliability and accuracy, comparing datasets or aspects, table layout, sharing a data table, using data alongside external sources |
| **Marie** | Data scientist (economics) — recurrent; expert tech and statistics | the Developer API, bulk/entire-dataset download, metadata, latest data, onward visualisation and analysis |

For **DLM / producer** work there is **no researched persona set** — only the role list in the
product overview (statistician, statistical assistant, data reporter, database manager, data
scientist, economist/analyst, methodology adviser, release officer). Name the role, but do not
claim researched evidence for its behaviour. The DLM's central design problem is that these roles
have wildly different guidance needs, so "as a user" makes the requirement ambiguous by
construction — and a DLM request that hinges on unresearched user behaviour is worth flagging as a
discovery gap rather than filling with assumption.

If the request implies a user that no persona or role covers, say so explicitly in the ticket — an
unresearched persona is a discovery finding, not a detail to invent past.

**For a bug or support ticket:** Summary · Steps to reproduce and live example (logs, screenshots,
test files, a link to the actual behaviour, healthcheck responses) · Expected behaviour ·
.Stat Suite version · Organisation.

---

## 4. Add acceptance criteria

The template doesn't have an AC section, but the PM owns user acceptance at `s::qa` — write them
anyway, under a `### Acceptance criteria` heading. They must be executable by someone other than
you, in the QA environment:

- Given / When / Then per scenario.
- Cover the negative and edge cases the functional-specifications checklist surfaced — that is
  where `t::QA bug`s come from.
- State the **data space and data state** where it matters (test vs disseminated, embargoed,
  point-in-time).
- Make performance claims measurable, not adjectival.
- Name the accessibility expectation for Data Explorer work.

---

## 5. Set a priority indication

**The PO "Implement" DoD requires a priority indication for every type of issue** — this is the
most commonly skipped step, so don't skip it.

**Place it in the order of precedence first** (see `pm-craft.md` §3):

> **1. Support** (`t::support`) → **2. blocking Bugs** → **3. MLG priorities** → everything else

- Is it **support**? Then it sits in tier 1 — ahead of the roadmap.
- Is it a **bug that meets the release policy's blocking test** (severe risk to the stability,
  security, reliability or usability of the *production* system)? Then tier 2, and it is a
  `Hotfix` conversation rather than a backlog one. If it does **not** meet the test, say so — a
  serious-but-not-blocking bug ranks below the MLG roadmap.
- Does it belong on the **priority roadmap**? `MLG` is the set voted by the SIS-CC Management
  Level Group each year or every two years. Don't apply `MLG` yourself — it is a governance
  decision. What you *can* do is build the case: state the demand-breadth evidence so the PM team
  can put it to the next vote.

Then, within its tier, cite the evidence (`dotstat-label-taxonomy.md`) and say what you used:

- What the **Data Explorer pop-up survey** says about the affected segment, if this is DE work
  (the `pm-expert` skill's `dotstat-de-survey-evidence.md`) — task success and satisfaction differ
  sharply by segment, and several common asks already sit on the user-written backlog there.
- How many member organisations have asked for this (count the requester labels across related
  tickets — the strongest evidence below the tier order).
- Security severity (`Sec. severity::critical` / `Sec. severity::high`)?
- Explicit priority (`P1`, `P2`)?
- Which demand tier: `wish list` (unscheduled) or `s::scheduled backlog` (committed near term)?

Don't apply `gravity::1/2/3` or set an issue weight — neither is used in this process.

---

## 6. Assemble the label set

Per the checklist in `dotstat-label-taxonomy.md`:

1. Board label — `.NET/SQL` and/or `JavaScript`. **Required.**
2. One `t::`.
3. One `s::` — a newly shaped ticket normally starts at **`s::review`** (the templates set this),
   or `s::implement` when the work is already fully scoped and ready to code.
4. `product-management` if PM-owned (the templates add it).
5. A `pm::` activity label if this is PM work rather than delivery work.
6. The requester `<ORG> request` label. **Don't lose this.**
7. Domain context: `sdmx`, `wcag`, `security`, `legacy`, `SDMX 3.0`, `AI`, …
8. `SemVer::major` if it breaks compatibility or forces a mandatory update.

Then verify every label exists on the target project:

```sh
glab api "projects/<url-encoded-path>/labels?per_page=100" 2>/dev/null
```

`glab issue create` fails on a label the project doesn't have.

---

## 7. Title and cross-links

- Concise and action-first — "Return the requesting organisation's locale on shared links", not
  "Locale issue".
- Cross-link related tickets and any prior discussion in the body.
- For cross-repo work, link the sibling tickets.
- **No AI attribution anywhere.**

---

## 8. Hand off

Show the user the proposed **project, title, label set, priority reasoning, and full body**, and
get agreement — creating a ticket notifies watchers.

Then hand the actual creation to **`dotstat-workflow`'s `create-ticket` skill**, which owns the
`glab issue create` mechanics, template detection and label verification. Pass it the finished
content rather than re-deriving it.

If `dotstat-workflow` isn't installed, say so and give the user the ready-to-paste body and label
list.

---

## What "done" looks like

The ticket you produce should pass the PO Review DoD unaided:

- [ ] Bug: clear enough to **identify and reproduce**.
- [ ] Feature: **functional or non-functional requirements** clearly detailed, and functional
      specifications described.
- [ ] A **priority indication** is set, with the reasoning stated.
- [ ] Persona named, benefit stated, requesting organisation recorded.
- [ ] AC executable by someone else in the QA environment.
- [ ] Board label + `t::` + `s::` + requester label, all verified to exist.
- [ ] Compatibility impact considered.
- [ ] Duplicate check done and reported.

## Availability

Ships in the **`pm-expert`** plugin (`dotstat-ai` marketplace, `dotstatsuite-ai-toolkit`).

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install pm-expert@dotstat-ai
```
