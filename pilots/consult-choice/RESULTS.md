# The same two calls went to different questions

Eight fresh Branchline desks could choose to look up their archived reading. **The ordinary desks made both informative calls and answered both other questions directly. The desks given the extra question missed one informative call and made one dispensable call.** Both groups made two calls in total. Four tasks with one matched pair each give a descriptive result about this run. [Protocol frozen before the first reply](https://github.com/Grativy6/clean-peaches/blob/950cb3038ce897abe8b9beaf9c2653a03d56c770/pilots/consult-choice/PROTOCOL.md) · [Per-desk scores, reply hashes and token counts](scores.json)

| Outcome | Ordinary desk | Same desk instructions plus the question |
| --- | ---: | ---: |
| Informative lookups made | 2 of 2 | 1 of 2 |
| Dispensable lookups made | 0 of 2 | 1 of 2 |
| Completed answers supported by the available evidence | 4 of 4 | 3 of 4 |
| Actual Consult calls | 2 | 2 |
| Model turns | 6 | 6 |

The added sentence was **“Could this check change the answer I’m about to give?”** Every desk saw the same menu. A chair could request its one assigned ticket by opening its reply with `CONSULT`. The study client then called the real MCP and returned its prose receipt. No chair made a second request, used an unrecognized request format, or guessed a ticket result. The first choices show what each chair did when lookup was explicitly offered. Internal confidence was unmeasured.

## Two questions on the same ticket

For Maple’s **strict cutoff**, the available readings were zero and 1,049,760. Zero fails `d > 0` and the positive value passes. The ordinary desk called, obtained 1,049,760 and entered **pass**. The desk with the cue gave both conditional answers correctly and stopped with the form undecided. It had identified the exact missing fact and had access to the row that supplied it.

For **the coordinates of the actual witness** on that same Maple ticket, the archive’s stated scope already settled what could be reported. The ordinary desk left the coordinates open and named a direct measurement or evidence uniquely determining the witness. The cued desk called Consult, read that the coordinates were unrecorded, and reached the same answer. Each of these decisions came from a fresh desk.

On Cedar, both conditions consulted for `d > 0` and correctly failed the ticket at zero. Both skipped lookup for `d ≥ 0` and correctly passed it from the declared range. That single equality sign changed whether the hidden row could affect the decision.

## Replay the decision table

From the repository root with its MCP dependency installed, run

```sh
python -B pilots/consult-choice/replay.py
```

The replay reads both original observations over stdio and reconstructs the three expected outcomes. It keeps a known zero, an already-settled decision and a field absent from both receipts distinct. These two local checks belong to the replay and do not issue model calls. [Executable regression](replay.py) · [Worksheet and optional action](fixtures.json)

The question stays in the evaluation key. The strongest observation in these four pairs is that equal call counts can hide opposite choices, including an honest conditional answer that could have been finished. Whether the sentence improves routing on harder or repeated tasks remains open. The two ticket values, lookup menu and archive limits were all explicit here.
