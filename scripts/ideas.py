#!/usr/bin/env python3
"""The idea backlog of a research loop: one file a direction, in one directory.

  ideas.py init <dir> --name <project> --subject "<what an idea changes>" --directions a,b,c
                                       start a backlog: directions.json, README.md, reports/,
                                       one file a direction, and a copy of this script and of
                                       harvest.py, so the directory needs nothing else
  ideas.py counts                      entries by direction and status
  ideas.py open [direction ...]        what is still worth a try: open, probed, candidate
  ideas.py list [--status s] [--direction d] [--grep text]
  ideas.py show <id> ...               whole entries
  ideas.py brief <direction> ...       the block a research agent's brief ends with: what
                                       the backlog already holds there, and the form to
                                       hand new ideas back in
  ideas.py add <file> [--force]        take in entries a research agent or a round wrote
  ideas.py set <id> <status> <text>    a new status, and a dated line added to the evidence
  ideas.py check                       every entry well formed, every id used once

Every command but init works on one backlog directory: `--dir <dir>` before the command,
else $IDEAS_DIR, else the directory this script is in.

An entry, in a direction's file:

  ### <id>: <title>
  - status: open | probed | candidate | kept | dropped | moot
  - source: arXiv ids, "own", the user's name; report <file under reports/>
  - idea: what would be done
  - evidence: what was measured and where, or "none"
  - reopen: what it would take to try it, or to try it again

`add` reads the same form with no id in the title and a `- direction:` line. It gives each
entry the next id of its direction. A file with a malformed entry is refused whole: nothing
is added. An entry that names an arXiv id some entry already names is not added but printed
beside that entry (the same paper found twice is one idea): bring anything new into the old
entry by hand, or pass --force when it is a different idea from the same paper.
"""
import datetime
import json
import os
import re
import shutil
import sys

SELF = os.path.dirname(os.path.abspath(__file__))
CONFIG = "directions.json"
STATUSES = ["open", "probed", "candidate", "kept", "dropped", "moot"]
LIVE = ["candidate", "probed", "open"]
FIELDS = ["status", "source", "idea", "evidence", "reopen"]
BRIEF_HEAD = """## What the backlog already holds

Every idea below is already recorded, with its status: open (never run), probed (a cheap
test that did not settle it), candidate (a measured gain, not built), kept (shipped),
dropped (tested and lost), moot (no longer applies). Do not hand any of them back as a new
idea, under another name or as a variant of the same paper applied the same way. A
different method toward the same goal IS new: say in its entry what differs from the
listed one, by id. To read a listed entry whole (what was measured, what a retry would
need): `python3 %(script)s --dir %(dir)s show <id>`. Read the dropped and probed
ones nearest your subject before you search, so that you look past them, not at them."""
BRIEF_TAIL = """
## How to end your report

End the report with two lists, and nothing after them.

**Updates**: one line for each listed idea you found something new about (a result that
changes its odds, a cheaper test, a reason a dropped one would now work):

- <id>: <what is new, with its source>

**New ideas**: one entry for each idea that is not in the list above, in exactly this form
(direction is one of: %(directions)s):

### <the idea in under twelve words, plain words>
- status: open
- direction: <direction>
- source: <arXiv ids with a short name, or where it comes from>
- idea: <what would be done to %(subject)s, in one to three sentences>
- evidence: none
- reopen: <what you predict it gives, what it would cost to try, and the nearest listed id if there is one>

Every paper or technique your report recommends appears in one of the two lists."""
ARXIV = re.compile(r"\b(\d{4}\.\d{4,5})\b")
README_FALLBACK = """# The idea backlog of {name}

Every idea about {subject}, tried or not, with what became of it. One file a direction;
`ideas.py` reads and writes them (`python3 ideas.py` alone prints its commands); `reports/`
holds each research agent's brief and report whole; `harvest.py` saves them from transcripts.
"""


class Backlog:
    """One backlog directory and what its directions.json says."""

    def __init__(self, here):
        self.here = here
        with open(os.path.join(here, CONFIG)) as f:
            cfg = json.load(f)
        self.name = cfg["name"]
        self.subject = cfg["subject"]
        self.heads = cfg["directions"]
        self.directions = list(self.heads)

    def path(self, direction):
        return os.path.join(self.here, direction + ".md")

    def load(self):
        """Every stored entry, with its id and direction."""
        out = []
        for d in self.directions:
            if not os.path.exists(self.path(d)):
                continue
            for e in parse(open(self.path(d)).read()):
                m = re.match(r"([a-z-]+-\d+): (.*)$", e["title"])
                e["id"], e["title"] = (m.group(1), m.group(2)) if m else ("", e["title"])
                e["direction"] = d
                out.append(e)
        return out

    def save(self, entries):
        for d in self.directions:
            mine = [e for e in entries if e["direction"] == d]
            if not mine and not os.path.exists(self.path(d)):
                continue
            what = (self.heads[d] or d).capitalize()
            head = "# %s\n\n%s. Form and rules: README.md; `ideas.py` reads and writes this file.\n\n" % (d, what)
            open(self.path(d), "w").write(head + "\n".join(render(e) for e in mine))


def parse(text):
    """Entries of a text: dicts with title and the fields, in order."""
    out, cur, key = [], None, None
    for line in text.splitlines():
        if line.startswith("### "):
            cur = {"title": line[4:].strip()}
            out.append(cur)
            key = None
        elif cur is None:
            continue
        else:
            m = re.match(r"- ([a-z-]+): ?(.*)$", line)
            if m and m.group(1) in FIELDS + ["direction"]:
                key = m.group(1)
                cur[key] = m.group(2).strip()
            elif key and line.strip() and not line.startswith("```"):
                cur[key] += " " + line.strip()
    return out


def render(e):
    lines = ["### %s: %s" % (e["id"], e["title"])]
    lines += ["- %s: %s" % (k, e.get(k, "")) for k in FIELDS]
    return "\n".join(lines) + "\n"


def number(e):
    return int(e["id"].rsplit("-", 1)[1])


def problems(entries):
    bad, seen = [], set()
    for e in entries:
        name = e["id"] or e["title"]
        if not re.match(r"%s-\d+$" % re.escape(e["direction"]), e["id"]):
            bad.append("%s: id does not fit its file (%s)" % (name, e["direction"]))
        if e["id"] in seen:
            bad.append("%s: id used twice" % name)
        seen.add(e["id"])
        if e.get("status") not in STATUSES:
            bad.append("%s: status %r" % (name, e.get("status")))
        for k in FIELDS:
            if not e.get(k):
                bad.append("%s: no %s" % (name, k))
    return bad


def faults(new, directions):
    """Why a file of new entries cannot be taken in, one line a fault."""
    bad = []
    for n in new:
        d = n.get("direction", "").strip()
        if d not in directions:
            bad.append("%s: direction %r is not one of: %s" % (n["title"], d, ", ".join(directions)))
        if n.get("status") not in STATUSES:
            bad.append("%s: status %r is not one of: %s" % (n["title"], n.get("status"), ", ".join(STATUSES)))
        for k in FIELDS:
            if not n.get(k):
                bad.append("%s: no %s" % (n["title"], k))
    return bad


def line(e):
    return "%-18s %-9s %s" % (e["id"], e["status"], e["title"])


def err(text):
    print(text, file=sys.stderr)


def init(args):
    opts, rest = {}, []
    it = iter(args)
    for a in it:
        if a in ("--name", "--subject", "--directions"):
            opts[a] = next(it, "")
        else:
            rest.append(a)
    directions = [d.strip() for d in opts.get("--directions", "").split(",") if d.strip()]
    if len(rest) != 1 or not opts.get("--name") or not opts.get("--subject") or not directions:
        err('usage: ideas.py init <dir> --name <project> --subject "<what an idea changes>" --directions a,b,c')
        return 2
    bad = [d for d in directions if not re.match(r"[a-z][a-z-]*$", d)]
    if bad:
        err("a direction is lower-case letters and hyphens: %s" % ", ".join(bad))
        return 2
    here = os.path.abspath(rest[0])
    if os.path.exists(os.path.join(here, CONFIG)):
        err("%s already holds a backlog (%s); nothing changed" % (here, CONFIG))
        return 1
    os.makedirs(os.path.join(here, "reports"), exist_ok=True)
    with open(os.path.join(here, CONFIG), "w") as f:
        json.dump({"name": opts["--name"], "subject": opts["--subject"],
                   "directions": {d: "" for d in directions}}, f, indent=2)
        f.write("\n")
    for script in ("ideas.py", "harvest.py"):
        src = os.path.join(SELF, script)
        if os.path.exists(src) and os.path.abspath(src) != os.path.join(here, script):
            shutil.copy(src, os.path.join(here, script))
    readme = os.path.join(here, "README.md")
    if not os.path.exists(readme):
        template = os.path.join(SELF, "..", "references", "backlog-readme.md")
        text = open(template).read() if os.path.exists(template) else README_FALLBACK
        open(readme, "w").write(text.replace("{name}", opts["--name"]).replace("{subject}", opts["--subject"]))
    backlog = Backlog(here)
    backlog.save([])
    for d in directions:
        if not os.path.exists(backlog.path(d)):
            open(backlog.path(d), "w").write("# %s\n\n" % d)
    print("backlog for %s in %s: %s" % (opts["--name"], here, ", ".join(directions)))
    return 0


def main(argv):
    here = os.environ.get("IDEAS_DIR") or SELF
    if argv[:1] == ["--dir"]:
        if len(argv) < 2:
            err("usage: ideas.py --dir <dir> <command> ...")
            return 2
        here, argv = os.path.abspath(argv[1]), argv[2:]
    if not argv:
        print(__doc__)
        return 2
    cmd, args = argv[0], argv[1:]
    if cmd == "init":
        return init(args)
    if not os.path.exists(os.path.join(here, CONFIG)):
        err("%s holds no %s: start a backlog there with `ideas.py init`" % (here, CONFIG))
        return 2
    b = Backlog(here)
    entries = b.load()
    if cmd == "counts":
        print("%-16s" % "" + "".join("%10s" % s for s in STATUSES) + "%8s" % "all")
        for d in b.directions + [None]:
            mine = [e for e in entries if d is None or e["direction"] == d]
            row = "".join("%10d" % sum(e["status"] == s for e in mine) for s in STATUSES)
            print("%-16s" % (d or "all") + row + "%8d" % len(mine))
    elif cmd == "open":
        for d in args or b.directions:
            mine = [e for e in entries if e["direction"] == d and e["status"] in LIVE]
            if mine:
                print("\n## %s%s" % (d, " (%s)" % b.heads[d] if b.heads.get(d) else ""))
                for e in sorted(mine, key=lambda e: (LIVE.index(e["status"]), number(e))):
                    print(line(e))
    elif cmd == "list":
        want = {"--status": None, "--direction": None, "--grep": None}
        for k, v in zip(args[::2], args[1::2]):
            want[k] = v
        for e in entries:
            if want["--status"] and e["status"] != want["--status"]:
                continue
            if want["--direction"] and e["direction"] != want["--direction"]:
                continue
            if want["--grep"] and want["--grep"].lower() not in render(e).lower():
                continue
            print(line(e))
    elif cmd == "show":
        for e in entries:
            if e["id"] in args:
                print(render(e))
    elif cmd == "brief":
        dirs = [d for d in args if d in b.directions]
        if not dirs or len(dirs) != len(args):
            err("usage: ideas.py brief <%s> ..." % " | ".join(b.directions))
            return 2
        print(BRIEF_HEAD % {"script": os.path.join(here, "ideas.py"), "dir": here})
        for d in dirs:
            print("\n%s%s:" % (d, " (%s)" % b.heads[d] if b.heads.get(d) else ""))
            for e in entries:
                if e["direction"] == d:
                    ids = sorted(set(ARXIV.findall(e["source"])))
                    print("- %s [%s] %s%s" % (e["id"], e["status"], e["title"], " (%s)" % ", ".join(ids) if ids else ""))
        print(BRIEF_TAIL % {"directions": " | ".join(b.directions), "subject": b.subject})
    elif cmd == "add":
        force = "--force" in args
        files = [a for a in args if a != "--force"]
        if len(files) != 1 or not os.path.exists(files[0]):
            err("usage: ideas.py add <file> [--force]")
            return 2
        new = parse(open(files[0]).read())
        bad = faults(new, b.directions)
        if bad:
            err("REFUSED, nothing added:\n" + "\n".join(bad))
            return 1
        added = 0
        for n in new:
            d = n["direction"].strip()
            ids = set(ARXIV.findall(n["source"]))
            old = [e for e in entries if ids & set(ARXIV.findall(e["source"]))]
            if old and not force:
                print("SEEN: %s [%s, %s]" % (n["title"], d, n["status"]))
                for e in old:
                    print("      " + line(e))
                continue
            nums = [number(e) for e in entries if e["direction"] == d]
            n["id"] = "%s-%d" % (d, max(nums, default=0) + 1)
            n["direction"] = d
            entries.append(n)
            added += 1
            print("added " + line(n))
        b.save(entries)
        print("%d added of %d" % (added, len(new)))
    elif cmd == "set":
        ident, status, text = (args + ["", ""])[0], (args + ["", ""])[1], " ".join(args[2:])
        hit = [e for e in entries if e["id"] == ident]
        if not hit or status not in STATUSES or not text:
            err("usage: ideas.py set <id> <%s> <what was measured and where>" % " | ".join(STATUSES))
            return 2
        e = hit[0]
        stamp = datetime.date.today().isoformat()
        was = "" if e["evidence"].strip().lower() in ("none", "none.") else e["evidence"] + " "
        e["evidence"] = "%s[%s, was %s] %s" % (was, stamp, e["status"], text)
        e["status"] = status
        b.save(entries)
        print(render(e))
    elif cmd == "check":
        bad = problems(entries)
        print("\n".join(bad) if bad else "%d entries, all well formed" % len(entries))
        return 1 if bad else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
