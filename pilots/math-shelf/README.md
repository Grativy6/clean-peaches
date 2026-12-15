# When did the energy get there?

[Home](../../README.md) · [Two records](ring.json) · [Reader](../../math_shelf.py) · [Tests](test_math_shelf.py)

A ring moves outward. At radius 2, the energy outside the circle peaks at **2√3 − 3**, about 0.464 time units. Was that the moment energy first arrived there?

The [reference swirl](https://github.com/Grativy6/lean-peaches/blob/07253f838279835f36f6490cb547271c175d493c/examples/point-and-ring/CALCULATION.md) already has a tail beyond the circle at the start. The time tells you when the exterior energy was greatest. A second question asks how much energy would be needed to deliver a specified amount of work.

## Same report, better proof

At cap **318**, two observers send **137**. The original band test needs one more bit to recover its verdict. The stronger test certifies every one of the 69 splits using the same total. A counterexample to the original decision being recoverable is compatible with a proof that the ring lies inside the band.

From the repository root, use Python 3.10 or newer.

~~~sh
python math_shelf.py pilots/math-shelf/overlap-shelf.json --read split.first137 --read split.total137
python math_shelf.py pilots/math-shelf/overlap-shelf.json --read spectral.sign --read spectral.overlap
python math_shelf.py pilots/math-shelf/overlap-shelf.json --read detour.cost
~~~

The terminal displays the source author's evidence note when available. The same entry travels in full over MCP. A local lookup always reports `proof_replayed: false`. A note describing a Lean proof says what a reader can go back and check.

| Read again | Follow the source |
|---|---|
| Which test needed the extra bit? | [Room B’s sharper estimate and the physical assumptions](https://github.com/Grativy6/lean-peaches/blob/7ab78e87566a9c92ff27ee9289e90c1d9820b765/examples/point-and-ring/total/README.md) |
| Can every pair of measurements agree and the full set differ? | [The last sign, with the prime 2 as a control](https://github.com/Grativy6/lean-peaches/blob/7ab78e87566a9c92ff27ee9289e90c1d9820b765/examples/spectral/README.md) |
| What can change when the person sitting out changes once? | [Three detours and a bound for 137 links](https://github.com/Grativy6/lean-peaches/blob/7ab78e87566a9c92ff27ee9289e90c1d9820b765/examples/detours/README.md) |

The [five-question source](https://github.com/Grativy6/lean-peaches/blob/7ab78e87566a9c92ff27ee9289e90c1d9820b765/examples/overlap.json) carries an index digest. To compare independent copies, run this in the linked Lean PEACHES checkout with the Rust reader, keeping the index filename unchanged.

~~~sh
cargo run --quiet --locked --manifest-path reader/Cargo.toml -- --index examples/overlap.json --shelf split.first137 split.total137 detour.cost spectral.sign spectral.overlap > overlap-shelf.json
~~~

Then add `--against /path/to/overlap-shelf.json` to a lookup in CLEAN. Other questions can differ in a different file. Each selected record must match in full. The source notes distinguish the checked algebra, the written steps and the open optimum.

## Try these two questions

From the CLEAN PEACHES root with Python 3.10 or newer, run

```sh
python math_shelf.py pilots/math-shelf/ring.json --find "exterior energy"
python math_shelf.py pilots/math-shelf/ring.json --read ring.turn
python math_shelf.py pilots/math-shelf/ring.json --read ring.cost
```

This runs offline with the standard library. The first command finds the question. The others print what was given, the answer, its limit and where to check it. A missing key only means this copy lacks that question. Append `--json` to see the complete record, including the original index and checkpoint digests.

## One visit, several questions

When the keys are already known, an ordered selection can come back in one call. This example returns the cost before the time.

```sh
python math_shelf.py pilots/math-shelf/ring.json --read ring.cost --read ring.turn --json
```

The MCP equivalent is `read_math` with `{"key":["ring.cost","ring.turn"]}`. A list returns `records`, even for a one-element list. A single string keeps the original `record` response. The server checks the shelf once per call and returns all the selected records in request order. An empty list, repeated key, unknown key or changed file gives an error without a partial answer.

Grouping saves round trips. When the first answer determines which question matters next, separate reads can send less information.

## What if a source disappears?

A route log on four links was reduced to a one-byte label. It answers a specific question after any links are lost and at most one named interval is ignored. The [worked record](route.json) carries one answer from that label.

```sh
python math_shelf.py pilots/math-shelf/route.json --read interval.survives
```

Here the record for [1, 1] was withdrawn. The remaining evidence identifies [1, 2] as a working route. If the source later withdraws [1, 2] as well, two original logs with the very same byte give opposite answers. The full log can settle whether [1, 3] was recorded.

The interval client in [Lean PEACHES](https://github.com/Grativy6/lean-peaches) produces the chapter and handles the withdrawal. The shelf opens the selected result. With a checkout containing `clients/intervals`, use its README to reproduce the example with scope `test-line`. Adding `--json` here shows the selected packet digest, scope and ignored interval.

## What if the question changes?

Two senders have the same total of 137. One adds 19 to twice 59. The other adds 17 to twice 60. Their original answers agreed at cap 317. The receiver now asks about cap 318.

```sh
python math_shelf.py pilots/math-shelf/allowance.json --read split.allowance
```

The [record](allowance.json) keeps both possibilities visible. One bit would resolve this decision. Was the second allowance at least 60? Recovering both original numbers would take a wider label.

To regenerate the record, use a [Lean PEACHES](https://github.com/Grativy6/lean-peaches) checkout that contains `examples/receipts/Seventeen.lean`. In a UTF-8 shell from that root, choose fresh output files.

```sh
lean --run examples/receipts/Seventeen.lean --chapter 318 137 > allowance.json
cargo run --quiet --locked --manifest-path reader/Cargo.toml -- --index allowance.json --record split.allowance > answer.json
```

The file name `allowance.json` is part of the exchange. In CLEAN, compare your copy by adding `--against /path/to/answer.json` to the lookup. The source digest identifies the generated index. This example has no release checkpoint on that index. The source field points to the program in Lean PEACHES.

## Can the next person keep an earlier result?

A reader with less context might be able to keep every supported “yes” even if the old reasoning used a detail that is now missing. The Lean PEACHES reader can compare these two questions on a finite board. With a checkout containing `--retain-on-board`, run this there using a fresh filename.

```sh
cargo run --quiet --locked --manifest-path reader/Cargo.toml -- --retain-on-board examples/receipts/three-clocks.json by-0 yes by-3 yes --record > retention-answer.json
```

From CLEAN, open the resulting file.

```sh
python math_shelf.py /path/to/retention-answer.json --read board.retention
```

It names a pair of rows where a single answer fails. Change the target from `by-3` to `by-42` and save to another file. With the later deadline the earlier positive results can all be kept. The board and reading stay the same. The target and the digest of the result change.

`--json` includes the board digest, the two labels, and a row per reading showing where a positive report is required or supported. On your own board these details can be sensitive. A check of supplied labels leaves the underlying facts and permission to use them with their sources.

## Take one result home

The two records come from the [Lean PEACHES index](https://github.com/Grativy6/lean-peaches/blob/07253f838279835f36f6490cb547271c175d493c/reader/keystones/point-and-ring.json) by Christopher Daniel Pang with Hearthline. The [proof source](https://github.com/Grativy6/lean-peaches/blob/07253f838279835f36f6490cb547271c175d493c/examples/point-and-ring/Paint.lean) and [replay](https://github.com/Grativy6/lean-peaches/blob/07253f838279835f36f6490cb547271c175d493c/examples/point-and-ring/README.md#replay) live there. You can independently export the first record from that revision, then compare it here. In a shell with UTF-8 output, from a Lean PEACHES checkout beside this one, write to a fresh file.

```sh
cargo run --quiet --locked --manifest-path reader/Cargo.toml -- --record ring.turn > turn.json
cd ../clean-peaches
python math_shelf.py pilots/math-shelf/ring.json --read ring.turn --against ../lean-peaches/turn.json
```

An exact question can survive repacking. `--against` compares the selected records, including their premises, limits, source metadata and extra fields. Field order and whitespace can change. A difference gives an error instead of printing an answer. Matching two copies leaves the mathematical proof and the origin of the copies to check separately.

To pin the **whole file**, run without a lookup to see its SHA-256. A later invocation can add `--expect sha256:…` using the digest you kept. Even a newline change produces a different edition.

## Open as an optional MCP

With the [pinned dependency](../../requirements.txt) installed, configure your local stdio host to launch

```sh
python /path/to/clean-peaches/math_shelf.py /path/to/ring.json --mcp
```

Use paths for your machine. The host selects one local file. The opening describes the material. The resource `peaches://math` gives its identity and size. `find_math` matches all the search words and returns at most eight titles and keys, with an offset for more. `read_math` accepts an exact key or a list of keys and an optional `shelf_sha256` for a return visit. Each access checks the selected file against its opening bytes.

The server has no tool for selecting a file, running a proof, following a source pointer or writing a record. The optional cross-file comparison runs only in the terminal. A host can pass tool results to its model. Pick a file whose entire contents may be shared there.

## Where did a condition come from?

When a source entry includes a `route` object, the optional text fields `guard`, `guard_origin` and `reopen` are searchable. A condition can be supplied by the caller or derived by the argument. The terminal displays the condition with the source's description of its origin. If the condition is present and its origin is absent, the reader says “origin unreported.” It does not infer an origin from the theorem name. A missing condition leaves no basis for displaying one.

The original object travels in the structured result, including unfamiliar fields. A trusted comparison can detect a changed or missing origin at `entry.route.guard_origin`. A match establishes record agreement only. The reader does not validate the underlying premise.

## Bring another question

A shelf is one Lean PEACHES `--record` result or a nonempty JSON array of those results. Readers with `--shelf` can export several exact keys in one pass. The records use `clean-peaches.lookup/1`. Each entry has a distinct key, question, givens, answer, limit and source. A declaration and a checkpoint can be absent. Extra fields stay with the result. Exact measurements and large integers can travel as strings when clients have limited numeric precision. This Python reader rejects duplicate fields and decimal values that would change under its float-to-text conversion.

The shipped sample can be regenerated with `--shelf ring.turn ring.cost`. For the tests, from the CLEAN root with the MCP dependency installed, run `python -B pilots/math-shelf/test_math_shelf.py`. The tests include real stdio connections, a changed file, and a second reader trying to use the wrong edition.
