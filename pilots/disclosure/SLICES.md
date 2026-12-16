# Where did 17 come from?

[Try the circles offline](slices.html) · [The mathematical chapter](https://github.com/Grativy6/lean-peaches/blob/0f94da012a08341bae8cc57fca83e984585ede91/examples/binary-slices/README.md) · [Board generator](slices.py) · [Tests](test_slices.py)

Someone sends you every prime number they can make with five positive whole-number weights. Each weight can be used once. All the subset sums are distinct. The weights add to 33. **Their report includes 17. Was 17 itself on the scale?**

| Weights | How they make 17 | Missing readings from 0 through 33 |
|---|---|---|
| 2, 3, 4, 8, 16 | 2 + 3 + 4 + 8 | 1 and 32 |
| 1, 2, 4, 9, 17 | 17 alone | 8 and 25 |
| 1, 2, 4, 8, 18 | They can’t | 16 and 17 |

The first two designs give the **same complete prime report**. One yes-or-no detail can distinguish them. For example, does the largest weight exceed the sum of all the others, and does the same rule hold for every smaller weight? Design A fails that rule at 4. B and C pass.

## Follow the missing pair

Open [the experiment](slices.html). First select 17 with five slices. The colored pieces reveal the origins of each reading. The reader in this experiment receives only the set of attainable numbers in the selected view.

Switch to six slices. The three missing pairs become **1 and 64**, **16 and 49**, and **32 and 33**. All six numbers are nonprime. No matter how long you study the prime report, these designs remain tied. Two fixed-width bits can carry a three-way choice.

Toggle **All readings**. The holes are visible again, and no extra message is needed. The [proof of the receipt price](https://github.com/Grativy6/lean-peaches/blob/0f94da012a08341bae8cc57fca83e984585ede91/examples/binary-slices/PrimeTicket.lean) assumes the receiver knows the number of slices and the common unit, and the sender can identify the design. It counts additional bits beyond the report.

## A nine-unit puzzle

With three slices and a total of nine, compare the weights 1, 2, 6 and 2, 3, 4. Remove 1 and 8 from the first report. Remove 4 and 5 from the second. Both are left with

**0, 2, 3, 6, 7, 9.**

Every sum has a partner that brings the total to nine. If only one reading disappears, its partner tells you what was lost. Lose a whole pair and the two histories can be indistinguishable. [The one-loss theorem](https://github.com/Grativy6/lean-peaches/blob/0f94da012a08341bae8cc57fca83e984585ede91/examples/binary-slices/OneLoss.lean) applies to separated subset sums with the total supplied independently. It recovers the weights up to reordering.

## Check it with CLEAN

The generator makes the three designs for 3 through 10 slices. The first command checks what one bit about the ordering settles. The second asks for the whole design. The third changes what the reader kept.

~~~sh
python3 -B pilots/disclosure/slices.py 5 | python3 -B reveal.py - ordered --sensitive design
python3 -B pilots/disclosure/slices.py 6 | python3 -B reveal.py - design --sensitive ordered
python3 -B pilots/disclosure/slices.py 6 --report all | python3 -B reveal.py - design --sensitive ordered
python3 -B pilots/disclosure/test_slices.py
~~~

These local counts use the generated cases. [Lean proves that the list is exhaustive](https://github.com/Grativy6/lean-peaches/blob/0f94da012a08341bae8cc57fca83e984585ede91/examples/binary-slices/Twice.lean) under the whole-number, distinct-sums and total-weight assumptions. In general the total is two above the minimum for that number of slices.
