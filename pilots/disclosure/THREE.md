# Three examples or six columns?

[Still six on row 118](SIX.md) · [Try the arithmetic](three_panels.py) · [The first break](https://github.com/Grativy6/lean-peaches/blob/d8dab31d2c021f4a1f6f5b5496c02e9d7352b3d9/examples/prime-frontier/README.md) · [Triangle proof](https://github.com/Grativy6/lean-peaches/blob/d8dab31d2c021f4a1f6f5b5496c02e9d7352b3d9/examples/prime-frontier/Triangle.lean) · [Shared routes](ROUTES.md)

Here’s a choice for the next person picking up your calculation. They can open **three examples** if they have seven columns available. If they have only **six columns**, they’ll need a fourth example.

## Find a sixth prime

Take Pascal’s row 820. Column $i$ contains the binomial coefficient $\binom{820}{i}$. Choose up to three inside columns at a time. Call each selection a panel. We want to tell whether their greatest common divisor is one.

We already check **2, 5, 7, 41, 43**. On some panels the gcd exceeds one but none of these primes divides it. Which single prime could we add to catch every miss?

Each miss gives evidence. Its gcd must be divisible by every possible answer. Take the gcd of the gcds to see what the examples still allow.

| Panel | Columns | Extra prime divisors among 3, 163, 409 |
|---|---|---|
| A | 15, 260, 410 | 3, 163 |
| B | 15, 260, 328 | 3, 409 |
| C | 20, 82, 344 | 163, 409 |

A and B still allow 3. A and C still allow 163. B and C still allow 409. All three together leave exactly

$$47\,828\,961\,001=269\times271\times809\times811.$$

Every one of those four works on every miss. The [proof](https://github.com/Grativy6/lean-peaches/blob/d8dab31d2c021f4a1f6f5b5496c02e9d7352b3d9/examples/prime-frontier/Triangle.lean) also shows that **any two** missed panels still agree on an extra prime. Three is the least number of examples that can isolate the four candidates this way.

## Reuse two columns

Keep **15 and 260** open. Change the third column through **82, 328 and 410**. You’ve now used five distinct columns. The common gcd is **908,750,259,019**. That is exactly **19 times** the answer above.

Try **41** in the third position. The extra 19 disappears. That’s four panels on six columns, and there’s another way to do it. Use 164 in place of 328.

The two costs are different even with exactly the same starting information, question and answer.

## Check the prices

From the repository root, Python 3.10 or later with its standard library is enough.

~~~sh
python3 -B pilots/disclosure/three_panels.py
~~~

The [finite calculation](three_panels.py) treats $i$ and $820-i$ as one position because their coefficients are equal. It counts unordered panels and ignores the order in which you read them. Repeating a position leaves the gcd unchanged.

Here is why the search is short.

1. Each miss needs a column whose entry escapes divisibility by 41. There are ten such positions in the reflected half. At each of them, the other four core primes divide the entry.
2. Any one position escapes at most two core primes. Both remaining positions must each escape two, with no overlap. Check the disjoint pairs with each of the ten positions and keep the cases with gcd greater than one. This gives **120 panels with 116 distinct gcds**.
3. To exclude the three extra primes, take one panel missing each of 3, 163 and 409. Every panel retains at least two of those primes, so these roles are distinct. There are $12\times24\times12$ combinations to check. Exactly **12** successful triples use seven columns, **48** use eight and **120** use nine.
4. Every such choice of roles uses at least five columns. If it already uses six, extra panels on those same columns cannot change the gcd of their union. If it uses five, any six-column solution must introduce its one remaining column in a single further panel. Testing that step leaves precisely the two six-column sets above.

The counts of positions come from the Python calculation. Lean verifies the minimum of three panels and the four primes. The distinction matters whenever a reader has to decide how much of an example to keep.

## One change to the question

Allow **four** entries per panel. Columns 41, 36 and 2 have gcd 195. Add column 40 to get 3. Swap it for 10 to get 13. The five core primes miss both, and no single prime divides both. The list of four answers belonged to the earlier question.
