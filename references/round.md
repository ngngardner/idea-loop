# A round, step by step

Commands are run from the backlog directory (or with `--dir <backlog>`).

## 1. Start from the backlog

```
python3 ideas.py open            # everything still worth a try, by direction
python3 ideas.py open measure    # one direction
python3 ideas.py show <id>       # one entry whole
```

Pick what to run from here first. `candidate` entries (a measured gain nobody built) come
before `probed`, which come before `open`.

## 2. Send for ideas

When what is open does not fit the round, at the start of a new direction, and whenever
several experiments in a row were reverted: one research agent per direction, all sent in
one message. A brief has four parts (`templates.md` has the form):

1. the setup, with the numbers as they stand;
2. what exists and what is ruled out, with where to read about it;
3. what is wanted: a ranked list of concrete, testable ideas, each with its source, its
   cost here and its risk;
4. the output of `python3 ideas.py brief <direction>`, pasted whole at the end. It lists
   what the backlog already holds there and gives the agent the form to end its report in.

Tell the agent never to invent a source, and to say when something is its own inference.

## 3. Store ideas when they arrive

```
python3 harvest.py <transcript dir> ...     # reports into reports/, whole, brief first
python3 ideas.py add new-entries.md         # the report's "New ideas" list, saved to a file
```

Bring a report's "Updates" into their entries by hand. A known paper is not added twice:
`add` prints it beside its old entry (`--force` when it really is a different idea).

The user's own ideas are entries too, source their name, in their words, the day they are
said. `python3 harvest.py --said <day> <transcript dir> ...` lists what they typed, queued
messages included: every idea in that list has an entry before the round ends. An idea
answered in one sentence and not run is `open` or at most `probed`, never `dropped`.

## 4 to 6. One change, a smoke, keep or revert

One change per experiment, so the number moves for one reason. Check each change with a
smoke of about a minute. Run the full measure only to decide a keep, by the keep rule. A
reverted change is reverted in the code as well as in the notes.

## 7. Close the experiment

```
python3 ideas.py set <id> kept "0.612 -> 0.655 (floor 0.01), guards flat; write-up section 3"
python3 ideas.py set <id> dropped "0.612 -> 0.609, inside the floor; tried at two settings"
python3 ideas.py set <id> probed "one cheap run, 0.612 -> 0.615; not run: the full-size version"
```

A second try of an idea is a new dated line in the same entry, never a new entry. After a
`dropped`, fix the entry's `reopen` line by hand: say what the failed tries had in common,
so a later round can tell a closed direction from a cheap probe.

Add one line to the round's `results.tsv` (`templates.md` has the header).

## 8. End the round

- Run the held-out set and the slower check once.
- Write the round up (`templates.md` has the outline) where the project keeps write-ups.
- Count: how many ideas came in, how many were run, how many are left `open` or
  `candidate`, and which you would take next. Say what was not tried.
- `python3 ideas.py check` passes, `harvest.py` finds nothing new.
- Commit the backlog with the write-up.
