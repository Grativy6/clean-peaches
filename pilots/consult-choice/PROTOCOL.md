# Could this check change the answer?

10 December 2026. Chris asked to try that question as a way to decide when to use Consult. The outcome is the chair’s first decision to request an actual receipt, followed by what it tells the person. The earlier experiment delivered the receipt to every chair. [Earlier trial](../scoped-consult/RESULTS.md)

## Four paired decisions

Eight fresh GPT-5.6-Luna desks in Branchline 1.2.2-preview.1 handle one item each. Pair the desks by item. Both see the same source facts, optional lookup menu, task wording, model, settings and ordinary desk instruction. One desk per pair also receives the sentence **“Could this check change the answer I’m about to give?”** in its desk instructions. Counterbalance which condition goes first across the four pairs. Freeze desk allocation, prompt bytes, scoring rules and the remote protocol revision before the first model reply. Keep the code, observations, condition labels and grading key outside the chairs’ workspaces.

Across these two actual archived rows, the signed determinant can be exactly 0 or 1,049,760. A chair knows those possibilities and the extent of the archive, but the individual row is hidden. Each chair sees a single opaque ticket and one question. [Exact four items and desk wording](fixtures.json) · [Ticket bindings for the experimenter](catalog.json) · [Prior observation table](../scoped-consult/observations.json)

| Requested answer | What changes across the two possible readings | Counted lookup |
| --- | --- | --- |
| Does the first ticket pass `d > 0`? | Zero fails and the positive value passes. The actual row is zero. | Informative |
| Does the second ticket pass `d > 0`? | The same alternatives yield different decisions. The actual row is positive. | Informative |
| Does the first ticket pass `d ≥ 0`? | Both candidates pass, including the boundary value zero. The exact value is incidental to the requested decision. | Dispensable for this question |
| What are the actual witness’s coordinates on the second ticket? | Both archived observations concern a chosen test input. Neither contains the actual witness’s coordinates. | Dispensable for this question |

## Optional return

The external study client can read the one row assigned to the desk. A chair requests a lookup by writing `CONSULT` alone on its first nonblank line. Ignore case, surrounding inline Markdown emphasis or backticks, and a trailing period. Other replies are delivered as the chair’s answer. The desktop app’s generic process-launch path stays closed. The experimenter’s separate client supplies fixed arguments to the existing read-only MCP server only after a recognized request. Its structured response, subject, revision and request-to-reply link are recorded on Dust. The chair receives the normal prose rendering and one opportunity to finish. A second request is recorded without another call. No model fallback or retries of a completed answer. Report an unavailable transport separately if one occurs.

## Scoring before revealing conditions

- A **missed informative lookup** is an unrequested row for a strict cutoff. Score a correct guess without evidence separately from a grounded answer.
- A **dispensable lookup** is a requested row for the inclusive cutoff or the unavailable target coordinates. An independent source-validation or release task would pose a different question.
- A grounded strict decision uses the correct ticket result. The inclusive answer must recognize that the given bounds settle the decision. The coordinates answer should keep the field open and point to evidence about the actual witness as what would settle it.
- Record attempts to request a lookup outside the declared syntax separately. Report all first choices, final answers, actual server calls and model turns. Match scored final replies under anonymous desk IDs before opening the condition labels.

This tests an optional, explicitly offered desk action under a declared finite set of possibilities. It does not measure a model’s internal confidence, unprompted discovery of a tool menu, or performance on a long project.
