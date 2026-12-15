# Did the answer change?

The [print desk](routes.json) sent a crate with a blue tag. A courier had at most six minutes and two transfers. Where could the crate have arrived?

| Route | Stop | Minutes | Transfers |
|---|---|---:|---:|
| Direct | Hall | 4 | 0 |
| Local | Hall | 5 | 0 |
| Express | Garden | 6 | 3 |
| Scenic | Garden | 21 | 2 |

Only Hall fits. The fastest Garden route takes six minutes. Another Garden route uses two transfers. **No Garden route meets both limits.** Keep the allowed number of transfers at two and the first possible Garden arrival is at 21 minutes.

## Try it locally

From the repository root with Python 3.10 or newer, run the following. The example needs no install, model or account.

~~~sh
python3 -B changes.py pilots/disclosure/routes.json stop --limit minutes=6 --limit transfers=2 --case direct --show
~~~

Change the first limit to 3, 4 and 21. These give three different outcomes.

- **No matching history.** Check the assumptions or the coverage of the record. A missing case cannot establish the opposite conclusion.
- **One answer.** At four minutes the answer is Hall. At five, another route fits but the answer is unchanged.
- **Open.** At 21 minutes Hall and Garden both fit. The price of reaching a different answer is now affordable.

The first changing route matters more than the second cheapest route. [Lean PEACHES proves](https://github.com/Grativy6/lean-peaches/blob/054310e6caac6353593d7df292e6ddeb198dd12f/CleanPeaches/Translation/FirstDifferent.lean) that two witnesses per group of remaining costs suffice for those three outcomes at all limits on the first cost. The reader still uses the full board to count alternatives and compare exact answer sets.

[Keep a route open](CARRY.md) if another visit may still arrive. The two witnesses here summarize a finished question. They can lose a useful endpoint.

## Compare two boards

The [two-visit experiment](https://github.com/Grativy6/lean-peaches/blob/054310e6caac6353593d7df292e6ddeb198dd12f/examples/two-primes/CHANGE.md) supplies a real comparison. Each state is a whole possible history. The reading gives three signs. The answering party also observes the first and second requests, including visible silence. Ask for the current source. Set `LEAN_PEACHES` to the companion checkout and use a fresh filename for the stationary board.

~~~sh
python3 -B "$LEAN_PEACHES/examples/two-primes/change.py" --board --move 0 > stationary.json
python3 -B "$LEAN_PEACHES/examples/two-primes/change.py" --board | python3 -B changes.py - now --by first --by second --limit move=1 --against stationary.json --show
~~~

At a limit of one, all 21 old observations retain exactly their old candidate lists. Four previously impossible observations each determine an answer. At six the total number of patterns with a unique answer returns to six. **One earlier result survives and five are new.**

Use `then` for the earlier source or `history` for the ordered pair. This command holds the sheet allowance fixed and finds the first change for the pattern that includes the stationary 29 history.

~~~sh
python3 -B "$LEAN_PEACHES/examples/two-primes/change.py" --board | python3 -B changes.py - now --by first --by second --case d29-d29 --limit move=6 --limit sheets=2 --show
~~~

The first different ending costs 21 with at most two changed sheets, or 6 with all three allowed. The numerical distance is supplied by the experiment. The reader never computes a distance between arbitrary identifiers.

## Reading the result

- A [finite board](README.md#use-your-own-board) lists states and exact text answers. A pattern is the reading together with each `--by` field. A history contributes to one pattern. A repeated answer does not increase the number of distinct possible values.
- `--against` names an already prepared baseline. Limits filter the **current** board. Each `--limit FIELD=N` selects a nonnegative decimal text cost on each current row. All bounds apply to the same history. The first field is varied for the selected pattern’s price calculation. With no limits all supplied histories are admitted.
- `--case ID` locates a pattern even if that history exceeds the limit. It does not require that history to have happened. The first possible answer and the first different answer may start together. In that case the answer is open from the beginning. A missing price means the supplied board provides no such witness at the other limits.
- `--json` includes the transition counts. New observations, vanished observations and changes at shared observations have separate counts. A shared pattern that keeps one answer with a different value is marked `replaced`. Only an unchanged unique value counts as retained.
- `--show` gives local values and witnesses for the selected case. With a baseline and no case it lists changed patterns. `--record` exports one aggregate entry for the [read-only shelf](../math-shelf/README.md) under `changes.compare`. `--chapter` produces its Rust index. Neither accepts individual cases or shown labels. Counts, question names, limits and digests can still disclose information.

The comparison uses the literal labels supplied on each side. A shared meaning, the scope of each record and any authority to link observations need their own basis. Use `--by` for fields already observed on a **whole history**. The [separate-source comparison](RETURN.md#do-the-visits-belong-together) in `reveal.py` addresses a different question about linking observations.

[Reader](../../changes.py) · [Tests](test_changes.py) · [Project map](../../MAP.md)
