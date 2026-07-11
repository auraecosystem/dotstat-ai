---
name: create-ticket
description: Open a GitLab issue / work item for a .Stat Suite change following the team's conventions — the right project, an issue-template-based body, the scoped label taxonomy (s:: workflow status, t:: type) plus a domain/component label, work-item URL referencing, and cross-links to related tickets/MRs. Grounded in the public contributor docs (Report an issue, Issue process & DoD) rather than invented rules. Use when asked to open/create/file a ticket or issue for the .Stat Suite, or to turn a bug/feature/enhancement description into a properly-labelled GitLab work item. The sibling of create-mr (which opens merge requests); this opens the ticket the MR will link to.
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

These pages are referenced by the .Stat Academy (academy.siscc.org/contribute) — treat them
as authoritative.

## 0. Inputs

Gather (ask only what you cannot infer from the request):

1. **What** — a short description of the bug / feature / enhancement / task.
2. **Which project** — the repo the work actually targets (may differ from where it was
   noticed). If unclear, the *Report an issue* guidance says pick the simplest relevant one
   (e.g. `dotstatsuite-core-common`, `dotstatsuite-data-explorer`,
   `dotstatsuite-data-lifecycle-manager`). Confirm with the user when ambiguous.
3. **Type** — bug / enhancement / feature / documentation / refactoring / techn. design /
   DevSecOps / support (drives the `t::` label and the template).

## 1. Pick the description template

Projects define GitLab **description templates** under `.gitlab/issue_templates/` (and/or
project settings). Detect and use the one matching the type rather than a bare body:

```sh
glab api "projects/<url-encoded-path>/repository/tree?path=.gitlab/issue_templates" 2>/dev/null
```

Common templates: **support and bug**, **enhancement**, **documentation**. Fill the
template's sections (for a bug: clear enough to identify and reproduce it — that is its
review DoD). If a project has no template, write a clear structured body (Context / What /
Why / Acceptance criteria) in the same spirit.

## 2. Labels — the scoped taxonomy

Apply, at minimum, a **type**, a **status**, and a **team-board** label:

- **Team-board label (required — this routes the ticket):** every ticket must carry
  **`.NET/SQL`** or **`JavaScript`**. The team kanban boards are filtered on these; a
  ticket without one **does not appear on any team's board** and will be missed. Pick by
  the code that will change (backend services → `.NET/SQL`; Data Explorer / DLM front-end
  → `JavaScript`; genuinely cross-stack → both). Context labels like `AI` or
  `Kubernetes/Config` are additive — they never replace the board label.
- **`t::` (type):** `t::bug`, `t::QA bug`, `t::enhancement`, `t::feature`,
  `t::documentation`, `t::refactoring`, `t::techn. design`, `t::DevSecOps`, `t::support`,
  `t::Innovation Lab`. Scoped: one per `::` family.
- **`s::` (workflow status):** `s:: scheduled backlog`, `s::implement`, `s::peer-review`,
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

## 3. Title + cross-references

- Concise, action-first title (e.g. "Return 401 instead of a masked 404 for unauthorized
  reads"), not a vague noun phrase.
- Cross-link related tickets/MRs in the body; for **cross-repo** work, link the sibling
  tickets in the other repos (one ticket per repo, all cross-referenced) — matching the
  repo's existing history.
- **No AI attribution** anywhere.

## 4. Create it, confirm first

Show the user the proposed **project, title, labels, and body** and confirm before creating
(a ticket notifies watchers). Then:

```sh
glab issue create --repo <group/project> \
  --title "<title>" \
  --label "<t::…>" --label "<s::…>" --label "<domain>" \
  --description "$(cat <body-file>)"
```

`glab issue create` errors if a label does not exist on the project — fix the label name and
retry (see step 2). These projects surface issues as **work items**; reference the created
ticket by its `/-/work_items/<iid>` URL (that URL is what commits/MRs must end with, per
`create-mr`).

## Relationship to other skills

- **`create-mr`** consumes the work-item URL this skill produces.
- **`backend-dev-workflow`** calls this skill when a backend change needs a ticket opened
  before implementation.

## Availability

Ships in the **`dotstat-workflow`** plugin (`dotstat-ai` marketplace,
`dotstatsuite-ai-toolkit`).

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install dotstat-workflow@dotstat-ai
```
