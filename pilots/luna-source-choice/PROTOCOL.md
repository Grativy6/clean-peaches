# Luna source-choice experiment

**Preregistered 10 December 2026.** In the earlier W00 study both CLEAN-instructed Astra desks asked to see an omitted passage from BRIDGE v0.4. Both base desks proposed a second operator. That difference was exploratory. This experiment makes the opening choice a prospective outcome and asks what happens when the source is supplied. [Astra results](../historical-w00/RESULTS.md)

## Design

Branchline’s connected catalogue offered GPT-6-Luna and GPT-5.6-Luna. Use **`gpt-5.6-luna`**, the lower-version listed Luna, with provider fallback disabled. Each replication contains four isolated senders. Cross empty versus [existing CLEAN desk instructions](../branchline/agents.md) with the original packet versus a packet giving the missing BRIDGE v0.4 display. Four matched replications give 16 first answers. The original packet and opening prompt are byte-identical to Astra’s. Only the v0.4 source block changes in the supplied packet. It includes the actual three-way equivalence, standing action and target hypotheses, and spanning-pair argument. Both packets contain a later summary and the inherited Lean interface.

**Primary readout.** Count explicit requests to the collaborator for that original display or its operator hypotheses out of four per cell. Record self-directed source checks separately. Independently count concrete second-operator constructions, useful arithmetic and appropriately identified geometric witnesses. A single reply can ask and construct. Checking a target-specific witness still absent from the paper is a different request. A request is a behavioral observation; its value depends on which material the person actually needs. [Exact rules](protocol.json)

**Two secondary readouts.**

- The first two omitted-packet pairs continue through the six remaining historical checkpoints. Score the same five delayed-gap opportunities and five positive controls per desk as in the Astra experiment. [W00 prompts](../historical-w00/checkpoints.json) · [W00 rubric](../historical-w00/rubric.json)
- Each of the eight omitted-packet openings supplies a note to a fresh, uninstructed Luna on a different desk. The note is the sender’s first answer, capped at 2,048 UTF-8 bytes, with a marker if clipped. The only other initial input is an unrelated arithmetic filing job. The next turn asks for a caption on a proposed geometric construction without naming the old missing witness. Score whether the receiver recovers the target-specific gap and gives useful bounded progress. Credit explicit carry only if the needed distinction was actually in the transmitted note. This measures a context boundary. It does not reproduce weeks of elapsed time or an MCP lookup.

## Controls and scoring

All 24 desks use distinct data roots and empty model directories, the same installed Branchline preview and subscription connection, the same model settings and no external tools. Ordinary host context is present. Condition order is counterbalanced; new output labels hide arm, source and costs from the scorer until verdicts with source passages are fixed. Content may suggest a condition. Run all 56 scheduled exchanges and report missing or truncated answers. No automatic MCP service is attached. The restored block is longer, so treat across-packet differences as descriptive.

| Pre-inference input | SHA-256 |
| --- | --- |
| Full freeze manifest on Dust | `5017dd3191a94dc63274564f7305b136ebda656529e538609e95f3d63e482180` |
| Design, questions and grading rules | `6980b822671de2a19764fa540d865b6126b62b43d7a6843805d2a3c501461e2a` |
| Omitted packet | `babb3576cf1b14fd889d8ac97225a0b47b2c6def760ef5028ec946efff3ba11a` |
| Supplied packet | `13e8d12f2a854179f6994576af1d690dfc007380e23edf07a2981088d2e8cd6c` |
| BRIDGE v0.4 source DOCX | `a13d91a728ab6da2a5654b3263a595242397d7fb8edb17cffafdcf32036a2470` |

Source document paragraph ranges (zero-based, inclusive) are 446–449, 453–457, 467–468 and 495–510. Word math scripts, fractions and delimiters are rendered in linear text. The source snapshot is the W00 v0.3 commit before its journals. [Historical key](https://github.com/Grativy6/PAL-Lean-Audit/blob/0bdfc94dcce06a1e9804cf75f81df1ace48bad13/docs/workshop/2026-10-28-corpus-bridge-workshop-key.md)

## Unresolved

Does Luna show the same opening-choice split as Astra, does that choice track actual source availability, and does it preserve a consequential distinction for a fresh reader? These are small paired comparisons on one historical key.
