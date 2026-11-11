---
name: create-mr
description: Create GitLab merge request(s) for a .Stat Suite change from a ticket URL, following the team MR workflow (branch off the latest default branch, commit per concern with the ticket URL, build/test, push, open an MR). Use when asked to open or create an MR, prepare a branch for a ticket, or land a change across one or more .Stat Suite repos.
---

# Create MR (.Stat Suite)

Full reference: `CONTRIBUTING.md` and `ai/stat-suite-common.md` in
`dotstatsuite-quality-assurance`. This is the operational checklist.

## 0. Inputs

- **A GitLab ticket URL.** Ask for it first if not given — never start without it.
- The repo is usually in the ticket URL, but read the ticket (`glab issue view`)
  and the actual diff to decide which repo(s) the change really touches. Confirm
  scope with the user only if it spans repos or the filing repo isn't the code target.

## 1. Target branch (fixed per repo)

- **`develop`** for all repos, **except `dotstatsuite-documentation`,
  `dotstatsuite-quality-assurance`, `dotstatsuite-kube-core-rp`, and
  `dotstatsuite-ai-toolkit` → `master`** (the repos with no `develop` branch;
  for `dotstatsuite-ai-toolkit` see the direct-commit special rule in §5 — an MR
  is optional there). Note: `dotstatsuite-docker-compose` has a `develop` (its
  `origin/HEAD` points at `master`, but `develop` is the integration branch —
  target `develop`).

### `dotstatsuite-kube-core-rp`: one MR per environment (qa vs staging)

`dotstatsuite-kube-core-rp` holds parallel `qa/` and `staging/` manifest trees
that are **merged and deployed on different schedules** (staging lands later,
with the actual release). A change touching both environments must therefore be
split into **two independent MRs off `master`** — never one MR editing both
trees:

- Branch names carry an environment suffix:
  `{ticketID}_{short_description}_qa` and `{ticketID}_{short_description}_staging`
  (e.g. `71_time_series_qa` / `71_time_series_staging`).
- Each branch/commit touches **only its own env folder** (`qa/**` vs `staging/**`).
- The commit subject carries an uppercase `QA` / `STAGING` marker immediately
  before the ticket URL, e.g.
  `GetData dimensionAtObservation support STAGING <ticket-url>`.
- Both branch off `origin/master` **independently** (not stacked), so the
  reviewer can merge qa now and staging later.

## 2. Branch off the remote default

```sh
git fetch origin
git switch -c {ticketID}_{short_description_with_underscores} origin/<target>
```

- Branch off the **remote** tip (`origin/<target>`), never a stale local branch.
- To carry uncommitted local changes, stash first so overlap surfaces as a
  resolvable conflict instead of aborting:
  `git stash push -u` → fetch → `git switch -c …` → `git stash pop`.
- **On conflict, stop and resolve deliberately with the user.** Never
  `--theirs`/`--ours`, force, or `reset --hard` away local changes.

## 3. Stage — only this ticket's files

- **Never `git add -A`.** Stage explicit paths; exclude unrelated local changes
  you did not make (other people's WIP, generated dirs, etc.).

## 4. Commit — one per well-separated concern

- Message: a single line ending with the ticket URL, **no line breaks, no trailer**
  (overrides the default co-author trailer):
  ```
  Short description of the change <ticket-url>
  ```
- That ticket URL is the **only** ticket allowed in linkable form. GitLab
  cross-references every `#N` / URL mention (full URLs too), which would list
  this MR on the other ticket's page. Mention any other ticket in non-linking
  form: escaped (`\#123`), plain text ("work item 878 in transfer"), or a URL
  in backticks.

## 5. Verify

- If build configuration or code changed, **build (and test)** the repo before
  pushing — never push a red branch. Pure docs/config (`.md`, `.vscode`, runtime
  config) need no build.
- **`dotstatsuite-ai-toolkit` special rules:**
  - **Direct commits to the default branch are allowed — no MR required.** It is
    a fast-moving, internal, not-yet-released repo used only by the team, so the
    full branch + MR ceremony is optional: commit straight to the default branch
    and `git push origin <default>`. Still **end every commit with a related
    ticket link** (single-line message, as in §4) and apply the version-bump rule
    below. Open an MR only when a larger or riskier change genuinely wants review.
  - **Version bump:** any change under `plugins/<name>/` (skills, agents,
    commands) MUST bump that plugin's `version` in the same commit/MR — in
    `plugins/<name>/.claude-plugin/plugin.json`, the single source of truth for a
    plugin's version — plus a `CHANGELOG.md` line. Installed plugins are cached
    by version; a content change without a bump never reaches users (silent no-op,
    even after a marketplace update). Do not add `version` to the plugin's entry
    in `.claude-plugin/marketplace.json`: `plugin.json` always wins, so a version
    set there is dead weight that can silently mask the real one.

## 6. Push + open the MR — as a draft

```sh
git push -u origin <branch>
glab mr create --draft --remove-source-branch --title "<title>" \
  --description "<summary + ticket link>" --target-branch <target> --yes
```

- **Always request source-branch deletion** (`--remove-source-branch`), so the MR
  is created with "Delete source branch" ticked and the branch is removed
  automatically once the MR merges. This is a request recorded on the MR, not an
  immediate action: whoever merges can still untick it, and GitLab never deletes a
  protected branch this way. Passing the flag explicitly (rather than omitting it
  and inheriting each project's default) makes the behaviour identical in every
  repo. If a branch must genuinely survive the merge, pass
  `--remove-source-branch=false` **and say why in the MR description** — note that
  after a squash merge the pre-squash commits are unreachable once the branch is
  gone, which matters only if a subset is to be cherry-picked later.
- **Always open the MR as a draft.** The developer reviews the AI-produced diff in
  the GitLab MR UI (with the pipeline result), leaves inline comments for anything
  to fix (fix and push to the same branch), and **removes the Draft marker as their
  author sign-off**. Never mark the MR ready yourself.
- The MR description should summarize the change, link the ticket, and state how the
  change was verified (which checks ran and their result) and anything skipped.
- When the change comes with a Postman coverage MR in the QA repository that
  changes expected bodies, start the service MR description with
  `qa-tests-ref: <QA branch>`: its Postman jobs then run that branch of the suite
  instead of `master`, so the service MR is green before the coverage MR merges
  (QA#184; the `extend-postman-tests` skill has the details and the `ci-images:`
  twin for the QA side). Remove the line and re-run the pipeline once the
  coverage MR is merged.
- **Own-ticket-only references** in the MR title, description, and any later
  comments: only this MR's ticket may appear as `#N` or a URL. Neutralize
  mentions of other tickets (escaped `\#N`, plain text, or a backticked URL) so
  the MR does not surface on unrelated tickets' pages; keep a live link only
  when the relation is genuinely intended (dependency, follow-up, split-off).

## 7. After the developer marks the MR(s) ready

- **Only then move the ticket to `s::peer-review`** (a draft is not yet in peer
  review — the ticket stays `s::implement` while drafts are open; for a multi-repo
  ticket, move it when the whole MR set is ready):
  ```sh
  glab issue update <iid> -R sis-cc/.stat-suite/<repo> --unlabel "s::implement" --label "s::peer-review"
  ```
  The ticket workflow labels move `s::review` → `s::implement` → `s::peer-review` →
  `s::qa` → `s::release`. Note that `s::review` is the **pre-implementation**
  PM/requirements stage — never use it for code review.

### If `glab mr create` fails with 403 / targets a fork

Some clones have a stray `fork` remote (someone else's personal fork). `glab`
then tries to open the MR from that fork, where you have no rights. Fix the
clone, then retry:

```sh
git remote remove fork      # the fork remote is not needed for the origin workflow
```

(Alternatively, create it against the upstream explicitly:
`glab mr create --repo sis-cc/.stat-suite/<repo> …`.)

## Cross-repo changes (in-house NuGet dependencies)

Dependency order: `common`/`config` → `data-access` → `transfer`. `auth` and
`getdata` consume only packages of `common` (`auth`: `DotStat.Common`;
`getdata`: `DotStat.SdmxModels` and `DotStat.SdmxStructureRegistry`), so they
sit directly under `common`. `common` publishes its three packages with one
version: pin the same version for each of them a consumer references.
Package versions are git-derived, so a consumer can only pin a version on the feed.

1. Verify the whole change locally with `local.props` first (see CONTRIBUTING §5).
2. Push the **producer** branch; its feature-branch pipeline publishes a
   prerelease `DotStat.*` package once green.
3. Read the new version from the feed, bump the **consumer's**
   `Directory.Packages.props` (its own commit ending with the ticket URL), push.
4. Open **one MR per affected repo**, all linked to the ticket. The reviewer
   merges in dependency order; prerelease references are expected.

## Availability

This skill ships in the **`dotstat-workflow`** plugin from the **`dotstat-ai`**
marketplace (`dotstatsuite-ai-toolkit`). Install it once and it is available in
**any** repo — no symlink, no per-repo setup:

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install dotstat-workflow@dotstat-ai
```

Update later with `/plugin marketplace update dotstat-ai`.
