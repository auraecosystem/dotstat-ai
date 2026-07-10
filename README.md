# dotstatsuite-ai-toolkit

> **TODO (QA#147):** add a project logo — placeholder for now.

AI tooling for the **.Stat Suite** (DotStat), distributed as installable
**Claude Code plugins** through the `dotstat-ai` marketplace.

## What

This repo is the home for the suite's shareable AI **capabilities** — the things
you *install* and use across every repo. It hosts one Claude Code plugin
marketplace, `dotstat-ai` (`.claude-plugin/marketplace.json`), with two plugins:

| Plugin | What it gives you | Docs |
|---|---|---|
| **`sdmx-expert`** | An SDMX / .Stat domain expert: an agent, a skill, and the `/sdmx-expert:ask-sdmx` command, grounded in the SDMX standard and the .Stat (DotStat) implementation. | [`plugins/sdmx-expert/README.md`](plugins/sdmx-expert/README.md) · [USAGE](plugins/sdmx-expert/USAGE.md) |
| **`dotstat-workflow`** | Cross-repo dev/release workflow skills: **`create-mr`** (ticket-driven merge requests), **`backend-release`** (a full backend release run), **`k6-performance-tests`** (local k6 performance runs against a demo stack), and **`benchmark-writers`** (BenchmarkDotNet before/after comparisons for `dotstatsuite-core-getdata`'s CSV/JSON writers). | skill files under [`plugins/dotstat-workflow/`](plugins/dotstat-workflow/) |

## Why a dedicated repo

These are **capabilities** — self-contained, versioned, and *installed* from a
marketplace, not imported. A dedicated repo gives them their own release cadence,
a clean install path (`/plugin marketplace add …/dotstatsuite-ai-toolkit.git`), and a
single home for change-control (`CODEOWNERS`, `CHANGELOG.md`).

It lives under the `sis-cc` group (not the `.stat-suite` subgroup) so it can grow
to serve more than the DotStat components over time.

> **Not here:** the suite's shared AI *guidance* — the `ai/*.md` files imported by
> every repo's `CLAUDE.md` — intentionally stays in
> [`dotstatsuite-quality-assurance`](https://gitlab.com/sis-cc/.stat-suite/dotstatsuite-quality-assurance),
> next to its human twin `CONTRIBUTING.md` and the CI templates. Those are the
> process/quality *rulebook*; this repo is the *tooling*.

## How to install

From Claude Code:

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install sdmx-expert@dotstat-ai
/plugin install dotstat-workflow@dotstat-ai
```

Update later with `/plugin marketplace update dotstat-ai`. Per-plugin usage,
verification, and troubleshooting are in each plugin's own README/USAGE.

## Layout

```
.claude-plugin/marketplace.json     # the dotstat-ai marketplace (lists the plugins)
plugins/
  sdmx-expert/                      # domain-expert plugin (agent + skill + command)
  dotstat-workflow/                 # workflow plugin
    skills/create-mr/               #   ticket-driven merge requests
    skills/backend-release/         #   full backend release run
    skills/k6-performance-tests/    #   local k6 performance runs against a demo stack
    skills/benchmark-writers/       #   BenchmarkDotNet before/after writer comparisons
```

## Versioning and updates (read before changing a plugin)

The plugin `version` field is **mechanically load-bearing, not cosmetic**: Claude
Code copies installed plugins into a local cache
(`~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`) and only replaces
that copy when the version changes. Consequences:

- **Any merged change under `plugins/<name>/` (skills, agents, commands, docs
  the skill reads) MUST bump that plugin's version in the same MR** — in both
  its `.claude-plugin/plugin.json` and the marketplace entry in
  `.claude-plugin/marketplace.json` — plus a `CHANGELOG.md` line. A content
  change **without** a bump is a silent no-op for everyone already installed:
  they keep the cached old copy forever, even after running a marketplace
  update. Patch for fixes/wording, minor for new skills/behavior.
- **Updates are not automatic by default.** The `autoUpdate` flag defaults to
  `false` for third-party marketplaces like `dotstat-ai`, so consumers either
  run `/plugin marketplace update dotstat-ai` manually or set
  `"autoUpdate": true` on their `dotstat-ai` registration to refresh at session
  start. There is no mid-session update either way.
- This applies to **`directory`-source registrations too**: plugins are cached
  at install even from a local clone — editing a skill in the clone changes
  nothing for the installed copy. For live iteration, develop the skill in a
  repo's `.claude/skills/` (loaded live, no cache) and move it into the plugin
  + bump the version when it ships.

## Contributing

Ticket-linked change per the .Stat Suite workflow: branch off `origin/develop`
(the integration branch; `master` is the release branch), one commit per concern
ending with the ticket URL, open an MR into `develop`. **Every MR that touches
`plugins/<name>/` bumps that plugin's version** (see *Versioning and updates*
above) and adds a `CHANGELOG.md` line.
