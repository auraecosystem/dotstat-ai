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

Installs come from the repo's **default branch, `master`** — the toolkit's
distribution channel, where every shipped change lands with a version bump. To
pin a specific branch or tag instead, append it to the URL, e.g.
`…/dotstatsuite-ai-toolkit.git#<branch-or-tag>`.

Update later with `/plugin marketplace update dotstat-ai` — see
[Staying up to date](#staying-up-to-date) to make that automatic. Per-plugin
usage, verification, and troubleshooting are in each plugin's own README/USAGE.

## Staying up to date

> **One-time migration (2026-07-13): re-point installs from `develop` to `master`.**
> This repo switched to a single `master` branch and **`develop` was deleted**. A
> marketplace **added before this date** still tracks the gone `develop` branch, so
> `/plugin marketplace update dotstat-ai` will not roll forward to new versions.
> Re-point it once (in an interactive session), pinned to `master`:
> ```
> /plugin marketplace remove dotstat-ai
> /plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git#master
> /plugin install dotstat-workflow@dotstat-ai
> /plugin install sdmx-expert@dotstat-ai
> ```
> Plugins are cached by version, so a plain `update` skips a plugin whose version
> is unchanged; re-adding pinned to `master` and re-installing pulls the current
> versions. New installs (default branch is now `master`) need no action.

`dotstat-ai` is a third-party marketplace, so Claude Code does **not** update it
automatically by default (only Anthropic's own marketplace does). Two options:

- **Update manually** — run `/plugin marketplace update dotstat-ai`, then
  `/reload-plugins` if it reports new plugin versions (otherwise they apply at
  next startup).
- **Turn on auto-update** — run `/plugin`, open the **Marketplaces** tab, select
  **`dotstat-ai`**, and choose **Enable auto-update**. Claude Code then refreshes
  the marketplace and updates installed plugins at every startup, prompting you
  to run `/reload-plugins` when anything changed.

Either way, updates apply at **startup only** — there is no mid-session
auto-update, and the public repo needs no access token. (Org admins can enable
auto-update for everyone by setting `"autoUpdate": true` on the `dotstat-ai`
entry under `extraKnownMarketplaces` in managed settings.)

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
- **Updates are not automatic by default.** `dotstat-ai` is a third-party
  marketplace, so its auto-update defaults to **off** — a merged content change
  does not reach already-installed users until they refresh the marketplace
  (see [Staying up to date](#staying-up-to-date)). Combined with the version-bump
  rule above, that is why an un-bumped change stays invisible even after an
  update. There is no mid-session update either way.
- This applies to **`directory`-source registrations too**: plugins are cached
  at install even from a local clone — editing a skill in the clone changes
  nothing for the installed copy. For live iteration, develop the skill in a
  repo's `.claude/skills/` (loaded live, no cache) and move it into the plugin
  + bump the version when it ships.

## Contributing

Ticket-linked change per the .Stat Suite workflow. `master` is the only
long-lived branch and the default — **merge = release**: anything on `master`
ships on the next marketplace update. Because this is a fast-moving, internal,
not-yet-released repo used only by the team, **direct commits to `master` are
allowed — no MR required**; still end each commit with the ticket URL. Open an MR
(off `origin/master`, targeting `master`) only when a larger or riskier change
wants review. **Every change that touches `plugins/<name>/` bumps that plugin's
version** (see *Versioning and updates* above) and adds a `CHANGELOG.md` line.
