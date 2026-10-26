#!/usr/bin/env python3
"""Collect one GitLab user's activity for the stand-up, grouped by ticket.

Prints a Markdown digest of raw facts (events, time logged, ticket and MR
state) for the previous working day and, with --today, for the current day
up to now. The stand-up summary is written from this digest; the script
itself makes no judgement calls.

Reads GitLab through `glab api` only (REST GETs plus one GraphQL query for the
time logs). It writes nothing.

Usage:
  standup-digest.py                 # previous working day
  standup-digest.py --today         # ... plus today, as a second section
  standup-digest.py --day 2026-10-13 [--today]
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

TICKET_URL = re.compile(r"https://gitlab\.com/([\w./-]+?)/-/(?:work_items|issues)/(\d+)")
BRANCH_IID = re.compile(r"^(\d+)_")
LOCAL_TZ = dt.datetime.now().astimezone().tzinfo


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


def local_day(iso):
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(LOCAL_TZ).date()


def local_time(iso):
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(LOCAL_TZ).strftime("%H:%M")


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
        found = BRANCH_IID.match(m["source_branch"])
        if found:
            return m["project"], int(found.group(1))
        return None

    def ticket_of_commit(self, pid, sha, ref):
        if (pid, sha) not in self.commit_tickets:
            c = glab(f"projects/{pid}/repository/commits/{sha}") or {}
            found = TICKET_URL.search(c.get("message", ""))
            if found:
                self.commit_tickets[(pid, sha)] = (found.group(1), int(found.group(2)))
            else:
                found = BRANCH_IID.match(ref or "")
                self.commit_tickets[(pid, sha)] = (self.project(pid), int(found.group(1))) if found else None
        return self.commit_tickets[(pid, sha)]


def describe(ev, res):
    """Return (ticket key or None, one-line description, MR key or None)."""
    pid = ev["project_id"]
    path = res.project(pid)
    action = ev.get("action_name", "")
    tt = ev.get("target_type") or ""
    note = ev.get("note") or {}
    push = ev.get("push_data") or {}
    t = local_time(ev["created_at"])

    if push:
        sha = push.get("commit_to")
        ref = push.get("ref", "")
        ticket = res.ticket_of_commit(pid, sha, ref) if sha else None
        verb = {"created": "pushed new branch", "pushed": "pushed to", "removed": "deleted branch"}.get(push.get("action"), push.get("action"))
        return ticket, f"{t} {verb} `{ref}` in {res.short(path)}: {push.get('commit_title', '')}", None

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


def timelogs(username, day):
    # The offset of that day, not of today (summer time). GitLab reads an endDate at
    # midnight as the end of that day, so the window closes at 23:59:59 of the day.
    offset = dt.datetime(day.year, day.month, day.day, 12).astimezone().strftime("%z")
    start = f"{day.isoformat()}T00:00:00{offset}"
    end = f"{day.isoformat()}T23:59:59{offset}"
    query = (
        f'{{ timelogs(username: "{username}", startDate: "{start}", endDate: "{end}", first: 100) '
        "{ nodes { timeSpent spentAt summary issue { iid webUrl } mergeRequest { iid webUrl } } } }"
    )
    data = glab("graphql", "-f", f"query={query}") or {}
    nodes = ((data.get("data") or {}).get("timelogs") or {}).get("nodes") or []
    per_ticket = defaultdict(int)
    for n in nodes:
        target = n.get("issue") or n.get("mergeRequest")
        if not target:
            continue
        # The path comes from the web URL: `project` is null for a group-level work item
        # and, being non-nullable, fails the whole query when requested.
        path = target["webUrl"].removeprefix("https://gitlab.com/").split("/-/", 1)[0]
        per_ticket[(path, int(target["iid"]))] += n["timeSpent"]
    return per_ticket


def hours(seconds):
    h = seconds / 3600
    return f"{h:g}h"


def section(label, day, user_id, username, res):
    print(f"\n## {label} ({day.isoformat()}, {day.strftime('%A')})\n")
    after = (day - dt.timedelta(days=1)).isoformat()
    before = (day + dt.timedelta(days=1)).isoformat()
    events = [e for e in paged(f"users/{user_id}/events?after={after}&before={before}&sort=asc")
              if local_day(e["created_at"]) == day]
    logged = timelogs(username, day)

    groups = defaultdict(list)
    mrs_by_ticket = defaultdict(set)
    loose = []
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
    ap.add_argument("--day", help="the day to report (YYYY-MM-DD); default: the previous working day")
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
    day = dt.date.fromisoformat(args.day) if args.day else previous_working_day(today)
    res = Resolver()
    print(f"# Stand-up digest for @{username}")
    section("Previous working day", day, user_id, username, res)
    if args.today and today != day:
        section("Today, before the stand-up", today, user_id, username, res)


if __name__ == "__main__":
    main()
