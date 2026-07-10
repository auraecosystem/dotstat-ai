# sdmx-expert

An SDMX domain expert for the .Stat Suite, packaged as a Claude Code plugin. It knows the **SDMX international standard** (information model, REST API, SDMX-ML/JSON/CSV, VTL, versioning/URNs — grounded in `github.com/sdmx-twg` and `sdmx.org`) **and** the **.Stat (DotStat)** implementation and the extensions the team has built on top of SDMX (data spaces, availableconstraint, PIT/embargo, referential metadata, HPR, permissions, getdata/transfer/NSI-WS behaviour).

## What's in it

| Component | What it is | When it's used |
|---|---|---|
| **`sdmx-expert` agent** | An isolated-context expert persona (read-only: Read/Grep/Glob/WebFetch/WebSearch/Skill) | Ask it directly for a focused, sourced answer without using up your main context. Invoke with the Agent tool / FleetView, or via `/sdmx-expert:ask-sdmx`. |
| **`sdmx-expert` skill** | The knowledge base: `SKILL.md` + `references/*.md` (SDMX standard + .Stat specifics + source maps) | Any agent — including subagents already deep in a task — can invoke it to load grounding mid-work. This is what makes the expertise reachable across your other agents. |
| **`/sdmx-expert:ask-sdmx` command** | A thin entry point: `/sdmx-expert:ask-sdmx <question>` | Quick one-off questions. |

> **Namespacing:** Claude Code prefixes everything a plugin contributes with the plugin name. So the command is invoked as **`/sdmx-expert:ask-sdmx`** (there is no bare `/ask-sdmx`), and because the skill's name equals the plugin name it appears as just **`/sdmx-expert`** in the slash menu. This is expected — not a broken install.

> Design note: the **skill is the knowledge core** (portable, invokable by anyone, incl. subagents); the **agent is the persona** that wraps it for direct Q&A in its own context. Subagents can invoke the skill but cannot spawn the agent — so the skill is the mechanism for cross-agent consultation.

📖 **Full developer guide:** [USAGE.md](USAGE.md) — installation, every way to invoke it, how it grounds answers, extending/releasing the knowledge base, cross-agent discovery, and troubleshooting.

## Install (developers)

This plugin ships from the marketplace defined at the **root of `dotstatsuite-ai-toolkit`** (`.claude-plugin/marketplace.json`, marketplace name `dotstat-ai`).

From Claude Code:

```
# Add the marketplace — local clone (works before anything is pushed):
/plugin marketplace add /absolute/path/to/dotstatsuite-ai-toolkit

# …or from GitLab once committed/pushed:
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git

# Then install:
/plugin install sdmx-expert@dotstat-ai
```

Verify: `/sdmx-expert:ask-sdmx what is the difference between a DSD and a Dataflow?` and check that the `sdmx-expert` agent and skill appear in their menus.

## Use

- **Direct question:** `/sdmx-expert:ask-sdmx <question>`, or "ask the sdmx-expert: …".
- **From another agent's task:** the agent invokes the `sdmx-expert` **skill** to load grounding, or (if it's the top-level agent) delegates to the `sdmx-expert` **agent**.
- **Discovery across your task-agents:** add a one-line pointer in the shared guidance so agents know to consult it — see the suite's shared `ai/` guidance in `dotstatsuite-quality-assurance`. Suggested line: *"For any SDMX or .Stat-standard question, consult the `sdmx-expert` skill/agent."*

## Maintain

- The knowledge lives in `skills/sdmx-expert/references/*.md`. Keep the **standard vs .Stat** split intact, keep the source maps current, and bump `version` in both `.claude-plugin/plugin.json` and the marketplace entry on meaningful changes.
- The references deliberately point to authoritative sources rather than freezing everything inline, so the agent can WebFetch current spec detail (`github.com/sdmx-twg`) and read live `.Stat` docs/code on demand.

## Sharing with a non-developer PM

The PM is not in Claude Code, so the plugin doesn't reach them directly. The same knowledge core publishes to a **claude.ai Project** — see `PM-CLAUDE-AI-SETUP.md`.
