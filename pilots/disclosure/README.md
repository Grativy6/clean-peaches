# What else would this answer give away?

A visitor already knows the shift. They ask where to pick up a print. Could telling them the room identify the volunteer?

| Shift already known | Pickup room | Volunteer |
|---|---|---|
| Morning | Hall | Robin |
| Morning | Garden | Ash |
| Evening | Hall | Ash |
| Evening | Garden | Robin |

The [fictional schedule](print-desk.json) is shared background. Either shift has two volunteers. Either room has two volunteers. **Morning and Garden together identify Ash.** Replacing the room with a code that the visitor can decode has the same effect.

## Try it locally

From the repository root, Python 3.10 or later is enough. No installation, model or account is needed.

~~~sh
python3 -B reveal.py pilots/disclosure/print-desk.json room --sensitive volunteer --case slot-2
python3 -B reveal.py pilots/disclosure/print-desk.json open --sensitive volunteer
~~~

The first answer identifies the volunteer in all four cases. The second leaves both volunteers possible. “Is pickup available?” is a different question. The visitor and host decide which one they need and what they have permission to share.

[Switch seats](RETURN.md) to see what asking the question can tell the person who answers. With an earlier observation, the forward reader also [compares linked and unlinked visits](RETURN.md#do-the-visits-belong-together).

## Use your own board

[reveal.py](../../reveal.py) accepts a finite Lean PEACHES board. The locally known possibilities go in `states`. Each state has a unique text `id`, one retained `reading`, and an `answers` object. List the question names once in `questions`. Use exact text for selected answers. A missing or null answer stops the check. Several possibilities for an unknown answer can be represented as separate states. The result is conditional on your list.

- The positional question is the answer that might travel. `--sensitive` names the further distinction that matters.
- Each `--keep KEY` adds a previously available answer to the reading. Existing knowledge changes the result.
- `--case ID` shows how many values still fit a particular case. `--json` returns counts, including how often the possibilities narrow without reaching one.
- `--record` creates one aggregate entry for the [local shelf](../math-shelf/README.md). `--chapter` exports its source index. Neither export accepts a selected case. Both include the question names and a SHA-256 digest of the input bytes. Even counts and digests may be identifying. Keep private inputs and results local unless you choose to share them.

The script reads a named file or standard input and prints the result. It does not send an answer, change a prompt, write a log or decide authority.

## How the counts work

Group cases by the reading and any retained answers. Count distinct sensitive values before and after splitting each group by the requested answer. A value already unique stays known. If it becomes unique, every message which recovers that answer in the same circumstances lets the receiver infer it. If several values survive, a more detailed message or extra outside information might still distinguish them. The preview covers the minimum disclosure inherent in answering.

`only_together` counts newly determined cases where the requested answer alone also leaves alternatives. `narrowed_open` counts cases still open with fewer possible values. These are subsets. The counts are numbers of states, with no probabilities or weights. The width is the number of bits needed to number the largest set of possible requested answers within a reading, with a common decoder and access to the reading at encoding time.

[Lean statement and proof](https://github.com/Grativy6/lean-peaches/blob/a00a8cdf9c3f0e93e96489606f5cf35fba5773b0/CleanPeaches/Translation/Disclosure.lean) · [Local tests](test_reveal.py). The tests search every one-bit encoder on all 4,096 binary reading, answer and sensitive-value assignments to four states. A run of this Python reader does not replay Lean.

## See it at two primes

The [dot experiment](https://github.com/Grativy6/lean-peaches/blob/a00a8cdf9c3f0e93e96489606f5cf35fba5773b0/examples/two-primes/README.md) supplies a board with an exact arithmetic control. Set `LEAN_PEACHES` to that checkout and run these commands from CLEAN PEACHES.

~~~sh
python3 -B "$LEAN_PEACHES/examples/two-primes/check.py" --board 38 | python3 -B reveal.py - aligned --sensitive source --case d17
python3 -B "$LEAN_PEACHES/examples/two-primes/check.py" --board 39 | python3 -B reveal.py - aligned --sensitive source --keep parity --case d38
~~~

At 38 the original view fits two sources, the proposed answer fits six, and their intersection is 17. In the second example the receiver also kept an earlier sign comparison. Under the corrected limit 29 sources are already identifiable. Only 38 and 39 need more evidence. Repeating that command for `d17` shows why the earlier result survives there.

## One bit for whom?

Each desk can have two possibilities and still need a different yes or no. Imagine three desks whose possible answers are A or B, A or C, and B or C. Giving A a blue mark makes B and C green on the first two desks. On the third desk, both alternatives are now green.

This can happen when a sender sees only the answer and has to use the same code at every desk. The preview tests this restriction explicitly. A reading with at least three answers rules out one bit immediately. Otherwise it draws a link between each pair that must be distinguished and tries to give linked answers opposite bits. The JSON field `answer_only_one_bit_suffices` records whether that succeeds. This test also returns true if the desk needs no extra message. A negative result alone gives no exact price above one bit.

[Try the actual triangle](https://github.com/Grativy6/lean-peaches/blob/42dfe28e0252bcfa98c401664ecbf1efbe45c7e3/examples/two-primes/THIRD.md). With the same checkout convention as above, try 107, 108, then 115.

~~~sh
python3 -B "$LEAN_PEACHES/examples/two-primes/third.py" --board 108 | python3 -B reveal.py - aligned --sensitive source
~~~

At 107 the answer alone lets the sender choose a bit. At 108 a single original column shared by both participants suffices to choose which bit to send. At 115 even a fully informed sender needs two bits. Making that extra column available to the sender is its own access decision.

The [tests](test_reveal.py) compare the two-color check with exhaustive bit assignments on all 1,024 simple graphs of five answers, including disconnected graphs and odd cycles.

## Optional shelf

Choose a fresh output name for the aggregate file. The existing read-only MCP server can serve that file with `--mcp`. Only the selected report is on the shelf.

~~~sh
python3 -B reveal.py pilots/disclosure/print-desk.json room --sensitive volunteer --record > desk-preview.json
python3 -B math_shelf.py desk-preview.json --read disclosure.preview
python3 -B pilots/disclosure/test_reveal.py
~~~
