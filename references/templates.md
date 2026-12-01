# Forms

## A research brief

```
Research task: literature and web search only. No code, no file writes. Your final message
is the report, under <N> words. Prefer recent work.

## The setup
<what the system is, how it is scored, the numbers as they stand, the hardware and limits>

## What exists and what is ruled out (do not hand these back)
<what was built, what was tried, where to read about it>

## What I need
<the question, and the areas to cover>

Return a ranked list of at most <N> concrete, testable ideas, each with: exactly what to do
here, the source (an arXiv id or URL you actually opened; if you cannot verify one, give
title and authors and say so; never invent one), what it costs here, how I would know it
worked, and the main risk. Say plainly when something is your inference.

<the whole output of: python3 ideas.py brief <direction>>
```

## An idea entry (as `ideas.py add` takes it)

```
### <the idea in under twelve words, plain words>
- status: open
- direction: <one of the project's directions>
- source: <arXiv ids with a short name, "own", or the user's name; report <file under reports/>>
- idea: <what would be done, in one to three sentences>
- evidence: none
- reopen: <what it would give, what it would cost to try, the nearest listed id if any>
```

## results.tsv (one a round)

```
ts	id	change	primary	interval	guards	kept	note
```

`id` is the backlog entry the experiment began from; `kept` is yes or no; `guards` names
any guard that moved and by how much.

## A round's write-up

```
# <project>: <round>, <date>

## Result
<the table: base against what was kept, on the practice and held-out sets>

## The measure
<the number, how a run is made, the noise floor, the keep rule; in a first write-up, the
tests the number passed and "Measurement problems found">

## What was tried
<one short section an experiment: the change, the numbers, kept or reverted, its entry id>

## The slower check
<judged or human results, and whether they agree with the fast number>

## What was not done
<ideas that came in and were not run, with entry ids>

## Count
<N ideas in, N run, N left open or candidate; the next ones to take, by id>
```
