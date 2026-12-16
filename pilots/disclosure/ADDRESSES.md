# Six addresses, one swap

[Play offline](addresses.html) · [The first address](HANDLE.md) · [Full proof](https://github.com/Grativy6/lean-peaches/blob/ca6109c7fd63a057f7a49fe3fbf42d9125ca9584/examples/where-to-read/README.md) · [Eight cases](addresses.py)

**A shortest request can leave the next reader with a longer record.**

Two plans send a colleague to one of six columns of Pascal’s triangle. A reading comes back with a letter. The letter records something about which column was used. The final reader knows the plan and sees just that letter and the returned number.

| Plan | Available columns | Letter for each column | Letters needed | Fixed-width bits |
|---|---|---|---:|---:|
| Greedy | 1, **3**, 6, 12, 18, 28 | A A B C D E | 5 | 3 |
| Swap | 1, **2**, 6, 12, 18, 28 | A A A B C D | 4 | 2 |

The selector uses the first listed column at least as large as the start. Changing one address lets three columns share the same letter. The bit count covers the letter alone. Both plans send back the numerical reading too.

## When a 1 carries a name

In the [offline example](addresses.html), try **start 2**. The target is 3 and the row is 4. Read the gcd of 3 and the chosen entry.

- The greedy plan goes to column 3. Its entry is 4. The reading is 1.
- The swap goes to column 2. Its entry is 6. The reading is 3.

Under the swap, tag A with a 1 is now available to name the prime **5**. To see why that matters, try start 4.

Here are the five tight examples. Each uses the target prime itself as the test number.

| Start | Target | Row | Greedy reading | Swap reading |
|---:|---:|---:|---:|---:|
| 2 | 3 | 4 | 1 | 3 |
| 4 | 5 | 8 | 1 | 1 |
| 7 | 11 | 17 | 1 | 1 |
| 13 | 17 | 29 | 1 | 1 |
| 19 | 23 | 41 | 1 | 1 |

For each target that always returns 1 across its menu’s legal addresses, the tag has to supply a distinct answer. [OneSwap.lean](https://github.com/Grativy6/lean-peaches/blob/ca6109c7fd63a057f7a49fe3fbf42d9125ca9584/examples/where-to-read/OneSwap.lean) proves the lower bounds even if the selector can see the whole case and can reassign the addresses. [Twelve.lean](https://github.com/Grativy6/lean-peaches/blob/ca6109c7fd63a057f7a49fe3fbf42d9125ca9584/examples/where-to-read/Twelve.lean) classifies every shortest menu for these starts.

## Same number twice

Now press **77 · Target 7** and **77 · Target 11**. Both return 7.

In the first case the row is 7, so column 1 gives a direct hit. In the second, the row is 18. Its column 12 contains 18,564, whose gcd with 77 is 7. The tag for column 12 tells the reader that a factor so small signals the exceptional prime 11. The [verified example](https://github.com/Grativy6/lean-peaches/blob/ca6109c7fd63a057f7a49fe3fbf42d9125ca9584/examples/where-to-read/OneSwap.lean) holds the test number and the reading fixed.

## What was assumed?

A target prime $p$ divides the test number $g$. The first possible column is $s$, with $1\le s\le23$ and $s<p$. The row is $n=p+s-1$. The gcd of $g$ and the entry at column $s-1$ is 1. The selector knows $s$. The desk returns the gcd of $g$ and the entry in the selected column. A valid rule must work across every allowed row. The cap is on the start, so a plan can use column 28 when it is inside every relevant row.

The guarantee changes if the preceding gcd may contain other factors. See [the five-pair loop](https://github.com/Grativy6/lean-peaches/blob/ca6109c7fd63a057f7a49fe3fbf42d9125ca9584/examples/where-to-read/rooms/README.md#room-b--two-candidates-three-labels).

## Try the existing reader

From the repository root, the small board generator supplies the same eight histories under each plan. The reader gets the returned number and checks what the tag reveals.

~~~sh
python3 -B pilots/disclosure/addresses.py greedy | python3 -B reveal.py - tag --sensitive prime
python3 -B pilots/disclosure/addresses.py swap | python3 -B reveal.py - tag --sensitive prime
python3 -B pilots/disclosure/test_addresses.py
~~~

Both runs settle every case after the tag is given. The reader reports three bits for the first plan and two for the second. That is a comparison on the supplied cases. The [address theorem](https://github.com/Grativy6/lean-peaches/blob/ca6109c7fd63a057f7a49fe3fbf42d9125ca9584/examples/where-to-read/Profiles.lean) also checks the plans against all permitted inputs.
