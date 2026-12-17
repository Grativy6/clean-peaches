# Two reports. How many checks?

[Local reader](../../corroboration.py) · [Four examples](reports.json) · [Tests](test_corroboration.py) · [Lean proof and offline experiment](https://github.com/Grativy6/lean-peaches/tree/403091992c3f47a6b900ce40b351d780f501244e/examples/two-readings) · [Lean PR #17](https://github.com/Grativy6/lean-peaches/pull/17)

**A checks whether 17 is prime. B reports the same answer. When you find out B has quoted A, what do you withdraw?**

Keep both reports. Withdraw the claim that B supplied a second calculation. This is the part Christopher D. Pang asked to keep one layer above the original accounts in July’s Test 42. Rule 44.24 gives a simple example. If a ledger repeats a reviewer’s report, that reviewer cannot cite the ledger as a second witness. This December exercise with Hearthline_Work lets another reader test the rule.

## The signed answer sheet

[Save the single HTML file](seventeen.html) using **Download raw file** on GitHub, then open it in a browser. Pick B’s source and make your own call. **Check signatures** lets you change one byte of a claimed date and restore it. The changed stamp fails verification. Restoring it repairs the signature while the wrong judgment stays wrong.

The [Book of PEACHES example](https://github.com/Grativy6/book-of-peaches/tree/main/vectors/seventeen) contains two public test stamps on one sheet of decisions. The keys represent reviewers of the reports. Counting those keys tells you nothing about how many calculations the desks made. [Lean PEACHES](https://github.com/Grativy6/lean-peaches/blob/main/interop/SEVENTEEN.md) compares both declarations with the four computed rows. The only disagreement is `copy`.

The page embeds the four cases and both stamps, checks their Ed25519 signatures and compares the declared file hash against the embedded bytes. Its small reader follows these four single-parent paths. It accepts no external stamp files. For other stamps use the Book’s Floor checker. If your browser lacks Ed25519, the paths still work and the signature check is marked unavailable.

## Try it

From the repository root with Python 3.10 or later, run the following command. It reads a local file and uses the standard library.

~~~sh
python3 -B corroboration.py pilots/disclosure/reports.json
python3 -B pilots/disclosure/test_seventeen.py
~~~

A checks the possible prime divisors 2 and 3. The four histories change what B reports and which information supplied that report.

| Case | B’s answer | Source of the answer | Agree? | Second matching check? |
| --- | --- | --- | --- | --- |
| fresh | Yes | A separate list of divisors | Yes | **Yes** |
| dissent | No | A separate report | No | **No** |
| copy | Yes | A ledger quoting A | Yes | **No** |
| missing | Yes | No source recorded | Yes | **Open** |

“Open” describes what the evidence leaves undecided. A missing link supplies no evidence that B either copied A or checked separately. The two reports can also be wrong together. The reader compares their answers literally.

## What should travel?

Run the same comparison twice. First keep just agreement. Then keep the source relation alongside it. The case ID selects an example for inspection. It is not an extra observation.

~~~sh
python3 -B corroboration.py pilots/disclosure/reports.json --board | python3 -B changes.py - second --by match --case copy --show
python3 -B corroboration.py pilots/disclosure/reports.json --board | python3 -B changes.py - second --by route --case copy --show
~~~

With agreement alone, all three results remain possible. With the route, only **no** fits the copy. For the missing case the route determines the appropriate report **open**. You know what to report while the underlying history remains unresolved.

To try the same question in a browser, [download Lean PEACHES](https://github.com/Grativy6/lean-peaches/archive/403091992c3f47a6b900ce40b351d780f501244e.zip), extract it and open `examples/two-readings/index.html`. Section 4 is the ledger. The earlier controls test whether two simulated reviewers follow a hint when their evidence conflicts. Seeing their responses alone can leave the source question entirely open.

## Use another claim

Make a local copy of [reports.json](reports.json). The top-level `question` sets one boundary for every case in the file. Each case has a unique `id`, two answer strings `A` and `B`, a list of `roots` and a map of `parents`. Use the same name for the same record throughout a case. A and B are reserved for the reports. Source identities are local to a case.

* **Choose what would count as a second check.** Two reviewers can recompute a total separately using the same table. That supports two arithmetic checks and still leaves one source for the observations. Use separate files for those two questions.
* **Include every dependency that supplied the answer.** A shared prompt asking a question need not supply the answer. A prompt supplying the result both desks repeat belongs on both paths. Include the sender or upstream draft where relevant. Each listed parent contributed. Put alternative histories in separate cases.
* **Stop at explicit roots.** An omitted parent entry for a reachable non-root marks a gap. A cycle supplies no fresh root. A path that forks and rejoins is fine. A shared draft already demonstrates overlap even when its own origin is unknown.
* **Keep the reports and their evidence.** If you discover a common source, change the affected paths in a new copy and compare. Revisit conclusions that used the second check. An unrelated report has no dependency on that change.

Within each case the reader walks every reachable node once per side. An intersection means `shared`. Two disjoint, fully resolved walks mean `distinct` at the chosen boundary. Otherwise the relation stays `open`. A mismatch always rules out a *matching* second check. The [source withdrawal example](ORIGINALS.md) asks the complementary question of what happens if linked records disappear together.

The reader accepts the declared identities and dependencies. It cannot spot an undisclosed common source, certify statistical independence or establish the truth of the answer. No outside service runs. The exported board includes the question, case IDs, agreement, overlap, route and second-check result. Raw answers and parent names stay in the input. Choose case IDs and questions safe for the intended recipient.

## Check the translation

[Lean PEACHES](https://github.com/Grativy6/lean-peaches/tree/403091992c3f47a6b900ce40b351d780f501244e/examples/two-readings) proves the shared-node rule and the one-bit obstruction for the three outcomes. Its [board](https://github.com/Grativy6/lean-peaches/blob/403091992c3f47a6b900ce40b351d780f501244e/examples/two-readings/board.json) comes from the visited nodes and completion flags. CLEAN computes those from the input graphs. The [Rust vocabulary](https://github.com/Grativy6/lean-peaches/blob/403091992c3f47a6b900ce40b351d780f501244e/examples/two-readings/route-to-second.json) maps the route for all four states. The Rust reader checks that mapping against every row. The two checkers for the Lean results have a different job from the graph tests.

With the two repositories side by side and the current directory at the CLEAN root, run the following commands.

~~~sh
python3 -B pilots/disclosure/test_corroboration.py
PYTHONPATH=. python3 -B ../lean-peaches/examples/two-readings/check.py --clean
~~~

The first compares both walks with a separate reachability and closure calculation on every graph with three possible non-roots, two terminals and up to five parents per non-root. That gives 32,768 graphs. The second compares the four rows and exercises the two-desk board through CLEAN.

To carry just three questions through the [read-only shelf](../math-shelf/README.md), use an unused output path for the local export.

~~~sh
cargo run --quiet --locked --manifest-path ../lean-peaches/reader/Cargo.toml -- --index ../lean-peaches/examples/two-readings/chapter.json --shelf readings.ledger readings.bit readings.adaptive > two-readings.json
python3 -B math_shelf.py two-readings.json --read readings.ledger
~~~
