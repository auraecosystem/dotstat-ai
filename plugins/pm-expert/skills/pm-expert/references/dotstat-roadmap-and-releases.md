# Roadmap and releases — the flight planner, the wish list, milestones, and what "released" means

Two authoritative sources:

- **Flight planner** — https://sis-cc.gitlab.io/dotstatsuite-documentation/about/flight-planner/
  (local: `dotstatsuite-documentation/content/about/flight-planner.md`)
- **Release and maintenance policy** —
  https://sis-cc.gitlab.io/dotstatsuite-documentation/about/release-and-maintenance-policy/
  (local: `dotstatsuite-documentation/content/about/release-and-maintenance-policy.md`)

Related: [[dotstat-label-taxonomy]], [[dotstat-product-process]], [[dotstat-product-landscape]].

---

## 1. The flight planner — how the roadmap is communicated

The team's roadmap metaphor, stated verbatim in the docs:

> "This flight planner allows travellers [*implementers*] getting a better understanding of the
> foreseen flight stops [*availability of features*] and their approximate timing according to
> the current fuel level [*resource capacity*] and Community priorities, and so to plan their own
> flight boarding [*deployment strategy*] as best as possible."

Read the bracketed glosses carefully — they define the roadmap's contract with the audience:

- The audience is **implementers** (SIS-CC member organisations deploying the Suite), not end
  users.
- What's promised is **availability of features** with **approximate timing**.
- Timing is explicitly conditioned on **resource capacity** and **Community priorities**.
- The purpose is to let organisations plan their **deployment strategy**.

**PM consequence:** roadmap communication is a *planning aid for deployers*, not a commitment
schedule. The docs say plainly that "the tickets in each milestone can be subject to change of
order or delay". Never present milestone contents as a dated promise — present them as the
current best plan, with the dependency on capacity stated.

### The priority roadmap — `MLG`

**The `MLG`-labelled set *is* the priority roadmap.** These are the priorities **voted by the
SIS-CC Management Level Group each year, or every two years** — the consortium's committed
strategic direction, decided above the delivery team.

Consequences:

- When asked "what's on the roadmap?", the `MLG` set is the answer — not the wish list, and not
  the current milestone.
- It is **not the team's to re-rank.** Surface tensions between MLG items and delivery reality to
  the PM team; don't resolve them by reordering.
- It sits **below Support and blocking bugs** in the SDLC order of precedence ([[pm-craft]] §3).
  Roadmap work yielding to support load or a blocking production bug is the process working as
  designed.
- Because the vote is annual or biennial, **getting something onto the roadmap is a periodic
  opportunity, not a continuous one.** Demand-breadth evidence gathered from the requester labels
  is what an MLG proposal should be built on — see [[dotstat-label-taxonomy]].
- The `2025` / `2026` year tags often correspond to the vote's planning period.

```sh
glab api "groups/sis-cc/issues?labels=MLG&state=opened&per_page=100" 2>/dev/null
```

### The three demand tiers

Distinct from the roadmap: these describe how close a ticket is to being delivered.

| Tier | Where | What it means |
|---|---|---|
| **Wish list** | `wish list` label — [board `9337422`](https://gitlab.com/groups/sis-cc/-/boards/9337422), and the [full list](https://gitlab.com/groups/sis-cc/-/issues?label_name%5B%5D=wish+list&scope=all&sort=weight_desc&state=opened) | "The full list of recorded feature requests and feature enhancements." Unscheduled demand. |
| **Scheduled backlog** | `s::scheduled backlog` — [Milestones board `7061159`](https://gitlab.com/groups/sis-cc/.stat-suite/-/boards/7061159) | "Our short-term delivery strategy for the upcoming evolutions." Each milestone "will be an attempt to produce a .NET/SQL or a JavaScript release." |
| **In progress** | the [Kanban boards](https://gitlab.com/groups/sis-cc/-/boards/834539) | Milestone(s) currently being worked. |

**Ignore issue weight.** The documentation's wish-list link carries `sort=weight_desc`, but
**weight is no longer used in the process** — it is a leftover in the URL, not a live
prioritisation mechanism. Never present the wish list as "prioritised by weight", and don't set
or read weights. Prioritise from the real signals in [[dotstat-label-taxonomy]]: requester
breadth, `MLG`, `P1`/`P2`, security severity, the blocking-issue test, and year tags.

---

## 2. Milestones — naming and meaning

Milestones live at group level: https://gitlab.com/groups/sis-cc/-/milestones

**Naming convention:** `dotstatsuite<STACK>@<codename>`, where the codename **advances
alphabetically** — matching the release policy's statement that releases "are created with tag
names ordered alphabetically".

| Stack | Prefix | Observed series |
|---|---|---|
| JavaScript | `dotstatsuiteJS@` | `baryon` → `causality` → `dirac` → `electron` → `feynman` → `gravity` → `h`… (physics-flavoured) |
| .NET / CORE | `dotstatsuiteNET@` | … `jackfruit` → `kiwi 🥝` → `l`… (fruit-flavoured) |
| Excel Add-in | `dotstatsuiteExcelAdd-in@` | plain semver: `3.3.15`, `3.4.0`, `3.5.5`, `3.6.2` |

Milestones are created ahead of naming: the *next* one often exists as a bare letter (`h`, `l`)
until a codename is chosen. Some historical ones carry a `_to_be_moved` suffix — housekeeping
artefacts, not real releases.

⚠️ **One milestone yields several releases.** Because the team works in continuous delivery,
components ship as they become ready, so the same codename can be released — and announced —
more than once. `kiwi` shipped in July 2026 ("all services except the sdmxri-nsi-ws") and again in
August 2026 ("all Core services, including the sdmxri-nsi-ws"); both changelog entries read "New
**major "kiwi"** release". Never treat a codename as a single dated event, and never describe a
delivery as completing a milestone unless the team says so. Meanwhile the **previous** milestone
can still receive **patch releases** (e.g. `jackfruit` in August 2026), so two milestones are
commonly live at once.

**Do not guess the next codename.** Read the live milestone list; the letter tells you the slot,
the codename is a human choice.

---

## 3. The release policy — two release modes

The policy's stated goal is "reconciling the objectives of frequent delivery of new features,
quick bug fixes and security hotfixes, vs the reduction of fixed cost entailed by quality
assurance of new releases (both on the supply end … and the receiving end — the teams in charge
of quality assuring new versions before any deployment by member organisations)."

That tension is the core of every release-scope conversation: **each release costs the member
organisations QA effort too.**

Releases are made **separately for the JavaScript and .Net stacks**:

- **JavaScript:** Data Explorer, Data Viewer, Data Lifecycle Manager apps, incl. search, share,
  urlShortener, config and proxy components.
- **.Net:** CORE, incl. SDMX (NSI), transfer and authorisation management components.

### Milestone releases (main releases)

Organised with milestones covering "all types of changes, including new features, feature
enhancements, bug fixes, and code refactoring". Once the milestone's goal is reached, the release
is created with an alphabetically-ordered **tag name** (e.g. `release "electron"`), all Docker
images get that tag, and organisations deploy it "as a single package, ensuring all components
are synchronized".

### Component-based releases

"Between milestones, each component (APIs, services and web-applications) can be released and
tracked individually using **semantic versioning**." The stated purpose: move toward continuous
delivery, increase the speed at which refactoring, fixes, enhancements and features reach
testing, enable continuous deployment, and thus *reduce* regression and integration risk while
getting user feedback faster.

Docker images are tagged per component (`search-service v1.2.1`, `data-explorer v1.3.0`), and
organisations can deploy them independently without waiting for the next milestone.

**PM consequence:** "when will this ship?" has two valid answers. Ask which the requester needs —
a component release can be days away while the milestone that bundles it is months out.

---

## 4. How a release is communicated — three channels

| Channel | What it is | Register |
|---|---|---|
| **Changelog** | The structured public record — `dotstatsuite-documentation`, published at https://sis-cc.gitlab.io/dotstatsuite-documentation/changelog/. Format below. | Terse, factual, complete |
| **Newsletter** | The **SIS-CC release newsletter**, sent by the PM team via **Mailchimp** from `newsletter@siscc.org` to opted-in subscribers. Subject: *"The .Stat Suite Releases - \<Month Year\>"*. An edition covers **one release or groups several** (July 2026 carried JavaScript `gravity`, .NET `kiwi`, and two Excel Add-in versions). | Warm, benefit-first, illustrated |
| **Mandatory operation changelog** | A separate document for changes requiring deployer action before upgrading. The newsletter links it prominently whenever a release carries mandatory operational changes — the `SemVer::major` counterpart in comms. | Imperative, specific |

The newsletter is the channel most people actually read, and it is **selective**: an item belongs
in it only if you can write what the change means for users. Everything else goes to the changelog.
Its full anatomy, register and drafting process live in the **`release-communication`** skill.

Previous editions are linked in each newsletter's footer, alongside the changelog — e.g.
*.Stat Suite highlights - April 2026*, covering JavaScript `feynman`, .NET `jackfruit`, and Excel
Add-in v3.4.0. Note the two observed title forms: *"Releases"* and *"highlights"*.

### The changelog format

The policy gives the canonical shape — milestone header with a **milestone summary** in plain
outcome language, then the individual component releases underneath, newest first:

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
|
|-- search-service v1.2.1 - 2025-10-07
|   - Resolved bug in single indexation

## Milestone "dirac" - 2025-09-22
|-- Milestone summary
|   - Revamped DLM UI
|   - Resolved DLM bugs
```

Note the register of the summary lines: **user-visible outcomes, one line each, no ticket
numbers, no component names.** The component sections carry the detail.

---

## 5. Maintenance policy — and what "blocking" means

> "**Blocking** issues found in **all recent main releases (<9 months old)** are hot-fixed on
> demand by an SIS-CC member organisation if affordable, except the last version, which is
> systematically fixed."

So: the **latest** release is always fixed; **older releases under 9 months** get fixes *on
demand* and *if affordable*; anything **over 9 months** is out of maintenance. The policy states
this "requires all software instance operators to regularly upgrade … to make sure no software
older than the above mentioned maintenance period is in production in any organisation at any
point in time."

**Definition of a blocking issue** (verbatim):

> "A blocking issue is any problem that requires immediate attention because it poses a severe
> risk to the stability, security, reliability or usability of the production system, in short,
> to the continuity of operations."

**PM consequence:** "is this blocking?" is a policy question with a defined test, not a severity
vibe. Apply the four criteria — stability, security, reliability, usability of the *production*
system — and the continuity-of-operations framing. A blocking issue in a maintained release
triggers the `Hotfix` path (see [[dotstat-label-taxonomy]]); a non-blocking one waits for the
normal cadence, and saying so early is kinder than implying otherwise.

---

## 6. Questions this reference answers

- *"When will X be available?"* → which stack; is it in a milestone or a component release; what
  does the flight planner say about approximate timing and capacity conditioning.
- *"Should this go in the next milestone?"* → scheduled backlog vs wish list; demand breadth;
  the QA cost the release imposes on member organisations.
- *"Do we hotfix this?"* → the blocking-issue definition + the <9-month maintenance window.
- *"Is this a breaking change?"* → `SemVer::major` semantics: non-backward compatible **or**
  mandatory update once released.
