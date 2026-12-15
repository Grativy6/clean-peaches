# Who asked twice?

[Open the offline page](return.html) · [Try the fictional shifts](shifts.json) · [Local reader](../../return_path.py)

The print pickup is in the hall or the garden. Either “Hall?” or “Garden?” earns a yes or no that tells the caller where to go. Now take the seat of the person **answering**. You know where pickup is. The only new information you hear is the wording of the question.

Morning always asks about the hall. Evening always asks about the garden. Midday can ask either way. Hearing “Hall?” leaves two shifts possible. Hearing “Garden?” also leaves two. Hearing both from one shift identifies midday.

## Try the local preview

Run from the repository root with Python 3.10+. No install or model is required. This reads the selected file and prints a calculation. It makes no calls, records no questions and keeps no state.

~~~sh
python3 -B return_path.py pilots/disclosure/shifts.json room --sensitive shift --ask heads --ask tails --visits 4 --case slot-3
~~~

For a midday caller with four independent fair choices there are 16 equally likely histories. Only the two constant histories remain ambiguous. The chance of exact identification is **14/16 = 7/8**. If the caller repeats the original choice, both possibilities remain open every time. Neither figure is a forecast of who will call.

## Which side knows what?

Use the [ordinary finite board](README.md#use-your-own-board). Each row gives the **caller’s** initial reading. The positional target is the answer needed by the caller, already known to the person replying. The sensitive question names a value the caller could reveal. Each `--ask` field is an observable request label from the row’s answers.

- One field gives a deterministic request. Two give a fair private choice. Equal labels within a case give a fixed request. The choice distribution must be the same throughout each original reading.
- By default only callers with more than one possible target send anything. `--all` makes every reading call. The output counts cases, conditional on observing a call. It makes no inference from an unobserved absence.
- The first two counts distinguish knowledge from the answer alone and knowledge added by arrival. Remaining chances concern the exact sensitive value among cases still ambiguous **after** arrival. The worst case is the largest probability at a single source. A null maximum means there is no such case.
- `--visits N` takes 1 through 1,024 linked visits from one unchanged source. A retained choice uses the same symbol each time. Fresh choices are independent from the same law. A candidate must admit the entire observed history. With two questions, histories are constant on one label or contain both. This gives exact fractions without enumerating exponentially many histories.
- `--case` names a local state. Its fractions include prior knowledge and the call itself. `--json` supplies the counts. The one-bit test checks whether some deterministic yes/no response works per request. It does not verify any specific implementation of a reply.
- `--record` and `--chapter` supply an aggregate lookup for the [read-only shelf](../math-shelf/README.md) or the Rust index. The lookup key is `return.preview`. The report includes question names and a digest of the input bytes. Review the report before sharing. Counts and digests can also disclose information.

The preview models exact identifiability within the board. A request can narrow possibilities without identifying anyone. Outside knowledge, timing, linkability, legal rights and the cost of retaining a choice are separate considerations.

## Do the visits belong together?

When a whole pair is already one state on a board, [compare the earlier and current lists](CHANGES.md) directly. Here we ask what warrants treating two observations as belonging to that same state in the first place.

The [Lean PEACHES chapter](https://github.com/Grativy6/lean-peaches/blob/f5c41f3a5d737221b04779ad8861858ec7e6d8f1/examples/two-primes/RETURN.md) has two schedules. Set `LEAN_PEACHES` to that checkout. The examples use different initial readings.

**The caller holds the original rows.** In the first example the *answering party* knows the aligned signs and hears the request. At the fixed source 29 the two probabilities after four calls are 15/16 and 1/2. One other source, 39, is already identified by arrival.

~~~sh
python3 -B "$LEAN_PEACHES/examples/two-primes/asking.py" --board | python3 -B return_path.py - aligned --sensitive source --ask heads --ask tails --visits 4 --case d29
~~~

**The observer already holds the aligned signs.** In the second example each observation is the request itself, including visible silence on a scheduled turn. Use `reveal.py` to compare two **different** rules, once with just the new request and once retaining the first. Here the width is for encoding the new observation. It does not measure the cost of the reply.

~~~sh
python3 -B "$LEAN_PEACHES/examples/two-primes/visits.py" | python3 -B reveal.py - second --sensitive source --case d29
python3 -B "$LEAN_PEACHES/examples/two-primes/visits.py" | python3 -B reveal.py - second --sensitive source --keep first --case d29
~~~

Six new identifications require the same-state link. At 29 the first observation fits 2 or 29. The second fits 8 or 29. If only the signs match, source 2 followed by 8 works too.

With `--keep`, the [forward reader](../../reveal.py) shows the effect of allowing **all** ordered pairs with the same base reading. Kept answers come from the first state together. The sensitive value and new answer concern the second. Every current candidate can be paired with the actual earlier state. The reader therefore groups by the base reading and current answer and counts pairs by squaring each reading’s population. It never treats the link as verified. Other transition rules could give intermediate results.

[Return tests](test_return_path.py) compare with direct histories. [Link tests](test_reveal.py) compare with explicit products of small boards. The [general proof](https://github.com/Grativy6/lean-peaches/blob/f5c41f3a5d737221b04779ad8861858ec7e6d8f1/examples/two-primes/Separate.lean) covers the projection step.
