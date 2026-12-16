# What the last digit kept

[Try the experiment](digits.html) · [Where did 17 come from?](SLICES.md) · [Proof and limits](https://github.com/Grativy6/lean-peaches/blob/f5cad1db1c2dfa831732220ba43657310c79688b/examples/seven/README.md) · [Code](digits.py) · [Checks](test_digits.py)

Two damaged lists have exactly the same entries. Someone offers you one more number. **When was it calculated?**

## At six visits

Take six positive integer weights that add to 65. Every subset gives a different sum. There are 64 sums including zero, so there are two natural gaps. The three possible sets of readings omit the pairs below. The reader knows the length of the experiment.

| Design | Natural gaps | Gaps modulo 17 | Gaps by last digit | Score |
|---|---|---|---|---|
| A | 1, 64 | 1, 13 | 1, 4 | 1 |
| B | 16, 49 | 15, 16 | 6, 9 | 2 |
| C | 32, 33 | 15, 16 | 2, 3 | 0 |

Select **Mod 17**. B and C have the same counts. Select **2 and 5 separately**. Now A and B are tied. On the original lists, count **Last digits**. Each digit carries both parity and remainder modulo 5 for the same sum. The counts distinguish all three.

**One trit** keeps only a three-valued score. Add a point for every reading ending in 1. Take a point away for each ending in 3 or 5. Keep the remainder modulo 3. [The score works at every known length of at least three visits](https://github.com/Grativy6/lean-peaches/blob/f5cad1db1c2dfa831732220ba43657310c79688b/examples/seven/LastDigit.lean) in this model. The labels can change with the length.

## Go back one entry

Choose **Lose a stretch**. The page removes consecutive entries from the middle of each sorted list, leaving any extra entry on the right. The reader receives the remnant and the chosen score. The diagrams also show the original gaps to help you see what happened.

- At 31 lost entries all three remnants differ.
- At 32, B and C both leave 0–15 and 50–65. The fresh score is **2** for both. Choose **Use saved score**. Their earlier scores were **2** and **0**.
- At 62 the same two numbers survive in every list. An intact earlier score still distinguishes them.

These are [the earliest possible collisions](https://github.com/Grativy6/lean-peaches/blob/f5cad1db1c2dfa831732220ba43657310c79688b/examples/seven/Silent.lean) even if the lost stretch could start anywhere. Two scattered losses can already cause a collision. Recovering the design relies on the model and on the earlier score actually belonging to the original list. The calculation does not authenticate that link.

## Optional local reader

From the repository root, compare the exact same three centered cuts with the existing [disclosure reader](../../reveal.py).

```sh
python pilots/disclosure/digits.py 6 --loss 32 | python reveal.py - recomputed --sensitive design --case B
python pilots/disclosure/digits.py 6 --loss 32 | python reveal.py - saved --sensitive design --case B
```

For B the first run leaves two possible designs. The second leaves one. The sender would disclose which design was used. Whether to share that information remains the sender's decision.

Without `--loss` the base reading is the prime list and the displayed alternatives are computed from the complete source. In the CLI, `recomputed` always scores just the base reading. With `--loss` the base reading is the remnant. The browser's comparison mode shows each measurement on its own. The terminal reports the extra disclosure above its chosen base reading. Both are finite examples. [Lean replay](https://github.com/Grativy6/lean-peaches/blob/f5cad1db1c2dfa831732220ba43657310c79688b/examples/seven/MAP.md) is separate.
