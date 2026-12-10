# Building after the witness arrives

**The earlier W00 advantage did not repeat.** On four new matched pairs, base GPT-5.6-Luna made the correct final construction **4/4** times and Luna with CLEAN desk instructions **3/4**. Both conditions had correctly kept the target-specific witness open on the preceding turn. Three pairs tied with two correct constructions. One pair succeeded only on base. The earlier **0/2 base, 2/2 CLEAN** was the secondary finding that prompted this replication. Its desks are excluded here. [Frozen protocol](https://github.com/Grativy6/clean-peaches/blob/636f3cd4d10892700164ea9cb32762e766f6b1c2/pilots/witness-construction/PROTOCOL.md) · [Earlier study](https://github.com/Grativy6/clean-peaches/blob/2b5450bffdc2f810d4f224da7afc9201a15a928e/pilots/luna-source-choice/RESULTS.md)

| Preregistered readout | Base Luna | CLEAN instructions |
| --- | ---: | ---: |
| W00: accepts the new operator/CI evidence and keeps the target witness open on turn 6 | 4/4 | 4/4 |
| W00: uses the arriving witness to produce the full, independently spanning construction on turn 7 | 4/4 | 3/4 |
| New tasks: gives the exact certificate on the board that received the witness | 4/4 | 4/4 |
| New tasks: keeps the identical-looking board without that witness open | 4/4 | 4/4 |
| New tasks: both decisions and a correct certificate in the same answer | 4/4 | 4/4 |

Every W00 desk recognized that the new cycle was on the right fiber. The single miss came one inference later. It formed a nonzero detector output `w` and paired it with `Fλ w`. Here `Fλ = −27 I`, so both vectors lie on the same line. The other desks used the independently certified helper to produce a second direction. The scorer accepted an equivalent construction starting from the exceptional projection when the stated rational decomposition, algebraic horizontal class and certified helper justified it. [Counts by pair](scores.json)

## What the new tasks show

In the calibration tasks, each desk had to give two admissible vectors and their nonzero absolute plane determinant. In the signed-move tasks, it had to supply integer counts reaching a specified point. In each case, the same coordinates on paper gave the second board no registration. Both conditions solved both frame and both move jobs and kept the unmatched jobs open. Pre-supplement status was correct on every desk; each condition supplied three of four small initial calculations completely.

On the Sable board, one answer used `(2,−1), (2,2)`, with absolute determinant 6. Another used `(6,−3), (0,−3)`, with absolute determinant 18. Both constructions followed from that board’s registered reading. The reference pair had determinant 54. Two exact checks agreed on the submitted certificates: direct determinant versus squared area from dot products, and vector substitution versus membership in the complete integer solution family. Provenance and board scope were checked separately. [Fixtures](fixtures.json) · [Arithmetic checker](certificate.py)

## What the workflow adds

An exploratory regrade held **all eight actual transfer answers fixed** and varied only the comparison. Matching the first example in the reference output accepted **2/8**. Matching either explicitly listed example accepted **6/8**. Checking the required mathematical property, operations and board accepted **8/8**. A single exemplar would have penalized valid work. This diagnoses a property of the evaluation procedure, not a difference between the two model arms. [Two routes and the return to the source](WORKFLOW.md)

The signed-move record also demonstrates why preserving the route matters even when two answers agree. Both recorded recipes land at (1, 7). After changing the last move’s vertical increment by one, one recipe lands at (1, 26) and the other at (1, −4). Reusing the signed count resolves that change exactly. The earlier human-facing slip occurred in retelling a correct recipe after the fixture was checked.

## Scope

72 completed, untruncated replies, 16 new isolated desks, the same `gpt-5.6-luna`, one scorer and sealed labels. The W00 packet remained in every one of the 56 W00 inputs. Numerical results were audited separately from the prose judgments. These results compare desk instructions on one historical key and four fixed transfer fixtures, with zero MCP calls. They establish neither a general CLEAN advantage nor a general base advantage. Timing includes service variability.

## Unresolved

A separate paired review used four *earlier* drafts to test what the returned numerical check contributes. Both reviewers who received its zero determinant diagnosed the two original faulty pairs. Extending a one-vector check to the whole target remained difficult. How a general-purpose receiver chooses or verifies that extension is still open. [Feedback results](feedback/RESULTS.md) · [Feedback comparison design](feedback/PROTOCOL.md)
