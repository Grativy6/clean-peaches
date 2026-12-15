# How far past the bell?

[Open the offline clock](remainders.html) · [Reader](../../residues.py) · [Proof and examples](https://github.com/Grativy6/lean-peaches/blob/792ceb970acd351632ea15b7fe6ad98972b49bfe/examples/remainders/README.md)

The bell at a print desk rings every four minutes from minute zero. A delivery might have arrived at minute 54 or 62. Either reading puts it two minutes past the bell. A third record says 68, exactly on the bell. That reopens the four-minute answer. At two minutes the answer is still zero.

Try it from the repository root with Python 3.10 or newer. No packages, model, account or internet connection are needed.

~~~sh
python3 -B residues.py --values 54 62 --mod 2 4 8 --show
python3 -B residues.py --values 54 62 68 --mod 2 4 8 --show
~~~

For actual rows that witness a disagreement or a source that can leave, see [When a copy counts](ORIGINALS.md).

## What travels

The reader calculates a period from the greatest common divisor of differences between the values, and a base from any value modulo that period. If the modulus divides the period, all the inputs agree. The unique answer is the base reduced at that modulus.

| Supplied values | Base | Period | What the record preserves |
|---|---:|---:|---|
| 54, 62 | 6 | 8 | One answer at each divisor of 8 |
| 54, 62, 68 | 0 | 2 | One answer at 1 and 2 |
| 54, 54 | 54 | 0 | The exact value, so every positive modulus is determined |
| No affordable history | — | — | No answer supported by this board and limit |

A base of 6 does not mean anyone observed a delivery at minute 6. An open verdict does not list the remaining possibilities. The clock can draw those possibilities because it has the original numbers.

## Add a visit before choosing the modulus

An ordinary [line packet](CARRY.md) preserves a fixed question. The remainder reader starts from the **original board** and carries a different record. Each position and amount paid can keep a calculated base and period. A row is needed only where the record changes from what cheaper routes can already deliver. The guarantee assumes the same future visits are available to every history, with one total cost equal to distance already paid plus absolute movements along an integer line.

Set `LEAN_PEACHES` to the [math checkout](https://github.com/Grativy6/lean-peaches/blob/792ceb970acd351632ea15b7fe6ad98972b49bfe/examples/remainders/README.md). Choose a fresh filename for the packet. A state ID selects one reading, leaving the alternative histories with that reading in play. Here the original target `now` always means the number at **visit two**.

~~~sh
python3 -B "$LEAN_PEACHES/examples/two-primes/change.py" --board | python3 -B residues.py - now --by first --by second --case d61-d68 --end now --spent move --packet > later.json
python3 -B residues.py later.json --visit 61,83 --visit 6,17,24,54,62,68,73,87 --visit 61,83 --visit 6,17,24,54,62,68,73,87 --budget 17 --mod 2 4 8
~~~

At a total allowance of 17 the original alternatives for visit two include 54, 62 and 68. The packet reports a forced zero at 2 and open at 4 and 8. Keep the packet and try another modulus without looking up the original histories again.

- `--values` is a standalone query on nonnegative integers. On a board, select a nonnegative decimal target, an integer endpoint and a nonnegative cumulative cost in `--spent`. The observation consists of the reading plus each `--by` field. An unknown price is different from zero.
- Each `--visit` accepts a position or comma-separated alternatives. `--budget` applies to the whole history at reporting time. Omitting it admits all supplied costs. To keep going, export a new packet without a budget or modulus.
- Each packet row is `[paid, position, base, period]`. These are cumulative summaries at the stated point and cost. They are not original journeys. The proved minimum counts rows for this representation with every next destination testable. Other formats or restricted schedules can have different costs.
- `--expect` compares the starting packet digest against a value already held separately. The digest does not authenticate the history. Packets contain positions, prices, numeric information, field names and fingerprints. A zero period reveals an exact value. Review what may travel. The tool itself reads the selected input and prints a result.
- `--json` includes any forced remainders. `--show` adds the local arithmetic summary. `--record` produces a [read-only shelf](../math-shelf/README.md) lookup called `remainders.check`. `--chapter` exports the matching Rust index. The two exports give only the statuses and query settings, with a source or packet digest. Even settings and digests can be identifying.

## Can the value itself change?

For a universally safe transformation on nonnegative integers, either multiply by a nonnegative integer and add another or repeat four outputs whose adjacent absolute steps are all equal, including the step back to the start. That includes the repeating wave 0, 1, 2, 1.

~~~sh
python3 -B residues.py --values 54 62 68 --affine 2 1 --mod 4 8
python3 -B residues.py --values 54 62 68 --cycle 0 1 2 1 --mod 2 4
~~~

The reader applies the selected transformation at query time. [The classification](https://github.com/Grativy6/lean-peaches/blob/792ceb970acd351632ea15b7fe6ad98972b49bfe/examples/remainders/TRANSFORM.md) explains why the two rules work. For a different function, a withdrawal or a changed source definition, return to the original material.

For instance, 1, 2 and the extended list 1, 2, 3 have the same original remainder record. Square each input and the first list forces 1 modulo 3 while the second is open. Even asking whether **any** number was divisible by three would require distinguishing these lists.

[Tests](test_residues.py) cover the arithmetic, later visits, packet checks, transformations and the boundary with fixed-answer packets. The calculations assume the stated model. They do not establish authorization or a link between actual visits.
