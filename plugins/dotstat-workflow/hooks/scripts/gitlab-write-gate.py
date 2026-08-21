#!/usr/bin/env python3
"""PreToolUse gate for externally visible GitLab writes.

Scans every Bash command for mutating glab / GitLab API calls (ticket or MR
comments, issue/MR create/edit, glab api POST/PUT/PATCH/DELETE, ...) and asks
for explicit confirmation, so a draft is always approved before anything is
posted — even when `glab` is broadly allowlisted. Read-only glab calls
(view/list/diff, `glab api` GETs) pass through silently.

Ships with the dotstat-workflow plugin; the team rule it enforces is
"Draft-First External Communication" in dotstatsuite-quality-assurance
ai/stat-suite-common.md.
"""

import json
import re
import sys

# `glab <resource> <subcommand>` pairs that write to GitLab. view/list/diff/
# checkout and friends deliberately stay unmatched so read-only work is
# prompt-free.
RESOURCE_WRITE_RE = re.compile(
    r"\bglab\s+(?:mr|issue|incident|release)\s+"
    r"(?:create|new|note|comment|reply|edit|update|merge|close|reopen|delete"
    r"|approve|revoke|rebase|subscribe|unsubscribe|upload|delete-asset)\b"
)

GLAB_API_RE = re.compile(r"\bglab\s+api\b")
# Explicit mutating method: -X POST, --method PUT, --method=DELETE, quoted too.
MUTATING_METHOD_RE = re.compile(
    r"(?:^|\s)(?:-X|--method)[=\s]+[\"']?(?:POST|PUT|PATCH|DELETE)\b",
    re.IGNORECASE,
)
# Explicit GET: fields are query parameters, the call stays read-only.
GET_METHOD_RE = re.compile(
    r"(?:^|\s)(?:-X|--method)[=\s]+[\"']?GET\b", re.IGNORECASE
)
# Field/body flags flip `glab api` from its GET default to POST.
FIELD_FLAG_RE = re.compile(r"(?:^|\s)(?:-f|-F|--field|--raw-field|--input)\b")


def is_gitlab_write(command: str) -> bool:
    if RESOURCE_WRITE_RE.search(command):
        return True
    if GLAB_API_RE.search(command):
        if MUTATING_METHOD_RE.search(command):
            return True
        if FIELD_FLAG_RE.search(command) and not GET_METHOD_RE.search(command):
            return True
    return False


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return  # unreadable input: never break unrelated tool calls
    if payload.get("tool_name") != "Bash":
        return
    command = (payload.get("tool_input") or {}).get("command") or ""
    if not is_gitlab_write(command):
        return
    # In dontAsk mode an "ask" decision is treated as "allow", which would
    # silently disarm the gate; bypassPermissions is not a mode that can
    # meaningfully prompt either. Deny there instead: the post can only
    # happen from a session that can show a prompt.
    if payload.get("permission_mode") in ("dontAsk", "bypassPermissions"):
        decision = "deny"
        reason = (
            "Blocked by the draft-first rule: externally visible GitLab "
            "writes need an interactive, per-post approval, and this "
            "permission mode cannot prompt. Show the draft in chat and let "
            "the developer post it, or re-run in a mode that can ask."
        )
    else:
        decision = "ask"
        reason = (
            "Externally visible GitLab write (draft-first rule): approve "
            "only if this exact content was shown as a draft and explicitly "
            "approved. Approval is per post."
        )
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": decision,
                    "permissionDecisionReason": reason,
                }
            }
        )
    )


if __name__ == "__main__":
    main()
