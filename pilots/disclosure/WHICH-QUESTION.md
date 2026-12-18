# Which question was asked?

[Open the offline exercise](which-question.html) · [Run the checker](which_question.py) · [Tests](test_which_question.py) · [CLEAN PEACHES](../../README.md)

Two teams use the same eight positions. They agree about the first seven measurements. They use the last position for different comparisons. At most **one reading or one label bit** can change. Keep the original values and check what each reading of the packet would imply.

## Three experiments

1. **Rival repairs.** With no label, the Porch changes AB² from 22 to 24. The other team, Dust, changes P² from 71 to 73. Both explain the packet. Ask whether AB² is at most 23. The result is open. Move the cutoff to 24. Both explanations pass.
2. **Same geometry.** Reveal a single 0. A changed last number and a flipped label remain possible. The first six squares already agree in both explanations. Reveal the next bit. A split label spends the one fault on the label, so all eight numbers arrived intact.
3. **Identical answers.** Two different questions both yield 765. With label 01, either question could have been asked. Reveal a third bit and use majority vote.

[The two signed comparisons](https://github.com/Grativy6/book-of-peaches/tree/0e6677d125da562f16907d18dd1cacd65c068b94/vectors/which-question) use the very same numbers in case 3. They record which comparison each declaration names. Even perfect transmission cannot remedy a mistaken initial declaration.

## Use your own packet

Use Python 3.11 or later. From the repository root, run the following commands. Leave the eight squares out to use the first example.

```sh
python -B pilots/disclosure/which_question.py
python -B pilots/disclosure/which_question.py --cutoff 24
python -B pilots/disclosure/which_question.py 24 62 17 52 7 45 69 765 --label 01
python -B pilots/disclosure/test_which_question.py
```

Input order is AB², AC², AD², BC², BD², CD², P², Q². Use integers or rational strings such as 17/3. The first six are squared distances between four labeled pair sums. Each extra question compares two allocations in a fixed report. Write their difference as $w$. The squared reading is $-\sum_{i<j} w_i w_j x_{ij}$ for squared edge table $x$. P uses $(1,1,-1,-1)$. Q uses $(1,2,-4,1)$ for label 0, or $(1,7,-3,-5)$ for label 1.

For each question the checker computes the two residuals, corrects at most one reading, counts label changes, and checks nonnegativity and the principal minors of the Gram matrix with D at the origin. A zero determinant is allowed. This admits collapsed examples. The script returns the incoming squares in normalized rational notation, each compatible explanation, and the conclusions common to them.

| Output | Meaning |
| --- | --- |
| yes or no | Every surviving explanation gives that answer at the chosen cutoff. |
| open | Explanations disagree. Preserve both and request the missing distinction if needed. |
| outside_model | No explanation meets the assumptions. There is no basis for choosing a repair. |

The exact worst-case prices are one vulnerable bit for the geometry, two for the original eight values, and three for the question and everything else. A separately protected bit suffices. [The Lean study](https://github.com/Grativy6/lean-peaches/tree/main/examples/handoff) proves the lower bounds for arbitrary fixed-length binary annotations and the matching constructions for these two protocols.

A mathematical answer alone grants no permission. If a decision requires a recorded Yes, an unresolved record may leave that requirement unmet without establishing that anyone said No. This pilot stays offline and changes no MCP tools.
