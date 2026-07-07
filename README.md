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
| **`dotstat-workflow`** | Cross-repo dev/release workflow skills: **`create-mr`** (ticket-driven merge requests) and **`backend-release`** (a full backend release run). | skill files under [`plugins/dotstat-workflow/`](plugins/dotstat-workflow/) |

## Why a dedicated repo

These are **capabilities** — self-contained, versioned, and *installed* from a
marketplace, not imported. A dedicated repo gives them their own release cadence,
a clean install path (`/plugin marketplace add …/dotstatsuite-ai-toolkit`), and a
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
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit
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
```

## Contributing

Ticket-linked change per the .Stat Suite workflow: branch off `origin/develop`
(the integration branch; `master` is the release branch), one commit per concern
ending with the ticket URL, open an MR into `develop`. Bump the relevant plugin
`version` (in both its `.claude-plugin/plugin.json` and the marketplace entry) on
meaningful changes and add a `CHANGELOG.md` line.
