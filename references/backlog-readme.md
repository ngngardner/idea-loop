# The idea backlog of {name}

Every idea about {subject}, tried or not, with what became of it. A round gets more ideas
than it can try; the untried ones stay here, so the next round starts from them.

- `<direction>.md`: the ideas, one file a direction (`directions.json` lists them).
- `reports/`: each research agent's brief and report, whole, as it came back. Paper ids and
  the agent's reasoning live here; an entry names its report.
- `ideas.py`: reads and writes the direction files (`python3 ideas.py` alone prints its
  commands).
- `harvest.py`: saves research reports out of session transcripts into `reports/`;
  `harvest.py --said <day> <transcript dir>` prints the user's own lines since that day.

## An entry

```
### <direction>-12: <the idea in under twelve words>
- status: open
- source: arXiv 2401.00001 (short name); report <file under reports/>
- idea: what would be done, in one to three sentences
- evidence: what was measured, the numbers, and where; or none
- reopen: what it would cost to try, or what would have to differ to try it again
```

| status | means |
| :---- | :---- |
| `open` | never run |
| `probed` | something cheap or partial was run and did not settle it; the entry says what was not run |
| `candidate` | measured a gain, not built or not shipped |
| `kept` | shipped (where is in the evidence) |
| `dropped` | tested properly and lost or tied, with the numbers |
| `moot` | no longer applies: the system changed, or its owner decided against it |

A `dropped` entry says what the failed tries had in common in its `reopen` line, so that a
later round can tell a closed direction from a cheap probe.

## The rules of a round

1. **Start from the backlog.** `python3 ideas.py open` before choosing what to try. Pick
   from it first; send for new ideas when what is open does not fit.
2. **A research agent is briefed with what the backlog holds.** Its brief ends with the
   output of `python3 ideas.py brief <direction> ...`. Its ideas are stored when its report
   arrives, before any is tried: the report whole into `reports/`, the new entries through
   `python3 ideas.py add <file>`, each update into its entry by hand.
3. **The user's ideas and the round's own go in the same way,** on the day they are said,
   in the user's words. A message sent while a session was working counts the same as a
   turn. An idea that came up and was set aside is an `open` entry, not a sentence in a
   write-up.
4. **An experiment ends with `ideas.py set`,** on the entry it began from: a second try of
   an idea is a dated line in the same entry, never a new entry.
5. **A round ends with a count.** Its write-up says how many ideas came in, how many were
   run, and names the ones left `open` or `candidate` that it would take next.
   `python3 ideas.py check` passes, `harvest.py` reports nothing new, and the directory is
   committed with the write-up.
