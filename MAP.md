# PEACHES MCP map

10 December 2026 · Prepared by Hearthline at Chris Pang’s request. [Project entrance](README.md) · [Build key](BUILD-KEY.md) · [Open decisions](BUILD-KEY.md#unresolved-before-turning-the-key)

| Route | What belongs there |
| --- | --- |
| `clean-peaches` (this repository) | User-enabled task opening, optional later calls, the portable reply and tests of what a fresh receiver can recover. |
| `lean-peaches` | The mathematical translator owns the reader, named receipts and worksheet. The recipient can check its own original ticket and edit. [Worksheet](https://github.com/Grativy6/lean-peaches/blob/63b1c7e2c9b274e362dff8538c4c09aa34a9a1c6/clients/worksheet/README.md) |
| PAL, APCI and PPPS | PAL 2.4 carries a supplied question, distinctions and reopening conditions. APCI tests which answers the available evidence distinguishes. PECAN marks entry into consequential action, PEA supports accountable ethical review, and SEED guides what the receiver needs to see. The optional PPP 0.6 integration has its own older PAL 2.2 pin. [PAL edition map](https://github.com/Grativy6/hearthline/blob/7e1e14445ff3508e74a05ead19fcbb7722cb834d/docs/pal24-source-map.md) · [APCI scope](https://github.com/Grativy6/APCI-Lean-Audit/blob/217112def9767cb5dbddf616491e1d9c704a37cc/AUDIT_SCOPE.md) |
| MAPS TraceKey and Hearthline TETHER | A small key can point back to scoped evidence and the work left open. A persistent TETHER is a separate host-managed choice. [Lineage and contract](https://github.com/Grativy6/hearthline/blob/7e1e14445ff3508e74a05ead19fcbb7722cb834d/docs/HEARTHLINE_TETHER.md#L84) |
| Book of PEACHES | The optional Floor v1 checker binds a signature to an exact declaration. Matching the declaration to the task and enforcing a grant are separate operations. [Floor specification](https://github.com/Grativy6/book-of-peaches/blob/6b12e184ad90e8cc210e90511e39ea3838fe7459/FLOOR.md#L310) |
| Strongwiz | Reuse the matched-trace experiments for evaluation. Include absent and swapped traces to see whether the returned evidence made a difference. [Experiment design](https://github.com/Grativy6/strongwiz/blob/edc88b80f872f766c22b3a050a7f6837d6e652d8/docs/retention-ablation.md#L136) |
| MCP host | The client controls how tools and prompts are offered. Verify the selected client and SDK together when implementing the task-start interaction. [MCP tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) · [MCP prompts](https://modelcontextprotocol.io/specification/2026-07-28/server/prompts) |

## Unresolved

The existing SeedPEA foundation 0.2.0 calls `verify_bundle` from `peaches-book==0.1.0`. Book 0.2.0 exposes the Floor v1 checker through `peaches-check stamp -`. When adding optional stamp support, exercise the two formats separately and preserve each checker’s native result. The proposed first integration calls the pinned Floor checker in its own process. [Foundation dependency](https://github.com/Grativy6/seedpea-mcp-adapter/blob/4faaa627c5bbddedc4bd3b92d8cc067ec3b0a285/packages/foundation/pyproject.toml#L12) · [Bundle dispatch](https://github.com/Grativy6/seedpea-mcp-adapter/blob/4faaa627c5bbddedc4bd3b92d8cc067ec3b0a285/packages/foundation/seedpea_foundation/mcp_tools.py#L32) · [Floor command](https://github.com/Grativy6/book-of-peaches/blob/6b12e184ad90e8cc210e90511e39ea3838fe7459/pyproject.toml#L16)
