# What if another stop comes in?

A courier picked up some prints at the Hall (marker 30) or the Garden (marker 39). The last reading fits markers 30, 74, 85 or 106. We care about the original pickup point.

If the trip ends now, the two shortest trips with different origins cost 0 and 9. They both end at 30. Now a desk at 74 confirms the courier arrived.

| Trip | Distance paid | Distance to 74 | Total |
|---|---:|---:|---:|
| Hall → 30 | 0 | 44 | 44 |
| Garden → 30 | 9 | 44 | 53 |
| Garden → 74 | 35 | 0 | 35 |

At 44, the two shortest trips alone would point to the Hall. **Both origins fit.** The third row matters because it was already at the next stop.

## Try it with Python alone

Run from the repository root with Python 3.10 or newer. The reader uses the [fictional courier board](courier.json). It prints a result and has no network or storage service.

~~~sh
python3 -B carry.py pilots/disclosure/courier.json origin --end marker --spent paid --visit 74 --budget 44 --show
~~~

Try limits 34, 35 and 44. The results are no match, Garden, and open. To exercise a handoff, use a fresh filename for the packet.

~~~sh
python3 -B carry.py pilots/disclosure/courier.json origin --end marker --spent paid --packet > courier-packet.json
python3 -B carry.py courier-packet.json --visit 74 --budget 44 --show
~~~

The packet carries three rows from the original eight. The original board stays available if the task changes. `--show` lists retained triples as distance paid, endpoint and answer. When the answer is open, the displayed rows need not include every alternative.

## The agreement behind the result

Use a [finite board](README.md#use-your-own-board) of admitted partial histories. Pick a fixed target. The endpoint field is signed integer text in one coordinate system. The spent field is a nonnegative integer in the same units. The charge for moving from one stop to another is the absolute difference. A record identifier has no assumed distance.

- Group by the initial reading and any repeated `--by` fields. If multiple groups remain, `--case ID` locates the intended observation. It retains the alternatives in that group.
- Each `--visit` names a destination or a comma-separated list of possible destinations. Repeat the option to add visits in order. Every history can move to any of the listed stops on the same terms. The original target stays fixed. A target named `now` still refers to the time the initial board was made.
- `--budget` is one limit on the full distance traveled. Visits never reset it. The default report is unbounded. Packets preserve all budget decisions, so apply the limit when reading a packet.
- `--packet` writes a portable JSON object to standard output. It includes the answer labels, positions, costs, selected field names, source digest, pattern digest and a chain of visit digests. `--expect` compares the incoming packet with a digest you already hold. A digest detects mismatched bytes or content relative to a trusted reference. It cannot authenticate a history. Keep source records for replay. The packet cannot reconstruct them.
- `--json` gives a local report. `--record` exports an aggregate lookup for the [read-only shelf](../math-shelf/README.md) at `carry.line`. `--chapter` exports the matching Rust index. Aggregates omit positions and answer values. Question names, digests, thresholds and counts can still reveal information.

A route is removable when the others can reach its endpoint at or below its paid cost with the same answer, or with at least two different answers. In the latter case, taking the same next steps cannot restore a unique result. The [Lean proof](https://github.com/Grativy6/lean-peaches/blob/969407f9731aa00fe60cee819039c28ee4b9c34f/CleanPeaches/Translation/Continuation.lean) and [minimum-row result](https://github.com/Grativy6/lean-peaches/blob/969407f9731aa00fe60cee819039c28ee4b9c34f/CleanPeaches/Translation/MinimumRows.lean) cover that comparison for a fixed question with common future travel. The packet keeps a smallest list of this row type for unrestricted next destinations.

If only certain future tests are allowed, a smaller list may suffice. If moves depend on private history, permission, order or a different cost law, the comparison needs the relevant information. To change the target, withdraw a route or ask for all possible answers, reopen the original board. A packet does not confer authority to reveal, link or act on a source.

To choose a remainder modulus later, [prepare a remainder packet](REMAINDERS.md) from the original numeric board. Each type keeps a different set of decisions.

## The stop we nearly dropped

Set `LEAN_PEACHES` to the [companion checkout](https://github.com/Grativy6/lean-peaches/blob/969407f9731aa00fe60cee819039c28ee4b9c34f/examples/two-primes/CARRY.md). Visit two is the question. Visit three can be 50 or 72. Both 32 and 46 remain possible at total cost 21.

~~~sh
python3 -B "$LEAN_PEACHES/examples/two-primes/change.py" --board | python3 -B carry.py - now --end now --spent move --by first --by second --case d29-d46 --visit 50,72 --budget 21 --show
~~~

A [second example](https://github.com/Grativy6/lean-peaches/blob/969407f9731aa00fe60cee819039c28ee4b9c34f/examples/two-primes/waiting.html) first reveals the omitted row after 54 switches. A fixed number of short trials can miss the error. The [tests](test_carry.py) compare direct paths, smaller candidate lists, later visits, read-only output and invalid packet controls.
