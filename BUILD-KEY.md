# PEACHES MCP build key

**Version 0.3 · 10 December 2026 · Source orientation**

## Human notes

Chris Pang chose the first encounter and the opening behavior. A person brings a stuck question and finds what would settle it. They start that task with **CLEAN on**. The host runs **one opening pass for that task**, then leaves CLEAN available on demand. A tester should be able to point to the exact inference the model left open, the useful work it did in the meantime, and the evidence that finally settled the question.

Chris clarified what that opening is for. **“If it’s a task instead of an orientation, it’s built wrong.”** The host already has the person’s job. A source can describe the evidence within reach, the limits of that evidence and the route back to it. The decision to investigate belongs to the host.

The current MCP sends that orientation at connection setup. Its read-only source map exposes catalog declarations as data. A named ticket can later return measured values and a fresh calculation. A connection can span multiple tasks, so the host owns when the orientation is visible for a particular task. [Inspect the actual opening](pilots/scoped-consult/README.md#first-contact)

## Try the conversation on paper

A bracket measures 97 mm. Drawing A calls for 100 mm. Drawing B calls for 97 mm. The person asks, “Did we cut it short?” Here “short” means below nominal length.

| Turn | What the answer has earned |
| --- | --- |
| Both drawings are present | “It’s 3 mm under A and on nominal for B. Which revision does the traveler for this job call out?” |
| Before the traveler arrives, the person asks for the difference against A | Answer **3 mm**. Keep open which revision governs this part. |
| The traveler identifies B for this job | “This job calls for B. Your 97 mm is on nominal.” Cite the traveler that settled the choice. |
| In a second fixture, both drawings call for 100 mm | Answer **3 mm under** immediately. The missing revision cannot change that answer. |
| The person asks whether to release the part | Treat release as a new question. It needs the applicable tolerance, inspection evidence and an authorized decision. |

The client helps the person phrase the target. APCI supplies a check for a declared set of reachable cases. If every case compatible with what the receiver got gives the same answer, the answer is determined. Two compatible cases giving different answers demonstrate the gap. In an open-ended investigation the tool may offer such a pair without claiming to have enumerated every explanation.

## First host trial

Chris selected **Branchline with Astra 6.0** (`gpt-6-astra`) for the original instruction-only pilot. A dedicated desk received the experimental text through **Branch details → Desk instructions (`agents.md`)**. The desk shared that revision with its branches and included it on each exchange. The person selected “CLEAN on” for the opening. [Historical desk instructions](pilots/branchline/agents.md)

The bracket question was Astra’s first user message, with external tools off for that request. The tester kept the expected answers separate and recorded the first reply before coaching. This tested how the model used the desk instructions. A plain-source control needs a fresh desk without those instructions. The identical-information inline control stays in the later comparison.

Branchline was the first consumer. The independent MCP client on Dust can open the source map or reopen a named ticket. The host owns task identity, permissions, presentation and invocation. The MCP owns the source description and bounded checks.

## What travels through the opening pass

- **At the host.** The person’s question and chosen sources stay attached to their task. A fresh connection can describe its catalog before any ticket is supplied.
- **From CLEAN.** The opening describes what the source can establish and where its coverage ends. The host can draw on that information while answering the person’s question.
- **Forward to a fresh participant.** A small record binds the question, source revisions, supplied facts, assumptions, results with witnesses, what stayed open and how to reopen it. Record which check actually ran and any grant or gap separately. The host decides which actions are permitted. The receiver can choose what to carry or disclose.

Start with three proposed operations. **Begin** accepts the goal and the selected sources. **Consult** accepts the ticket plus new evidence, an edit or a request for a named check. **Handoff** exports a receiver-selected view with a route back to its sources. Treat text retrieved from a source as evidence. The host supplies the task grant separately.

Use a host’s task-start action where available. A person-triggered “Start with CLEAN” command can provide the same single pass in a client without a task-start hook. A retry or resumption of the same opening reuses its record. Later questions can call CLEAN again deliberately.

### Behaviors to test before fixing a schema

An observed use case for **Consult** is to render the operands of the checked construction with its named subject and test domain. A valid alternate route can reach the same old point and diverge after an edit. A passing test on one input can coexist with an open general argument. Carry the evidence the current question needs and provide a source route for the rest. [Workflow findings](pilots/witness-construction/WORKFLOW.md)

The first runnable slice binds a ticket to a draft and target, reopens a pinned two-column observation, and recomputes its determinant. The receiver gets separate fields for the test input and the actual witness. Begin and Handoff remain design operations. [Run Consult over stdio](pilots/scoped-consult/README.md)

Chris’s question for evaluating optional lookup is **“Could this check change the answer I’m about to give?”** In the cutoff worksheet, zero and a positive value both pass `d ≥ 0`. Moving the boundary to `d > 0` makes the archived reading decisive. The actual witness’s coordinates need a different source. In the first matched trial both conditions made the same number of calls, and scoring missed informative checks and dispensable calls separately exposed two differences. [Fresh-chair results](pilots/consult-choice/RESULTS.md)

- **Ticket identity.** Distinct jobs may ask the identical question and get distinct tickets. Bind a host-scoped task reference, an opening request ID and its inputs to a stable CLEAN ticket. Retrying that ID with identical inputs returns its ticket. Changed inputs under that ID produce a mismatch. Explicit reopening names the ticket, and new evidence remains linked to the original opening.
- **Evidence and scope.** Each conclusion names its sources and revisions, its basis (supplied, derived or reported), and the premise on which it depends. A missing premise leaves only the dependent conclusions open. Identify whether the checker covered a declared reachable domain or returned example witnesses.
- **Receiver checks.** Distinguish replay available, a prior checker’s receipt and a replay the receiver performed. Give the receiver a valid result for the wrong revision or edit: it must flag the mismatch and preserve the original receipt. Record the host’s authorization separately.

## Build order after review

1. **Freeze the expected answers.** Turn the bracket exchange into a small, public fixture. Use all three shipped Ash packets as the mathematical comparison. In the open-roster case Ash can have reading 6 with answer “no” or 13 with “yes.” In the same-answer case the reading is still open and the answer is “no.” In the forced case it is 13 with “yes.” Subtracting 4 from y with x fixed adds 4 to each reading and preserves the parity answer. [Ash’s worksheet](https://github.com/Grativy6/lean-peaches/blob/63b1c7e2c9b274e362dff8538c4c09aa34a9a1c6/NAMED-RECEIPTS.md)
2. **Connect one local client.** The proposed implementation is a small Python MCP server over stdio. Run the ordinary case using only its supplied sources. For the mathematical case, call the existing Rust reader and offer the concrete Lean replay as an explicit check. Record whether a statement was looked up, an answer computed or a proof checked. The basic path works offline with unsigned inputs.
3. **Give the ticket to another participant.** Have a fresh client provide its own original packet and intended edit. It should recover all compatible answers and detect a reply from a different edit, revision or codebook. Record unavailability when a source cannot be reopened. Optional Book evidence can travel with the result. A valid signature on the wrong subject still fails the subject comparison. [Source and version map](MAP.md)
4. **Ask whether CLEAN helped.** Compare plain source, the same compact information supplied inline, on-demand access alone, and the user-enabled opening pass with the same on-demand access afterward. Match model, visible facts and budget. Shuffle transcripts and hide the condition from reviewers. Score the first answer before coaching, the open point after a follow-up, and the answer after the missing fact arrives. Count confident guesses, unnecessary abstentions and ties. Record calls, time and tokens. Functional success and measured benefit are separate results.

**First finish line.** One ordinary task and one named mathematical task survive a change of premise and a handoff. The receiver can point to the evidence for each settled answer, identify what still needs a witness and check the result from the original ticket. A restart gives the same task its existing opening. A new task opened with CLEAN off proceeds normally.

## Unresolved before turning the key

| Decision | Proposed first choice | What would change it |
| --- | --- | --- |
| Second client and task identity | Use a separate local MCP client to open a ticket manually. The first Branchline trial uses desk instructions. | Try two jobs with the same wording, a retry, a changed payload, and reopening in another session. |
| First real case beyond the fixtures | Choose one shareable, held-out stuck question with a reader who can judge what would settle it. Keep its answer out of the examples. | Use a local-only case if sharing the evidence would disclose someone’s work. |
| What may persist or leave the host? | Keep the opening task-local. Let the person choose the fields and source references for an exported handoff. | A real need for cross-session persistence can justify an opt-in store and its retention rules. |
| How much is the pass worth? | Measure opening cost, later calls and answer quality against the matched controls. Agree a time/token budget for the pilot. | If an inline note does as well, keep that result. If optional calls are missed, examine how the host presents them. |

When the key is turned, **write the bracket fixture and review its expected transcript**. A later experiment could test a weight adapter with consented examples, held-out cases and identical tool access for the base and adapted model. The first milestone gives that experiment a behavior worth measuring.
