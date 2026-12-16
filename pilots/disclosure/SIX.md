# Still six

[Two pictures, one handle](HANDLE.md) · [Open the offline experiment](six.html) · [General proof](https://github.com/Grativy6/lean-peaches/blob/3197ecf0b3ae2b40698f8cdb655dddd445241b3e/examples/prime-space/FlatPrice.lean) · [All seven lists](https://github.com/Grativy6/lean-peaches/blob/3197ecf0b3ae2b40698f8cdb655dddd445241b3e/examples/prime-space/Seven.lean) · [Three examples on row 820](THREE.md)

**The list can cost the same and leave you six fewer choices.** In row 118 of Pascal’s triangle, each inside column $i$ contains $\binom{118}{i}$. A panel is a selection of columns. Prepare a list of prime numbers before seeing the panel. If any listed prime divides every entry, the greatest common divisor is different from one. If none does, we want to be sure the gcd is one.

The list must work for all panels up to the agreed size. The inside columns are 1 through 117. Repeats are allowed, and the empty gcd is zero, which also has to be distinguished from one.

## Find the missing name

With up to three columns, five primes already have places on any working list. The first five rows below force one apiece. The sixth row gives seven more possibilities. A prime in the right column has to cover each row.

| Columns | GCD | Prime choices |
|---|---:|---|
| 1, 59 | 2 | 2 |
| 2, 1 | 59 | 59 |
| 59, 2, 13 | 9 | 3 |
| 59, 9, 2 | 13 | 13 |
| 59, 27, 4 | 23 | 23 |
| **59, 27, 48** | **49,206,307,460,273** | **37, 97, 101, 103, 107, 109, 113** |

Each of the seven can finish a working six-prime list. The [full checks](https://github.com/Grativy6/lean-peaches/blob/3197ecf0b3ae2b40698f8cdb655dddd445241b3e/examples/prime-space/Seven.lean) cover every allowed panel. Now keep **59, 27, 48** and add just one column.

- **Column 1** leaves gcd 1. This panel needs no prime.
- **Column 6** leaves gcd 113. Every list that works through four columns must include 113.
- **Column 37** leaves six common primes. The label 37 disappears and returns when the fourth column moves to 45.

Even with a fourth column allowed, the six ending in 113 suffice. So the later price is still six and the later list is unique. The same price at two stages is already enough to [force a unique later minimum](https://github.com/Grativy6/lean-peaches/blob/3197ecf0b3ae2b40698f8cdb655dddd445241b3e/examples/prime-space/Necessary.lean) on every Pascal row from 2 onward.

## Try it locally

Save [six.html](six.html) and open it in a browser. It runs offline with exact integer arithmetic. The display folds mirror columns together, since column $i$ and column $118-i$ contain the same integer. The slider changes only the fourth column of this particular panel. The mathematical guarantee for all panels comes from the linked proofs.

For a pencil check, $118=113+5$. In column 6, the numerator $118\times117\times116\times115\times114\times113$ contains 113. None of the six other candidates divides that product. The denominator $6!$ removes no 113. Since the earlier gcd is exactly the product of the seven candidates, the new gcd is 113.

## What survives a handoff?

Imagine the only note you get is “the price was six and it stayed six.” That is enough to know the later optimum is unique. To recover its actual labels you can use the earlier panels and where their prime factors divide the row. The [recovery criterion](https://github.com/Grativy6/lean-peaches/blob/3197ecf0b3ae2b40698f8cdb655dddd445241b3e/examples/prime-space/Necessary.lean) gives that distinction precisely. A price alone omits the row and its patterns.
