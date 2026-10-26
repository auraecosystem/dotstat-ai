#!/usr/bin/env python3
"""Collect one GitLab user's activity for the stand-up, grouped by ticket.

Prints a Markdown digest of raw facts (events, time logged, ticket and MR
state) for the last working day with activity and, with --today, for the
current day up to now. A weekday with no event and no time logged counts as a
day off (a public holiday the script cannot know), so the digest steps back
from the previous weekday to the last one with activity and names the days it
skipped. The stand-up summary is written from this digest; the script itself
makes no judgement calls.

Reads GitLab through `glab api` GETs only (REST, plus one GraphQL query for the
time logs, also sent as a GET so the draft-first write gate stays silent). It
writes nothing. Needs Python 3.9 or newer.

Usage:
  standup-digest.py                 # last working day with activity
  standup-digest.py --today         # ... plus today, as a second section
  standup-digest.py --day 2026-10-13 [--today]   # exactly that day
  standup-digest.py --user someone  # another username (default: the glab user)
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import urllib.parse
from collections import defaultdict

# A project ticket or a group-level work item (epic): the path then starts with `groups/`.
TICKET_URL = re.compile(r"https://gitlab\.com/([\w./-]+?)/-/(?:work_items|issues|epics)/(\d+)")
BRANCH_IID = re.compile(r"^(\d+)_")
# The trailer GitLab writes into a merge commit: `See merge request <path>!<iid>`.
MERGE_REQUEST_REF = re.compile(r"See merge request [\w./-]+!(\d+)")
# How many weekdays without activity the default day may step back over.
MAX_DAYS_OFF = 10


def glab(path, *args):
    """Run `glab api <path>` and return the parsed JSON (None on error)."""
    cmd = ["glab", "api", path, *args]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        print(f"<!-- glab api {path} failed: {out.stderr.strip()[:200]} -->", file=sys.stderr)
        return None
    try:
        return json.loads(out.stdout)
    except json.JSONDecodeError:
        return None


def paged(path):
    items = []
    for page in range(1, 11):
        sep = "&" if "?" in path else "?"
        chunk = glab(f"{path}{sep}per_page=100&page={page}")
        if not chunk:
            break
        items += chunk
        if len(chunk) < 100:
            break
    return items


def previous_working_day(today):
    day = today - dt.timedelta(days=1)
    while day.weekday() >= 5:  # Saturday, Sunday
        day -= dt.timedelta(days=1)
    return day


# `astimezone()` without an argument converts with the local offset of that instant,
# so an event from before a summer-time change keeps its own hour and day.
def local_day(iso):
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone().date()


def local_time(iso):
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone().strftime("%H:%M")


def branch_ticket(path, ref):
    """The ticket named by the `<iid>_` prefix of a branch, or None."""
    found = BRANCH_IID.match(ref or "")
    return (path, int(found.group(1))) if found else None


class Resolver:
    """Caches project, ticket and MR lookups."""

    def __init__(self):
        self.projects = {}
        self.tickets = {}
        self.mrs = {}
        self.commit_tickets = {}

    def project(self, pid):
        if pid not in self.projects:
            p = glab(f"projects/{pid}") or {}
            self.projects[pid] = p.get("path_with_namespace", str(pid))
        return self.projects[pid]

    @staticmethod
    def short(path):
        if path.startswith("groups/"):
            return "epic"
        return path.rsplit("/", 1)[-1].replace("dotstatsuite-", "").replace("core-", "")

    def ticket(self, path, iid):
        key = (path, iid)
        if key not in self.tickets:
            if path.startswith("groups/"):  # a group-level work item (epic)
                enc = urllib.parse.quote(path.removeprefix("groups/"), safe="")
                t = glab(f"groups/{enc}/epics/{iid}") or {}
            else:
                enc = urllib.parse.quote(path, safe="")
                t = glab(f"projects/{enc}/issues/{iid}") or {}
            self.tickets[key] = {
                "path": path,
                "iid": iid,
                "title": t.get("title", f"#{iid}"),
                "url": t.get("web_url", f"https://gitlab.com/{path}/-/work_items/{iid}"),
                "state": t.get("state", "?"),
                "labels": [l for l in t.get("labels", []) if l.startswith(("s::", "t::"))],
                "assignees": [a["username"] for a in t.get("assignees", [])],
                "milestone": (t.get("milestone") or {}).get("title"),
            }
        return self.tickets[key]

    def mr(self, pid, iid):
        key = (pid, iid)
        if key not in self.mrs:
            m = glab(f"projects/{pid}/merge_requests/{iid}") or {}
            approvals = glab(f"projects/{pid}/merge_requests/{iid}/approvals") or {}
            pipeline = m.get("head_pipeline") or {}
            failed = []
            if pipeline.get("status") == "failed" and pipeline.get("id"):
                jobs = glab(f"projects/{pid}/pipelines/{pipeline['id']}/jobs?scope[]=failed") or []
                failed = [j["name"] for j in jobs]
            self.mrs[key] = {
                "iid": iid,
                "title": m.get("title", f"!{iid}"),
                "url": m.get("web_url", ""),
                "state": m.get("state", "?"),
                "draft": m.get("draft", False),
                "reviewers": [r["username"] for r in m.get("reviewers", [])],
                "approved_by": [a["user"]["username"] for a in approvals.get("approved_by", [])],
                "merged_by": (m.get("merged_by") or {}).get("username"),
                "merged_at": m.get("merged_at"),
                "pipeline": pipeline.get("status"),
                "failed_jobs": failed,
                "description": m.get("description") or "",
                "source_branch": m.get("source_branch") or "",
                "project": self.project(pid),
            }
        return self.mrs[key]

    def ticket_of_mr(self, pid, iid):
        m = self.mr(pid, iid)
        found = TICKET_URL.search(m["description"])
        if found:
            return found.group(1), int(found.group(2))
        commits = glab(f"projects/{pid}/merge_requests/{iid}/commits") or []
        for c in commits:
            found = TICKET_URL.search(c.get("message", ""))
            if found:
                return found.group(1), int(found.group(2))
        return branch_ticket(m["project"], m["source_branch"])

    def ticket_of_commit(self, pid, sha, ref):
        if (pid, sha) not in self.commit_tickets:
            c = glab(f"projects/{pid}/repository/commits/{sha}") or {}
            message = c.get("message", "")
            found = TICKET_URL.search(message)
            merge = MERGE_REQUEST_REF.search(message)
            if found:
                self.commit_tickets[(pid, sha)] = (found.group(1), int(found.group(2)))
            elif merge:  # a merge commit: its merge request names the ticket
                self.commit_tickets[(pid, sha)] = self.ticket_of_mr(pid, int(merge.group(1)))
            else:
                self.commit_tickets[(pid, sha)] = branch_ticket(self.project(pid), ref)
        return self.commit_tickets[(pid, sha)]

    def mr_of_branch(self, pid, ref):
        """The MR key of the newest merge request opened from that branch, or None."""
        enc = urllib.parse.quote(ref, safe="")
        found = glab(f"projects/{pid}/merge_requests?source_branch={enc}&order_by=updated_at&per_page=1") or []
        return (pid, found[0]["iid"]) if found else None


def describe(ev, res):
    """Return (ticket key or None, one-line description, MR key or None)."""
    pid = ev["project_id"]
    path = res.project(pid) if pid else "group"  # a group-level event (epic) names no project
    action = ev.get("action_name", "")
    tt = ev.get("target_type") or ""
    note = ev.get("note") or {}
    push = ev.get("push_data") or {}
    t = local_time(ev["created_at"])

    if push:
        sha = push.get("commit_to")
        ref = push.get("ref", "")
        mr = None
        if sha:
            ticket = res.ticket_of_commit(pid, sha, ref)
        else:
            # A deleted branch has no commit left to read; its merge request names the
            # ticket (the `<iid>_` prefix alone would point into the wrong project for
            # a branch opened in another repository, such as a QA coverage branch).
            mr = res.mr_of_branch(pid, ref)
            ticket = res.ticket_of_mr(*mr) if mr else None
        verb = {"created": "pushed new branch", "pushed": "pushed to", "removed": "deleted branch"}.get(push.get("action"), push.get("action"))
        title = push.get("commit_title")
        return ticket, f"{t} {verb} `{ref}` in {res.short(path)}" + (f": {title}" if title else ""), mr

    if note:
        kind = note.get("noteable_type")
        iid = note.get("noteable_iid")
        body = (note.get("body") or "").strip().replace("\n", " ")
        body = body[:160] + ("…" if len(body) > 160 else "")
        if kind == "MergeRequest":
            ticket = res.ticket_of_mr(pid, iid)
            return ticket, f"{t} commented on MR !{iid} ({res.short(path)}): {body}", (pid, iid)
        if kind in ("Issue", "WorkItem"):
            return (path, iid), f"{t} commented on the ticket: {body}", None
        return None, f"{t} commented on {kind} #{iid} ({res.short(path)}): {body}", None

    iid = ev.get("target_iid")
    title = ev.get("target_title") or ""
    if tt == "MergeRequest":
        ticket = res.ticket_of_mr(pid, iid)
        return ticket, f"{t} {action} MR !{iid} ({res.short(path)}): {title}", (pid, iid)
    if tt in ("Issue", "WorkItem"):
        return (path, iid), f"{t} {action} the ticket", None
    if tt == "Milestone":
        return None, f"{t} {action} milestone {title} ({res.short(path)})", None
    return None, f"{t} {action} {tt} #{iid} ({res.short(path)}) {title}".strip(), None


def timelogs(username, day, res):
    """Seconds logged per ticket that day, plus the lines for time not tied to a ticket."""
    # The offset of that day, not of today (summer time). GitLab reads an endDate at
    # midnight as the end of that day, so the window closes at 23:59:59 of the day.
    offset = dt.datetime(day.year, day.month, day.day, 12).astimezone().strftime("%z")
    start = f"{day.isoformat()}T00:00:00{offset}"
    end = f"{day.isoformat()}T23:59:59{offset}"
    query = (
        f'{{ timelogs(username: "{username}", startDate: "{start}", endDate: "{end}", first: 100) '
        "{ nodes { timeSpent issue { iid webUrl } mergeRequest { iid webUrl project { id } } } } }"
    )
    # GitLab answers GraphQL queries on a GET too; with `-f` alone glab would POST and
    # the draft-first write gate would ask to confirm a read.
    data = glab("graphql", "-X", "GET", "-f", f"query={query}") or {}
    nodes = ((data.get("data") or {}).get("timelogs") or {}).get("nodes") or []
    per_ticket = defaultdict(int)
    loose = []
    for n in nodes:
        issue, mr = n.get("issue"), n.get("mergeRequest")
        if issue:
            # The path comes from the web URL: a time log's `project` is null for a
            # group-level work item and, being non-nullable, fails the whole query.
            path = issue["webUrl"].removeprefix("https://gitlab.com/").split("/-/", 1)[0]
            per_ticket[(path, int(issue["iid"]))] += n["timeSpent"]
        elif mr:
            pid = int(mr["project"]["id"].rsplit("/", 1)[-1])  # gid://gitlab/Project/<id>
            ticket = res.ticket_of_mr(pid, int(mr["iid"]))
            if ticket:
                per_ticket[ticket] += n["timeSpent"]
            else:
                m = res.mr(pid, int(mr["iid"]))
                loose.append(f"{hours(n['timeSpent'])} logged on MR [{res.short(m['project'])} !{m['iid']}]({m['url']})")
    return per_ticket, loose


def hours(seconds):
    h = seconds / 3600
    return f"{h:g}h"


def collect(day, user_id, username, res):
    """The user's events of that local day, the time logged per ticket, and loose lines."""
    # `after` and `before` are exclusive UTC dates: ask for the UTC days around the
    # local day as well, then keep the events of the local day only.
    after = (day - dt.timedelta(days=2)).isoformat()
    before = (day + dt.timedelta(days=2)).isoformat()
    events = [e for e in paged(f"users/{user_id}/events?after={after}&before={before}&sort=asc")
              if local_day(e["created_at"]) == day]
    logged, loose = timelogs(username, day, res)
    return events, logged, loose


def has_activity(facts):
    return any(facts)


def section(label, day, facts, res, skipped=()):
    print(f"\n## {label} ({day.isoformat()}, {day.strftime('%A')})\n")
    for d in skipped:
        print(f"_No GitLab activity and no time logged on {d.isoformat()} ({d.strftime('%A')}): treated as a day off._")
    if skipped:
        print()
    events, logged, loose = facts

    groups = defaultdict(list)
    mrs_by_ticket = defaultdict(set)
    for ev in events:
        ticket, line, mr = describe(ev, res)
        if ticket:
            groups[ticket].append(line)
            if mr:
                mrs_by_ticket[ticket].add(mr)
        else:
            loose.append(line)
    for ticket in logged:
        groups.setdefault(ticket, [])

    if not groups and not loose:
        print("_No GitLab activity and no time logged._")
        return

    for ticket in sorted(groups, key=lambda k: (k[0], k[1])):
        info = res.ticket(*ticket)
        print(f"### [{res.short(info['path'])} #{info['iid']}: {info['title']}]({info['url']})")
        for line in groups[ticket]:
            print(f"- {line}")
        status = [info["state"]] + info["labels"]
        if info["assignees"]:
            status.append("assigned: " + ", ".join(info["assignees"]))
        if info["milestone"]:
            status.append("milestone: " + info["milestone"])
        print(f"- Ticket: {'; '.join(status)}")
        for mr_key in sorted(mrs_by_ticket[ticket]):
            m = res.mr(*mr_key)
            parts = [m["state"], "draft" if m["draft"] else "ready"]
            if m["reviewers"]:
                parts.append("reviewers: " + ", ".join(m["reviewers"]))
            if m["approved_by"]:
                parts.append("approved by: " + ", ".join(m["approved_by"]))
            if m["merged_by"]:
                parts.append(f"merged by {m['merged_by']} at {local_day(m['merged_at'])} {local_time(m['merged_at'])}")
            if m["pipeline"]:
                parts.append("pipeline: " + m["pipeline"] + (f" ({', '.join(m['failed_jobs'])})" if m["failed_jobs"] else ""))
            print(f"- MR [{res.short(m['project'])} !{m['iid']}]({m['url']}): {'; '.join(parts)}")
        print(f"- Logged: {hours(logged[ticket]) if ticket in logged else 'nothing'}")
        print()

    if loose:
        print("### Not tied to a ticket")
        for line in loose:
            print(f"- {line}")
        print()

    total = sum(logged.values())
    print(f"Time logged on {day.isoformat()}: {hours(total) if total else 'nothing'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--day", help="the day to report, exactly (YYYY-MM-DD); default: the last weekday with activity")
    ap.add_argument("--today", action="store_true", help="also report the current day so far")
    ap.add_argument("--user", help="GitLab username; default: the glab-authenticated user")
    args = ap.parse_args()

    me = glab("user") or {}
    username = args.user or me.get("username")
    if args.user and args.user != me.get("username"):
        u = (glab(f"users?username={args.user}") or [{}])[0]
        user_id = u.get("id")
    else:
        user_id = me.get("id")
    if not user_id or not username:
        sys.exit("Cannot resolve the GitLab user; run `glab auth status`.")

    today = dt.date.today()
    res = Resolver()
    print(f"# Stand-up digest for @{username}")
    if args.day:
        day = dt.date.fromisoformat(args.day)
        section("Reported day", day, collect(day, user_id, username, res), res)
    else:
        # A weekday without any event or time logged was a day off (a public holiday
        # the script cannot know): step back to the last weekday with activity.
        day = previous_working_day(today)
        facts = collect(day, user_id, username, res)
        skipped = []
        while not has_activity(facts) and len(skipped) < MAX_DAYS_OFF:
            skipped.append(day)
            day = previous_working_day(day)
            facts = collect(day, user_id, username, res)
        label = "Last working day with activity" if skipped else "Previous working day"
        section(label, day, facts, res, skipped)
    if args.today and today != day:
        section("Today, before the stand-up", today, collect(today, user_id, username, res), res)


if __name__ == "__main__":
    main()
