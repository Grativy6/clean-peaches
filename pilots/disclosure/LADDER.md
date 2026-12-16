# One question in 108

[Open the experiment](ladder.html) · [Make a reply slip](ladder.py) · [Check the example](test_ladder.py) · [Proof and limits](https://github.com/Grativy6/lean-peaches/blob/b40bc081a403367c92692d8f92592a0fb5ed64cb/examples/ladder/README.md)

Move **18 to 2**. Two possible histories now give the same reply slip after thirteen mistakes on each side. Move **18 to 64** instead. The guarantee returns. The number of questions stays at 108, but one more of them has to go to the ends.

## The two records

Each original list has the numbers 0 through 65 except for two gaps. A lacks 1 and 64, B lacks 16 and 49, C lacks 32 and 33. Each then loses exactly 17 consecutive entries. A yes-or-no question asks whether a particular number remains. The source stays fixed. Each reply can be damaged independently, up to a budget of 13 mistakes.

- Take A and remove 19 through 35.
- Take C and remove 17 through 35. Its two original gaps are inside this interval, so this also costs 17 entries.

The lists now differ at **1, 17, 18 and 64**. The original schedule asks about those four positions 13, 0, 1 and 13 times. That gives 27 differences. Moving 18 to 2 leaves 26. Changing the first 13 differences in one history and the last 13 in the other creates a common slip.

## Why the diagram is only one test

Each link needs 27 votes including questions at the two end addresses 1 and 64. The other count conditions matter too. Move **32 to 1**. Every link is covered, yet 32 now has only six copies where the left intervals require seven. The [full test](https://github.com/Grativy6/lean-peaches/blob/b40bc081a403367c92692d8f92592a0fb5ed64cb/examples/ladder/CHECKS.md) agrees with the exhaustive comparison.

| Trials at six visits | Count |
|---|---:|
| Address unchanged | 20 |
| Different address, still reliable | 14 |
| Different address, guarantee lost | 1,286 |

The 14 genuine successes all move an alternating position to the appropriate end. Moving any occupied address to a different number loses either reliability or the saving at the ends. [Lean proves uniqueness at 26 end questions](https://github.com/Grativy6/lean-peaches/blob/b40bc081a403367c92692d8f92592a0fb5ed64cb/examples/ladder/UniquePattern.lean). The [finite check](https://github.com/Grativy6/lean-peaches/blob/b40bc081a403367c92692d8f92592a0fb5ed64cb/examples/ladder/check.py) distinguishes self-replacements from the 14 real moves.

## Follow a specific slip

Run from the repository root. The first command compares all 6,912 pairs. The next two send one constructed slip at a time to the existing [local disclosure reader](../../reveal.py).

```sh
python pilots/disclosure/ladder.py 18 2
python pilots/disclosure/ladder.py 18 2 --board | python reveal.py - design --sensitive start --case A-18
python pilots/disclosure/ladder.py 18 64 --board | python reveal.py - design --sensitive start --case A-18
```

A-18 means design A with the cut beginning at zero-based stored index 18. It is a local selector. The board tests all 144 histories and keeps every one compatible with the chosen slip and the error budget. With 18 moved to 2, that slip permits A or C. With 18 moved to 64, the new slip identifies A while leaving two starting positions possible. The example supplies a single slip per schedule. The guarantee for all slips comes from the minimum distance calculation.
