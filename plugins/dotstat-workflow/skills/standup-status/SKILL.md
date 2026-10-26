---
name: standup-status
description: Prepare the developer's status for the daily stand-up from their own GitLab activity — the previous working day (and the current morning, as a separate last group) grouped by ticket, each group headed by the exact ticket title as a working link, with what was pushed, opened, commented or closed, where the ticket stands now (s:: label, MR draft/ready/approved/merged and by whom, pipeline colour) and the time logged on it that day. Reads GitLab through glab only (events, timelogs, tickets, MRs); writes nothing. Use when asked "what did I do yesterday", "prepare my stand-up", "status for the daily", or for a short per-ticket report of one's own GitLab activity for a day.
---

# Stand-up status (.Stat Suite)

Purpose: turn the developer's own GitLab trail into the two-minute status they read
out at the daily stand-up — as short as possible, grouped by ticket, every reference
a working link, nothing recalled from memory. The reader is the developer; the
listeners are the team, so the text must stand on its own without the chat history.

Read-only: every call is a `glab api` GET plus one GraphQL query for the time logs.
Nothing is posted, labelled or edited.

## Inputs

- Nothing is required. The user is the `glab`-authenticated account; the day is the
  last working day with activity: the script starts at the previous weekday and,
  when it finds no event and no time logged there, treats it as a day off (a public
  holiday it cannot know) and steps back one weekday at a time, up to ten, naming
  the days it skipped. `--day` reports exactly that day.
- Needs `glab` authenticated (`glab auth status`) and Python 3.9 or newer.
- Optional: a specific day (`--day YYYY-MM-DD`), another user (`--user <username>`).
- Always include the current day as well (`--today`): anything done in the morning
  before the stand-up belongs in the report as a final, separate group.

## 1. Collect the facts with the script

```sh
python3 -I "<plugin>/skills/standup-status/scripts/standup-digest.py" --today
```

(`<plugin>` is this plugin's install directory; from the toolkit clone it is
`plugins/dotstat-workflow`.) The script prints a Markdown **digest** of raw facts and
is the only data source of the report:

- **Events** of the user on that day (local time), from `users/:id/events`: pushes,
  MRs opened, comments on tickets and MRs, tickets opened/closed. Each event is tied
  to its ticket by the ticket URL in the commit message or MR description (the team
  convention: every commit ends with the ticket URL), falling back to the MR's
  commits and finally to the `<iid>_` branch-name prefix; a merge commit and a
  deleted branch are tied through their merge request. A QA-repo MR for a getdata
  ticket therefore lands under the getdata ticket.
- **Time logged** per ticket on that day, from the GraphQL `timelogs(username:,
  startDate:, endDate:)` query — the REST events carry no time logs, and time may
  be logged on a ticket with no visible activity, so such tickets appear too. Time
  on a group-level work item (an epic) counts, and time on a merge request counts
  under the merge request's ticket. The query is sent as a GET, so the draft-first
  GitLab write gate stays silent.
- **Ticket state** now: open/closed, `s::` and `t::` labels, assignees, milestone.
- **MR state** now, for every MR touched: open/merged, draft or ready, reviewers,
  who approved, who merged and when, head-pipeline status with the failed job names.
- Events the script could not tie to a ticket are listed under "Not tied to a
  ticket" — tie them by hand (open the MR or commit) rather than dropping them.

Pitfalls the digest cannot see: marking an MR ready, label changes and approvals
are not user events, so they show only in the *state* lines; the day boundary is
the local time zone; `glab` must be authenticated (`glab auth status`).

## 2. Write the status

One group per ticket, previous day first, then **"Today, before the stand-up"** as
the last group (repeat a ticket there if it was touched both days). Per group:

```
**[<repo> #<iid>: <exact ticket title>](<ticket web_url>)**
- <what I did>: pushed / opened [MR !N](<url>) / commented / closed — one or two bullets, who merged if someone did.
- Status: <s:: label or closed>; <MR draft/ready, approved by X, merged by Y on <date>, pipeline green/red (failed jobs)>.
- Logged: <Nh | nothing>
```

Rules:

- **The heading is the exact ticket title** from GitLab, never paraphrased, as a
  link; the repo alias is the short form the team uses (`getdata`, `transfer`,
  `QA`, `ai-toolkit`, `oecd-deployment`); a group-level work item is headed
  `epic #<iid>`.
- **Every MR, ticket or pipeline mentioned is a full-URL link** — short `#N` / `!N`
  forms are not clickable outside their project.
- **Status says explicitly whether the work was already peer-reviewed or merged**,
  by whom, and what is still waiting (reviewer, pipeline, un-drafting, the QA MR of
  a merged service MR). Name people by username or first name, as the team does.
- **Logged** is the time on that ticket for that day; "nothing" when none, and a
  one-line total for the day under the previous-day group when it helps.
- **When the digest skipped days**, open the status with one line naming them as
  days off ("Friday 23 October: day off, no activity"), then the groups of the last
  active day under its own date, so the listeners know which day is being reported.
- Keep it short: no preamble, no explanation of the collection, no bullet longer
  than two sentences. Lead the reply with anything that changed since the user last
  looked (a merge, a red pipeline, a reassignment) — that is what they need to say.
- Report only what the digest shows. If the script failed for a repo (see its
  stderr), say so instead of filling the gap from memory.

## Availability

Ships in the **`dotstat-workflow`** plugin (`dotstat-ai` marketplace,
`dotstatsuite-ai-toolkit`).

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install dotstat-workflow@dotstat-ai
```
