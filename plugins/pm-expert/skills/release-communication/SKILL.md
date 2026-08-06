---
name: release-communication
description: >-
  Draft .Stat Suite release and milestone communication from live GitLab data — changelog entries
  in the documented format (milestone header, outcome-level milestone summary, per-component
  semver sections), release notes and upgrade guidance for implementing organisations, milestone
  status summaries, and "what shipped and why it matters" write-ups for stakeholders. Grounded in
  the release & maintenance policy (milestone vs component releases, alphabetical milestone
  codenames, the 9-month maintenance window) and the flight planner's roadmap contract, so timing
  is never presented as a commitment. Use when asked to write release notes, a changelog entry, a
  milestone summary, upgrade guidance, or a stakeholder update about what was delivered. Advisory:
  it drafts, it does not publish.
---

# Draft .Stat Suite release communication

The audience for release communication is **implementers** — the SIS-CC member organisations that
deploy the Suite and must QA every version themselves. They need to decide whether and when to
upgrade. Write for that decision.

**Ground yourself first:** invoke the **`pm-expert`** skill and read
`references/dotstat-roadmap-and-releases.md` (release modes, milestone naming, the changelog
format, the maintenance window) and `references/pm-craft.md` §6 (audience register).

---

## 0. Establish what you're writing about

| Question | Why it changes the output |
|---|---|
| **Milestone release or component release?** | Two different things. A milestone bundles everything into one alphabetically-named tag deployed as a synchronised package; a component release ships one service under semver, deployable independently between milestones. |
| **Which stack?** | JavaScript (DE, Data Viewer, DLM, search, share, urlShortener, config, proxy) and .Net (CORE: SDMX/NSI, transfer, auth-management) release **separately**. Don't merge them into one narrative. |
| **Which audience?** | Changelog entry, release notes for deployers, a stakeholder/governance summary, or an end-user-facing note. |
| **Shipped or planned?** | Shipped = state it. Planned = the flight planner's rules apply; see §5. |

---

## 1. Pull the real contents

Don't write from recollection of what was worked on.

```sh
# what's in the milestone
glab api "groups/sis-cc/issues?milestone=<url-encoded-title>&per_page=100&state=all" 2>/dev/null

# the milestone itself (state, dates)
glab api "groups/sis-cc/milestones?per_page=60&state=active" 2>/dev/null
glab api "groups/sis-cc/milestones?per_page=60&state=closed" 2>/dev/null
```

⚠️ **Paginate** (`per_page=100`, then `&page=2`, …) — a truncated first page has previously caused
a release run to miss tickets, which in this context means a shipped change going unannounced.

⚠️ Some tickets get **moved** between projects; a moved ticket carries `moved_to_id`. Follow it and
reference the destination work item, not the tombstone.

⚠️ Redirect `glab` stderr before parsing JSON.

For each ticket capture: title, `t::` type, board label, requesting organisation(s), `SemVer::`
label, and — most importantly — **what a user can now do that they couldn't before**. The ticket
title is usually written for the team, not for the audience; expect to rewrite every one.

---

## 2. The changelog format

The release policy gives the canonical shape. Follow it exactly — milestone header with a
**milestone summary** in outcome language, then component releases newest-first beneath:

```txt
## Milestone "electron" - 2025-11-01
|-- Milestone summary
|   - Added download extended options
|   - Introduced new filtering behavior
|   - Resolved API timeout
|
|-- search-service v1.2.2 - 2025-10-17
|   - Fixed regression found in v1.2.1
|
|-- data-explorer v1.3.0 - 2025-10-15
|   - New feature for data download option.
```

**The register of the summary lines is the whole craft here:** user-visible outcomes, one line
each, **no ticket numbers, no component names, no internal vocabulary**. Detail belongs in the
per-component sections. Three to six summary lines is typical — a milestone summary that lists
twenty items has failed to summarise.

Milestone titles follow `dotstatsuiteJS@<codename>` / `dotstatsuiteNET@<codename>` /
`dotstatsuiteExcelAdd-in@<semver>`, codenames advancing alphabetically. **Read the live milestone
list; never invent a codename** — the next one often exists as a bare letter until it is named.

---

## 3. Release notes for implementing organisations

Beyond the changelog, deployers need to decide *whether and when to upgrade*. Cover:

- **What's now possible** — grouped by product (DE / DLM / CORE) and by user job, not by repo.
- **Breaking changes and mandatory updates** — anything labelled `SemVer::major`: "non-backward
  compatibility or mandatory update of a service/app/config once released". Lead with these; they
  are the single most consequential thing on the page. Say what breaks, what must be updated, and
  what the deployer has to do.
- **Configuration or data-space implications** — anything a deploying organisation must change on
  their side.
- **Fixes**, especially any resolving a **blocking** issue (severe risk to stability, security,
  reliability or usability of production).
- **Security** — anything carrying `security` or `Sec. severity::`.
- **Accessibility** (`wcag`) — a stated product quality for Data Explorer and often the reason a
  public-sector deployer upgrades.
- **Which organisations' requests this release satisfies** — from the requester labels. This is
  genuinely valuable to the community: it shows the consortium model working, and it tells an
  organisation their request landed.
- **Maintenance implications** — the policy: the **latest** release is systematically fixed; older
  main releases **under 9 months** get hot-fixes on demand, if affordable; anything **over 9
  months** is outside the maintenance window. If this release moves an older version out of that
  window, say so — that is the strongest honest reason to upgrade.

---

## 4. Stakeholder and governance summaries

For SIS-CC governance (including the `MLG`) and internal stakeholders, lead with outcomes against
intent rather than throughput:

- What the milestone set out to achieve, and whether it did.
- Which member organisations' requests were satisfied (countable from requester labels).
- What moved out of scope and why — the flight planner already says milestone contents can be
  reordered or delayed, so this is expected, not an admission.
- What's next, framed per §5.

Resist ticket counts as a headline metric. "Twenty-three issues closed" answers no stakeholder's
actual question.

---

## 5. Writing about what's *not* shipped yet

The flight planner is explicit: it gives "a better understanding of the foreseen flight stops
[*availability of features*] and their **approximate timing** according to the current **fuel
level** [*resource capacity*] and **Community priorities**", and "the tickets in each milestone can
be subject to change of order or delay."

So, when writing about future work:

- Say **approximate**, and say what the timing depends on (capacity and Community priorities).
- Never publish a milestone date as a commitment.
- Distinguish "in the scheduled backlog" (short-term delivery strategy) from "on the wish list"
  (recorded demand, unscheduled). Conflating them is the fastest way to create a promise you
  didn't intend.
- When someone asks "when will X be available?", check whether it can ship as a **component
  release** — that answer is often weeks rather than months, and it's the one they actually want.

---

## 6. Output and hand-off

Produce the draft in the requested format, ready to use — plus:

- **Coverage note** — which milestone/tickets you read, how many, how many pages. Flag anything you
  couldn't resolve (moved tickets, ambiguous scope).
- **Items needing a human decision** — anything where you couldn't tell whether a change is
  user-visible, or whether something counts as breaking.
- **Where it goes** — the changelog lives in `dotstatsuite-documentation` (`content/changelog/`,
  published at https://sis-cc.gitlab.io/dotstatsuite-documentation/changelog/).

**Do not publish.** Committing documentation, posting to GitLab, or sending to the community are
outward-facing acts — show the draft and let a human decide. If the draft should land as a
documentation change, hand off to **`dotstat-workflow`**'s `create-mr`. If the release run itself
is what's needed (tags, pipelines, GitLab releases, milestone wrap-up), that is
`dotstat-workflow`'s **`backend-release`** skill — this skill writes the words, that one runs the
release.

**No AI attribution** anywhere in published text.

## Availability

Ships in the **`pm-expert`** plugin (`dotstat-ai` marketplace, `dotstatsuite-ai-toolkit`).

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install pm-expert@dotstat-ai
```
