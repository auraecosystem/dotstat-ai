# SDMX Expert — Developer Guide

A complete guide to installing and using the **`sdmx-expert`** plugin: what it is, every way to invoke it, how it produces answers, and how to extend and release it. For the short version see [README.md](README.md); for the PM/non-developer channel see [PM-CLAUDE-AI-SETUP.md](PM-CLAUDE-AI-SETUP.md).

---

## 1. Mental model

The plugin is **one knowledge base** exposed through **three entry points**:

```
                 ┌──────────────────────────────────────────────┐
                 │  skills/sdmx-expert/                          │
                 │    SKILL.md  +  references/*.md               │  ← the knowledge core
                 │    (SDMX standard  |  .Stat specifics)        │
                 └──────────────────────────────────────────────┘
                        ▲                ▲                 ▲
        invokes (Skill) │                │ grounds         │ reads
        ┌───────────────┘     ┌──────────┘                 └───────────┐
   any agent /          sdmx-expert agent          /sdmx-expert:ask-sdmx
   subagent             (isolated-context persona)  (thin entry point)
```

- **Skill = the knowledge core.** Curated, sourced reference material plus the maps to drill into the authoritative specs. It is invokable by *any* agent — including a subagent already deep in a task. This is the reusable asset.
- **Agent = the persona.** A read-only expert with its **own context window** that uses the skill to answer. Best when you want a focused, sourced answer without spending your main conversation's context, or a "second opinion".
- **Command = a shortcut.** `/sdmx-expert:ask-sdmx <question>` for quick one-offs.

> **Namespacing — read this if you can't find `/ask-sdmx`.** Claude Code prefixes *everything a plugin contributes* with the plugin name (`sdmx-expert`). So the command is `/sdmx-expert:ask-sdmx`, never a bare `/ask-sdmx`; and because the skill's name equals the plugin name, it collapses to just `/sdmx-expert` in the slash menu. Seeing `/sdmx-expert` and `/sdmx-expert:ask-sdmx` (and *no* `/ask-sdmx`) means the install is correct. The agent isn't a slash command — invoke it via the Agent tool / FleetView or "ask the `sdmx-expert`: …".

### Why three things instead of one

A Claude Code **subagent cannot spawn another subagent**. So if the expert were *only* an agent, a sibling agent already working on a task could not consult it. A **skill** *can* be invoked by any agent. Hence the split: the skill makes the expertise reachable everywhere; the agent gives you the nice isolated-context persona for direct questions.

---

## 2. Installation

The plugin ships from a marketplace named **`dotstat-ai`**, defined at the root of `dotstatsuite-ai-toolkit` (`.claude-plugin/marketplace.json`).

### From the GitLab repo (recommended for the team)

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install sdmx-expert@dotstat-ai
```

### From a local clone (works before anything is pushed)

```
/plugin marketplace add /absolute/path/to/dotstatsuite-ai-toolkit
/plugin install sdmx-expert@dotstat-ai
```

### Verify

```
/sdmx-expert:ask-sdmx what is the difference between a DSD and a Dataflow?
```

Then confirm the **`sdmx-expert`** agent appears in your agent menu and the **`sdmx-expert`** skill (shown as `/sdmx-expert`) in your skills list. The command and skill are namespaced under the plugin — see the namespacing note in §1.

### Update / uninstall

- After a new version is published: `/plugin marketplace update dotstat-ai` then reinstall/upgrade `sdmx-expert`.
- Remove: `/plugin uninstall sdmx-expert@dotstat-ai` (and `/plugin marketplace remove dotstat-ai` to drop the source).

> Exact `/plugin` subcommand spellings can vary by Claude Code version — run `/plugin` with no args to see the menu in your build.

---

## 3. The options — every way to use it

| # | How | Best for | What happens |
|---|---|---|---|
| 1 | **`/sdmx-expert:ask-sdmx <question>`** (command) | A quick, sourced one-off that keeps your main context clean | Expands a prompt template that invokes the skill, reads the right reference(s), and answers + cites against a fixed contract (`[SDMX]` vs `[.Stat]`, sources, audience). **May delegate broad questions to the isolated `sdmx-expert` agent** and relay its answer. |
| 2 | **Ask the agent directly** — "ask the `sdmx-expert`: …", or pick it in FleetView/the agent menu | A focused answer in an **isolated context**, a design review, or keeping your main context clean | Spawns the `sdmx-expert` agent; it grounds in the skill, drills into sources, returns a self-contained answer. |
| 3 | **Let it auto-trigger** — just work on an SDMX/.Stat task | Hands-off; the model decides | The skill's `description` is written for discovery, so Claude can invoke it when a task is clearly SDMX-related. Reinforced by the shared `ai/` pointer (§6). |
| 4 | **`/sdmx-expert <question>`** (skill), or "use the `sdmx-expert` skill to …" | When you want *this* conversation to absorb the knowledge and keep using it — grounding persists for follow-ups | The current agent loads the references and answers **in your context** — no isolated agent, no auto-delegation (that's Row 1's job). |
| 5 | **From inside another agent's task** | An agent you launched hits an SDMX question mid-work | That agent invokes the **skill** (subagents can't spawn the agent, but they *can* use the Skill tool). The top-level orchestrator can instead delegate to the **agent**. |
| 6 | **In a Workflow** | Multi-agent orchestration that needs SDMX grounding | Use `agentType: 'sdmx-expert'` on an `agent()` call, or have stages invoke the skill. |

### `/sdmx-expert` (skill) vs `/sdmx-expert:ask-sdmx` (command) — which to use

Both draw on the same knowledge base and give near-identical answers — the command just wraps the skill with the same rules. The real difference is **context**:

- **`/sdmx-expert:ask-sdmx <q>`** — the normal "ask the expert one question" path. Contract-shaped (always labels `[SDMX]`/`[.Stat]` and cites), and offloads heavy/broad questions to the isolated agent so your conversation doesn't fill up. **Default choice.**
- **`/sdmx-expert <q>`** — when you want *this* conversation to absorb the SDMX knowledge and keep working with it: the references load **inline** and stay available for several follow-ups in the same chat. No isolated agent, no auto-delegation.
- **Ask the `sdmx-expert` agent** (Row 2) — the *fully* isolated persona, in its own context window. The command may route to it for broad questions; the bare skill never will.

### Examples worth trying

Developer / exactness:
- `/sdmx-expert:ask-sdmx what's the exact path grammar and key wildcards for an SDMX REST v2 data query, and how does it differ from what our NSI exposes?`
- `/sdmx-expert:ask-sdmx how does .Stat compute and store the "actual" content constraint, and where does availableconstraint read it from?`
- `/sdmx-expert:ask-sdmx which Accept media types does GetData honour for SDMX-JSON, and what's the default when none is sent?`

Design review / "is this SDMX-compliant?":
- "Ask the `sdmx-expert`: I'm about to model multiple measures in a DSD — is that supported by .Stat today, and what's the SDMX 2.1 vs 3.1 story?"
- "Ask the `sdmx-expert` to sanity-check this availableconstraint response shape against the standard."

Onboarding / conceptual:
- `/sdmx-expert:ask-sdmx in plain terms, what are dimensions vs attributes vs measures, and what is the "key" of an observation?`

---

## 4. How it produces answers (so you can trust/verify them)

1. **Classifies** the question: pure SDMX standard, pure .Stat, or a mapping between them.
2. **Grounds** in the bundled references (`skills/sdmx-expert/references/`), which are split into:
   - **SDMX standard** — information model, REST API, formats, versioning/URNs, and a source map.
   - **.Stat specifics** — services & architecture, the additions/deviations on top of SDMX, the concrete API surface, and a local doc/code source map.
3. **Drills into the authoritative source when precision matters** — WebFetches the `github.com/sdmx-twg` spec / `sdmx.org` docs, or reads the local `.Stat` files named in the source maps. It is told **not to invent** endpoint names, parameter spellings, or version numbers.
4. **Cites** load-bearing claims and **labels** them `[SDMX]` vs `[.Stat]`.

Two standing rules baked into the skill and agent: (1) **"SDMX 3" always means SDMX 3.1** — the latest release (no 3.2); it never defaults to or describes SDMX 3.0, which the suite does not use. (2) **.Stat Core is SDMX 2.1-modelled** (single PrimaryMeasure, no MeasureDimension; NSI speaks REST v1.x; GetData exposes `/rest/data` + `/rest/availableconstraint`) — it will not present SDMX 3 features as if .Stat already supports them.

---

## 5. Extending & maintaining the knowledge base

The value is in the references. To improve the expert, edit Markdown — no code.

- **Files:** `skills/sdmx-expert/references/*.md`. Keep the **SDMX-standard vs .Stat** split intact; that separation is the whole point.
- **Prefer pointers over freezing everything inline.** The references deliberately link to authoritative sources so the agent can fetch current detail. When you add a fact, add where it came from.
- **Add a new topic:** create `references/<topic>.md`, then add a routing line for it in `SKILL.md` (§"How to use this skill") so the agent knows when to read it.
- **Correct a caveat:** several notes carry explicit ⚠️ caveats (e.g. exact auth permission bitflags, deprecated-vs-deleted SDMX constructs). When you confirm the truth against source, replace the caveat with the verified fact + citation.
- **Tune discovery:** if agents aren't auto-invoking the skill for a class of question, broaden the `description:` in `SKILL.md` (and the agent's) with the missing keywords.

### Releasing an update to the team

1. Edit references / persona.
2. Bump `version` in `plugins/sdmx-expert/.claude-plugin/plugin.json` (the single source of truth for the plugin version) and add a `CHANGELOG.md` line. Do **not** add `version` to the `sdmx-expert` entry in `.claude-plugin/marketplace.json` — `plugin.json` always wins, so a value there is dead weight that can silently mask it.
3. Commit per the team workflow (ticket-linked). This repo is **single-branch**: `master` is the only long-lived branch and the default, and **direct commits to `master` are allowed** for this fast-moving internal repo (open an MR off `origin/master` only if a change wants review). See the root `README.md` and the `create-mr` skill.
4. Teammates run `/plugin marketplace update dotstat-ai` and upgrade.
5. If the change is substantive, refresh the claude.ai Project knowledge for the PM channel too (see `PM-CLAUDE-AI-SETUP.md`).

---

## 6. Cross-agent discovery

For agents to *consult the expert on their own* while working anywhere in the workspace, two things must hold:

1. **The skill is installed** (then it's *available*, and its `description` makes it auto-discoverable).
2. **A pointer in the shared guidance** makes it *expected*. Add a short note to the suite's shared AI guidance (`dotstatsuite-quality-assurance/ai/stat-suite-common.md`, imported by every repo's `CLAUDE.md`) telling agents to consult the `sdmx-expert` skill/agent for any SDMX/.Stat-standard question — see the suggested one-liner in the [README](README.md) *Use* section. Because the import degrades gracefully, repos without the plugin are unaffected, so it is safe to add suite-wide once the plugin is available.

If you maintain your own personal agents/skills, you can also add the equivalent pointer to your user-level `~/.claude/CLAUDE.md`.

---

## 7. Limitations & caveats

- **Only as current as its references + live fetches.** For anything fast-moving or exact, it fetches the source; but offline or rate-limited, it falls back to the bundled notes (which carry caveats where the docs were ambiguous).
- **.Stat conformance is a moving target.** The references capture the 2.1-modelled state at authoring time; verify load-bearing .Stat behaviour against the current `core-getdata` README / `using-api` docs.
- **Read-only.** The agent analyses and explains; it does not edit code. Treat its output as expert advice, not an automated change.
- **Not a registry/runtime.** It knows the *model and the APIs*; it does not query a live SDMX registry or your databases.

---

## 8. Troubleshooting

| Symptom | Fix |
|---|---|
| Can't find `/ask-sdmx` in the slash menu | Expected — plugin commands are namespaced. Use **`/sdmx-expert:ask-sdmx`**; the skill shows as `/sdmx-expert`. See the namespacing note in §1. |
| `/sdmx-expert:ask-sdmx` not found | Plugin not installed, or marketplace not added. Re-run the install steps (§2); run `/plugin` to inspect. |
| Agent/skill missing from menus | `/plugin marketplace update dotstat-ai`, then reinstall. Confirm `.claude-plugin/marketplace.json` lists `sdmx-expert` and the `source` path resolves. |
| Answers feel generic / not .Stat-aware | Make sure the skill actually loaded; ask explicitly ("use the `sdmx-expert` skill"). Check the references exist under the installed plugin dir. |
| Stale info after an update | `/plugin marketplace update dotstat-ai` and upgrade the plugin; marketplaces are cached. |
| Wrong SDMX version assumed | "SDMX 3" means **3.1** for the information model; .Stat's own v2 REST surface is labelled "SDMX 3.0", so don't treat 3.0 as never-used. For .Stat's own model the default is **2.1**; add "for our NSI v1.x…" if you need that lens. |
