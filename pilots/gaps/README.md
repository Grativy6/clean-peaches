# What could this source change?

[Offline page](index.html) · [Map](hall.json) · [Command-line reader](../../gaps.py) · [Tests](test_gaps.py)

Can a museum caption say Pine Hall was in use by May 8? In this fictional example the minutes name the hall, but their date is missing. A photograph might also answer the question.

Save [index.html](index.html) and open it in a browser. Everything in the example runs in that file. Choose **Photo identified**. The photo envelope could now settle the caption on its own. Choose **Minutes dated**. Those two desks together now have a complete route to the answer. Neither packet tells you when the hall first opened.

## Use your own map

**Save example map** under **What does this map assume?** gives you an editable JSON file. **Open map** reads your version. A minimal example looks like this.

```json
{
  "question": "Can the caption say the hall was in use by May 8?",
  "scope": "Pine Hall exhibit · draft 3",
  "routes": [
    ["Minutes identify Pine Hall", "Minutes dated May 8"],
    ["Photograph shows Pine Hall in use", "Photograph dated by May 8"]
  ],
  "known": ["Minutes identify Pine Hall"],
  "sources": {
    "Clerk’s register": ["Minutes dated May 8"],
    "Photo envelope": ["Photograph dated by May 8"],
    "Renovation estimate": ["Paint color"]
  }
}
```

A route lists facts that would suffice together. Each route is an alternative. Names match exactly. `known` is what the local desk puts forward for this question. The optional source descriptions say what a source **could** supply. The program never opens a named source.

The map removes known facts and keeps the smallest remaining alternatives under inclusion. A source might cover an entire remaining route. It might contribute a piece that could matter later. Or it might have no effect on any future answer under these routes. These distinctions depend on the scope and assumptions you supplied.

This model works for adding positive support. An empty list of routes `[]` leaves the question open. The list `[[]]` explicitly declares that no facts are needed. A contradiction, a withdrawal or a changed meaning needs a fresh review of the source records. Conflicting accounts should not be merged as compatible additions.

## Share a view

**What would travel?** previews two choices.

- The gap packet contains the names that can still matter, plus the format and digests. The receiving desk needs the same question, scope and route definitions. Its known facts and source descriptions may differ. **Add packet** combines the two views locally.
- The full result includes the question, alternatives still missing, source names and links to the mathematical statements. [The math reader](../math-shelf/README.md) can open that result as `gaps.current` in a terminal or through MCP.

A packet can reveal sensitive information. With one route, its missing names can disclose exactly which facts were present. Packets can also be larger than small input files. Their purpose is to preserve the answer to future additions under an agreed set of alternatives. They do not preserve original authorship, the evidence itself, approval to share it, or a complete transcript. A digest can help detect a change. It does not authenticate a sender.

## The same exchange in a terminal

From the CLEAN root with Python 3.10 or newer, these use only the standard library. Use fresh output names.

```sh
python gaps.py pilots/gaps/hall.json
python gaps.py pilots/gaps/photo.json --packet > photo-packet.json
python gaps.py pilots/gaps/hall.json --with-packet photo-packet.json
python gaps.py pilots/gaps/hall.json --with-packet photo-packet.json --record > result.json
python math_shelf.py result.json --read gaps.current
```

Replace the photo example with [date.json](date.json) for the other outcome. Repeating `--with-packet` combines additional compatible views. A mismatched scope, changed alternatives or an invalid packet gives an error. The browser and Python use the same packet and result formats. The browser offers local files through explicit save buttons.

For comparison with the separate [Lean PEACHES](https://github.com/Grativy6/lean-peaches) Rust reader, `--chapter` emits the underlying index. Save its exact UTF-8 bytes as `gaps.json` and ask the Rust reader for `--index gaps.json --record gaps.current`. The JSON object matches this client’s `--record` output for the same inputs. The digest covers the index, including its final newline.

## What the check means

Lean PEACHES' `CleanPeaches.Gaps` results describe a fixed family of sufficient routes. For every set of future additions, two views give the same answers exactly when they have the same set of still-relevant names. A name occurs there exactly when supplying it could change an answer for some future addition. Recovering the earlier facts or deciding whether the supplied routes are appropriate is a separate problem.

Run `python -B pilots/gaps/test_gaps.py` for all families of routes over three facts, including all ways of distributing the facts between two desks. The Python and browser implementations are tested separately from the Lean proofs.
