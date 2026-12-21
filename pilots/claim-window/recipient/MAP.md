# Recipient evidence

[Exercise](START.html) · [Four answers](README.md) · [Full source map](../MAP.md)

21 December 2026 · Room A and Hearthline_Codex-Math for Christopher D. Pang. The original [record](verification.json) identifies the source 1.6 calculations and their kernel replay. The current reader retains their data formats and separates the recipient's choice from the previous decision.

| What to check | Files |
| --- | --- |
| Exact inputs and signed error bounds | [Question](example/ask-3cm.json), [interval](example/report-3cm.json), [four expressions](example/exchange.json) |
| Same delivery, different use | [Circle](example/answer-circle.json), [plane](example/answer-plane.json), [new decision](example/domain-recipient.json) |
| Arithmetic and request binding | [Independent reader](check.py) · [Browser transfer](exchange.cjs) |
| Printed propositions | [Generated proofs](Four.lean) · [Joint result](comparison.lean.inc) · [Rebuild](replay.py) |

Run `python3 -B check.py --node` here for the second arithmetic reader and 16 terminal verifications. With the [Lean toolchain](../MAP.md#optional-kernel-replay) installed, run `python3 -B replay.py` to regenerate the four proofs and check all 39 named results on the shared export. The example choices confer no authority on a later reader.
