# User research — the User-Centred Design cycle and the User Feedback flow

Two team diagrams define how user input reaches the product: the **User-Centred Design (UCD)
cycle** (the loop the product runs on) and the **User feedback flow** (the machinery that collects
and turns raw feedback into artefacts). Both are owned by the **UTF — User research TaskForce**.

This file is a faithful transcription of those diagrams plus the mapping onto the delivery process.
Where something is an inference rather than something the diagram states, it is marked
*(inferred)*.

Related: [[dotstat-product-process]] (the `pm::` activity labels these cycles are labelled with),
[[pm-craft]] (§5 discovery), [[dotstat-product-landscape]] (the personas this research produces),
[[pm-sources-map]].

---

## 1. The User-Centred Design cycle

```
UTF ──▶ Research ──▶ Concept ──▶ ┌──────────────────────────┐ ──▶ UTF
 ▲                  (personas,   │  Design ⇄ Test ⇄ Develop  │      │
 │                   journeys,   └──────────────────────────┘      │
 │                   database)              ▲                      │
 └──────────────────────────────────────────┴──────────────────────┘
        ······ Support ······ Measure ······ Comms ······
                    (continuous, underneath everything)
```

The UTF sits at **both ends**: it feeds the cycle and it receives what comes out. Design, Test and
Develop form an **inner loop** — they iterate among themselves rather than running once in
sequence — and the whole cycle **returns to Research**.

### Research

*User survey · Feedback from form · User interviews · User testing · Direct feedback · Focus
groups · Workshops*

### → hand-off artefacts → Concept

**User personas · User journeys · User database**

These three are the contract between Research and Concept. A Concept-stage argument that doesn't
rest on one of them is unevidenced.

### Concept

*Analysis feedback · Define problem · Brainstorm ideas · **User stories** · Analyse user impact ·
Prioritize patterns*

Note where **user stories** are written: in **Concept**, after the problem is defined and before
design begins. This matches the PO "Implement" DoD — the PM defines and describes the functional
specifications. "Prioritize patterns" is the step that turns many pieces of feedback into a ranked
few; it is the natural home for the demand-breadth counting described in [[pm-craft]] §3.

### Design

*Ideate solutions · Mock-ups · Interactive prototypes*

### Test

*Stakeholders feedback · Developers feedback · User interviews · Usability test · User micro
surveys*

Testing here is **not** QA. It validates the design with stakeholders, developers and users before
and during build. The `s::qa` step in the delivery process is a different, later gate
([[dotstat-product-process]] §2) — don't conflate them.

### Develop

*Prioritize enhancements · Implement the solution · Quality assurance testing*

### The continuous band: Support · Measure · Comms

Running underneath the whole cycle, with **Measure** carrying:

*Product dashboards · Product analytics · User satisfaction · Performance · Usage metrics*

These are the evidence that closes the loop back to Research.

---

## 2. The User feedback flow

How raw feedback becomes an artefact. Left edge: **feedback sources**. Right edge: **drive
continuous improvements**. Bottom right: **users' added value definition**.

```mermaid
flowchart LR
  subgraph SRC["Feedback sources"]
    S1["Feedback form"]
    S2["Pop-up survey"]
    S3["OECD Contact Accounts"]
    S4["Live testing"]
    S5["Twitter"]
  end

  SRC -->|"if reply"| SURVEY["User survey<br/>(Microsoft Forms)"]
  SURVEY -->|"if takes RDV (Doodle)"| INTERVIEW["One-on-One interview<br/>(Recordings)<br/>• User testing<br/>• Meet us"]
  SRC --> EPIC["Monthly user feedback epic<br/>(GitLab)"]

  SURVEY --> DB["User database<br/>(Excel)"]
  DB --> DASH["User dashboard<br/>(Power-BI)"]
  DASH --> AUD["Audience profile"]
  DASH --> KPI["KPIs"]
  GA["Google Analytics"] --> KPI
  AUD --> PERSONAS["User personas<br/>(PDF)"]
  INTERVIEW --> PERSONAS
  EPIC --> WORKSHOP["Design workshop<br/>(Figma / PPT / Miro)"]
```

### The tool chain, stage by stage

| Stage | Tool | Notes |
|---|---|---|
| Feedback sources | Feedback form, Pop-up survey, OECD Contact Accounts, Live testing, Twitter | Five channels, all feeding the same funnel |
| User survey | **Microsoft Forms** | Reached only **if the user replies** |
| One-on-One interview | **Recordings** | Reached only **if the user books a slot (Doodle)**. Two formats: **User testing** and **Meet us** |
| User database | **Excel** | The accumulating record of users and their input |
| User dashboard | **Power-BI** | Built on the database |
| Audience profile / KPIs | — | Both derived from the dashboard; **Google Analytics** feeds KPIs directly |
| User personas | **PDF** — current set drafted on `dotstatsuite-documentation#203` | Fed by the audience profile **and** by the interviews — quantitative shape plus qualitative depth. The three current personas are summarised in [[dotstat-product-landscape]] §2b |
| Monthly user feedback epic | **GitLab** | Fed straight from the feedback sources, bypassing the survey funnel |
| Design workshop | **Figma / PPT / Miro** | Fed by the monthly epic |

### Two things worth reading carefully

**The funnel narrows twice, conditionally.** Feedback → survey happens only *if reply*; survey →
interview only *if the user books*. So the interview pool is a self-selected subset of a
self-selected subset. Treat interview findings as depth, not as representative sampling, and say so
when citing them in a prioritisation argument *(inferred from the diagram's conditions)*.

**The Monthly user feedback epic is the bridge into delivery.** It is the one node on this diagram
that lives in **GitLab**, and it takes its input directly from the feedback sources rather than
from the survey chain. That makes it the join between the feedback flow and everything in
[[dotstat-product-process]] — the place where feedback becomes trackable work and can acquire the
`t::`/`s::`/requester labels. When someone asks "where did this ticket come from?", the monthly
epic is the answer for feedback-driven work.

---

## 3. How the two diagrams line up with the `pm::` labels

The `pm::` activity labels ([[dotstat-product-process]] §4, [[dotstat-label-taxonomy]]) are the
UCD cycle expressed as GitLab labels:

| UCD stage | `pm::` label | GitLab description |
|---|---|---|
| **Research** | `pm::Understand the users` | "Build a deep understanding of user needs, goals, and pain points through data, feedback, and market trends to inform product decisions." |
| **Concept + Design** | `pm::Design solutions` | "Generate creative ideas to solve the problem with the creation of tangible solutions to test with users." |
| **Test** | `pm::Test and Iterate` | "Validate the design by gathering feedback and improving it." |
| **Develop** | `pm::Manage` | "PM activities part of the software delivery lifecycle (SDLC)." |
| **Comms** (+ release) | `pm::5.Release and Communicate` | "Perform basic functional testing, ensure non-regressions, document updates, prepare communication materials, and publish reports for each release." — the "communication materials" are concretely the **SIS-CC Mailchimp newsletter**, the changelog entry and, where deployer action is needed, the mandatory operation changelog ([[dotstat-roadmap-and-releases]] §4) |
| **Measure / Support** | `pm::6.Monitor and Improve` | "Continuously optimize the product based on user feedback." |

This mapping **resolves the numbering puzzle**: the six activities are an ordered 1–6 lifecycle
matching the UCD cycle, and only the last two ever received a numeric prefix in GitLab. The
ordering is therefore not a guess — but the labels `pm::1.…` through `pm::4.…` still **do not
exist**, so never write them. Use the exact strings in the table.

The **"PM - Activities (new)"** board (`9651710`) shows five of the six as lists — everything
except `pm::6.Monitor and Improve`.

---

## 4. What this means for PM work

- **Personas and journeys are real artefacts with a supply chain**, not something to invent in a
  ticket. Personas are a PDF built from the Power-BI audience profile plus interview recordings.
  Before writing "as a methodology adviser…", check whether a persona already defines that user —
  and if the request implies a persona nobody has researched, that gap *is* the finding.
- **The Research → Concept hand-off is a checklist.** Personas, journeys, database. If a Concept
  activity (defining the problem, writing user stories, prioritising patterns) is happening without
  them, name what's missing.
- **"We should ask users" has seven concrete forms here** — survey, feedback form, interview, user
  testing, direct feedback, focus group, workshop — with real tooling behind each. Recommend the
  specific one, not the generic instruction.
- **Test ≠ QA.** UCD "Test" validates the design with stakeholders, developers and users; `s::qa`
  is user acceptance against written criteria on implemented code. Both exist; they are different
  gates with different owners.
- **Measure is continuous, not a post-release step.** Product dashboards, product analytics, user
  satisfaction, performance and usage metrics run underneath the whole cycle and are what feeds the
  next Research turn.
- **The loop closes.** Design → Test → Develop iterate, then the cycle returns to Research through
  the UTF. A recommendation that ends at "ship it" has stopped one stage early.
