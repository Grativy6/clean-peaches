# The twelfth question

[Open the experiment](mixed.html) · [The earlier cut](CUT.md) · [Proof map](https://github.com/Grativy6/lean-peaches/blob/581e7ba0b10d54a57e1c4b09e4de4371525c05a5/examples/mixed/MAP.md) · [Generate a board](mixed.py) · [Controls](test_mixed.py)

**You have one question left. What can it protect against a mistake?**

Three lists cover the numbers from 0 through 65. A lacks 1 and 64. B lacks 16 and 49. C lacks 32 and 33. A single cut removes 17 consecutive stored entries. Each question asks whether a number remains. The file stays fixed while you collect replies. You know the length of the cut and the order of the questions.

## Switch 17 to 2

In the example A loses 16 through 32. C loses 1 through 17. The first eleven questions are

```text
1  16  49  64  1  64  16  16  49  49  32
```

The only differences in the true replies are the two questions at 64. A mistaken answer to the first copy in A and the second copy in C can make the slips agree.

Asking about **17** gives no in both histories. Asking about **2** gives yes in A and no in C. Now the true replies differ three times. Changing one reply in either possible history cannot make the slips agree.

The example compares all 6,912 pairs from different designs. The same two cuts attain the minimum distance for every last question on the page. The [working addresses](https://github.com/Grativy6/lean-peaches/blob/581e7ba0b10d54a57e1c4b09e4de4371525c05a5/examples/mixed/Slot.lean) are 2–15, 18–31, 33 and 64. The first 11 positions stay fixed. Switch to **One blank** to drop the first quartet and replace a wrong reply with a visibly missing answer. The same last addresses work.

## Compare the handoffs

The [local reader](../../reveal.py) can also ask how much information someone needs after receiving a slip.

```sh
python pilots/disclosure/mixed.py 17 | python reveal.py - design --sensitive start --case A-15-4
python pilots/disclosure/mixed.py 2 | python reveal.py - design --sensitive start --case A-15-4
```

A-15-4 selects A with a cut starting at stored index 15, counting from zero, and a wrong reply in question 4, counting from one. The selector is for the local comparison. The recipient gets the questions and replies. Each board contains all 144 choices of source and position, with an intact slip or one mistake at any of twelve positions, for 1,872 histories.

With 17 the selected slip permits two designs. The sender needs one extra bit in the worst case to name the design. With 2 the design is already determined for every slip. The cut position can still be uncertain on other slips. These are finite possibilities with no probability weights.

## Where this choice comes from

[The schedule classification](https://github.com/Grativy6/lean-peaches/blob/581e7ba0b10d54a57e1c4b09e4de4371525c05a5/examples/mixed/README.md) counts 178 shortest question lists up to reordering. Only ten are combinations of three clean four-question sets. The rest combine a quartet with one of 56 special eight-question lists. A reader rearranging a list has to carry the answers along in the same order.

The browser and command-line examples run without a server. The formal replay is separate.
