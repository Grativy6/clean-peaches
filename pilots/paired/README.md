# What disappeared from the edit?

[Home](../../README.md) · [Local client](../../marks.py) · [Test cases](test_marks.py) · [Mathematics](https://github.com/Grativy6/lean-peaches/blob/e840d0091a606da0996dfdf387d7c1783ac8f1ea/examples/paired/README.md)

A draft adds a title, a caption and a photo credit. A second desk removes the photo credit. The final list has just the title and caption. A reviewer wants to know whether the photo credit was ever there.

From the CLEAN PEACHES root, try these two reports using Python 3.10 or newer. No model, server, account or additional package is needed.

~~~sh
python marks.py pilots/paired/plain.json
python marks.py pilots/paired/draft.json pilots/paired/edit.json
~~~

Both have the same net changes. Only the second keeps **photo credit** among the names missing from the net. No claim about who made the change, when it happened or whether it was authorized follows from the answer.

## What travels

Each batch has a shared scope and two lists of exact, case-sensitive names. An occurrence on the first side contributes +1. An occurrence on the second side contributes −1. Negative counts are allowed. An empty net means the entries balanced. An empty input list means the desk supplied no marks on that side.

A packet keeps nonzero net counts and the names that appeared but balanced exactly. This suffices for questions about which names appeared and for combining more such batches. It omits ordered changes, the number of canceled pairs and original evidence. Two opposite histories can have identical packets. Use the original dated records for a question about which came last.

**The packet discloses every name used**, including canceled ones. The scope text must mean the same thing on both desks. It is compared literally. The digest detects accidental changes relative to the packet. It cannot authenticate a sender or detect a missing batch. Repeating an input counts its changes again. A packet does not tell you that two files came from independent sources.

Choose fresh output filenames in a UTF-8 shell. The following example saves a packet, joins it with the edit, and writes a read-only lookup. The program reads only the files you name and writes its result to standard output.

~~~sh
python marks.py pilots/paired/draft.json --packet > first-packet.json
python marks.py first-packet.json pilots/paired/edit.json --record > report.json
python math_shelf.py report.json --read marks.used
~~~

The existing [optional MCP](../math-shelf/README.md#open-as-an-optional-mcp) can open the report. A host choosing to share that file may expose its names and counts to a model. There is no automatic observation of edits. The report describes the supplied batches. A fully canceled name, an absent name in a complete record and an incomplete record are three different situations.

## A second way to see it

[The seven mathematical questions](paired.json) let the receiver revisit a prime-number version of this experiment. Two paths to six are 6/1 and 30/5. The second has a pair of Fives in it.

~~~sh
python math_shelf.py pilots/paired/paired.json --read pairs.five --read pairs.names
python math_shelf.py pilots/paired/paired.json --read pairs.side --read pairs.four
python math_shelf.py pilots/paired/paired.json --read pairs.feed
~~~

To compare the two implementations, give `marks.py` the same two batches with `--chapter`, save the exact UTF-8 output as `marks.json`, then use the [Lean PEACHES reader](https://github.com/Grativy6/lean-peaches/blob/e840d0091a606da0996dfdf387d7c1783ac8f1ea/examples/paired/README.md#check-this-chapter) with `--index marks.json --record marks.used`. The `--against` option on `math_shelf.py` compares the complete records.

The local client counts labels directly. The math assigns distinct primes to names and counts exponents. Renaming labels preserves this presence test when the registry changes consistently. The [single-side test](https://github.com/Grativy6/lean-peaches/blob/e840d0091a606da0996dfdf387d7c1783ac8f1ea/examples/paired/sides.html) is different. Replacing a prime modulus with a mixed composite can change which question works.

## Recheck

Run `python -B pilots/paired/test_marks.py`. The tests include changed scopes, altered packets, duplicate names, equal results after opposite histories, 6,561 prime comparisons and 65,536 merges against a direct count. The seven sample questions were exported with the Rust reader from [this revision](https://github.com/Grativy6/lean-peaches/blob/e840d0091a606da0996dfdf387d7c1783ac8f1ea/examples/paired/chapter.json).
