#!/usr/bin/env python3
"""Save every research agent's brief and report out of Claude Code transcripts into reports/.

  harvest.py [--dir <backlog>] <transcript dir> ...
  harvest.py [--dir <backlog>] --said <YYYY-MM-DD> <transcript dir> ...
                                     the user's own lines since that day, to check that
                                     every idea of theirs has an entry

A transcript dir is a directory of session .jsonl files: a path, or the name of a project
directory under ~/.claude/projects. Name every project the round ran in, worktrees
included. The backlog is `--dir`, else $IDEAS_DIR, else the directory this script is in.

A report already in reports/ is left alone, so it is safe to run at the end of every
round: it catches a report nobody saved by hand. An agent counts as a research agent when
its description says research, arXiv or literature.

A report is found in three places, the longest wins: the Agent call's own result (an agent
run in the foreground), the task notification's <result> (one run in the background), and
the agent's own SubagentHandback call in its transcript under <session>/subagents/.

--said prints what the user typed, both as a turn and as a message queued while the
session was working. A queued message is recorded as an attachment, not as a user turn,
and an idea sent that way is the easiest one to answer in a sentence and never test.
"""
import glob
import json
import os
import re
import sys

SELF = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser("~/.claude/projects")
USAGE = "usage: harvest.py [--dir <backlog>] [--said <YYYY-MM-DD>] <transcript dir> ..."
RESEARCH = re.compile(r"arxiv|research|literature", re.I)


def texts(d):
    """Strings of a transcript line that may hold a task notification."""
    if d.get("type") == "queue-operation" and isinstance(d.get("content"), str):
        yield d["content"]
    a = d.get("attachment")
    if isinstance(a, dict) and isinstance(a.get("prompt"), str):
        yield a["prompt"]
    c = (d.get("message") or {}).get("content")
    if isinstance(c, str):
        yield c
    elif isinstance(c, list):
        for b in c:
            if isinstance(b, dict) and b.get("type") == "text":
                yield b.get("text", "")


def handbacks(session_file):
    """tool-use id of an Agent call -> the report its agent handed back."""
    out = {}
    for mf in glob.glob(session_file[:-len(".jsonl")] + "/subagents/*.meta.json"):
        meta = json.load(open(mf))
        best = ""
        jf = mf[:-len(".meta.json")] + ".jsonl"
        if not os.path.exists(jf):
            continue
        for line in open(jf):
            if "SubagentHandback" not in line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            c = (d.get("message") or {}).get("content")
            for b in c if isinstance(c, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "SubagentHandback":
                    t = max((v for v in b["input"].values() if isinstance(v, str)), key=len, default="")
                    best = max(best, t, key=len)
        if meta.get("toolUseId"):
            out[meta["toolUseId"]] = best
    return out


def session(f):
    """(timestamp, description, brief, report) of each research agent a session sent."""
    uses, res = {}, {}
    for line in open(f):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        c = (d.get("message") or {}).get("content")
        for b in c if isinstance(c, list) else []:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use" and b.get("name") in ("Agent", "Task"):
                old = uses.get(b["id"], ("", "", ""))
                uses[b["id"]] = (d.get("timestamp") or old[0], b["input"].get("description", ""), b["input"].get("prompt", ""))
            if b.get("type") == "tool_result":
                cc = b.get("content")
                t = cc if isinstance(cc, str) else "\n".join(x.get("text", "") for x in (cc or []) if isinstance(x, dict))
                if not t.startswith("Async"):
                    res[b.get("tool_use_id")] = max(res.get(b.get("tool_use_id"), ""), t, key=len)
        if "task-notification" in line:
            for t in texts(d):
                # several notifications may come in one text: take each block by itself
                for block in re.findall(r"<task-notification>.*?</task-notification>", t, re.S):
                    m = re.search(r"<tool-use-id>(.*?)</tool-use-id>", block)
                    r = re.search(r"<result>(.*)</result>", block, re.S)
                    if m and r:
                        res[m.group(1)] = max(res.get(m.group(1), ""), r.group(1), key=len)
    for i, t in handbacks(f).items():
        res[i] = max(res.get(i, ""), t, key=len)
    for i, (ts, desc, brief) in uses.items():
        if RESEARCH.search(desc):
            yield ts, desc, brief, res.get(i, "")


def said(f):
    """(timestamp, text) of each line the user wrote in a session, queued ones included."""
    for line in open(f):
        if '"user"' not in line and "queued_command" not in line:
            continue
        try:
            d = json.loads(line)
        except ValueError:
            continue
        a = d.get("attachment") or {}
        if a.get("type") == "queued_command" and a.get("commandMode") != "task-notification":
            found = [a.get("prompt")] if isinstance(a.get("prompt"), str) else []
        elif d.get("type") == "user" and not d.get("isMeta") and not d.get("isSidechain"):
            c = (d.get("message") or {}).get("content")
            found = [c] if isinstance(c, str) else [b.get("text", "") for b in c or [] if isinstance(b, dict) and b.get("type") == "text"]
        else:
            continue
        for t in found:
            t = re.sub(r"<system-reminder>.*?</system-reminder>", "", t, flags=re.S).strip()
            skip = ("<task-notification", "<agent-message", "<command-", "<local-command", "<side-sessions-event",
                    "This session is being continued", "[Request interrupted", "Claude Code was restarted")
            if t and not t.startswith(skip):
                yield d.get("timestamp", ""), t


def transcripts(names):
    """The session files of each named directory (a path, or a project under ~/.claude/projects)."""
    for name in names:
        d = name if os.path.isdir(name) else os.path.join(ROOT, name)
        for f in sorted(glob.glob(os.path.join(d, "*.jsonl"))):
            yield f


def main(argv):
    here = os.environ.get("IDEAS_DIR") or SELF
    if argv[:1] == ["--dir"] and len(argv) > 1:
        here, argv = os.path.abspath(argv[1]), argv[2:]
    since = None
    if argv[:1] == ["--said"]:
        if len(argv) < 2:
            print(USAGE, file=sys.stderr)
            return 2
        since, argv = argv[1], argv[2:]
    if not argv:
        print(USAGE, file=sys.stderr)
        return 2
    if since is not None:
        rows = {}
        for f in transcripts(argv):
            for ts, t in said(f):
                if ts[:10] >= since:
                    rows.setdefault(t[:200], (ts, t))
        for ts, t in sorted(rows.values()):
            print("%s | %s" % (ts[:16], " ".join(t.split())[:600]))
        return 0
    out = os.path.join(here, "reports")
    os.makedirs(out, exist_ok=True)
    new = 0
    for f in transcripts(argv):
        for ts, desc, brief, report in session(f):
            slug = re.sub(r"[^a-z0-9]+", "-", desc.lower()).strip("-")
            name = "%s_%s.md" % (ts[:16].replace(":", ""), slug)
            if os.path.exists(os.path.join(out, name)):
                continue
            if len(report) < 400:
                print("no report found yet: %s (%s)" % (name, os.path.basename(f)[:8]))
                continue
            body = "# %s\n\nsession %s, %s\n\n## Brief\n\n%s\n\n## Report\n\n%s\n" % (desc, os.path.basename(f)[:8], ts, brief, report)
            open(os.path.join(out, name), "w").write(body)
            print("saved " + name)
            new += 1
    print("%d new" % new)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
