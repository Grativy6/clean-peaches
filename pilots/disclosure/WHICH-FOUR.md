# Which four?

[Open the five cards](which-four.html) · [Check originals locally](../../witnesses.py) · [Proof and price bounds](https://github.com/Grativy6/lean-peaches/blob/fc89f8bb0242d0049dea31a685fc991cead780ac/examples/remainders/LINKS.md)

Two rows both say zero. Did one source send both? If it leaves, will we lose both copies? A record may leave that link unresolved.

Take **0, 0, 1, 1, 3**. One source can withdraw. The other three cards have separate sources. You want to keep the smallest list that still tells you whether each positive modulus forces one remainder, leaves several possible, or has no readings. The same withdrawal applies at both desks.

| Assumption | Smallest selections by row number |
|---|---|
| The zeros leave separately | 1, 2, 3, 4 |
| Both zeros leave together | 1, 3, 4, 5 or 2, 3, 4, 5 |
| We need one selection before we know | All five |

The missing link affects which rows to pack, even when the price under either known history is four. [Try both histories side by side](which-four.html). The experiment runs locally with no setup.

## Keep the link open

From the root with Python 3.10 or later, try these three readings in order.

~~~sh
python3 -B witnesses.py --values 0 0 1 1 3 --loss 1
python3 -B witnesses.py --values 0 0 1 1 3 --loss 1 --sources 1 1 2 3 4
python3 -B witnesses.py --values 0 0 1 1 3 --loss 1 --may-share 1 1 2 3 4
~~~

A label in `--sources` means these rows definitely leave together. Without it, each row has its own ID. A label in `--may-share` gives the rows that *could* leave together. The reader considers every possible split inside those groups while keeping the definite links. Distinct groups cannot share a supplier. A known source spanning two possible groups is inconsistent input.

The program uses the links you supply. It cannot establish actual provenance. Source labels are local nonnegative integers, one per input row. Equal numbers in two different options belong to their respective columns.

### See how a proposed selection can fail

~~~sh
python3 -B witnesses.py --values 0 0 1 1 3 --loss 1 --may-share 1 1 2 3 4 --check 1 3 4 5 --json
~~~

The response includes one possible source assignment. In this case the two zeros can leave separately. Withdraw row 1's source. The copy now looks entirely odd. The second zero still exists at the original desk. The assignment is an example consistent with the given labels. It supplies no evidence that those links actually existed.

Each `withdraw` number refers to a source in the example assignment when `--may-share` is present. The output may use a fresh number to distinguish an isolated label. The `rows` in a successful result always name one-based positions on the original list.

### Keep a confirmed link while testing another

~~~sh
python3 -B witnesses.py --values 0 0 1 1 3 --loss 1 --sources 8 8 2 3 4 --may-share 1 1 2 2 4
~~~

Here the zeros must leave together. The ones might. The new constraint also works with [allowed rows, line travel, input checksums and the search limit](ORIGINALS.md). The digest includes all supplied link assumptions. The reader only prints results. Command arguments may enter shell history.

For a report that depends on several named suppliers together or allows fallback routes, [Who was paired with two?](ROUTES.md) uses explicit alternatives.

## What one test can expose

For a proposed remainder, check the rows that disagree. Enough original evidence remains if all dissenting known sources are still represented by a dissenter, or if dissenters from more separate groups remain than can be withdrawn. If neither condition holds, separating one missing source and joining the others within their groups can expose the error. The [proof](https://github.com/Grativy6/lean-peaches/blob/fc89f8bb0242d0049dea31a685fc991cead780ac/examples/remainders/Uncertain.lean) explains why this handles even large families. Searching for a minimum selection can still be costly.

The slider's two-supplier example adds a lower bound on each supplier's contribution. Its [separate theorem](https://github.com/Grativy6/lean-peaches/blob/fc89f8bb0242d0049dea31a685fc991cead780ac/examples/remainders/Quota.lean) covers that specific family. The command line does not enforce a supplier count or minimum contribution.

## What the next reader sees

The optional [MCP shelf](../math-shelf/README.md) and Rust exports include the outcome, counts and whether the result covers all permitted groupings. The actual labels, input digest, selected row IDs and example failure remain local. Counts can still reveal information. A shelf read reports a previous calculation. Reopen the original input to check another source model.

[Direct tests](test_uncertain.py) · [When a copy counts](ORIGINALS.md) · [Two matching reports](CORROBORATION.md)
