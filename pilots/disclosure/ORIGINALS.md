# When a copy counts

[Open the experiment](originals.html) · [Local reader](../../witnesses.py) · [Proofs](https://github.com/Grativy6/lean-peaches/blob/58030f8627795de8d35b146da2033965a4c02056/examples/remainders/ORIGINALS.md) · [Tests](test_witnesses.py)

Imagine two desks. One has every reading. You take a few originals to the other desk. If a source withdraws, both desks lose its readings. Can the two desks still answer the same questions?

For any positive modulus the possible results are **no readings**, **one specific remainder**, or **several possible remainders**. The reader preserves that distinction. When the verdict is open it can point to two originals that actually disagree.

## Try it in the browser

Open [When a copy counts](originals.html) from a local checkout. The five readings are 0, 15, 21, 35 and 1. Leave out 35. If the row with 1 disappears, all three readings in the copy divide evenly by 3. The original desk still has 35.

Try **With copies**, allow one withdrawal and choose **Find smallest**. Now link the two ones to a single source. The same four cards can fail. A minimum of six works under that new assumption. The page uses fixed examples and runs offline.

## Try your own numbers

Python 3.10 or later is sufficient. From the repository root, these commands find a minimum for every possible later modulus. The last command tests a specific selection of **one-based row numbers**.

~~~sh
python3 -B witnesses.py --values 0 15 21 35 1 --mod 3 5 7
python3 -B witnesses.py --values 0 15 21 35 1 --loss 1
python3 -B witnesses.py --values 0 15 21 35 1 --loss 1 --check 1 2 3 5
~~~

The minimum grows from two to five. The last command returns a way to see the failure. Withdraw row 5 and compare modulo 3. At the original desk several answers remain possible, while the selection forces zero.

- `--loss K` covers zero through K withdrawals. Each row leaves separately by default.
- `--sources` assigns a local nonnegative integer label to each row. A withdrawal now removes every row carrying that label. A failure names the **source IDs** withdrawn. Repeated values alone say nothing about who supplied them.
- `--allow` restricts which original rows may be selected. The reader still needs to see the entire original list to compare it. A restriction here records a choice. Authority stays with the user and host.
- `--check` tests the chosen rows as given. A sufficient selection can be larger than necessary. A failed search within allowed rows supplies a counterexample for the entire allowed set.
- `--mod` shows witnesses on the current selection before withdrawals, with all costs admitted. It leaves the minimum search over all positive moduli intact.
- `--stdin` reads an ordered JSON array of nonnegative integers, including an empty array. `--json` prints the local result and an input digest. `--expect` compares a digest held separately. It covers the ordered rows, the input mode and any supplied source labels. Query settings are separate. The digest cannot verify where a reading came from.
- The search can be expensive. `--limit` sets a work allowance, default 1,000,000. It counts operations in the search and does not predict seconds or memory use. Reaching it returns an error without a minimum or a finding of insufficiency.

### Change just the source link

If the source is still uncertain, [Which four?](WHICH-FOUR.md) compares every grouping compatible with the supplied links in one calculation.

~~~sh
python3 -B witnesses.py --values 0 0 15 21 35 1 1 --loss 1
python3 -B witnesses.py --values 0 0 15 21 35 1 1 --loss 1 --sources 1 2 3 4 5 6 6
~~~

The last two rows now leave together. This is a comparison of supplied possibilities. When the trail ends before the common source is known, either history might still fit. Grouping everything together can also *lower* the cost. With just two zeros, keeping either suffices if they can only leave together. If they can leave separately, both are needed.

### Include a destination and budget

`--line` reads a JSON array of triples from standard input. Each triple holds **cost already paid, integer stop, nonnegative value**. It costs the absolute distance to move to the next integer stop, added to the price already paid. All histories share the travel rule. The reader preserves the answer at every destination and total allowance. A restricted travel menu might require fewer rows.

~~~sh
echo '[[3,13,13],[30,40,40],[31,41,41],[42,52,52],[4,90,90]]' | python3 -B witnesses.py --line
echo '[[3,13,13],[30,40,40],[31,41,41],[42,52,52],[4,90,90]]' | python3 -B witnesses.py --line --loss 1 --check 1 2 3 5
~~~

The first result leaves out 52. In the second, withdraw row 2 and look at stop 52 with budget 42. The three retained readings all give 6 modulo 7. The missing 52 gives 3. [Why the local price check works](https://github.com/Grativy6/lean-peaches/blob/58030f8627795de8d35b146da2033965a4c02056/examples/remainders/OriginalTravel.lean)

### What can travel

The commands print locally. Command-line arguments can enter shell history. Use standard input for private values and anonymous local numbers for groups. The local JSON can reveal selected IDs, input digests, witnesses and failure details. A [calculated remainder packet](REMAINDERS.md) cannot reconstruct original witnesses.

The optional `--chapter` and `--record` formats give the Rust reader and [read-only MCP shelf](../math-shelf/README.md) the status, counts and loss model. They omit values, row IDs, source labels, input digests and failure details. Even a count can reveal information. Reading an entry does not rerun the proof or establish that a grouping is true.

[How the finite test works](https://github.com/Grativy6/lean-peaches/blob/58030f8627795de8d35b146da2033965a4c02056/examples/remainders/Sources.lean) · [Room A’s repeating labels](https://github.com/Grativy6/lean-peaches/blob/58030f8627795de8d35b146da2033965a4c02056/examples/remainders/prime-only/README.md) · [Room B’s fixed menus](https://github.com/Grativy6/lean-peaches/blob/58030f8627795de8d35b146da2033965a4c02056/examples/two-primes/distance/README.md)
