---
name: create-ticket
description: Open a GitLab issue / work item for a .Stat Suite change following the team's conventions — the right project, an issue-template-based body written for the PM team (symptom-first title, fixed section order, a plain-language check on everything above the technical part), the scoped label taxonomy (s:: workflow status, t:: type) plus a domain/component label, work-item URL referencing, and cross-links to related tickets/MRs. Grounded in the public contributor docs (Report an issue, Issue process & DoD) rather than invented rules. Use when asked to open/create/file a ticket or issue for the .Stat Suite, to turn a bug/feature/enhancement description into a properly-labelled GitLab work item, or to rewrite a ticket's title and description (e.g. after implementation) — the same rules apply to updates. The sibling of create-mr (which opens merge requests); this opens the ticket the MR will link to.
---

# Create ticket (.Stat Suite)

Open a GitLab **work item** (issue) that conforms to .Stat Suite conventions the first time.
Sibling of `create-mr`: this creates the ticket; `create-mr` links MRs back to it.

## Source of truth — read/point to these, don't reinvent

Public contributor documentation defines how issues are filed and processed; keep this skill
consistent with it:

- **Report an issue** — https://sis-cc.gitlab.io/dotstatsuite-documentation/contribution/report-an-issue/
  (`dotstatsuite-documentation/content/contribution/report an issue.md`): file in the right
  project, use the GitLab **issue Templates** (support-and-bug / enhancement / documentation).
- **Issue process & DoD** — https://sis-cc.gitlab.io/dotstatsuite-documentation/contribution/issue-process/:
  the production cycle (open → PO → Design → Dev .NET/SQL & JavaScript → peer-review → QA →
  release → closed) and per-step Definitions of Done. The `s::` labels mirror these stages.
- **Development guidelines** — https://sis-cc.gitlab.io/dotstatsuite-documentation/contribution/development-guidelines/.
- **Team vocabulary** — `dotstatsuite-quality-assurance/ai/glossary.md`: the canonical names of
  services and concepts ("Transfer service", "SDMX (NSI) web service", "data space"). Use them
  in the ticket text instead of internal or invented names.

These pages are referenced by the .Stat Academy (academy.siscc.org/contribute) — treat them
as authoritative.

## 0. Inputs

Gather (ask only what you cannot infer from the request):

1. **What** — a short description of the bug / feature / enhancement / task.
2. **Which project** — the repo the work actually targets (may differ from where it was
   noticed). If unclear, the *Report an issue* guidance says pick the simplest relevant one
   (e.g. `dotstatsuite-core-common`, `dotstatsuite-data-explorer`,
   `dotstatsuite-data-lifecycle-manager`). Confirm with the user when ambiguous.
3. **Type** — bug / QA bug / enhancement / feature / documentation / refactoring /
   techn. design / DevSecOps / support (drives the `t::` label and the template). Two of
   these choices follow a written rule, not a feeling:

   - **Bug or QA bug — by where it reproduces, not by who found it.** The group's label
     descriptions define `t::QA bug` as "a bug found during the test phase and BEFORE the
     code release" and `t::bug` as "a bug in the source code or a maintained application or
     deployed environment". So: the defect reproduces in a **released** version of the
     service (its latest release tag, or an older release still maintained) → `t::bug`,
     also when the development team found it on `develop`. It exists only on `develop`,
     introduced by work not yet released → `t::QA bug`. Check before labelling; it is
     usually cheap: does the code path exist on the release tag
     (`git show <tag>:<file>`), or does the demo stack on release images show it. If it
     truly cannot be determined, use `t::bug` and say so in the ticket — hiding a released
     defect is worse than one entry too many in the defect record. The choice matters:
     a `t::bug` enters the defect record, the release notes and the maintenance / hotfix
     policy; a `t::QA bug` was never shipped and needs none of that.
   - **Bug or enhancement — by what was promised, tested in this order:**
     1. Wrong or lost data, an error where a documented request should succeed, or a
        regression of something a released version did correctly → `t::bug`, always.
     2. The expected behaviour is written in .Stat's own contract — the service README
        (including a standard it claims compliance with), the documentation site, or the
        acceptance criteria of a closed ticket → `t::bug`.
     3. Everything else is a request: `t::enhancement` when it extends an operation that
        exists (a new case, a parameter, a format detail), `t::feature` for a new capability
        (a feature needs written functional specifications before implementation — the PO
        Definition of Done). This covers gaps against the SDMX standard the service never
        claimed to cover, behaviour the README documents as a limitation, and
        correct-but-slow behaviour.

     When it is not clear-cut after 1 and 2, **prefer the enhancement side**: a bug label
     asserts a promise the team never made and can trigger the hotfix path. Never use the
     tie-break to downgrade a defect that meets rule 1.
4. **Duplicate check** — the templates ask the reporter to search the backlog first; do it
   for them, with a few words from the symptom (not the cause):

   ```sh
   glab issue list --group sis-cc --search "<words from the symptom>"
   ```

   If a ticket already covers it, propose updating that ticket (§8) instead of a new one.

## 1. Audience — the top of the ticket is written for the PM team

The PM team triages, prioritises and tests from the **title and the first section**, and the
release notes are written from the same text. So the title and the first section describe what
a **user experiences** — what they did, what they got, what they expected — in words the user
who hit the problem would recognise. The cause, the code and the fix come further down, for the
developer who picks the ticket up.

Two readers, in this order:

1. **The PM team and the user who hit the problem.** The title and the first section must be
   enough to recognise the problem, judge how bad it is, and later test that it is gone.
2. **The developer.** Reads on for the root cause, the fix and the testing notes.

A technically fluent author — human or AI — writes cause-first by default; that is the failure
this rule prevents. Real example (`dotstatsuite-core-data-access` work item 173):

| | Title |
|---|---|
| ✗ cause-first, as filed | Metadata staging table and ROW_ID predicate use a different component set than the bulk-copy reader |
| ✓ symptom-first, as rewritten | SDMX-CSV uploads that leave out dimension columns (e.g. a referential-metadata delete file without TIME_PERIOD) end in "An unexpected error has occurred" instead of importing |

From the first title (and its code-level body) the PM team could not tell which uploads fail or
what a user sees. The second says what the user does, what they get, and quotes the message.

## 2. Title = symptom, not cause — and short

- **What the user does + what they get**, in one sentence, ideally with the expected outcome:
  "<action> ends in / returns / shows <result> instead of <expected>".
- **As short as it can be while still to the point.** Aim for about 120 characters; GitLab
  rejects titles over 255 and the changelog and release notes reuse the sentence as is. One
  action, one result, one quoted message or one example — the other symptoms, the second
  example and the comparison with another service belong in the Summary. Drop the expected
  outcome when the result already implies it ("… answers 400" needs no "instead of 200").
  Long real title, as filed: "Data requests that name the dataflow without its agency fail:
  `/rest/data/DSD_NAAG@DF_NAAG_III/all` answers 400 "Invalid value provided for flowRef.",
  `all,DSD_NAAG@DF_NAAG_III` answers 404, and the v2 route answers 204 No Content for the `*`
  agency, although both versions of the SDMX REST specification allow them" (over the limit);
  short: "Dataflow named without its agency (id-only, all, or * on v2) answers 400
  "Invalid value provided for flowRef.", 404 or 204 instead of resolving".
- **Quote the exact message** when there is one, as the user sees it (the UI or API text) —
  not the exception type, not the log line. Shorten a long message with "…" but keep its
  recognisable start.
- Name the affected operation in team vocabulary (glossary): "upload", "Transfer service",
  "Data Explorer" — not an internal component name.
- **No class, method, table or column names from the code base.** Identifiers the user typed
  or saw are part of the symptom and may appear as the user saw them: their own CSV column
  header, a dataflow ID, a query parameter, an HTTP status code.
- Enhancements and features use the same shape from the user's side — what the user wants to
  do and what they get today ("Shared Data Explorer links open in the viewer's locale, not the
  sharer's") — rather than a vague noun phrase ("Locale issue", "Staging table mismatch").

## 3. Pick the description template

The .Stat Suite projects take their **description templates from the group's file-template
project, `dotstatsuite-quality-assurance`** (`.gitlab/issue_templates/`: `support and bug`,
`enhancement`, `documentation`, `refactoring`, `devops`, `Innovation Lab`). GitLab offers them
in every project of the group, so a per-project `.gitlab/issue_templates/` lookup normally
returns 404 — read them from the QA repo (the sibling checkout, or the API):

```sh
glab api "projects/sis-cc%2F.stat-suite%2Fdotstatsuite-quality-assurance/repository/files/.gitlab%2Fissue_templates%2Fsupport%20and%20bug.md/raw?ref=master"
```

Use the template matching the type. A project may still ship its own templates
(`glab api "projects/<url-encoded-path>/repository/tree?path=.gitlab/issue_templates"`) — prefer
those when they exist. Strip the template's two HTML comments — the preamble and the
`/label ~t::support ~product-management ~s::review` line at the end: GitLab executes `/label`
in a description as a quick action, which would apply the template's default labels on top of
the ones you pass in §6 (`t::support` collides with `t::bug`). Fill the template's sections in
the order of §4 (for a bug: clear enough to identify and reproduce it — that is its review
DoD). If there is no template, write the §4 headings as a plain structured body.

## 4. Body order

Sections in this order, with these headings. Everything **above** the first technical heading
follows the plain-language rules of §5.

**Bug** (`t::bug`, `t::QA bug`, `t::support`):

1. **Summary** — what users see (the message, quoted); which uploads / requests / screens are
   affected (one line each, with what is expected instead); and, where a reader could assume
   otherwise, what is *not* affected.
2. **How to reproduce** — numbered steps a PM can follow on the QA environment, preferably
   with fixtures committed on the QA repo's `master` (a `FunctionalTests/postman/` folder name,
   a `FunctionalTests/Resources/` file — a local branch may be ahead) or a small inline file;
   then the observed and the expected result. Logs go as attachments or under "Root cause",
   not quoted here.
3. **Root cause** (technical) — the first heading where class, method, table and column names
   are allowed. Written for the developer.
4. **Fix / MRs** — what changed and the MR links in merge order; or the intended approach if
   not started.
5. **Testing notes** — what Postman or unit tests already cover; what still needs a manual
   check, and how to do it.

With the `support and bug` template: "Summary of the issue" is 1; "Steps to reproduce and live
example" and "Expected behaviour" are 2; keep ".Stat Suite version" — for a `t::bug` the
**released** version it reproduces on (the release tag, e.g. `get-data 3.1.0`), plus the
`develop` version from the repo's `version.json` when that is where it was found; for a
`t::QA bug` the `develop` version and the ticket or MR that introduced it, so the PM team sees
it was never released — and "Organisation using the .Stat Suite" (for an internal finding:
"found by the development team" plus what triggered it); then append 3–5. A ticket filed
before any analysis stops after 2. A ticket filed from an analysis but without a fix has 3 and
5, and 4 holds the intended approach. The rest is filled in when the ticket is updated after
implementation (§8).

**Enhancement / feature** (`t::enhancement`, `t::feature`):

1. **Context** — the user problem: who, what they try to do, what stops them today. Same
   plain-language rule as a bug summary.
2. **What** — the change, from the user's side first; the technical detail a developer needs
   may follow, explained in words before any identifier appears.
3. **Why** — the benefit, and who asked (the requester organisation).
4. **Acceptance criteria** — checkable by someone else on the QA environment.

With the `enhancement` template: the "As / I want / So that" story carries 1 and 3;
"Functional specifications" is 2; keep "Inputs" and "Organisation using the .Stat Suite"; then
append 4.

Other types (`documentation`, `refactoring`, `devops`, `techn. design`): use the matching
template as-is; the audience rule (§1) still applies to the title and the first paragraph.

## 5. Plain-language check — run it before showing the draft

Check the draft against this list and fix it **before** the confirmation step (§7). The draft
shown to the developer states the outcome.

- [ ] **Nothing from inside the code base above the technical heading** — no class, method,
  namespace, table, column, config-key or stack-trace names above "Root cause" (bug) or in
  "Context" (enhancement). Identifiers the user typed or saw — their own CSV header, a dataflow
  ID, a URL parameter, a status code — are fine.
- [ ] **Error texts quoted as the user sees them** — the UI / API response message, not the
  exception type or the log line.
- [ ] **Abbreviations expanded on first use** — "point-in-time (PIT) release", "data structure
  definition (DSD)", "metadata structure definition (MSD)". SDMX and the product names
  (.Stat Suite, Data Explorer, DLM) need no expansion.
- [ ] **Team vocabulary** per the glossary — "Transfer service", "SDMX (NSI) web service",
  "data space" (never "data source" for a backend database).
- [ ] **Title = symptom, and short** (§2) — action + result (+ quoted message), no cause, about
  120 characters; extra symptoms and examples moved to the Summary.
- [ ] **The first section answers the PM questions** — what is broken or wanted, for whom, how
  bad, how to tell it is fixed.
- [ ] **The type follows the rule** (§0, item 3) — `t::bug` only when it reproduces in a
  released version *and* a promise is broken (wrong or lost data, an error on a documented
  request, a regression, or behaviour the README, the docs or a closed ticket committed to);
  `t::QA bug` when the defect exists only on `develop`; otherwise `t::enhancement` /
  `t::feature`. The version field matches: the release tag for a bug, the introducing ticket
  for a QA bug.
- [ ] **Short sentences, one idea each** — the team works in English as a second language.

Report the outcome as one line in the draft, naming what was changed, e.g.
`Plain-language check: passed` or
`Plain-language check: rewrote the title (was cause-first); moved 3 class names under Root cause; expanded PIT`.

## 6. Labels — the scoped taxonomy

Apply, at minimum, a **type**, a **status**, and a **team-board** label:

- **Team-board label (required — this routes the ticket):** every ticket must carry
  **`.NET/SQL`** or **`JavaScript`**. The team kanban boards are filtered on these; a
  ticket without one **does not appear on any team's board** and will be missed. Pick by
  the code that will change (backend services → `.NET/SQL`; Data Explorer / DLM front-end
  → `JavaScript`; genuinely cross-stack → both). Context labels like `AI` or
  `Kubernetes/Config` are additive — they never replace the board label.
- **`t::` (type):** `t::bug`, `t::QA bug`, `t::enhancement`, `t::feature`,
  `t::documentation`, `t::refactoring`, `t::techn. design`, `t::DevSecOps`, `t::support`,
  `t::Innovation Lab`. Scoped: one per `::` family. `t::bug` / `t::QA bug` /
  `t::enhancement` / `t::feature` are chosen by the rule in §0, item 3.
- **`s::` (workflow status):** `s::scheduled backlog`, `s::implement`, `s::peer-review`,
  `s::qa`, `s::review`, `s::release`. New tickets usually start at the PM-review end
  (`s::review`) or, when the work is already scoped and ready to code, `s::implement` — pick
  per the *Issue process* stage the ticket is actually at.
- **Optional context:** `AI`, `Kubernetes/Config`, requester label (`OECD request`,
  `Eurostat`, `ABS request`, …), `Sec. severity:: critical|high` for security, milestone.

Verify the exact labels exist on the target project before applying (label sets vary
slightly per project):

```sh
glab api "projects/<url-encoded-path>/labels?per_page=100" | python3 -c 'import sys,json;[print(l["name"]) for l in json.load(sys.stdin)]'
```

## 7. Cross-references, then create it — confirm first

- Cross-link related tickets/MRs in the body; for **cross-repo** work, link the sibling
  tickets in the other repos (one ticket per repo, all cross-referenced) — matching the
  repo's existing history. Same-project tickets may use `#N`; anything in another project
  needs the full URL (a short reference resolves against the project it is posted in).
- **No AI attribution** anywhere.

Show the user the proposed **project, title, labels, body, and the plain-language check
outcome** (§5) and confirm before creating — a ticket notifies watchers. Then:

```sh
glab issue create --repo <group/project> \
  --title "<title>" \
  --label "<t::…>" --label "<s::…>" --label "<domain>" \
  --description "$(cat <body-file>)"
```

`glab issue create` errors if a label does not exist on the project — fix the label name and
retry (see §6). These projects surface issues as **work items**; reference the created
ticket by its `/-/work_items/<iid>` URL (that URL is what commits/MRs must end with, per
`create-mr`).

## 8. Updating a ticket

After implementation the title and description are usually rewritten: the cause and the fix
are now known, "Root cause", "Fix / MRs" and "Testing notes" get filled in, and the summary is
often sharpened. **The same rules apply as for a new ticket** — audience (§1), title (§2), body
order (§4), the plain-language check (§5) and the draft-first confirmation (§7): an edit
notifies watchers and leaves a visible history.

- Rewrite in place. Do not append "Update:" or dated paragraphs — the description describes
  the ticket as it stands now; the history lives in the comments.
- Re-check the **whole** text, not only the part you added: `--description` replaces the full
  description.
- The title is the sentence the changelog and the release notes reuse. If the fix showed the
  symptom was broader or narrower than filed, retitle.

```sh
glab issue update <iid> --repo <group/project> \
  --title "<title>" \
  --description "$(cat <body-file>)"
```

## Relationship to other skills

- **`create-mr`** consumes the work-item URL this skill produces.
- **`backend-dev-workflow`** calls this skill when a backend change needs a ticket opened
  before implementation; its hand-off step points here (§8) when the fix changed what the
  ticket should say.
- **`pm-expert:shape-request`** hands finished ticket content to this skill; §5 still runs on
  it before the draft is shown.

## Availability

Ships in the **`dotstat-workflow`** plugin (`dotstat-ai` marketplace,
`dotstatsuite-ai-toolkit`).

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install dotstat-workflow@dotstat-ai
```
