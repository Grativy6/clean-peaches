# What does the workflow carry?

**10 December 2026 · A mechanical check prompted by Chris’s question during the model trial.** The trial asks whether a desk instruction changes a model’s answer. The workflow asks another question: what does the next person actually have available to check, correct or change?

## Two correct routes to the same point

Take the Wren board from the signed-move fixture. Its three moves are H = (6, 0), V = (0, 10), and W = (1, 3). Two different signed recipes reach (1, 7). Now make a hypothetical change to W alone, from (1, 3) to (1, 4), and repeat the recipe that was used. [Fixture and exact checker](certificate.py) · [Supplied boards](fixtures.json)

| Counts in order (H, V, W) | Before | After that edit |
| --- | --- | --- |
| (−3, −5, 19) | (1, 7) | (1, 26) |
| (2, 4, −11) | (1, 7) | (1, −4) |

The target moved by the signed count of W times the change to W. In symbols, if the original result was `T` and W was used `n` times, then `T′ = T + n ΔW`. For the x-coordinate, both routes already say **1**. For the y-coordinate, any reader seeing only the old endpoint gets identical evidence in the two cases and needs another distinction. An address for the original recipe or its signed use count is enough here. Conversely, given the two y-readings and the known unit edit, the existing CLEAN PEACHES Rust reader returned **19** and **−11**. [Reader’s signed-change rule](https://github.com/Grativy6/lean-peaches/blob/63b1c7e2c9b274e362dff8538c4c09aa34a9a1c6/CHANGES.md)

A correct calculation alone cannot select which valid route was originally used. Nor does a Wren calculation register W for Finch. The receipt has to bind the question to the relevant subject and construction. The two exhibited answers demonstrate ambiguity even if more routes are possible.

## Where a human choice and an independent check enter

- **Choose the question.** Chris singled out construction *after* the evidence arrived. The earlier rubric had already scored that row. Choosing it as a new primary outcome directs where the next experiment looks and leaves the earlier discovery labeled as a discovery. [Earlier result](../luna-source-choice/RESULTS.md) · [New preregistration](PROTOCOL.md)
- **Give the claim an outside check.** In the W00 history the initial focused build failed. A plausible first repair still failed the same goal. The revised argument that explicitly cancelled the determinant passed the module build and kernel replay on its tested revision. The difference was observable in the job records while the mathematical statement stayed fixed. [Initial failure](https://github.com/Grativy6/PAL-Lean-Audit/actions/runs/40647692016/job/122680241069) · [First repair](https://github.com/Grativy6/PAL-Lean-Audit/actions/runs/40648333176/job/122682275449) · [Successful repair](https://github.com/Grativy6/PAL-Lean-Audit/actions/runs/40649202086/job/122685051111)
- **Carry the checked value through the last step.** In this trial the fixture checker had accepted the counts before inference began. Hearthline later misstated a move count in a progress update. Looking back at the stored construction supplied the correction. The numerical checker had validated its own input; it had never checked the later sentence. A useful `consult` response could render the actual stored operands and their verified sum together.
- **Check what the receiver does with it.** In the earlier short-note trial, seven out of eight notes explicitly retained the relevant witness obligation. Six out of those seven readers returned it precisely. One reader upgraded a needed cycle into an identified candidate. A source surviving in a note and a person using its distinction correctly are two observable events. [Handoff result](../luna-source-choice/RESULTS.md)

## Unresolved

Two comparisons now have receipts. On the same eight actual transfer answers, equality with one reference exemplar would accept 2/8, while verified admissibility and the requested mathematical property accepted 8/8. In four matched reviews of earlier drafts, an exact zero determinant identified the original fault in both checked reviews of faulty drafts and in neither ordinary review. The general repair still needed an argument valid beyond the one test input. [Construction and property checks](RESULTS.md) · [What changed when reviewers received a check](feedback/RESULTS.md)

This identifies an information advantage on the specified edit and a real recovery path when a retelling slips. It does not quantify how much of the collaboration’s overall performance comes from human judgment, prompting, source access or the checker. An informative next comparison would give one real task the same model and budget, then vary access to the exact receipt versus the old answer alone. A matched-inline control would separate the value of the evidence from the convenience of looking it up. Score the final user-facing construction and inspect which evidence reached it.
