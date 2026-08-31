# PM Expert — User Guide

How to install, invoke, trust, extend and troubleshoot the `pm-expert` plugin. For the short
version, see [README.md](README.md).

---

## 1. Mental model

The plugin has three layers:

```
  /pm-expert:ask-pm  ──────────┐   thin entry point for one-off questions
                               │
  pm-expert agent  ────────────┤   the persona: isolated context, does the digging,
                               │   returns a self-contained recommendation
                               ▼
  pm-expert skill  ────────────────  the knowledge core: SKILL.md + 8 references/*.md
        ▲
        │  consumed by the four task skills:
        └──  shape-request · triage-backlog · review-spec · release-communication
```

**Why several things instead of one.** The *skill* is portable — any agent, including a subagent
already deep in a task, can invoke it to load PM grounding. The *agent* wraps that knowledge in a
persona with its own context window, so a long ticket sweep doesn't fill yours. Subagents can
invoke skills but cannot spawn agents, so the skill is what makes the expertise reachable across
your other agents. The *task skills* are the recurring PM jobs, written once so they're done the
same way every time.

**What it is grounded in.** Not generic PM theory. The references quote the published
documentation (Issue process & DoDs, Report an issue, Product overview, Flight planner, Release &
maintenance policy), the canonical issue templates in `dotstatsuite-quality-assurance`, the team's
**User-Centred Design cycle** and **User feedback flow** diagrams, two analysed waves of the
Data Explorer pop-up survey, and live GitLab state (labels,
boards, milestones) verified with `glab`. Where the docs and reality disagree — and in a couple of
places they do — the references say which is which.

---

## 2. Installation

### From the GitLab repo (recommended)

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install pm-expert@dotstat-ai
```

The `.git` suffix matters. Without it, `/plugin marketplace add` treats the URL as a direct link
to a `marketplace.json` file and fetches GitLab's HTML page instead, failing with
`Invalid marketplace schema from URL … expected object, received string`.

### From a local clone (works before anything is pushed)

```
/plugin marketplace add /absolute/path/to/dotstatsuite-ai-toolkit
/plugin install pm-expert@dotstat-ai
```

### Prerequisite: `glab`

Several skills read live GitLab state. Install the GitLab CLI and authenticate once:

```sh
glab auth login
glab auth status
```

Everything the plugin does with `glab` is a read-only `GET`.

### Verify

```
/pm-expert:ask-pm what does the PO Definition of Done require before a feature can leave s::review?
```

A good answer quotes the DoD's actual wording ("the issue is created and quality checked… a
feature's type must have a clear detail of the functional or non-functional requirements") and
cites the issue-process page. Then check that the `pm-expert` agent and the five skills appear in
their menus.

### Update / uninstall

```
/plugin marketplace update dotstat-ai
/reload-plugins
/plugin uninstall pm-expert@dotstat-ai
```

`dotstat-ai` is a third-party marketplace, so updates are not automatic by default — see the repo
[README](../../README.md) for enabling auto-update.

---

## 3. Every way to use it

| You want… | Use |
|---|---|
| A quick answer about process, labels, policy | `/pm-expert:ask-pm <question>` |
| A deeper answer without burning your context | delegate to the **`pm-expert` agent** |
| PM grounding loaded mid-task (incl. from a subagent) | invoke the **`pm-expert` skill** |
| An email/idea turned into a ticket | "turn this into a ticket" → **`shape-request`** |
| A backlog groomed or a milestone planned | "triage the wish list" → **`triage-backlog`** |
| A ticket checked before Dev picks it up | "review WI-123" → **`review-spec`** |
| A newsletter, release notes or a changelog entry | "draft the July newsletter" → **`release-communication`** |

### `/pm-expert` (skill) vs `/pm-expert:ask-pm` (command)

`/pm-expert:ask-pm <question>` is the **command** — it carries the answer rules (cite, verify
live state, don't oversell the roadmap, hand off writes) and will delegate to the agent when the
question is heavy. `/pm-expert` is the **knowledge skill** — invoke it when you want the grounding
loaded into the current conversation and then intend to keep working yourself. For a question,
prefer the command.

### Examples worth trying

```
/pm-expert:ask-pm what's the difference between t::bug and t::QA bug, and why does it matter?
/pm-expert:ask-pm we've had a hotfix request against a release from 11 months ago — what does the policy say?
/pm-expert:ask-pm how many member organisations have asked for something like hierarchical codelist improvements?
/pm-expert:ask-pm this ticket has no board label — what actually goes wrong?
/pm-expert:ask-pm an MLG roadmap item is slipping because of support load — is that a problem?
/pm-expert:ask-pm what does the DE survey say about why statisticians are our least satisfied users?
```

```
Turn this into a ticket: "STATCAN says the language selector should come before the search box
on every page — their accessibility audit flagged it."

Triage the open wish list and tell me what belongs in the next JavaScript milestone.

Review dotstatsuite-data-explorer#1764 — is it ready for dev?

Draft the changelog entry and release notes for the current .NET milestone.

Draft the newsletter edition covering the JavaScript and .NET releases that just shipped.
```

---

## 4. How it produces answers (so you can verify them)

1. **Routes** the question to the right reference file(s) via the skill's routing table.
2. **Reads** them — they are dense, cross-linked, and quote the sources verbatim where the exact
   wording matters.
3. **Drills to the source** when the claim is load-bearing. The skill's drill rule makes this
   mandatory for: the current label set on a project it would write to; a milestone's contents,
   state or name; what a specific ticket says or where it sits; the exact wording of a DoD it is
   holding someone to; and anything a reference marks ⚠️.
4. **Cites** — the doc page, the template file, or the `glab` query it ran.
5. **Flags** what it could not verify.

**How to spot a weak answer:** it asserts a live fact (a label exists, a milestone contains X)
without having run a query this turn; it hands you a RICE table as though it were house method; or
it states a milestone date as a commitment. All three are things the skill explicitly tells it not
to do.

---

## 5. Extending & maintaining the knowledge base

The knowledge lives in `skills/pm-expert/references/*.md`. When you change something:

- **Keep the two-layer split honest.** Documented process (quotable, stable) and live GitLab state
  (queryable, drifting) are different kinds of claim. Every live-state claim should carry the
  `glab` query that re-verifies it.
- **Keep the ⚠️ markers.** They are load-bearing: they're what stops the agent confidently
  asserting things like the missing `pm::1–4` labels. Remove one only when you've actually
  resolved the uncertainty — as was done for issue templates (inherited across all `sis-cc`
  sub-groups and sub-projects), and for issue weight and the `gravity::` labels (neither is used
  in the process, so the references say to ignore them outright rather than hedge).
- **Add new labels and boards when they appear.** Re-run the queries in `pm-sources-map.md` — the
  taxonomy is not static.
- **Don't duplicate the neighbours.** SDMX semantics belong to `sdmx-expert`; GitLab write
  mechanics belong to `dotstat-workflow`. Cross-reference instead.

### Releasing an update

The repo uses a single `master` branch and allows direct commits for this fast-moving internal
toolkit (see the `create-mr` skill's `dotstatsuite-ai-toolkit` rule). For a change here:

1. Edit the files.
2. Bump `version` in `plugins/pm-expert/.claude-plugin/plugin.json` — **only there**. Do not add a
   `version` to the marketplace entry: resolution is `plugin.json` → marketplace entry → git SHA,
   so a duplicate can silently mask the real value.
3. Add a `CHANGELOG.md` entry naming the plugin and new version.
4. Commit with the ticket URL, push to `master`.
5. Users pick it up with `/plugin marketplace update dotstat-ai` + `/reload-plugins`.

---

## 6. Cross-agent discovery

So that other agents know to consult it, add a pointer in the shared guidance (the suite's `ai/`
files in `dotstatsuite-quality-assurance`, imported by every repo's `CLAUDE.md`). Suggested line:

> *For any question about how product work is run here — ticket quality, labels, priorities,
> milestones, the roadmap or the release policy — consult the `pm-expert` skill/agent.*

---

## 7. Limitations & caveats

- **Advisory only.** It never creates or edits work items, comments, relabels, publishes, or
  **sends the newsletter**. Those reach people; they need a human decision. Writes belong to
  `dotstat-workflow`; loading copy into Mailchimp and hitting send is yours alone.
- **Newsletter drafts are copy, not a finished edition.** It cannot produce the screenshots the
  house style relies on, and it will list any `Documentation` link it could not resolve rather than
  inventing one.
- **Live state drifts.** Labels, boards and milestones change without notice. The plugin queries
  rather than assumes — but a reference note that hasn't been refreshed can still be stale. Trust
  the query, not the note.
- **The documentation lags the practice in places.** One example is already recorded: the
  documented wish-list link still sorts by issue weight, but weight is no longer used in the
  process, so the references tell the agent to ignore it. Expect to find more, and record them
  when you do.
- **No SDMX judgement.** It defers to `sdmx-expert` rather than paraphrasing SDMX semantics.
- **Most user-research artefacts are out of reach.** The feedback flow runs on Microsoft Forms,
  Excel, Power-BI, Google Analytics, recordings, PDFs and Figma/Miro — none of which the plugin can
  read. It knows the *shape* of the flow and what each artefact is for, and it knows the **Monthly
  user feedback epic** in GitLab is the one queryable node. For the rest, it will tell you to ask
  the UTF rather than guess.
- **It cannot attend the MLG vote.** The `MLG`-labelled set is the priority roadmap, voted each
  year or every two years. The plugin can read that set and build a demand-breadth case for what
  *should* be proposed next time — it cannot tell you what will be voted, and it will not re-rank
  what already was.
- **The survey evidence has an expiry date.** `dotstat-de-survey-evidence.md` covers the 2024 and
  2025 waves only, and several of its numbers are explicitly directional rather than significant.
  It will tell you so, but it cannot know about a newer wave — check before treating a figure as
  current.
- **It cannot see what isn't in GitLab.** Meeting outcomes, MLG decisions and community
  conversations that never landed on a ticket are invisible to it. If a priority was set in a
  room, tell it.

---

## 8. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `Invalid marketplace schema from URL … expected object, received string` | Missing `.git` suffix on the marketplace URL. |
| `/pm-expert:ask-pm` not found | Plugin not installed or not reloaded — `/plugin install pm-expert@dotstat-ai`, then `/reload-plugins`. |
| Only `/pm-expert` shows in the slash menu, not the skills | Expected: skills appear under the plugin namespace, and the knowledge skill shares the plugin's name. Ask for the job in plain language and the right skill loads. |
| A `glab` call fails with a JSON parse error | `glab` printed its "Update available" banner to stderr. The skills redirect with `2>/dev/null`; do the same in ad-hoc commands. |
| `glab issue create` rejects a label | The label doesn't exist on that project. Verify with `glab api "projects/<path>/labels?per_page=100"`. Watch the exact spellings — `t::techn. design` is abbreviated with a full stop, and `s::scheduled backlog` / `Sec. severity::critical` / `Sec. severity::high` were **renamed to drop stray spaces**, so anything still using `s:: scheduled backlog` or `Sec. severity:: critical` will fail. |
| A triage or release draft seems to have missed tickets | Pagination. Group issue queries must use `per_page=100` and follow further pages — this has caused real misses. Ask it to state how many tickets and pages it read. |
| It won't apply a label or close a ticket | By design — it's advisory. Take the proposed list to `create-ticket`, or do it yourself. |
