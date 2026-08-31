---
name: release-communication
description: >-
  Draft .Stat Suite release and milestone communication from live GitLab data — the **SIS-CC
  release newsletter** (the Mailchimp email the PM team sends to opted-in subscribers, covering one
  release or grouping several), changelog entries in the documented format (milestone header,
  outcome-level milestone summary, per-component semver sections), release notes and upgrade
  guidance for implementing organisations, milestone status summaries, and "what shipped and why it
  matters" write-ups for stakeholders. Grounded in the release & maintenance policy (milestone vs
  component releases, alphabetical milestone codenames, the 9-month maintenance window) and the
  flight planner's roadmap contract, so timing is never presented as a commitment. Use when asked
  to write a newsletter, release notes, a changelog entry, a milestone summary, upgrade guidance,
  or a stakeholder update about what was delivered. Advisory: it drafts, it does not send or
  publish.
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
| **Which artefact?** | **Newsletter** (§6 — the Mailchimp email, the team's main outward channel), **changelog** entry (§2), **release notes** for deployers (§3), or a **stakeholder/governance summary** (§4). They have different structures and registers; don't produce one when asked for another. |
| **Milestone release or component release?** | Two different things. A milestone bundles everything into one alphabetically-named tag deployed as a synchronised package; a component release ships one service under semver, deployable independently between milestones. |
| **Which stack?** | JavaScript (DE, Data Viewer, DLM, search, share, urlShortener, config, proxy) and .Net (CORE: SDMX/NSI, transfer, auth-management) release **separately**. Keep them as separate sections — a newsletter may cover several, but never merge two releases into one narrative. |
| **One release or several?** | A newsletter edition covers **one release or groups several** (the July 2026 edition carried JavaScript `gravity`, .NET `kiwi` **and** two DLM Excel Add-in versions). Ask which. |
| **Has this codename been announced before?** | Under continuous delivery **one milestone yields several releases**, so the same codename can headline more than one edition. Check the previous editions and the changelog before writing the intro — see §6b. |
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

## 6. The SIS-CC release newsletter (Mailchimp)

The team's main outward release channel: an email sent by the PM team via **Mailchimp**, from
**SIS-CC `<newsletter@siscc.org>`**, to subscribers who opted in via the website. Subject line
shape: **"The .Stat Suite Releases - <Month Year>"**.

**An edition covers one release or groups several.** The July 2026 edition carried three: the
JavaScript release `gravity`, the .NET release `kiwi`, and two DLM Excel Add-in versions
(v3.5.5 and v3.6.2). Ask which releases the edition should cover before drafting.

### Anatomy of an edition

```
.Stat Suite Releases - <Month Year>            ← title

In this edition                                 ← linked contents list, one line per release
  New JavaScript release <codename>
  New .NET release <codename>
  New DLM Excel Add-in <version>

── per release ────────────────────────────────
New JavaScript release '<codename>'             ← section heading, codename in quotes
  Opening: "We are pleased to announce…"
  Teaser paragraph: names 3-5 highlights inline-linked, ending "and so much more..."

  <Themed sub-section>                          ← e.g. "New in DLM: …", "New in DE filters"
    Feature name (bold)
    What it does, in the user's terms
    • bullet list of the options/behaviours
    Documentation ←link

  Additional highlights in this release         ← smaller items, one bullet each + Documentation
  Bug fixes                                     ← plain bullet list, plain language

── footer ─────────────────────────────────────
.Stat Suite changelog ←link
Read our previous newsletter editions ←links
Copyright © <year> OECD · opt-in notice · update preferences / unsubscribe
```

### Per-stack specifics

- **JavaScript edition section** — organised by *application area* (DLM, DE, Data Explorer/Viewer
  integration), each with a themed heading. Screenshots are used heavily, with the new UI element
  circled or highlighted.
- **.NET edition section** — opens by **listing the component versions** it bundles, e.g.
  *"including get-data v2.0.1, core-transfer v18.2.0, data-access v33.0.0"*. If the release
  requires deployer action, it carries a prominent callout immediately after: *"**Mandatory
  operational changes** are necessary ahead of deployment, make sure to carefully read through the
  **mandatory operation changelog**"* — linked. **Never omit this when a `SemVer::major` change is
  in the release.**
- **Excel Add-in section** — "Latest DLM Excel Add-in releases", plain semver versions, split into
  **New Features** and **Bug fixes**.

### The register — this is the craft

The newsletter voice is warm, first-person plural, and relentlessly translated into user benefit.
Model it on the real thing:

- *"We are pleased to announce the release of JavaScript **Gravity**, introducing many new
  enhancements of our beloved .Stat Suite front-end applications!"*
- The best single example of the house style, on a purely internal refactor:
  > *"The DLM now removes the extra delete/cleanup-mappingsets call during dataflow deletion. It
  > sounds very "technical" to many of you I guess, but what this means for users is: a simpler
  > deletion flow with fewer backend calls; a reduced risk of deadlock errors from duplicate
  > cleanup actions."*

  **Every technical change gets a "what this means for users" translation.** If you cannot write
  one, that item probably belongs in the changelog, not the newsletter.
- Feature bullets are **capability-first**: "You can now quickly focus your work in the DLM with the
  new filter by data availability option…"
- **Credit contributors by name and link them**: *"New Chinese language available as DE interface
  language. (Thanks to FAO for their code contribution)"*, *"Support PostgreSql database with the
  Get-Data API — Thanks to CBS for their code contribution"*. This is the consortium model made
  visible; never drop a contribution credit. Source it from the requester/contributor labels and
  the MR authorship, and **verify before crediting** — miscrediting an organisation is worse than
  omitting the line.
- **Every substantive feature carries a `Documentation` link.** An item with no documentation link
  is a flag: either the docs are missing (the Dev DoD says the feature must be documented) or the
  link wasn't gathered.
- Bug fixes are listed plainly, in the user's words, no ticket numbers.

### 6b. The same codename announced more than once

**A milestone is not one release.** The team works in **continuous delivery**: components ship as
they become ready, so a single milestone codename can headline several editions over months. Real
example — `kiwi` was announced in July 2026 ("a new version of all services except the
sdmxri-nsi-ws") and again in August 2026 ("a new version of all Core services, including the
sdmxri-nsi-ws"). Both are legitimately "a new major kiwi release".

This is the easiest way to write something misleading, in two opposite directions:

- **Don't imply completion.** "Kiwi is now complete", "the final piece", "the Kiwi upgrade is
  done" — unless the team has actually said so. Under continuous delivery there may well be
  another delivery under the same milestone, and deployers who read "complete" will plan around a
  finish line that doesn't exist.
- **Don't imply repetition either.** Readers who acted on the earlier edition need to know
  immediately what is *new this time*, or they will assume they already have it and skip the
  upgrade — including its mandatory steps.

So, when a codename returns:

1. **Say what is new in this delivery**, explicitly and early — name the components that were not
   in the previous one.
2. **Frame it as "a new major \<codename\> release"**, not as the completion of anything.
3. **State the delivery model once**, so the repetition reads as intentional. Something like: *"In
   line with our continuous delivery approach, Core services are released as they become ready
   rather than waiting for a single cut-off — so this may not be the last delivery under the
   \<codename\> milestone."*
4. **Do not promise the next one.** "May" and "expected", never a date or a commitment — the
   flight planner's roadmap contract applies to newsletters too (§5).

The same logic applies to a **patch release on an older milestone** shipping alongside a newer
one. Backported fixes will appear in **both** changelog entries, so an edition covering both must
say who each section is for — otherwise the duplication reads as an error. Lead the older
milestone's section with its audience: *"Staying on \<older codename\>? These fixes are available
to you without upgrading."*

### Drafting an edition

1. Confirm which releases the edition covers, and their exact codenames/versions from the live
   milestone list (§1) — never invent a codename. Check whether any codename has headlined a
   previous edition (§6b).
2. Pull each release's tickets (§1), paginated. **Diff the sections against each other** — when an
   edition covers a new release and a patch on an older milestone, backported items appear in
   both, and each section must say who it is for.
3. Sort each release's items into: headline features (get a themed sub-section), additional
   highlights (one bullet), bug fixes (one line), and *not newsworthy* (changelog only).
4. Write a "what this means for users" line for every headline and highlight item.
5. Gather the documentation link for each — flag any you can't find.
6. Identify contributor credits and mandatory operational changes.
7. Draft the teaser paragraph **last** — it names 3-5 of the highlights you actually wrote.

### What this skill does not do

**It drafts; it does not send.** Loading the copy into Mailchimp, choosing the audience segment and
hitting send are human acts against a real subscriber list — outside this skill entirely. Deliver
the copy plus a list of the assets a human still needs to supply: **screenshots** (with the new
element highlighted, as the house style does) and any links you could not resolve.

---

## 7. Output and hand-off

Produce the draft in the requested format, ready to use — plus:

- **Coverage note** — which milestone/tickets you read, how many, how many pages. Flag anything you
  couldn't resolve (moved tickets, ambiguous scope).
- **Items needing a human decision** — anything where you couldn't tell whether a change is
  user-visible, or whether something counts as breaking.
- **Assets a human must supply** — for a newsletter: screenshots (with the new element
  highlighted), and any `Documentation` link you could not resolve.
- **Where it goes** — the changelog lives in `dotstatsuite-documentation` (`content/changelog/`,
  published at https://sis-cc.gitlab.io/dotstatsuite-documentation/changelog/); the newsletter goes
  into Mailchimp, sent as SIS-CC to the opted-in subscriber list.

**Do not publish or send.** Committing documentation, posting to GitLab, and sending the newsletter
to the subscriber list are outward-facing acts — show the draft and let a human decide. A
newsletter in particular reaches an external audience irreversibly; never treat drafting it as
authorisation to send it. If the draft should land as a documentation change, hand off to
**`dotstat-workflow`**'s `create-mr`. If the release run itself is what's needed (tags, pipelines,
GitLab releases, milestone wrap-up), that is `dotstat-workflow`'s **`backend-release`** skill —
this skill writes the words, that one runs the release.

**No AI attribution** anywhere in published text.

## Availability

Ships in the **`pm-expert`** plugin (`dotstat-ai` marketplace, `dotstatsuite-ai-toolkit`).

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install pm-expert@dotstat-ai
```
