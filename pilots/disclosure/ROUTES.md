# Who was paired with two?

[Try the three pairings](two-teams.html) · [Local calculation](../../routes.py) · [Proofs](https://github.com/Grativy6/lean-peaches/blob/2bc7a66d249dfbdeabe39c711659416940890a34/examples/remainders/routes/PAIRING.md) · [Pascal’s row 210](https://github.com/Grativy6/lean-peaches/blob/2bc7a66d249dfbdeabe39c711659416940890a34/examples/remainders/routes/PASCAL.md)

[Three examples or six columns?](THREE.md) Try changing one column at a time in Pascal’s row 820. The number of questions and the number of original positions you have to keep can favor different choices.

Four primes name four suppliers. Two suppliers working together form a team. Either intact team can support the same report. Each supplier belongs to one team in this example.

Every pairing gives the same total product, 210. Any single absence leaves the report available. Now remove 2 and 3 together. The report gets through only if 2 and 3 belonged to the same team. In that case the other team, 5 and 7, is still intact.

The [offline page](two-teams.html) compares three arrangements. Each test starts from the same intact list. The [exchange proof](https://github.com/Grativy6/lean-peaches/blob/2bc7a66d249dfbdeabe39c711659416940890a34/examples/remainders/routes/RoutePrice.lean) explains why replacements in a smallest blocking set can recover disjoint teams.

## If two routes overlap

For each possible list of suppliers, the local reader keeps the same original reports and tests whether they preserve the [remainder decisions](ORIGINALS.md) after the same losses at both desks. It can use a different route to the same report. It never borrows a route from another history.

Take a list where the first report can use either A or B. The second needs A and B together. With either supplier absent, only the first report remains. If both reports give the same value, that first report alone preserves every remainder decision. Now suppose it might actually be two separate reports, one requiring A and one requiring B. The survivor counts for all withdrawals are identical. Deciding which one to retain requires the missing link.

## Seven arithmetic readings

The [sample file](six-routes.json) has one zero followed by six ones. Each one needs four of the suppliers A through F together. The other two names identify losses that leave the report available. The zero has its own supplier Z.

Use Python 3.10 or later from the repository root. The reader uses only the standard library.

~~~sh
python3 -B routes.py pilots/disclosure/six-routes.json --loss 1 --story ring
python3 -B routes.py pilots/disclosure/six-routes.json --loss 1 --story triangles
python3 -B routes.py pilots/disclosure/six-routes.json --loss 1 --check 1 2 4 6 --show
~~~

The ring needs four rows including the zero. The triangles need five. The third command tests a minimum ring selection against **both** supplied histories. In the triangles, lose D. Only the zero survives in the selection. Row 5 in the full list can still give 1 using A, B, C and F. Compare modulo 2.

Running without `--story` searches for **one selection** valid in every supplied history. The same five rows suffice in these two labelled drawings. If every permutation could be the true wiring, two drawings alone would be too narrow a test. [Room A’s six reports](https://github.com/Grativy6/lean-peaches/blob/2bc7a66d249dfbdeabe39c711659416940890a34/examples/remainders/routes/README.md) also considers that larger question.

## Read your own example

The input is a JSON object with exactly two fields. Positions start at one. Each story has one entry per position in `values`. Each entry lists alternative routes. Within a route, every listed supplier must be present.

~~~json
{
  "values": [1, 1],
  "stories": {
    "separate": [[["A"]], [["B"]]],
    "spare": [[["A"], ["B"]], [["A", "B"]]]
  }
}
~~~

| Entry for one report | When that report survives |
|---|---|
| `[["A","B"]]` | A and B are both present |
| `[["A"],["B"]]` | A or B is present |
| `[[]]` | Always, under this model |
| `[]` | Never |

Values are nonnegative integers. Names are nonempty printable strings, with no surrounding spaces or repetitions inside one route. Use a file path or `-` for standard input. Use one of the following scopes.

- `--loss K` compares both desks after every loss of zero through K suppliers.
- `--all-losses` compares every possible withdrawal. For each objection it checks the inclusion-minimal routes directly.
- `--availability` additionally reports whether at least one report survives every allowed loss. Two empty desks agree. When the originals can all disappear, copying them faithfully does not provide a positive availability guarantee.

`--check` tests specific row numbers, while `--allow` limits a minimum search to eligible rows. The calculation still reads the full supplied input. The result counts reports at one fixed reading. It uses no travel costs, probabilities, or inferred source identities. For a single supplied source per row and unresolved groups, see [Which four?](WHICH-FOUR.md).

### What makes a selection minimum?

`--show` prints local JSON. On a failure, one loss exposes a difference. The response lists surviving witness rows and example routes. There may be a smaller loss. On a successful search, every entry in `required` gives a set of rows from which at least one must be kept. Test each proposed remainder against the surviving values to check that set. An impossible remainder of 1 modulo 1 is the special test for whether any reports remain.

Those sets justify a lower bound. The reader separately checks that the chosen rows work. [The proof](https://github.com/Grativy6/lean-peaches/blob/2bc7a66d249dfbdeabe39c711659416940890a34/examples/remainders/routes/RouteChoice.lean) gives the argument. For overlapping routes the search keeps a full route alive and tries to block the selected alternatives. For many fixed single routes it can instead keep the cheapest way to reach each survivor set. The search can still be expensive. The default `--limit` is 1,000,000 work units. Crossing it reports no conclusion. Work units do not predict elapsed seconds or memory.

### What travels?

`--json` includes a local digest of the entire input. `--expect` compares an independently retained digest. The loss allowance and the selected story are query choices. The optional `--chapter` and `--record` formats carry only the scope, status and counts to the [read-only shelf](../math-shelf/README.md), including availability statuses if requested. No source names, input digests, selected row IDs or counterexamples travel in those two formats. Counts can still disclose information. Receiving a calculation does not run its proofs, verify the supplied routes or authorize a withdrawal.

[Tests of the arithmetic and the exported record](test_routes.py) · [Six-column proof](https://github.com/Grativy6/lean-peaches/blob/2bc7a66d249dfbdeabe39c711659416940890a34/examples/remainders/routes/Horizon.lean) · [Exact count of the 36 nested minimum lists](https://github.com/Grativy6/lean-peaches/blob/2bc7a66d249dfbdeabe39c711659416940890a34/examples/remainders/routes/ThirtySix.lean)
