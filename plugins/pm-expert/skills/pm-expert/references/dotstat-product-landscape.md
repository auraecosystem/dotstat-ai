# The product landscape — what the .Stat Suite is, who it's for, and where a ticket belongs

Authoritative source: **Product overview** —
https://sis-cc.gitlab.io/dotstatsuite-documentation/about/product-overview/ (local:
`dotstatsuite-documentation/content/about/product overview.md`). For anything SDMX-technical,
defer to the **`sdmx-expert`** plugin rather than paraphrasing here.

Related: [[dotstat-roadmap-and-releases]] (how these ship), [[dotstat-label-taxonomy]] (requester
labels = the stakeholder map).

---

## 1. Three modules

| Module | What it is | Stack |
|---|---|---|
| **.Stat Data Explorer (DE)** | "an easy-to-use **front-office web application** … to find, understand and use (share, download) statistical data exposed by SDMX endpoints" | JavaScript |
| **.Stat Data Lifecycle Manager (DLM)** | "an efficient **back-office web application** … to manage data and (structural and reference) metadata stored in SDMX endpoints through their statistical lifecycle (Design, Collect, Process, Disseminate)" | JavaScript |
| **.Stat CORE** | "an **SDMX endpoint (API) implementation** to securely store and retrieve data and (structural and reference) metadata in an MS SQL Server database using SDMX protocols and formats" | .NET/SQL |

The DE/DLM ↔ CORE split *is* the `JavaScript` ↔ `.NET/SQL` board-label split. A ticket that
changes what the user sees **and** what the API returns is genuinely both, and per the Issue
process runs the Dev workflow twice (.NET/SQL first, then JavaScript).

---

## 2. Data Explorer — the front-office product

**Functional vision, in the user's voice:** *"Let me easily access the organisation's statistical
data. Let me find, understand and use the data I need."*

The three data-user needs, which are the natural top-level frame for any DE feature argument:

1. **Find** — "through an efficient well-tuned navigation and search approach"
2. **Understand** — "to make sure that the data found fits the user's needs through appropriate
   data previews and contextual metadata"
3. **Use** — "through downloadable standard formats, APIs or share features"

Main features: faceted search (free-text AND, category browsing, dynamic facets); dataset view
(overview, table, chart, filters, customisations, downloads as CSV/Excel/SDMX, sharing, developer
API, full screen). Plus four cross-cutting qualities the docs call out explicitly: **branding**
(integrate into the organisation's own site, brand/localise), **responsive design**, **fast
response times**, and **high web accessibility**.

> That last one is why `wcag` is a first-class label with its own board (Accessibility Focus
> Group, `9616797`). For DE, accessibility is a stated product quality, not a nice-to-have — a
> useful thing to be able to point at when an accessibility ticket is challenged on priority.

Page structure: landing page (free-text search or browse by configurable concepts) → search
results (browse by content type and indexed concepts, drill-down via dynamic filtering, direct
download) → dataset view (metadata-driven dimension selection, instant preview, table/chart
layout options, downloads, share, Open Data API query generator).

---

## 3. Data Lifecycle Manager — the back-office product

**Functional vision:** *"Let me easily produce the organisation's statistical data. Let me
define, run, automate, control and evaluate the data processes I need."*

The producer's five needs map directly onto the verbs in that sentence: **Define** structures and
processes with guidance, per GSBPM · **Run** processes in non-automatable situations · **Automate**
through scheduled, metadata-driven workflows · **Control** via reports, notifications and
non-automatable validations · **Evaluate** with activity reports and usage/usability statistics.

### The DLM's central product problem, in its own words

This is the most important paragraph in the product overview for a PM, and it should shape how
DLM requirements get written:

> "while functional requirements seem converging across the board in statistical organisations …
> there exists *wide gaps in statistical and data modelling skills* under users, who have
> therefore *diverging levels of needs for guidance, terminology and automation or hiding of more
> advanced choices*. Indeed, methodology advisers (who usually are SDMX experts) need access to
> very advanced data modelling options, while many statisticians, especially in countries with
> lower capacity are more used to mainly dealing with ad-hoc data tables."

So a DLM feature request is rarely "add this control". It is "add this control **at the right
level of guidance for which user**". A DLM spec that doesn't say *which* skill level it serves is
under-specified.

### DLM personas (verbatim from the overview)

statisticians · statistical assistants · data reporters · database managers · data scientists ·
economists/analysts · methodology advisers · release officers.

Note the deliberate range: `pm::Understand the users` work and the `User Research` label exist
because these personas have genuinely different needs. There is an open ticket for **User
personas** (`dotstatsuite-documentation#203`) and an **API users survey**
(`dotstatsuite-documentation#204`) — check their state before commissioning new persona work.

### DLM functional modules and their status

Per the overview: **Model** (SDMX structures — *not implemented yet*) · **Get** (import/transfer/
export with mappings via BIS-FMR; data capture *not implemented yet*) · **Edit** (in the DLM
Excel Add-in: data grid editing, referential metadata editing) · **Calculate** (VTL validations
and calculations — *not implemented yet*) · **Analyse** (*not implemented yet*) · **Disseminate**
(→ Data Explorer) · **Flow** (workflows *not implemented yet*; data embargo implemented) ·
**Script** (task automation — *not implemented yet*) · **Track** (*not implemented yet*).

⚠️ These "not implemented yet" markers are a snapshot of the documentation, not a live status.
Verify against the current release before telling anyone something doesn't exist.

### Framing vocabulary the team uses

- **GSBPM** (Generic Statistical Business Process Model): *specify needs, design, build, collect,
  process, analyse, disseminate, evaluate*. Data processes are the subset dealing with actual
  data: *collect, process, analyse, disseminate*. Quality management and metadata management are
  overarching.
- **"ERP of official statistics"** — the DLM's stated ambition.
- **"Quality Assurance by design"** — the framing for validation, automation, robustness and
  data-integrity work.
- **"Management by exception"** — the stated principle for automated runs: don't notify on
  success, only invite intervention when things go wrong. A useful, already-agreed argument in
  notification-design discussions.
- **Data spaces** — "logically fully separated SDMX endpoints/databases" for the different data
  versions across the production process (test, collected, validated, staging, disseminated). The
  overview stresses: "It is very important that users are always very clear about the data space
  they are currently dealing with."

---

## 4. .Stat CORE — the API product

Built on Eurostat's **NSI Web Service** implementation within the SDMX Reference Infrastructure —
hence the `Eurostat` label ("requires an interaction with Eurostat") and
`nsiws-V10 compatibility`. It stores and retrieves data and attribute values, localisable
structural and referential metadata, process information and user roles/permissions; supports any
OpenID Connect identity provider; and manages separate physical versions of data through multiple
Data Store instances plus a transfer service.

For anything deeper — SDMX artefacts, the REST surface, data spaces, PIT/embargo, permissions —
**consult the `sdmx-expert` agent or skill.** Don't re-derive SDMX semantics here.

---

## 5. Repo → product routing (for filing tickets)

| Repo | Belongs to | Board label |
|---|---|---|
| `dotstatsuite-data-explorer` | DE | `JavaScript` |
| `dotstatsuite-data-viewer`, `dotstatsuite-d3-charts`, `dotstatsuite-components`, `dotstatsuite-visions` | DE/shared front-end | `JavaScript` |
| `dotstatsuite-data-lifecycle-manager` | DLM | `JavaScript` |
| `dotstatsuite-excel-addin` | DLM Excel Add-in | `JavaScript` |
| `dotstatsuite-sdmx-faceted-search`, `dotstatsuite-share`, `dotstatsuite-url-shortener`, `dotstatsuite-sdmxjs` | DE supporting services | `JavaScript` |
| `dotstatsuite-core-getdata`, `dotstatsuite-core-transfer`, `dotstatsuite-core-sdmxri-nsi-ws`, `dotstatsuite-core-auth-management`, `dotstatsuite-core-data-access`, `dotstatsuite-core-common` | CORE | `.NET/SQL` |
| `dotstatsuite-config-data`, `dotstatsuite-core-config`, `dotstatsuite-docker-compose`, `dotstatsuite-kube-core-rp` | configuration & deployment | depends on the change |
| `dotstatsuite-documentation` | docs | often neither; `t::documentation` |
| `dotstatsuite-quality-assurance` | QA, process, issue templates, shared AI guidance | usually `t::DevSecOps` |
| `dotstatsuite-ai-toolkit` | this toolkit — Claude Code plugins | `AI` |

When the right repo is genuinely unclear, the Report-an-issue guidance says pick the simplest
relevant one: `dotstatsuite-data-explorer`, `dotstatsuite-data-lifecycle-manager` or
`dotstatsuite-core-common`. Cross-repo work = **one ticket per repo, all cross-referenced**.

---

## 6. Stakeholders and governance

- **SIS-CC** — the consortium behind the Suite. Its **Management Level Group (MLG)** votes the
  **priority roadmap** — each year, or every two years. The `MLG`-labelled set of work items *is*
  that roadmap. It is not the team's to re-rank, and it sits below Support and blocking bugs in
  the SDLC order of precedence — see [[pm-craft]] §3 and [[dotstat-roadmap-and-releases]] §1.
- **Member organisations** — the requester labels in [[dotstat-label-taxonomy]] are the live
  stakeholder map: national statistical offices (ABS, BFS, CBS, INE Chile, INS_TN, SNZ, STATCAN,
  STATEC), international organisations (FAO, ILO, UNICEF, World Bank, OECD, ECFIN), and others
  (NBB, SPC, UKDS, FCSC).
- **OECD** — both a member and the host of a large platform; hence the distinct `OECD request`,
  `OECD platform`, `OECD migration success`, `ECO data platform` and `OECD-PAC` labels.
- **Implementers vs end users** — the flight planner's audience is *implementers* (organisations
  deploying the Suite). Their end users (data users, statisticians) are one step further out.
  Roadmap and release communication is written for implementers; feature rationale is written
  about end users. Keep the two registers distinct.

**The demand-breadth signal.** Because requests are labelled by organisation, "how many member
organisations want this" is directly countable — and it is the most defensible prioritisation
argument available in this product. Use it (see [[pm-craft]] §3).
