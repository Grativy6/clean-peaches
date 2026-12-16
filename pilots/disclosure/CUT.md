# When can 33 replace 64?

[Open the experiment](cut.html) · [The proof and its limits](https://github.com/Grativy6/lean-peaches/blob/462b54d1bd1f55720d2334b319cb716aaf8fbe24/examples/exact-cut/README.md) · [Make the board](cut.py) · [Checks](test_cut.py)

A damaged list used to contain all the numbers from 0 through 65 except one pair. A lacks 1 and 64. B lacks 16 and 49. C lacks 32 and 33. These gaps are possible in the [six-visit experiment](SLICES.md). All three lists gave the same prime readings before damage.

Someone removes a stretch of consecutive **stored entries**. A question asks whether a particular number is still there. Assume the replies are accurate and in order.

## Try one step either way

At six visits use the questions **1, 16, 49, 33**. The reader knows the exact number of entries removed.

| Entries lost | What could give the same answer? |
|---:|---|
| 16 | A loses 18 through 33. C loses 0 through 15. Both reply NYYN. |
| 17 | No two different designs give the same reply. The page checks all 144 locations across the three designs. |
| 18 | A loses 16 through 33. C loses 0 through 17. Both reply NNYN. |

Every 17-entry cut that removes 1 from C reaches 16. In A a cut needs **18 entries** to remove 16 and 33 together. B is the only design that can say no at both 16 and 49.

Switch the last question back to 64. The four answers now settle the design at every displayed loss length, even if the exact length stayed private.

## What does telling someone “17” disclose?

Suppose the reader has NNYN and only knows that the cut took 16, 17 or 18 entries. That word fits A or C. Saying **17** rules out A. The length alone fits A, B and C. The length and the word together identify C, while two possible positions of the cut remain.

The [local disclosure reader](../../reveal.py) compares all 432 choices of design, length and position. The four replies alone settle the design in 378 cases. Sharing the exact length settles 34 more. Twenty stay open. These are counts of possible histories. There is no assumed probability distribution.

```sh
python pilots/disclosure/cut.py | python reveal.py - length --sensitive design --case C-17-0
python pilots/disclosure/cut.py | python reveal.py - length --sensitive start --case C-17-0
python pilots/disclosure/cut.py --original | python reveal.py - length --sensitive design --case C-17-0
```

The label C-17-0 selects design C, length 17, starting at index 0. The recipient receives only the specified reading and extra answer. The label is for local comparison.

## Follow the moving number

With five visits the new question is 17. At six visits the special length is 17 and the new question is 33. At seven visits the special length is 33. [Lean classifies all the shortest sets at the special length](https://github.com/Grativy6/lean-peaches/blob/462b54d1bd1f55720d2334b319cb716aaf8fbe24/examples/exact-cut/ThreeMenus.lean). The [price of blanks and wrong replies](https://github.com/Grativy6/lean-peaches/blob/462b54d1bd1f55720d2334b319cb716aaf8fbe24/examples/exact-cut/PRICES.md) is a separate calculation. The browser and terminal examples run locally without replaying a proof.
