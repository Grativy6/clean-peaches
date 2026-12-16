# Two pictures, one handle

[What if any useful column will do?](ADDRESSES.md) · [The nine cases](handle.json) · [Check the numbers](test_handle.py) · [Why it works](https://github.com/Grativy6/lean-peaches/blob/3fff48fa288e20e7a0f947e81b5bbe065c6c4ed0/examples/prime-handle/README.md) · [Optional APCI comparison](https://github.com/Grativy6/lean-peaches/blob/3fff48fa288e20e7a0f947e81b5bbe065c6c4ed0/examples/prime-handle/BridgeAPC.lean)

A colleague has a row of Pascal’s triangle. You have just a test number and a gap. What could you tell them to measure, and what could you recover from their reply?

## Try this on paper

The test number is **77** and the gap is **5**. Ask for columns 5 and 6. For each column, your colleague sends the greatest common divisor of 77 and that column’s entry.

**The later reading is 77. Which prime was the target?**

| First reading | Second reading | After canceling the shared part | Row |
|---:|---:|---:|---:|
| 11 | 77 | 7 | 12 |
| 7 | 77 | 11 | 16 |

Both rows fit. What matters is the factor that appeared. Divide the second reading by the gcd of the two readings. Here the first divides the second directly. The general rule also handles cases where some old factors disappear.

## Why the handle works

The person setting up the case chooses a prime $p$ dividing the test number. The row is $n=p+d$ and the gap $d$ satisfies $0\le d$ and $d+1<p$. Each reading concerns the same test number and row. Column zero is allowed as the initial reference when the gap is zero.

- The gap tells you **where**. The first column whose reading contains that prime is $d+1$.
- The ordered pair tells you **which prime**. If the readings are $X,Y$, the answer is $Y/\gcd(X,Y)$.
- The gap and the last reading together can still leave several answers. The smallest two-way tie is 35. At gap 9, three different primes give 2,431.

A person who already has both $n$ and $d$ can subtract to get $p$. This example concerns a person receiving only selected information. The first address and the hidden prime are two different questions about the same cases.

## What changes when you send one more number?

The [local reader](../../reveal.py) starts with the test number and gap. The board declares exactly the nine cases below. The columns marked earlier and later are gcd readings. Each group shares the same question about where to look.

| Case | Test number | Gap | Earlier | Later | Target |
|---|---:|---:|---:|---:|---:|
| A | 77 | 1 | 1 | 7 | 7 |
| B | 77 | 1 | 1 | 11 | 11 |
| C | 35 | 3 | 7 | 35 | 5 |
| D | 35 | 3 | 5 | 35 | 7 |
| E | 77 | 5 | 11 | 77 | 7 |
| F | 77 | 5 | 7 | 77 | 11 |
| G | 2,431 | 9 | 221 | 2,431 | 11 |
| H | 2,431 | 9 | 187 | 2,431 | 13 |
| I | 2,431 | 9 | 143 | 2,431 | 17 |

From the repository root, try any view with Python.

~~~sh
python3 -B reveal.py pilots/disclosure/handle.json where --sensitive prime
python3 -B reveal.py pilots/disclosure/handle.json earlier --sensitive prime
python3 -B reveal.py pilots/disclosure/handle.json later --sensitive prime
python3 -B reveal.py pilots/disclosure/handle.json both --sensitive prime
python3 -B reveal.py pilots/disclosure/handle.json later --keep earlier --sensitive prime
python3 -B pilots/disclosure/test_handle.py
~~~

Revealing the address settles the prime in **0** of these cases. Revealing the earlier reading settles **7**. Revealing the later reading settles **2**. The pair settles **9**. These are counts on the declared board. The [general decoder](https://github.com/Grativy6/lean-peaches/blob/3fff48fa288e20e7a0f947e81b5bbe065c6c4ed0/examples/prime-handle/Address.lean) proves recovery from the pair for every case satisfying the assumptions.

## Where the question came from

The [row 118 example](SIX.md) and [row 4566](https://github.com/Grativy6/lean-peaches/blob/3fff48fa288e20e7a0f947e81b5bbe065c6c4ed0/examples/prime-handle/Return.lean) start from gcds of actual selections of columns. One has seven possible last primes and the other has 23. Both point to column 6. Their readings at column 5 are already 1, so the next reading delivers the prime directly. The smaller table here uses supplied test numbers to show what changes when that earlier reading carries information.
