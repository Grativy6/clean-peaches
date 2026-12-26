# Did the change keep every approval?

[One-page comparison](example.pdf) · [Open offline](index.html) · [Reproduce the counts](MAP.md) · [44 decision baskets](https://github.com/Grativy6/lean-peaches/tree/96b29b11c300e2d243193ef14fb356c0cb8daf6e/examples/baskets)

**A supplier changed the review process. Both versions approve 348 out of 720 cases. Would you accept the statement that every previous approval still stands?**

Start by choosing what you need to know. Keep the original wording of that request. A different question can earn a different answer from the same evidence.

| Your question | Just the two totals | Match the cases by order |
| --- | --- | --- |
| Did the approval count stay the same? | Yes | Yes |
| Did every old approval survive? | Open | No. 24 were lost. |
| Did any decision change? | Open | Yes. There were 48 changes. |

## Try it before reading a proof

[Download CLEAN PEACHES](https://github.com/Grativy6/clean-peaches/archive/refs/heads/main.zip), extract the folder and open **pilots/decision-baskets/index.html**. Choose **Every old approval still passes**. Compare **Totals only** with **Pair every case**. All inputs are fictional. The page runs offline and stores no answers.

The buyer has one quote covering the entire invoice, marked ★, plus five rival quotes A through E. Visit every quote once. Drop it unless some item would lose its last match. In this exercise, approval means ★ finishes alone.

| Item | [Blue rivals](blue.tsv) | [Gold rivals](gold.tsv) |
| --- | --- | --- |
| Plate | A B E | B C D |
| Cut | C D | A E |
| Finish | B C E | B C E |
| Delivery | D E | D E |

Try **C, D, ★, A, B, E**. At ★, Blue has no other match for cut. Gold still has A and E. The same order that worked on Blue fails on Gold. Start with A and E instead and the result reverses.

A single counterexample settles the preservation question. Finding out which review somebody actually ran would take a different record. You can use [Claim Window](../claim-window/README.md) to keep the requested claim, the result and your decision separate.

## Follow the same case through four repositories

| Where | What can you check? |
| --- | --- |
| [CLEAN](audit.py) | Replay both sheets and match the individual order labels. [Inspect the 720 pairs](pairs.tsv). |
| [Lean PEACHES · B43](https://github.com/Grativy6/lean-peaches/tree/96b29b11c300e2d243193ef14fb356c0cb8daf6e/examples/baskets/same-score) | Compare the Lean and Rocq proofs for the 48 switches. Try a different order or check another pair of small sheets. |
| [WISP · VM 0](https://github.com/Grativy6/wisp-peaches/blob/654eba287ff7711dcdeb17f7db931d3624ba3655/checks/PAIRED-ORDERS.md) | Feed the same two verdicts to a four-instruction machine. Flip one bit or let the host lose the order labels. |
| [Lean PEACHES · B44](https://github.com/Grativy6/lean-peaches/tree/96b29b11c300e2d243193ef14fb356c0cb8daf6e/examples/baskets/one-line-twice) and [Book of PEACHES](https://github.com/Grativy6/book-of-peaches/tree/3e6f7c70a113141ca84dde09bd946d1dcb3464d1/vectors/one-line-twice) | Two choices on Blue yield the same rule. Both signed examples check. Which one actually names choice 29? |

## Start with another decision

- [Two reports, one test?](https://github.com/Grativy6/lean-peaches/tree/96b29b11c300e2d243193ef14fb356c0cb8daf6e/examples/baskets/run-names) Try two different names for the same execution.
- [Can we honor both managers’ approvals?](https://github.com/Grativy6/lean-peaches/tree/96b29b11c300e2d243193ef14fb356c0cb8daf6e/examples/baskets/missing-row) Follow the consequences of a blank line.
- [Is one quote enough?](https://github.com/Grativy6/lean-peaches/tree/96b29b11c300e2d243193ef14fb356c0cb8daf6e/examples/baskets/which-quote) See why checking pairs can miss a disagreement across the whole invoice.
- [Were the reasons available at the time?](https://github.com/Grativy6/lean-peaches/tree/96b29b11c300e2d243193ef14fb356c0cb8daf6e/examples/baskets/in-time) Keep the final list and change the order.

The paired studies make their assumptions inspectable. A second proof system can check the same model without supplying a second observation of a real event.

[Full field guide](https://github.com/Grativy6/lean-peaches/tree/96b29b11c300e2d243193ef14fb356c0cb8daf6e/examples/baskets) · [How to grow a PEAR](https://github.com/Grativy6/lean-peaches/blob/96b29b11c300e2d243193ef14fb356c0cb8daf6e/examples/bell-at-the-fair/two-covers/PEAR.md) · [CLEAN PEACHES](../../README.md)
