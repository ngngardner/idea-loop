# idea-loop

An agent skill for hill climbing anything with a score: a model, a ranker, a prompt or a
pipeline. It tests the measure before the climb, keeps every idea in a backlog on disk,
changes one thing at a time, keeps a change only when it beats the noise, and leaves a
record the next session can start from.

## Install

Clone it into your skills directory:

```
git clone https://github.com/ngngardner/idea-loop ~/.claude/skills/idea-loop
```

The scripts need only Python 3.

## Usage

Ask for `/idea-loop`, or say "continue climbing", "do N more iterations" or "improve the
metric". `SKILL.md` has the loop; `references/` has the detail. To start a backlog by hand:

```
python3 scripts/ideas.py init <backlog dir> --name "<project>" \
    --subject "<what an idea changes>" --directions measure,<direction>,other
```
