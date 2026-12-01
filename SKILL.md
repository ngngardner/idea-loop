---
name: idea-loop
description: "Use when a goal has a score that can be measured again and many ways to move it: hill climbing a model, a ranker, a prompt or a pipeline; 'autoresearch'; 'continue climbing'; 'do N more iterations'; 'improve the metric'; a climb that has plateaued, or that keeps retrying what an earlier session already tried. Use for /idea-loop."
---

# Idea loop

A research loop for anything with a score: test the measure, keep every idea in a backlog on
disk, change one thing at a time, keep a change only when it beats the noise, and leave a
record the next session can start from.

**Core principle:** the climb is only as good as its number and its memory. A number nobody
tested gets climbed in the wrong direction; an idea nobody wrote down gets tried twice or
never.

## When to use

- A system that can be scored again and again, and changed one thing at a time.
- A climb that spans sessions, or that a person will pick up later.
- A plateau: several changes in a row that did not help.

Not for a one-off fix, or a change with one obvious answer. When nobody can score the goal
yet, building the score is the first job: start at "Before the first round".

## Start or resume

| What you find | Do |
| :--- | :--- |
| The project has a backlog directory (a `directions.json` in it) | Read its `README.md` and the last round's write-up, run `python3 ideas.py open`, go to "A round" |
| No backlog yet | Set one up (below), then "Before the first round" |

**Setting up a backlog.** Save this skill's `scripts/ideas.py` and `scripts/harvest.py` into
one directory (copy them from the skill's `scripts/` directory). Then:

```
python3 ideas.py init <backlog dir> --name "<the project>" \
    --subject "<what an idea changes, e.g. the ranker or its measure>" \
    --directions measure,<direction>,<direction>,other
```

`init` copies both scripts and a README of the rules into the backlog, so the directory
needs nothing else afterwards. Directions are the project's own: the handful of places an
idea can act (`measure` and `other` belong in every list). Put the backlog where the
project's notes live and commit it there.

## Before the first round

A round does not start until these exist, written in the project's first write-up
(`references/measure-first.md` has the detail and the tests):

1. **The number**, and the command that prints it.
2. **Tests the number passed:** things whose order is known come out in that order; a thing
   compared with itself reads as no difference.
3. **The noise floor:** the spread of the number over repeated runs of one configuration.
4. **A held-out set** the climb never looks at, and a slower check (a judge, a person) for
   the end of a round.
5. **The keep rule:** keep a change when the number improves by more than the noise floor
   and no guard gets worse by more than its own.

## A round

Each step leaves something on disk. `references/round.md` has the commands and the forms.

1. **Start from the backlog:** `python3 ideas.py open`. Pick from it before asking for more.
2. **Send for ideas when what is open does not fit, and on every plateau:** one research
   agent per direction, each brief ending with `python3 ideas.py brief <direction>`.
3. **Store every idea when it arrives, before any is tried:** `harvest.py`, then
   `ideas.py add`. The user's ideas go in the same way the day they are said, a message sent
   while you were working included.
4. **One change per experiment.**
5. **A smoke per change** (about a minute); the full check only for a keep decision.
6. **Keep or revert** by the keep rule.
7. **Close the experiment in the backlog:** `python3 ideas.py set <id> <status> "<numbers,
   where>"`, and one line in the round's `results.tsv`.
8. **End the round:** the held-out set and the slower check once; a write-up that counts
   ideas in, run and left and names what it would take next; `python3 ideas.py check`;
   commit.

## What the project supplies

Its directions; its measure, guards and keep rule; where write-ups go; and its standing
rules: what may be spent and which machines may be used. Ask before the first paid call,
before using subscription quota at volume, and before taking a machine somebody else
uses. A credential being present is not permission.

## Quick reference

| Command | For |
| :--- | :--- |
| `ideas.py open [direction]` | what is still worth a try |
| `ideas.py brief <direction> ...` | the end of a research agent's brief |
| `ideas.py add <file> [--force]` | take in new entries; a known paper is shown beside its old entry |
| `ideas.py set <id> <status> "<text>"` | close or update an experiment |
| `ideas.py show <id>` / `list --grep <text>` | read entries |
| `ideas.py check` / `counts` | the backlog is well formed; totals |
| `harvest.py <transcript dir> ...` | save research agents' reports into `reports/` |
| `harvest.py --said <day> <transcript dir> ...` | the user's own lines since a day |

Statuses: `open` (never run), `probed` (a cheap test that did not settle it), `candidate`
(a measured gain, not built), `kept`, `dropped` (tested properly and lost, with numbers),
`moot`.

## Common mistakes

| Mistake | Instead |
| :--- | :--- |
| Climbing before the number was tested on known-order cases | "Before the first round", every time |
| Keeping a gain smaller than the noise | Measure the floor first; compare runs made the same way |
| Ideas and dropped tries living only in a reply or a transcript | `ideas.py add` when they arrive, `ideas.py set` when they end |
| One agent with a four-part brief | One agent per direction, each told what the backlog holds |
| Calling a direction closed after one cheap test | `probed`, and say what was not run (`references/lessons.md`) |
| The full evaluation after every change | A smoke per change, the full check once per keep decision |
| A round that ends with only what shipped | Count what came in, what ran, and what is left |
