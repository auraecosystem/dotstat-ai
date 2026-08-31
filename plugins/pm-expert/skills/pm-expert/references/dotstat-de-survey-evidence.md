# Data Explorer user evidence — the pop-up survey, 2024 and 2025

The **pop-up survey** is one of the five feedback sources in the User feedback flow
([[dotstat-user-research-cycle]] §2). This file holds what two waves of it actually *found* — the
evidence layer, as opposed to the machinery that collects it.

**Source:** `Data_Explorer_user_survey.xlsx` (sheet `Form1`), analysed per column across two waves.
**Base sizes: 2024 n=311, 2025 n=254** (full samples unless a column notes otherwise).

Related: [[dotstat-product-landscape]] §2b (the researched personas this evidence sits beside),
[[pm-craft]] §3b (how evidence ranks), [[pm-sources-map]] (where the source file lives).

---

## 0. Read this before quoting a number

The survey is genuinely useful, and it is easy to over-claim from. Five guardrails, all
load-bearing:

1. **⚠️ The NPS scale is 1–10, not the canonical 0–10.** Promoters 9–10 / Passives 7–8 /
   Detractors 1–6 were applied. Track it **internally over time**; **never benchmark it against an
   external 0–10 NPS figure.**
2. **⚠️ The headline NPS move is not statistically significant.** −4 → +5 sits within roughly ±5 SE
   per wave (z ≈ 1.15, p ≈ 0.25) — **directional, not proven**. A third wave would settle it. Do
   not report "NPS improved" as a fact.
3. **⚠️ Answer options were redesigned between waves** for **visit frequency (B)**, **features used
   (G)** and **how-did-you-hear (M)**. G is the worst: the option list was rebuilt 10 → 14 and
   passive "View" actions were added, so average selections rose 2.30 → 3.03 as a **menu-length
   artefact, not deeper engagement**. Most raw G deltas are unreliable. Purpose (C), task success
   (K), affiliation (N) and expertise (O) *are* cleanly comparable.
4. **⚠️ A composition shift confounds the topline.** Students grew +9.3 pt to become the largest
   group, and students sit ~15 NPS points above average — so part of any topline lift is **who
   answered**, not what improved.
5. **Respondent share is not traffic.** Pop-up self-selection throughout; free-text columns are
   themed on English keywords, which undercounts the FR/ES/ZH/JA/KO answers.

**Rule of thumb:** use this evidence to choose *what to work on*, not to claim *that things got
better*.

---

## 1. The one-line finding

> **Users love the DATA and struggle with the PLATFORM.** Promoters praise the content
> (authoritative, comprehensive, cross-country, up to date); detractors criticise the tool (can't
> find data, slow, worse than the old site). **The data is the moat; UX is the ceiling.**

---

## 2. Task success — the KPI to adopt

Column K, *"Did you find the information you were looking for?"* — stable options, everyone
answers, cleanly comparable. **The best task-success KPI the product has.**

| Outcome | 2024 | 2025 | NPS 2024 | NPS 2025 |
|---|---|---|---|---|
| Found everything | 36.3% | 36.2% | +35 | +23 |
| Found part | 43.7% | 48.8% | +1 | +9 |
| Found nothing | 19.9% | **15.0%** | −85 | −53 |

- **The win:** outright failure fell ~5 pt.
- **The problem:** *full* success is **stuck at ~36%** — leavers moved into "found part", not
  "found everything". **Roughly two-thirds never get everything they came for.**
- **Findability is the dominant NPS driver** — a 100+ point spread between finding everything and
  finding nothing. The topline NPS lift is largely the "found nothing" group shrinking and
  de-escalating (−85 → −53), not fans becoming fonder.
- "Found everything" actually **cooled** (+35 → +23): UX friction nags even successful users.

**What this supports:**

- Adopt **"found everything"** as a standing task-completion KPI, cross-tabbed by purpose (C),
  frequency (B), affiliation (N) and expertise (O).
- The **highest-leverage play is the "found part" half** (~49% of respondents, only +9 NPS).
  Moving them to "found everything" is worth more than chasing the residual failures.

---

## 3. The finding that should shape prioritisation: two unhappy segments, two different fixes

From expertise (O) and affiliation (N), pooled across both waves:

| Segment | n | NPS | Found everything | Found nothing | Diagnosis |
|---|---|---|---|---|---|
| **Statistics** | 108 | **−23** | **44%** (best) | 10% | **Workflow failure** — they *find* the data and dislike the experience |
| **Policy** | 38 | −13 | 26% | **32%** (worst) | **Discovery failure** — they cannot find it |
| Economics | 202 | +6 | 32% | 19% | mixed |
| Public sector | 117 | **−14** | 32% | 23% | worst-served affiliation |
| Student | 131 | +15 | 31% | 11% | happiest, least demanding |

**Two consequences a PM should state out loud:**

- **You cannot lift NPS with one lever.** Discovery work (browse tree, search, migration
  crosswalks) rescues Policy and public sector. Workflow and power features (saved queries,
  one-click pivot, clean exports, API) rescue Statisticians. Shipping only one leaves half the
  problem standing.
- **⚠️ The users who fund and justify the platform are served worst.** Public sector and
  statisticians are the closest proxy for the **NSO / SIS-CC co-investor community**, and they show
  the lowest NPS and the highest failure rate. Meanwhile students — the happiest and least
  demanding group — are growing fastest and flattering the topline. Any "satisfaction is improving"
  narrative should be checked against this split before it reaches governance.

---

## 4. Why "we are missing data" is usually the wrong read

Column L is answered **only** by respondents who chose "found nothing" — a precise census of
failure cases (n ≈ 84 across both waves). Sorted by *mode* rather than by subject:

| Failure mode | Example | What it actually means |
|---|---|---|
| **Migration / "disappeared" data** (largest) | AMNE, TiVA, MNE survey, Country Risk Classifications; "new table doesn't match old" | The data **exists** — a findability and crosswalk problem |
| **Functional / selection limits** | "interface only allows one country" (COFOG); multi-region combinations | The selector cannot express the query (one user scored 7 on NPS *and still failed*) |
| **Reliability failures** | "data did not upload, waste of time" | An availability or performance bug, counted by the user as "not found" |
| **Scope mismatch** | Index of Economic Freedom; Russian GDP | Genuinely off-platform — no action |
| **Pure search failure** | "a simple search did not provide them" | Search-engine shortfall |

> **Most "couldn't find the data" reports are not coverage gaps.** Reading column L as a coverage
> backlog would ship the wrong thing entirely. The fixes are discovery, migration crosswalks,
> multi-country selection and reliability.

**Named ticket candidates from the census:** an old→new crosswalk and discoverability for
**AMNE / TiVA / MNE survey** and **Country Risk Classifications**; removing the **single
reference-area limit** on COFOG-type multi-country pulls.

---

## 5. The user-written competitive backlog

Column J asks what users like on *other* data sites — roughly 100 substantive answers per wave, in
effect a backlog written by users. Ranked by how often it recurs:

1. **Browse-by-subject discovery** — a Eurostat-style navigation **tree**, plus "a list of all
   datasets". The #1 ask.
2. **A genuinely good search engine** — the top theme in 2025; "maddening", "you need the code in
   advance".
3. **One-click table manipulation** — drag-and-drop layout, pivot rows↔columns.
4. **Save / replicate a query or preset** — recurs independently in columns F, I *and* J.
5. **A country selector** that aggregates all of a country's data, or selects all OECD in one click.
6. **Clearer inline labels and machine-readable metadata in downloads.**
7. **API improvements** — higher rate limits, better documentation and examples.

Most-named platforms: **Eurostat** (hierarchical tree, drag-and-drop layout), **World Bank WDI**
(finding known indicators, coverage), **the old OECD.Stat** (clear labels, drag-and-drop pivot,
save/replicate tables), and — rising in 2025 — **national statistical offices** (KOSIS, Statistics
Sweden, US Census, Statistics Norway). The benchmark set broadening toward NSOs means the UX bar
users hold the product to is **rising**.

---

## 6. Other columns worth knowing

- **Design dislikes (I)** — answered by **promoters too**, so it is the fix-list for people who
  already like the product. **Findability rose sharply (12.8 → 20.4 per 100 respondents)** and
  reaches fans; **old-site regret collapsed and speed eased** (real wins). Two actionable clusters:
  dimension/filter selection UX ("too much disaggregation with no guidance", "can't tell what's
  selected", "select all OECD in one click") and the **table→export path** (skip the heavy
  on-screen table, non-dumped CSV, shape Excel before download, pre-sorted countries).
- **Reason for score (F)** — findability/search is the persistent #1 theme, flat as a rate but
  softening in tone from dealbreaker to papercut; the failure mode is discovery *without knowing
  the indicator code*. **Improved:** download/export (−64% of mentions), speed (~halved),
  visualisation, old-site regret. **New in 2025:** API rate limits, mobile.
- **Features used (G)** — a **download-first tool**: Excel and CSV lead in both years. The one
  clean signal is that **Developer API usage grew 8.4% → 12.6%**, which pairs with the API
  rate-limit complaints in F and J. Sharing is **underused and flat** (~9–13%). Accessibility and
  language switching grew off a small base. Everything else in G is confounded — see §0.
- **Purpose (C)** — the audience tilted ~11 pt **away from professional/policy toward
  academic/education**; coursework nearly tripled and academic research became the #1 purpose.
- **Acquisition (M)** — small base (62 / 38), but **search plus OECD's own site dominate
  discovery** (~60–66% combined), and search is growing. Word-of-mouth and third-party referral are
  minimal, echoing the underused Share features in G. Dataset-page SEO and deep-linking from OECD
  publications are the ownable levers.

---

## 7. How this lines up with the personas

The researched personas ([[dotstat-product-landscape]] §2b) and this survey describe the same
population from two directions, and they largely agree:

| Persona | Survey counterpart | Fit |
|---|---|---|
| **Juliette** (student, casual) | Students — now the **largest** group (28.3%) and the happiest (NPS +15) | Strong. Her growth is real, and it is what flatters the topline. |
| **Randy** (policy analyst / journalist) | Policy — **worst retrieval** (32% found nothing), NPS −13 | Strong, and sharper than the card: his provenance focus sits on top of a **discovery** problem. |
| **Marie** (data scientist, API-first) | The growing Developer-API segment (8.4% → 12.6%) | Strong, and growing. |

⚠️ **The gap: there is no persona for the statistician / NSO user.** That segment has the *best*
retrieval and the *worst* NPS (−23), is the closest proxy for the SIS-CC co-investor community, and
its problem — **workflow, not discovery** — is not represented by any of the three cards. Treat this
as a live discovery gap; it is the most consequential audience the persona set does not cover, and
it overlaps the DLM producer roles that also lack researched personas
([[dotstat-product-landscape]] §3).

---

## 8. Using this file

- **Cite it for user-side evidence below the tier order** ([[pm-craft]] §3b). It is the strongest
  *user* evidence available, alongside requester-label demand breadth, which is the strongest
  *organisation* evidence. They answer different questions — use both, and say which.
- **Quote the segment split, not the topline**, whenever a recommendation touches satisfaction.
- **Respect §0 every time.** If a claim rests on the NPS delta, the frequency scale or the feature
  list, say it is directional and say why.
- This analysis covers the **2024 and 2025 waves only**. Before treating a number as current, check
  whether a newer wave exists.
