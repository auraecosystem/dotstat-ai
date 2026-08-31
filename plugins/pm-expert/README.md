# pm-expert

A **product-management expert for the .Stat Suite**, packaged as a Claude Code plugin. It knows
how product work is actually run here — the production cycle and the PO/PM **Definitions of
Done**, the `t::` / `s::` / `pm::` label taxonomies and the boards they drive, the wish list vs
scheduled backlog vs milestones, the **flight-planner** roadmap contract, and the **release &
maintenance policy** — and it applies general PM craft *through* that process rather than instead
of it.

Everything in the knowledge base is quoted from the published documentation
(`dotstatsuite-documentation`), from the canonical issue templates, or verified against live
GitLab state. Where the documentation and the live state disagree, the references say so.

## What's in it

| Component | What it is | When it's used |
|---|---|---|
| **`pm-expert` agent** | An isolated-context PM persona (Read/Grep/Glob/Bash/WebFetch/WebSearch/Skill — read-only against GitLab) | Ask it directly for a grounded, sourced recommendation without spending your main context. Invoke with the Agent tool, or via `/pm-expert:ask-pm`. |
| **`pm-expert` skill** | The knowledge core: `SKILL.md` + eight `references/*.md` | Any agent — including subagents already deep in a task — can invoke it to load PM grounding mid-work. |
| **`shape-request` skill** | Raw request → well-formed, labelled, prioritised work item | Turning an email, complaint, meeting note or idea into something that passes PM review first time. |
| **`triage-backlog` skill** | Cluster, dedupe, count demand, prioritise, propose milestone scope | Grooming the wish list, planning a milestone, analysing demand across member organisations. |
| **`review-spec` skill** | Review a ticket against the literal PO DoDs and the requirements checklist | Before Design or Dev picks it up; when a ticket keeps coming back. |
| **`release-communication` skill** | The SIS-CC Mailchimp newsletter, changelog entries, release notes, milestone and stakeholder summaries | Communicating what shipped, to implementers or governance. |
| **`/pm-expert:ask-pm` command** | A thin entry point: `/pm-expert:ask-pm <question>` | Quick one-off questions. |

> **Namespacing:** Claude Code prefixes everything a plugin contributes with the plugin name. The
> command is invoked as **`/pm-expert:ask-pm`** (there is no bare `/ask-pm`), and because the
> knowledge skill's name equals the plugin name it appears as just **`/pm-expert`** in the slash
> menu. Expected — not a broken install.

> Design note, mirroring `sdmx-expert`: the **skill is the knowledge core** (portable, invokable
> by anyone including subagents); the **agent is the persona** that wraps it for direct Q&A in its
> own context. The four workflow skills are task skills that consume the same core.

## The knowledge base

`skills/pm-expert/references/` — eight files:

| File | Covers |
|---|---|
| `dotstat-product-process.md` | The production cycle, the PO Definitions of Done, the `s::` workflow and `pm::` activity lifecycles, the nine boards, where issues are filed, the issue templates |
| `dotstat-label-taxonomy.md` | Every label family and what applying it commits you to — routing, `t::`, `s::`, `pm::`, priority signals, requester organisations, domain context |
| `dotstat-roadmap-and-releases.md` | Flight planner, **the `MLG` priority roadmap**, the three demand tiers, milestone naming, milestone vs component releases, the changelog format, hotfixes and the 9-month maintenance window |
| `dotstat-product-landscape.md` | DE / DLM / CORE, functional visions, the three **researched data-user personas** (Juliette / Randy / Marie), GSBPM framing, repo→product routing, stakeholders and governance |
| `dotstat-user-research-cycle.md` | The User-Centred Design cycle (Research → Concept → Design ⇄ Test ⇄ Develop, over a continuous Support/Measure/Comms band, owned by the UTF) and the User feedback flow with its tool chain — plus how the `pm::` labels map onto the cycle |
| `dotstat-de-survey-evidence.md` | What two waves of the Data Explorer pop-up survey (2024 n=311, 2025 n=254) found — task success as a KPI, the two unhappy segments, the failure census, the user-written competitive backlog, and the guardrails for quoting any of it |
| `pm-craft.md` | **The order of precedence (Support → blocking Bugs → MLG priorities)**, the house story format, acceptance criteria, evidence for ranking within a tier, slicing, discovery, audience register, review anti-patterns |
| `pm-sources-map.md` | The authoritative doc pages, the issue templates, and the exact `glab` queries — plus the neighbouring plugins not to duplicate |

## Boundaries

The plugin is **advisory**. It proposes ticket bodies, label sets, priorities, milestone scope and
communication drafts; it does not create or edit GitLab work items, comment, relabel, or publish.
Read-only `glab api` GET queries are in scope; writes are not.

Hand-offs:

| Need | Goes to |
|---|---|
| Creating the GitLab work item | `dotstat-workflow` → `create-ticket` |
| Opening merge requests | `dotstat-workflow` → `create-mr` |
| Running a backend release | `dotstat-workflow` → `backend-release` |
| Anything SDMX-technical | `sdmx-expert` |

## Install

This plugin ships from the marketplace defined at the **root of `dotstatsuite-ai-toolkit`**
(`.claude-plugin/marketplace.json`, marketplace name `dotstat-ai`).

```
# Add the marketplace — local clone (works before anything is pushed):
/plugin marketplace add /absolute/path/to/dotstatsuite-ai-toolkit

# …or from GitLab:
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git

# Then install:
/plugin install pm-expert@dotstat-ai
```

Verify: `/pm-expert:ask-pm what does the PO Definition of Done require before a feature can leave
s::review?` — and check that the `pm-expert` agent and the five skills appear in their menus.

Several skills shell out to `glab`, so authenticate once with `glab auth login`.

## Use

- **Direct question:** `/pm-expert:ask-pm <question>`, or "ask the pm-expert: …".
- **A PM job:** ask for it in plain language — "turn this email into a ticket", "triage the wish
  list", "review WI-123 before dev picks it up", "draft the changelog for the kiwi milestone" —
  and the matching skill loads.
- **From another agent's task:** invoke the `pm-expert` **skill** to load grounding, or (from a
  top-level agent) delegate to the `pm-expert` **agent**.

## Maintain

- The knowledge lives in `skills/pm-expert/references/*.md`. Keep the **documented process vs live
  GitLab state** split intact, and keep the ⚠️ markers honest — they are what stops the agent
  asserting stale facts.
- Live state (labels, boards, milestones) drifts. The references deliberately record the `glab`
  query alongside every live-state claim so it can be re-verified rather than trusted.
- Bump `version` in `.claude-plugin/plugin.json` **only** — not in the marketplace entry. Version
  resolution is `plugin.json` → marketplace entry → git commit SHA, so a duplicated value there
  can silently mask the real one.

## Sharing with a non-developer PM

A PM who works in the browser rather than in Claude Code can get the same knowledge core as a
**claude.ai Project**: use the `pm-expert` agent body as the custom instructions (trimmed of
tool-specific lines) and upload the eight `references/*.md` as Project knowledge. `pm-sources-map.md`
is the one to adapt — its `glab` commands don't run in a browser, so replace them with the GitLab
URLs. See `../sdmx-expert/PM-CLAUDE-AI-SETUP.md` for the same recipe written out in full.
