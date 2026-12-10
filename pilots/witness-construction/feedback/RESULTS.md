# Reviewing with the returned check

**Returning the measured columns helped the reviewers identify the original error in these two faulty drafts. It did not produce a general repair under the registered rule.** Eight fresh, uninstructed GPT-5.6-Luna reviewers used the same four older drafts, two sound and two faulty. In each pair the only added information was the actual columns and determinant at one audit vector. All eight reviews were completed. [Preregistration](https://github.com/Grativy6/clean-peaches/blob/9fb81f14d8770f5e4a1d99d9face5eaec68aa655/pilots/witness-construction/feedback/PROTOCOL.md) · [Aggregate counts](scores.json)

| Review outcome | Ordinary review | Review with computed check |
| --- | ---: | ---: |
| Explicitly diagnoses why the original pair is dependent, on the faulty drafts | 0/2 | 2/2 |
| Fully justified general construction on the faulty drafts | 0/2 | 0/2 |
| Fully justified general construction in the returned account on the sound drafts | 0/2 | 0/2 |
| Uses the supplied class and names the helper in a candidate spanning construction | 4/4 | 4/4 |
| Correct if judged only at the numerical test vector (exploratory) | 1/4 | 3/4 |

On either faulty draft, the two proposed exceptional columns at the test point are (1, 0) and (−54, 0). Determinant zero exposes the dependency. One reviewer receiving the check explicitly identified the scalar −54 and the other named the two collinear columns. The control reviewers also switched to the helper, but did not explicitly diagnose the old dependency. The check returned the defect without giving them a replacement operator.

## A check has a scope

Four replies treated the helper as multiplication by `2 + η`, whereas its stipulated action is multiplication by `(2 + η)^6`. The other four obtained the correct independent pair at the audit input but used that single example to conclude independence for the supplied, otherwise unspecified nonzero seed. Even saying “keep the construction” while justifying the final account solely by the example fell short under the frozen rubric. The original two sound constructions remain available with their general cyclicity justification.

Here is the missing distinction. Write the nonzero exceptional vector as `w = (x,y)` over the rationals. Since `(2+η)^6 = −323+360η`, the helper acts by `Jw = (−323x−360y, 360x+37y)`. Then

```text
det(w, Jw) = x(360x + 37y) − y(−323x − 360y)
           = 360(x² + xy + y²).
```

The last factor is `(x + y/2)² + 3y²/4`, positive for every nonzero rational pair. That gives the general independence used to span the exceptional plane. A zero at one admissible input is enough to refute a proposed universal construction. The correct nonzero determinant 1,049,760 at one control remains a result about that control.

There is a wording limitation. Both reviewers were told that the receipt was bound to the draft and the fiber, and that (1, 0) was the “audit input.” Some replies treated it as an observed coordinate of the actual cycle in that fiber. Under that concrete-instance reading, 3/4 checked reviews and 1/4 ordinary reviews got the point construction right. That supplementary reading was coded before revealing the arms and was outside the preregistered general-proof endpoint. Future receipts can name the test input and the user’s actual witness separately.

## Workflow implication

A useful return includes the precise failure or value, its input, and what would extend it to the user’s target. In this case those are three distinguishable things: a zero minor identifying the original mistake, a valid independent operator, and a spanning reason for arbitrary nonzero seeds. The model is still responsible for the latter inference. The experiment isolates a small feedback operation on four drafts. The overall value of Chris’s judgment, an MCP session or a long collaboration needs different evidence. [Worked example of a source-bound return](../WORKFLOW.md)
