---
name: backend-release
description: Run a full .Stat Suite backend release from a release-orchestration ticket - find the milestone's release tickets, propose semver per repo, release each repo in NuGet dependency order (merge develop into master, release commit, pipelines, tags, merge-back), verify Docker Hub and staging health, then do the GitLab wrap-up (close tickets, GitLab releases, milestone page, orchestration comment). Use when asked to do or prepare a backend release. NOT for hotfix releases that patch an earlier version (those are cut on version side branches with a different flow).
---

# .Stat Suite Backend Release

Distilled from the kiwi v2 release run
(https://gitlab.com/sis-cc/.stat-suite/dotstatsuite-quality-assurance/-/work_items/139)
and refined by the kiwi August (https://gitlab.com/sis-cc/.stat-suite/dotstatsuite-quality-assurance/-/work_items/157)
and kiwi final (https://gitlab.com/sis-cc/.stat-suite/dotstatsuite-quality-assurance/-/work_items/170) runs.
Front-end and Excel add-in have their own release cycles — out of scope here.

## 0. Scope and inputs

- **Ask for the release-orchestration ticket URL first** — never start without it.
  Read it to find the **release name** (named tag, e.g. `kiwi`) and the milestone.
- **Hotfix check:** if the goal is to patch an *earlier* version (not the latest
  develop state), STOP — that is the version-side-branch hotfix flow, not this skill.
- The orchestration ticket contains PM-team checklist items (docs, mailchimp,
  performance tests…) — those are NOT yours. Your scope: the repo releases,
  verification, and the GitLab wrap-up below.

## 1. Discovery

- Find **all open tickets of the milestone with label `s::release`** via a group
  query (`glab api graphql` on group `sis-cc`, `milestoneTitle` + `labelName` +
  `state: opened`, `includeSubgroups: true`). The orchestration ticket's linked
  items are NOT necessarily complete.
  - **Paginate — do NOT trust the first page.** GraphQL `workItems` returns ~100
    nodes; a big group truncates silently and you miss tickets (missed
    get-data #107 on the kiwi v2.0.1 run). Page through `pageInfo.hasNextPage` /
    `endCursor`, or cross-check by querying each candidate repo's issues for the
    milestone directly.
- **Resolve moved tickets (`moved_to_id`).** A ticket moved between repos is
  *closed* on the source with a `moved_to_id` and re-created on the target with a
  new number; commit messages keep linking the **old** number. Follow
  `moved_to_id` to the live ticket and reference the **moved-to** ticket in the
  changelog and wrap-up (kiwi v2.0.1: core-common#134 → get-data#107 — the fix
  shipped in get-data, so the changelog links get-data#107).
- For every ticket, verify its changes are merged using the
  **`related_merge_requests` API** — grepping commit messages misses squash
  merges, and a ticket may have shipped in an *earlier* release already (then it
  is just closed now, with no changelog entry). Tickets with no MRs at all are
  closed with the rest and get no changelog entry.
- **A ticket on another milestone whose fix is in the delta** (e.g. a `t::QA bug`
  filed on the JS milestone because it was never exposed in a release) ships with
  the master merge: give it its changelog entry, but leave its milestone and its
  state to its owner — do not re-milestone or close it on your own (kiwi final:
  get-data #126, ruling by the PM).
- **Tickets homed in repos without a release cycle** (quality-assurance,
  ai-toolkit, documentation, kube-core-rp) whose MRs are already on their
  master are simply closed with the release — nothing to build or tag there.
- Map tickets to repos. Also inventory repos with `origin/master..origin/develop`
  deltas that carry cross-repo ticket work (e.g. data-access changes driven by a
  transfer ticket) — they release too, even with no ticket of their own.

## 2. Version proposal (user checkpoint #1)

- Per repo, analyze `git log --no-merges origin/master..origin/develop` and the
  public-contract diffs (config schema, endpoints, DB schema, NuGet API).
  Semver: breaking → major, feature → minor, else patch.
- **Floors:** the new version must exceed every burned version — check `git tag`
  including tags that live only on **side branches** (hotfixes are cut there;
  e.g. a `v32.0.0` tag on branch `32.0.0` while master says 31.1). Also check the
  package feeds.
- **Make sure the local clone cannot lie about tags.** `git remote -v` must list
  only `origin`. A stray second remote — e.g. a `glab-base` remote left behind
  by a `glab … -R <other-repo>` call, pointing at core-common — imports *that*
  repo's tags on every fetch (VS Code auto-fetch included): the transfer clone
  kept showing common's `v9…v31` as "relic transfer tags", purges came back
  within minutes, and in the kiwi August run `git push origin v19.0.0` pushed a
  2023 **common** commit as the transfer release tag. Remove such remotes, then
  compare `git tag -l` with `git ls-remote --tags origin` and delete every
  local-only tag before any tagging.
- **Semver precedents** (so the next run does not re-debate them): a required
  DataDB upgrade alone is *minor* (transfer 18.2.0 with DataDB 8.3.0, get-data
  3.1.0 with DataDB 8.7); a removed public property of a NuGet package is
  *major* even when no consumer used it (common 31.0.0); an internal refactor
  with unchanged API and configuration is a *patch* (auth 12.0.1). A consumer
  pinned to a *stable* producer version that is re-released in the same run is
  re-pinned to the new release — the release build validates the combination
  (auth 12.0.1 → Common 31.0.0).
- **Default scope rule: a repo with merged MRs belonging to a release-column
  ticket is IN the release** — including repos touched by *cross-repo* tickets
  homed elsewhere (e.g. a getdata-homed tooling ticket with MRs merged into
  common/config). That is the team's ticket-driven expectation.
- **Skipping such a repo is a deviation that needs an explicit team decision.**
  When the delta is build-infra/docs only (central package management, VS Code
  tasks, CLAUDE.md…) and the shipped payload is byte-equivalent, skipping and
  re-pinning consumers to the existing stable version is usually the better
  call (verify pin-equivalence: the prerelease pin's commit must not contain
  payload changes beyond that stable version) — but present it explicitly as
  "repo X has release-ticket MRs yet no payload change; convention says release,
  I recommend skipping", get approval, and **record the decision and rationale
  in the release summary comment** so the team can veto it asynchronously.
  (Kiwi precedent: common/config were skipped this way and the team retro-
  approved, deferring them to the next release — re-raise the policy question
  if it recurs.)
- **Skipped repos still get release housekeeping** (source builders check out the
  release-name tag in *every* repo):
  - tag the repo with the release name at the **consumed release commit** (the
    exact source of the pinned package version — possibly on a version side
    branch from a past hotfix-style release);
  - if master is *behind* that commit (side-branch release legacy), check whether
    it is a pure descendant and **fast-forward master** to it. Push with
    `-o ci.skip` when the package version is already published (the
    `publish public feed` jobs have no `--skip-duplicate`, so a re-run pipeline
    would go red on the duplicate push); same for the tag pushes in these repos;
  - then do the develop catch-up: merge master into develop (expect central-
    package-management vs inline-version csproj conflicts — keep develop's
    structure, the central props already pin the right versions), commit
    `Removed fixed patch version` (`version.json` → `"A.B"` of the *released*
    A.B), and drop any one-off release-branch CI plumbing that came over. This
    fixes NuGet prerelease ordering (develop prereleases must sort *above* the
    last release; e.g. `28.1.x-g…` < `29.0.0` was a latent wart).
- Present as a table: `repo: vOLD → vNEW — major/minor/patch because <one clause>`
  and get explicit approval. Once approved, the numbers are frozen.

## 3. Release order

NuGet dependency chain (producers before consumers):

```
core-common (Common, SdmxModels, SdmxStructureRegistry), core-config   [independent]
        → core-data-access (Common, Config, SdmxModels, SdmxStructureRegistry)
                → core-transfer (DataAccess.NuGet, Test.Shared, SdmxModels)
        → core-auth-management (Common only)
        → core-getdata (SdmxModels, SdmxStructureRegistry)
```

core-common publishes its three packages with **one version**: a consumer pins
every one of them it references (`DotStat.Common`, `DotStat.SdmxModels`,
`DotStat.SdmxStructureRegistry`) to the same release version. get-data
publishes no package: it is a consumer of core-common and is released after it.

`sdmxri-nsi-ws` and `dotstatsuite-docker-compose` are independent of the NuGet
chain; compose comes last (it pins everyone's released image tags).
Release NuGet packages are published to the **public feed (nuget.org) by the
master branch pipeline** — a consumer's re-pin can only be built after its
producers' master pipelines succeeded AND nuget.org finished indexing (check
`https://api.nuget.org/v3-flatcontainer/<package-id-lowercase>/index.json`).

## 4. Standard per-repo flow (.NET services)

Work in the repo itself if its working tree is safe (untracked files survive
branch switches), otherwise in a temporary `git worktree` — never disturb a WIP
branch with tracked modifications.

1. `git switch develop && git pull --ff-only origin develop`;
   `git switch master && git pull --ff-only origin master`.
2. **Merge develop into master with fast-forward allowed** (`git merge develop`,
   no `--no-ff` — mirrors Sourcetree with "create a new commit even if
   fast-forward" unchecked). If master has hotfix-era commits, conflicts are
   expected: verify per file that develop is the superset (fixes are re-landed on
   develop), resolve to develop's side, then assert the merged tree equals
   develop (`git diff develop` empty except intentionally kept master content).
3. **Release commit `Release vA.B.C`** (single-line message, no trailers):
   - `version.json`: `"A.B"` → `"A.B.C"` (always 3 parts; C=0 by default).
     Never merge develop's floating 2-part version to master unbumped — Nerdbank
     would mint versions below already-burned tags.
   - `CHANGELOG.md`: replace an `## Unreleased` section with the release version
     (cross-check it against the actual commit inventory — it is usually
     incomplete) or author the entry from scratch. **Follow each repo's own
     layout** — they differ:
     - getdata: `## vA.B.C` + rich sections (Breaking/Behavior/Configuration/
       Database compatibility/Issues), links `[#N](…/-/work_items/N)`.
     - data-access: `## A.B.C (DataDB vX.Y.Z, CommonDB vX.Y)` (no `v` prefix),
       `### Description` + `### Issues`. DB versions come from
       `DotStat.DbUp/DatabaseVersion.cs`.
     - transfer: `## vA.B.C` + `### Database compatibility`
       (StructureDB/DataDB/CommonDB) + `### Issues`.
     - auth: `## vA.B.C` + `### Description` + `### Issues`.
     - Ticket links only for tickets with actual code in this delta.
     - **Check the RENDERED output, never blindly copy broken precedent**: the
       historical data-access headings were `##33.0.0` (no space) — CommonMark
       does not treat that as a heading, so GitLab rendered it as text and
       autolinked `#33` into `##33 (closed).0.0`. Always `## ` with a space
       (kiwi feedback; the old headings were fixed in data-access!580).
   - **Pin `DotStat.*` dependencies to the release versions** in
     `Directory.Packages.props` (consumers only).
4. **Build + test with release dependencies:** temporarily move `local.props`
   aside (it swaps NuGet references to ProjectReferences and would mask pin
   errors), `dotnet restore`, build, run the repo's test command **in the same
   configuration CI uses** (transfer CI tests Debug; its `GetReferencedStructure`
   tests are known to fail under `-c Release` — pre-existing, not a blocker).
   Restore `local.props` afterwards.
5. **User review checkpoint** — show the release-commit diff, wait for approval.
6. Commit, `git push origin master`, **wait for a successful master pipeline**
   (it publishes NuGet to the public feed, pushes the Docker image and usually
   deploys staging). **Known exception — the postman-on-master circularity:**
   the get-data and transfer master pipelines run `mssql-postman-test` against
   the docker-compose **master** demo (`DOCKER_COMPOSE_BRANCH=master`), which is
   only updated at the end of the release, so that job fails on the first run
   *by design* and `deploy-staging` + `container_scanning` are skipped with it.
   Proceed once `unit test` and `release-refs` are green (neither service
   publishes a NuGet package, so there is no `publish public feed` job to wait
   for), and **retry the job after the compose release commit is pushed** — the retry
   also runs the skipped jobs. Before proceeding, confirm the failure is the
   pairing and not the code: the identical develop content's pipeline is green
   (its postman job pairs with compose develop), or a local `docker run` of the
   `:master` image reproduces the expected startup error. Signatures seen:
   `curl -sf … /health` exit 22 in the health wait (a DB-version prerequisite —
   get-data 3.1.0 on a DataDB 8.6 demo reports `Unhealthy`) and
   `container <svc> exited (139)` under `compose up --wait` (an unhandled startup
   exception — transfer 20.0.0 without `auth__sdmxAuthorizationUrl`).
7. `git branch A.B.C master && git push origin A.B.C` (version branch).
8. Tags: `git tag -a <releasename> -m "<releasename>" master` (annotated;
   create, or **move** with `git tag -f -a` + `git push -f origin <releasename>`
   if it exists) and `git tag -a vA.B.C -m "vA.B.C" master`. **Assert both
   resolve to master before pushing** (`git rev-parse 'vA.B.C^{commit}'`): a
   pre-existing local tag makes `git tag -a` fail — good — and if that check is
   skipped, `git push origin vA.B.C` pushes whatever the local tag is (see the
   stray-remote note in §2). Push both. **Tag pipelines only re-tag the existing
   Docker manifest** (`buildx imagetools`) — they need the master pipeline's
   image to exist, which is why step 6 must be green first. Wait for the
   branch/tag pipelines.
9. Merge-back: `git switch develop && git merge master` (fast-forwards), then
   commit `Removed fixed patch version` setting `version.json` back to `"A.B"`,
   push, wait for the develop pipeline.

## 5. Special repos

### dotstatsuite-docker-compose (demo)

- Released with the suite: merge develop→master, then a release commit named
  after the release (e.g. `Kiwi <orchestration-ticket-URL>`) setting the
  `demo/.env` image pins (`NSI/TRANSFER/AUTH/DBUP/GET_DATA_IMAGE_TAG`) to the
  release name tag; keep master's newer `JS_RELEASE_TAG`.
- **After the merge, diff master against develop**: the only difference must be
  the intended `.env` pins. Auto-merges here have silently kept stale master
  hunks before (ports, Kong settings, auth config) — take develop's file
  wholesale if in doubt.
- Named tag only (no `vX` tags, no GitLab release), **no merge-back to develop**
  (develop keeps floating `develop` pins), **no CI** (nothing to wait for).
- All pinned image tags must already exist on Docker Hub (release the services
  and re-tag NSI first).
- **Final / repeated run under the same name** (master already pins the release
  name from an earlier run): nothing is left for a separate release commit, so
  merge with `git merge --no-ff -m "<Name> <orchestration-ticket-URL>" develop`
  and let the merge commit be the named release commit. Front-end edits that
  live only on master (a newer `JS_RELEASE_TAG`, the data-viewer service
  removal) must survive; they show up in the residual diff as the only
  differences beside the pins.
- **config-data**: `repository/compare?from=master&to=develop` — front-end-only
  deltas (i18n, lock files) need nothing; a backend delta is merged
  develop→master only after the Docker named tags have moved.

### dotstatsuite-core-sdmxri-nsi-ws (NSI + MAAPI)

- Version convention: 4th digit = OECD-specific rebuild of the same upstream
  (e.g. `v10.11.6.1`). Release commit only touches `CHANGELOG.md` (no
  version.json — the version is injected at build time).
- **Refresh the SIS-CC mirrors of the ESTAT repositories first.** "Update
  SIS-CC mirrors of ESTAT repositories" is the first technical task on every
  NSI deploy ticket, and `build` clones `nsi`, `maapi.net` and
  `authorization.net` from those mirrors
  (`gitlab.com/sis-cc/eurostat-sdmx-ri/*.mirrored`) at the version branch
  pinned in `.gitlab-ci.yml` (`nsi_branch`, `maapi_branch`,
  `authorization_branch`) — a stale mirror silently builds a stale NSI. Use
  the `sync-mirrors` CI job of the nsi-ws project (bare-clone from the EC SDLC
  GitLab, `https://sdlc.webcloud.ec.europa.eu/sdmxri/source/<NAME>.git`, then
  `git push --mirror` to each SIS-CC mirror):
  - Run it **manually** in any pipeline (it is optional there and never
    blocks), or let a **pipeline schedule** with `SYNC_MIRRORS=true` run it
    automatically (then `allow_failure: false`, so a failed scheduled sync is
    visible). `SYNC_MIRRORS_DRY_RUN=true` is a non-destructive check;
    `SYNC_MIRRORS_REPOS` limits the run to a subset of the nine upper-case
    project names (`AUTHDB.SQL AUTHORIZATION.NET DR.NET
    ESTAT_SDMXSOURCE_EXTENSION.NET MAAPI.NET MSDB.SQL NSIWS.NET SDMXSOURCE.NET
    SR.NET`).
  - It needs the `ESTAT_GIT_TOKEN` (`read_repository` on the EC server) and
    `MIRROR_GIT_TOKEN` (`write_repository`, owned by a Maintainer of
    `sis-cc/eurostat-sdmx-ri` — every mirror's `master` is protected) CI/CD
    variables. They are **masked but deliberately not protected**, so the job
    runs from any branch; it fails fast with an explicit message when either
    is missing.
  - Expected trace when nothing changed upstream: `Everything up-to-date` for
    each repository, then `sync-mirrors: all repositories synced`. It is a
    mirror push: refs deleted on the ESTAT side are deleted on the mirror too.
    Afterwards confirm the mirrors carry the version branches the release pins.
  - Fallback: the local scripts in `estat-repository-sync/` (`init.all.sh`
    once, then `update.all.sh`). They need an EC SDLC access token in the git
    credential store (EU Login account; user name `oauth2`, token as the
    password) — see that directory's `README.md`.
- The `build` job is **manual** and reads `NSI_WS_VERSION`. Job-level variables
  via the play API do NOT reach it reliably — **create a pipeline with the
  variable instead**: `POST /projects/:id/pipeline` with JSON body
  `{"ref":"master","variables":[{"key":"NSI_WS_VERSION","value":"A.B.C.D"}]}`
  (needs `-H "Content-Type: application/json"`), then play the build job in
  that pipeline. Verify the trace line `Image target version = A.B.C.D`.
- CI pushes **unprefixed** image tags (`A.B.C.D`); manually re-tag on Docker Hub:
  `docker buildx imagetools create -t siscc/sdmxri-nsi-maapi:vA.B.C.D
  siscc/sdmxri-nsi-maapi:A.B.C.D` and the release-name tag. Same for
  `siscc/sdmxri-nsi`.
- **Version branch `A.B.C.D` from master too** (like every released repo —
  missed at kiwi and needed for the milestone `tree/<branch>` link).
- Git tags `vA.B.C.D` + release name; tag/develop pipelines stay in "manual"
  state — that is normal, do not wait on them. Merge-back to develop: yes.
- Staging deploys are separate **manual** jobs — a DevOps decision, highlight
  to the user rather than run.
- **Unchanged NSI** (the `nsi_branch` / `maapi_branch` / `authorization_branch`
  pins are identical on develop and master): no rebuild. Housekeeping only —
  fast-forward master to develop, move the release-name git tag to master, leave
  the resulting master pipeline in its `manual` state (never play `build`), keep
  the previous `vX.Y.Z.W` images, drop `:new:` from the milestone row, and say
  in the summary comment that the `kiwi` git tag now sits after the `vX` tag.

### core-common / core-config

- CI publishes to the public feed from the **master branch pipeline only**
  (`only: master`); tags trigger nothing. Often skippable entirely (see §2).
- core-common publishes three packages with one version: `DotStat.Common`,
  `DotStat.SdmxModels` (the SDMX-JSON structure models, published by get-data
  up to 3.1.x) and `DotStat.SdmxStructureRegistry` (the structure registry
  client that get-data and transfer share). A change to the models or to the
  client is therefore a core-common release, followed by its consumers.
- The first release that carries `DotStat.SdmxStructureRegistry` is the
  first-ever publish of that package id on nuget.org: expect the 403 of the
  nuget.org pitfall in §8 until the key may push it. `DotStat.SdmxModels`
  exists there already; its versions continue at the core-common version (31.x
  after 3.1.x).

### core-data-access

- Publishes `DotStat.DataAccess.NuGet` + `DotStat.Test.Shared` and two Docker
  images. **`siscc/dotstatsuite-devops-db-config` has no tag-triggered publish
  job** — after the release, re-tag it manually from the **release-commit
  short-SHA tag** the master pipeline pushed (verify its digest equals
  `:master` and is multi-arch first), never blindly from `:latest`:
  `docker buildx imagetools create -t siscc/dotstatsuite-devops-db-config:vA.B.C
  -t siscc/dotstatsuite-devops-db-config:<releasename>
  siscc/dotstatsuite-devops-db-config:<sha8>`. Docker Desktop's stored login is
  enough — do not probe it with `docker-credential-desktop list` (it hangs),
  just run the command and verify the tags on Docker Hub.
- Local tests need SQL Server (a local container works; CI uses a service).

## 6. Verification

- **Docker Hub**: for every released image check `vA.B.C` + release-name tags
  exist and are **multi-arch** (amd64+arm64):
  `https://hub.docker.com/v2/repositories/siscc/<repo>/tags/<tag>`.
  Anything missing → manual `imagetools create` re-tag (needs `docker login`
  with siscc push rights — ask the user).
- **Staging health** after each service's master pipeline:
  - getdata: `https://getdata-staging.siscc.org/health`
  - transfer: `https://transfer-demo.siscc.org/health`
  - auth: `https://authz-demo.siscc.org/health`
  Expect `Healthy` and `version: A.B.C+<release-commit-sha>`.
- **How staging deploys work** (kube-core-rp has **no CI**; manifests are applied
  by hand with `kubectl apply`): `deploy-staging` on a master pipeline only runs
  `kubectl set image`, so the pod restarts with whatever env the last apply
  left; dbup runs as **init containers** of the transfer and NSI deployments, so
  the transfer rollout migrates the staging DataDB — a service that requires the
  new DB version (get-data 3.1.0 → DataDB 8.7) must deploy *after* transfer;
  with one replica, a rolling update and a readiness probe, a new version that
  cannot start **never goes live while the old pod keeps serving**. A required
  new key (transfer 20.0.0 `auth__sdmxAuthorizationUrl`) therefore shows up as
  "staging still on the old version", not as an outage, until DevOps merges
  *and applies* the manifest. Raise the manifest MR at the version-proposal
  checkpoint and re-check the health page after the apply.
- **DevOps highlights** (report, don't do): open kube-core-rp MRs that are part
  of the release (staging manifests are merged/deployed at release time), NSI
  manual staging deploys, image-pin inconsistencies in the manifests.
- **Tag/branch alignment sweep across ALL repos** (including skipped ones):
  the release-name tag must exist everywhere, point at the consumed release
  content, and `master == <release-name> tag` must hold in every repo. Named
  tags are **annotated** by team convention. Verify against the **remote**
  (`git ls-remote origin refs/tags/<name> 'refs/tags/<name>^{}'`) — never trust
  local tags: `git fetch` silently keeps moved tags, so stale local tags are a
  recurring source of confusion (fix a clone with `git fetch --tags --force`).

## 7. GitLab wrap-up

1. **Close all the milestone's `s::release` tickets** (`state_event=close`;
   keep the `s::release` label — that is the convention). Closing notifies the
   watchers, so it is an approval checkpoint (§9) — run the closes as direct
   `glab api` calls, not from a wrapper script.
2. **GitLab releases**: name = tag = `vA.B.C`, empty description, on each
   released repo (`POST /projects/:id/releases` with `tag_name` + `name`).
   Not for docker-compose (named tags only).
3. **Milestone page** (group milestone description; externally visible, so an
   approval checkpoint — §9). The REST endpoint takes the milestone **id**, not
   the iid (`PUT groups/sis-cc/milestones/<id>`; `…/milestones?iids[]=<iid>`
   returns the id), and the stored text is CRLF — keep the line endings so the
   diff stays reviewable:
   - `## summary` table with ALL apps/svcs (released rows marked `:new:`):
     kubernetes | named tags | releases & semver tags | images | NuGet package.
     Repos not re-released keep their previous release row (e.g. common/config
     stay on the previous named tag). Verify every link.
   - **App/svc name links point to `/-/tree/<version-branch>`** when the branch
     exists, else the plain repo URL — **never to a tag** (kiwi feedback; this
     is also why every released repo needs its version branch, incl. nsi-ws).
   - `## changelogs` split into `### (mandatory) operational changelog` and
     `### (soft) config changelog`, with **version-stamped per-service blocks
     kept historically** — add `#### <svc> vNEW` blocks on top and leave the
     previous release's blocks (e.g. `#### get-data v1.0.1`) below.
   - **Operational changelog admission rule: ONLY breaking changes and
     mandatory operator actions** (config migrations, DB upgrades via dbup,
     deployment prerequisites/limitations). Features, fixes, image/build
     improvements do NOT belong there — they live in the repo changelogs and
     GitLab releases; remove them from the milestone (kiwi feedback).
   - **Link documentation, not tickets**: every operational/config line links
     the relevant README anchor (e.g.
     `https://gitlab.com/sis-cc/.stat-suite/dotstatsuite-core-getdata#dataspace`)
     or the functional documentation site — verify the anchor/key actually
     exists in the doc. A ticket link is acceptable only when no documentation
     exists yet, and that doc gap should be flagged (kiwi feedback).
   - `## compatibilities`: NSI version, JS release, DataDB/CommonDB/StructureDB.
4. **Orchestration ticket comment**: released components as a
   `previous → released + bump reason` table, NuGet versions, staging health
   versions, notes (tickets closed without code, release-time findings, pending
   DevOps items). **Write it to a file for the user to review — post only after
   explicit approval.**
   - **Use full cross-project URLs for every ticket reference**, never bare `#N`.
     The comment lives on the orchestration (QA) repo, so `#105` autolinks to a
     QA-repo issue — the wrong project. Link the actual repo's work item, e.g.
     `[get-data#105](https://gitlab.com/sis-cc/.stat-suite/dotstatsuite-core-getdata/-/work_items/105)`
     (kiwi v2.0.1 feedback).
   - **Always link the group milestone page**
     (`https://gitlab.com/groups/sis-cc/-/milestones/<iid>`) near the top, plus
     the GitLab release / version-branch / NuGet / Docker / staging-health URLs.

## 8. Pitfalls learned the hard way

- **zsh**: never name a loop variable `path` (it aliases `PATH` and breaks the
  shell mid-script).
- **compose `--wait` + one-shot services**: CI's compose fails when a one-shot
  service exits unless some service `depends_on` it with
  `service_completed_successfully` (the dbup pattern).
- **Fresh vs long-lived environments**: CI compose environments start with empty
  databases; local demos keep volumes (and seeded rows like the anonymous
  read-access authorization rule) across `compose up`. A test that passes
  locally and in QA can still fail deterministically in CI — compare the
  environment *state*, not just the code.
- **`glab api` with JSON bodies** needs `-H "Content-Type: application/json"`
  and `--input <file>`; nested form params (`job_variables_attributes`) silently
  don't work.
- **nuget.org**: pushing a brand-new package ID needs API-key permissions
  (expect 403 on first-ever publish; the group key may need updating), and
  indexing takes a few minutes — poll the flat-container index before building
  consumers.
- **Retry ≠ fresh evidence**: a red integration job that fails identically on
  rerun is deterministic; reproduce it in an isolated environment (fresh
  volumes, no host-port/name collisions: strip `container_name`, rename the
  network, `ports: !override []`) and read the service logs CI throws away.
  Watch host resources — a parallel SQL Server can OOM-kill the user's own demo.
- **`pipelines?sha=` needs the full 40-character SHA** — a short SHA returns an
  empty list and a watcher loops until its timeout; `pipelines?ref=master&per_page=1`
  is the quick alternative. Parse `glab api` output with a tolerant decoder
  (`json.JSONDecoder().raw_decode`) — it can carry trailing data.
- **macOS has no `timeout`**; use the tool's own timeout for long commands.
- **Auth build side effect**: building auth regenerates the tracked
  `DotStatServices.AuthorizationManagement/DotStatServices.AuthorizationManagement.xml`;
  `git checkout` it before committing the release.
- **Wrapper scripts vs direct commands**: an auto-mode classifier may block a
  shell script that performs mutating `glab` calls while the same calls typed
  inline are allowed — keep GitLab writes as direct commands.
- **Merge direction truth-check**: after any develop→master release merge,
  `git diff master develop` should reduce to exactly the intended release-only
  changes. Silent mis-merges happen when master carried old hotfix-era edits.

## 9. User-approval checkpoints (never skip)

1. Version numbers + which repos release (§2).
2. Each repo's release-commit diff before commit/push (§4.5).
3. Any scope addition mid-release (extra repo, CI/compose fix, image re-tags
   needing credentials).
4. Posting the orchestration-ticket comment (§7.4).
5. Closing the release tickets and editing the milestone description
   (§7.1, §7.3) — one approval may cover all three wrap-up actions.
