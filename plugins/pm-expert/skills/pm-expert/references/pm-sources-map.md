# Source map — where the authoritative answers live, and how to fetch them

The other reference files in this skill are a **navigation layer**. When a claim is exact,
contested, or load-bearing, come here and go to the source. Live GitLab state (labels, boards,
milestones, ticket contents) changes without notice — **always** query it rather than quoting a
reference note.

---

## 1. Published documentation (the process/policy authority)

| Topic | URL | Local path |
|---|---|---|
| Issue process & Definitions of Done | https://sis-cc.gitlab.io/dotstatsuite-documentation/contribution/issue-process/ | `dotstatsuite-documentation/content/contribution/issue process.md` |
| Report an issue | https://sis-cc.gitlab.io/dotstatsuite-documentation/contribution/report-an-issue/ | `dotstatsuite-documentation/content/contribution/report an issue.md` |
| Development guidelines | https://sis-cc.gitlab.io/dotstatsuite-documentation/contribution/development-guidelines/ | `dotstatsuite-documentation/content/contribution/development guidelines.md` |
| External contribution | — | `dotstatsuite-documentation/content/contribution/external-contribution.md` |
| Team members | — | `dotstatsuite-documentation/content/contribution/team members.md` |
| Product overview | https://sis-cc.gitlab.io/dotstatsuite-documentation/about/product-overview/ | `dotstatsuite-documentation/content/about/product overview.md` |
| Flight planner (roadmap) | https://sis-cc.gitlab.io/dotstatsuite-documentation/about/flight-planner/ | `dotstatsuite-documentation/content/about/release-and-maintenance-policy.md`'s sibling: `flight-planner.md` |
| Release & maintenance policy | https://sis-cc.gitlab.io/dotstatsuite-documentation/about/release-and-maintenance-policy/ | `dotstatsuite-documentation/content/about/release-and-maintenance-policy.md` |
| Changelog | https://sis-cc.gitlab.io/dotstatsuite-documentation/changelog/ | `dotstatsuite-documentation/content/changelog/` |
| Code of conduct | — | `dotstatsuite-documentation/content/about/code of conduct.md` |
| User-facing docs (DE / DLM / API / Excel add-in) | https://sis-cc.gitlab.io/dotstatsuite-documentation/ | `dotstatsuite-documentation/content/using-de/`, `using-dlm/`, `using-api/`, `using-dlm-excel-addin/` |

⚠️ The issue-process and report-an-issue pages are referenced as external resources by the **.Stat
Academy** (https://academy.siscc.org/contribute/) — their URLs are load-bearing. Any change
affecting them must be communicated to the Academy content admin in advance (stated in an HTML
comment at the top of both pages).

The local clone is typically at `dotstatsuite-documentation/` alongside the other repos. Prefer
the local file when it exists (it's the source the site is built from); fall back to WebFetch.

---

## 2. Issue templates

The templates are **defined once and applied to all sub-groups and sub-projects of `sis-cc`**.
Canonical bodies: **`dotstatsuite-quality-assurance/.gitlab/issue_templates/`** —
`Default.md`, `enhancement.md`, `support and bug.md`, `documentation.md`, `refactoring.md`,
`devops.md`, `Innovation Lab.md`.

Read them from the QA repo (local clone preferred):

```sh
cat "dotstatsuite-quality-assurance/.gitlab/issue_templates/enhancement.md"
glab api "projects/sis-cc%2F.stat-suite%2Fdotstatsuite-quality-assurance/repository/tree?path=.gitlab/issue_templates" 2>/dev/null
```

Don't look for `.gitlab/issue_templates/` inside an individual project — it isn't there (the
templates are inherited, not copied), and a repository-tree lookup returns 404. That is expected,
not a missing template.

---

## 3. Live GitLab state — the queries that matter

All via `glab` (authenticate once with `glab auth login`).

**Labels on a group or project** — always check before applying:

```sh
glab api "groups/sis-cc/labels?per_page=100"
glab api "groups/sis-cc%2F.stat-suite/labels?per_page=100"
glab api "projects/<url-encoded-path>/labels?per_page=100"
```

**Boards and their lists:**

```sh
glab api "groups/sis-cc/boards?per_page=50"
glab api "groups/sis-cc%2F.stat-suite/boards?per_page=50"
```

**Milestones** (naming series, what's active, what's next):

```sh
glab api "groups/sis-cc/milestones?per_page=60&state=active"
glab api "groups/sis-cc/milestones?per_page=60&state=closed"
```

**Issues by label** — the workhorse for triage and demand analysis:

```sh
# everything the PM team owns
glab api "groups/sis-cc/issues?labels=product-management&state=opened&per_page=100"

# unscheduled demand
glab api "groups/sis-cc/issues?labels=wish%20list&state=opened&per_page=100"

# one organisation's requests
glab api "groups/sis-cc/issues?labels=OECD%20request&state=opened&per_page=100"

# a milestone's contents
glab api "groups/sis-cc/issues?milestone=dotstatsuiteNET%40kiwi%20%F0%9F%A5%9D&per_page=100"

# a PM activity column
glab api "groups/sis-cc/issues?labels=pm::Understand%20the%20users&state=opened&per_page=100"
```

**Search across the group** (duplicate detection):

```sh
glab api "groups/sis-cc/search?scope=issues&search=<terms>"
```

**A single work item:**

```sh
glab api "projects/<url-encoded-path>/issues/<iid>"
glab api "projects/<url-encoded-path>/issues/<iid>/notes?per_page=100"
```

⚠️ **Pagination is a real trap here.** Group issue queries routinely exceed one page, and a
truncated first page has previously caused a release run to miss tickets. Always pass
`per_page=100` and follow `X-Next-Page` / check whether you got exactly `per_page` results.

⚠️ `glab` may print an "Update available" banner to stderr. Redirect it (`2>/dev/null`) before
piping JSON to a parser, or the parse will fail.

---

## 3b. User research artefacts and tools

The User feedback flow and the UCD cycle ([[dotstat-user-research-cycle]]) live largely **outside
GitLab**, so most of these can't be fetched — ask the **UTF (User research TaskForce)** or the PM
team for the current version rather than assuming:

| Artefact | Lives in | Reachable from here? |
|---|---|---|
| User survey | Microsoft Forms | No |
| Interview recordings | recordings store | No |
| User database | Excel | No |
| User dashboard | Power-BI | No |
| Audience profile, KPIs | Power-BI (+ Google Analytics) | No |
| **User personas** | **GitLab work item `dotstatsuite-documentation#203`** (persona cards as attached images) | **Yes** — read the work item. Three researched *data-user* personas: Juliette (student), Randy (policy analyst/journalist), Marie (data scientist). Summarised in [[dotstat-product-landscape]] §2b. Still unpublished — the ticket says "To update in the documentation" |
| **Data Explorer pop-up survey** | `Data_Explorer_user_survey.xlsx` (sheet `Form1`), plus a per-column analysis document | Partly — the **analysis is distilled into [[dotstat-de-survey-evidence]]**, which is enough for most PM questions. The workbook itself is not in GitLab; ask the PM team / UTF for it, and for any wave after 2025. ⚠️ The analysis document has no permanent home yet — worth filing alongside the personas |
| **API users survey** | — | ticket `dotstatsuite-documentation#204` |
| **Monthly user feedback epic** | **GitLab** | **Yes** — the one node that is queryable |
| Design workshop material | Figma / PPT / Miro | No |
| **Release newsletter** | **Mailchimp** (sent as SIS-CC from `newsletter@siscc.org`) | No — drafting only; sending is a human act against a real subscriber list. Past editions are linked in each newsletter's footer and alongside the changelog |
| Mandatory operation changelog | linked from the newsletter | Check `dotstatsuite-documentation` |

Find the monthly feedback epic and user-research work in GitLab:

```sh
glab api "groups/sis-cc/search?scope=issues&search=user%20feedback" 2>/dev/null
glab api "groups/sis-cc/issues?labels=User%20Research&state=opened&per_page=100" 2>/dev/null
glab api "groups/sis-cc/issues?labels=pm::Understand%20the%20users&state=opened&per_page=100" 2>/dev/null
```

---

## 4. Key URLs

- Group issues (all): https://gitlab.com/groups/sis-cc/-/issues
- Subgroup issues: https://gitlab.com/groups/sis-cc/.stat-suite/-/issues
- Milestones: https://gitlab.com/groups/sis-cc/-/milestones
- Boards: `https://gitlab.com/groups/sis-cc/-/boards/<id>` — PM Activities `9651710`,
  .NET/SQL dev `1200473`, JavaScript dev `1200479`, All development `834539`, Wish List
  `9337422`, Support by siscc members `9342444`, Support `7521347`, Accessibility Focus Group
  `9616797`; and `https://gitlab.com/groups/sis-cc/.stat-suite/-/boards/<id>` — Milestones
  `7061159`, Development `835786`.
- Wish list:
  https://gitlab.com/groups/sis-cc/-/issues?label_name%5B%5D=wish+list&scope=all&sort=weight_desc&state=opened
  (the `sort=weight_desc` in this documented URL is a leftover — weight is no longer used)
- .Stat Academy: https://academy.siscc.org/contribute/

---

## 5. Neighbouring capabilities — don't duplicate them

| Need | Use |
|---|---|
| Anything SDMX-technical, or how .Stat implements/extends SDMX | the **`sdmx-expert`** agent / skill (`/sdmx-expert:ask-sdmx`) |
| Actually creating the GitLab work item (project, template, label mechanics, `glab issue create`) | **`dotstat-workflow`**'s `create-ticket` skill |
| Opening merge requests for a ticket | **`dotstat-workflow`**'s `create-mr` skill |
| Running a backend release end-to-end | **`dotstat-workflow`**'s `backend-release` skill |
| Taking a backend ticket from URL to MR | **`dotstat-workflow`**'s `backend-dev-workflow` skill |

This plugin owns the **product judgement**; those own the **mechanics**. When a PM task ends in a
GitLab write, hand off rather than re-implementing.
