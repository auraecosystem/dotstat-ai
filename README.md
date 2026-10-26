# dotstatsuite-ai-toolkit

> **TODO (QA#147):** add a project logo — placeholder for now.

AI tooling for the **.Stat Suite** (DotStat), distributed as installable
**Claude Code plugins** through the `dotstat-ai` marketplace.

## What

This repo is the home for the suite's shareable AI **capabilities** — the things
you *install* and use across every repo. It hosts one Claude Code plugin
marketplace, `dotstat-ai` (`.claude-plugin/marketplace.json`), with three plugins:

| Plugin | What it gives you | Docs |
|---|---|---|
| **`sdmx-expert`** | An SDMX / .Stat domain expert: an agent, a skill, and the `/sdmx-expert:ask-sdmx` command, grounded in the SDMX standard and the .Stat (DotStat) implementation. | [`plugins/sdmx-expert/README.md`](plugins/sdmx-expert/README.md) · [USAGE](plugins/sdmx-expert/USAGE.md) |
| **`dotstat-workflow`** | Cross-repo dev/release workflow skills: **`backend-dev-workflow`** (take a backend ticket end-to-end, dispatching to the leaf skills below), **`create-ticket`** (convention-following, PM-readable GitLab issues / work items), **`create-mr`** (ticket-driven merge requests), **`backend-local-test`** (spin up the demo backend and verify a getData / transfer / auth behaviour against a real stack with one small fixture), **`extend-postman-tests`** (draft or extend Postman API test coverage as reviewable merge requests on the committed suite), **`standup-status`** (the developer's own GitLab activity for the daily stand-up, grouped by ticket with current state and time logged), **`backend-release`** (a full backend release run), **`benchmark-writers`** (BenchmarkDotNet before/after comparisons for `dotstatsuite-core-getdata`'s CSV/JSON writers), and **`k6-performance-tests`** (local k6 performance runs against a demo stack). Plus the **draft-first GitLab write gate** — a `PreToolUse` hook that forces per-post confirmation before any externally visible GitLab write (see [The GitLab write gate](#the-gitlab-write-gate-hook)). | skill files under [`plugins/dotstat-workflow/`](plugins/dotstat-workflow/) |
| **`pm-expert`** | A .Stat Suite product-management expert: an agent, a knowledge skill and the `/pm-expert:ask-pm` command grounded in the team's documented process (production cycle & PO Definitions of Done, the `pm::`/`t::`/`s::` label taxonomy and boards, the flight planner, milestones, the release & maintenance policy), plus four PM workflow skills — **`shape-request`** (raw request → well-formed, labelled, prioritised work item), **`triage-backlog`** (cluster, count demand across member organisations, prioritise, propose milestone scope), **`review-spec`** (readiness review against the PO DoDs), and **`release-communication`** (the SIS-CC Mailchimp newsletter, changelog entries, release notes, stakeholder summaries). Advisory — it proposes; `dotstat-workflow` writes. | [`plugins/pm-expert/README.md`](plugins/pm-expert/README.md) · [USAGE](plugins/pm-expert/USAGE.md) |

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
/plugin install pm-expert@dotstat-ai
```

Installs come from the repo's **default branch, `master`** — the toolkit's
distribution channel, where every shipped change lands with a version bump. To
pin a specific branch or tag instead, append it to the URL, e.g.
`…/dotstatsuite-ai-toolkit.git#<branch-or-tag>`.

Update later with `/plugin marketplace update dotstat-ai` — see
[Staying up to date](#staying-up-to-date) to make that automatic. Per-plugin
usage, verification, and troubleshooting are in each plugin's own README/USAGE.

## Staying up to date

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
    skills/backend-dev-workflow/    #   take a backend ticket end-to-end (orchestrator)
    skills/create-ticket/           #   convention-following, PM-readable GitLab issues / work items
    skills/create-mr/               #   ticket-driven merge requests
    skills/backend-local-test/      #   verify a getData/transfer/auth behaviour on a live demo stack
    skills/extend-postman-tests/    #   draft or extend Postman API test coverage on the committed suite
    skills/standup-status/          #   own GitLab activity for the daily stand-up, grouped by ticket
    skills/backend-release/         #   full backend release run
    skills/benchmark-writers/       #   BenchmarkDotNet before/after writer comparisons
    skills/k6-performance-tests/    #   local k6 performance runs against a demo stack
    hooks/hooks.json                #   draft-first GitLab write gate (PreToolUse hook)
    hooks/scripts/gitlab-write-gate.py
  pm-expert/                        # product-management plugin (agent + command + 5 skills)
    skills/pm-expert/               #   the PM knowledge core (process, labels, roadmap, releases, craft)
    skills/shape-request/           #   raw request -> well-formed, labelled, prioritised work item
    skills/triage-backlog/          #   cluster, count demand, prioritise, propose milestone scope
    skills/review-spec/             #   readiness review against the PO Definitions of Done
    skills/release-communication/   #   newsletter, changelog, release notes, stakeholder summaries
```

## The GitLab write gate (hook)

`dotstat-workflow` ships a `PreToolUse` hook that enforces the team's
**Draft-First External Communication** rule (in `dotstatsuite-quality-assurance`
`ai/stat-suite-common.md`): an AI session must show the exact text of any
externally visible GitLab post in chat and get explicit approval before
posting — and approval is per post, never session-wide.

How it works:

- Every Bash command is scanned. Writes to GitLab — mutating
  `glab mr|issue|incident|release` subcommands (create/note/comment/edit/
  update/merge/close/…) and `glab api` calls with `POST`/`PUT`/`PATCH`/`DELETE`
  or body/field flags (`-f`/`-F`/`--field`/`--raw-field`/`--input`) — get a
  **permission prompt**, even when `glab` is broadly allowlisted: a hook `ask`
  decision takes precedence over `allow` rules. Read-only calls (`view`,
  `list`, `diff`, `glab api` GETs) pass silently.
- **To approve a post:** read the draft the AI showed in chat, then accept the
  permission prompt for that one command. If no draft was shown, or the
  command's text differs from the approved draft, deny the prompt and ask for
  the draft first.
- In `dontAsk` / `bypassPermissions` modes no prompt can be shown (`ask` would
  degrade to allow), so the gate **denies** the call there instead: posting
  always requires an interactive approval.
- Scope: the gate matches `glab` only — it is a backstop for the guidance
  rule, not a general egress firewall. Over-matching is accepted by design (a
  rare extra prompt, e.g. on a commit message that quotes `glab mr create`,
  is harmless; a silent post is not).

The hook applies automatically with the installed plugin — updates reach users
through the normal version bump + marketplace update, and take effect at next
startup (or `/reload-plugins`).

## Versioning and updates (read before changing a plugin)

The plugin `version` field is **mechanically load-bearing, not cosmetic**: Claude
Code copies installed plugins into a local cache
(`~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`) and only replaces
that copy when the version changes. Consequences:

- **Any change under `plugins/<name>/` (skills, agents, commands, docs
  the skill reads) MUST bump that plugin's version in the same commit/MR** — in
  its `.claude-plugin/plugin.json`, the **single source of truth** for the
  version; do **not** add `version` to the plugin's entry in
  `.claude-plugin/marketplace.json` (`plugin.json` always wins, so a value there
  is dead weight that can silently mask it) — plus a `CHANGELOG.md` line. A
  content change **without** a bump is a silent no-op for everyone already
  installed: they keep the cached old copy forever, even after running a
  marketplace update. Patch for fixes/wording, minor for new skills/behavior.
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
