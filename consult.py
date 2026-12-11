"""Return the exact two-column check selected by a host. Run over MCP stdio."""

import argparse
import hashlib
from pathlib import Path
from typing import Annotated, Literal

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, ConfigDict, Field, StrictInt, TypeAdapter


Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
Pair = tuple[StrictInt, StrictInt]
SOURCE_MAP_URI = "peaches://source-map"
WORK_RECORDS_URI = "peaches://guides/work-records"
LOCAL_WORKFLOW_URI = "peaches://guides/local-workflow"
ORIENTATION = (
    "CLEAN PEACHES links a draft revision to its evidence. "
    "This catalog describes two columns reported at one test input. "
    "The consult tool can reopen those columns and recompute their signed determinant. "
    "The actual witness’s coordinates lie outside that observation. "
    "Ω-humility means a record can carry a checked result alongside a question its evidence leaves open. "
    f"The source map is at {SOURCE_MAP_URI}."
)


class Draft(BaseModel):
    ticket: str
    revision: Digest
    row: str
    operations: tuple[str, str]


class Catalog(BaseModel):
    subject: str
    basis: str
    control: Pair
    witness: str
    open_question: str
    source_sha256: Digest
    manifest_sha256: Digest
    drafts: list[Draft]


class Columns(BaseModel):
    model_config = ConfigDict(extra="forbid")
    first: Pair
    second: Pair
    determinant: StrictInt


class Receipt(BaseModel):
    ticket: str
    subject: str
    draft_sha256: Digest
    source_sha256: Digest
    prior_manifest_sha256: Digest
    source_row: str
    basis: str
    audit_input: Pair
    coverage: Literal["one audit input"]
    operations: tuple[str, str]
    archived: Columns
    recomputed_determinant: int
    target_witness: str
    target_witness_coordinates: None
    open_question: str


def make_server(catalog: Catalog, source: Path) -> FastMCP:
    drafts = {draft.ticket: draft for draft in catalog.drafts}
    if len(drafts) != len(catalog.drafts):
        raise ValueError("Duplicate ticket in the host catalog")
    server = FastMCP("CLEAN PEACHES", instructions=ORIENTATION)

    @server.resource(SOURCE_MAP_URI, name="source_map", title="CLEAN PEACHES source map",
                     description="Catalog scope, recorded fields, and the route from a draft to its observation.",
                     mime_type="application/json")
    def source_map() -> dict:
        return {
            "orientation": ORIENTATION,
            "catalog": {
                "subject": catalog.subject,
                "basis": catalog.basis,
                "expected_observation_sha256": catalog.source_sha256,
            },
            "observation_format": {
                "coverage": "one audit input",
                "recorded_fields": list(Columns.model_fields),
                "unmeasured_fields": ["target_witness_coordinates"],
            },
            "route": {
                "from": "the draft handle supplied by the host",
                "tool": "consult",
                "arguments": ["ticket", "subject", "draft_sha256"],
                "recomputes": "signed determinant of the two archived columns",
            },
        }

    @server.resource(WORK_RECORDS_URI, name="work_records", title="Local work records",
                     description="Optional guide to visible, user-authorized workspace maps and receipts.",
                     mime_type="text/markdown")
    def work_records() -> str:
        return Path(__file__).resolve().with_name("WORK-RECORDS.md").read_text(encoding="utf-8")

    @server.resource(LOCAL_WORKFLOW_URI, name="local_workflow", title="Make CLEAN PEACHES your own",
                     description="One-page starting point for drafting a workflow in the person’s own workspace and terms.",
                     mime_type="text/markdown")
    def local_workflow() -> str:
        return Path(__file__).resolve().with_name("START-HERE.md").read_text(encoding="utf-8")

    @server.tool()
    def consult(ticket: str, subject: str, draft_sha256: Digest) -> Receipt:
        """Reopens a draft’s two archived columns at one test input and recomputes their signed determinant."""
        draft = drafts.get(ticket)
        if draft is None:
            raise ValueError("Unknown ticket")
        if subject != catalog.subject or draft_sha256 != draft.revision:
            raise ValueError("Subject or draft revision mismatch")
        try:
            data = source.read_bytes()
        except OSError:
            raise ValueError("Observation source unavailable") from None
        if hashlib.sha256(data).hexdigest() != catalog.source_sha256:
            raise ValueError("Observation source digest mismatch")
        table = TypeAdapter(dict[str, Columns]).validate_json(data)
        if draft.row not in table:
            raise ValueError("Missing observation for this draft")
        columns = table[draft.row]
        a, b = columns.first
        c, d = columns.second
        determinant = a * d - b * c
        if determinant != columns.determinant:
            raise ValueError("Archived determinant disagrees with its columns")
        return Receipt(
            ticket=ticket, subject=subject, draft_sha256=draft.revision,
            source_sha256=catalog.source_sha256, prior_manifest_sha256=catalog.manifest_sha256,
            source_row=draft.row, basis=catalog.basis, audit_input=catalog.control,
            coverage="one audit input", operations=draft.operations, archived=columns,
            recomputed_determinant=determinant, target_witness=catalog.witness,
            target_witness_coordinates=None, open_question=catalog.open_question,
        )

    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path, help="Host-selected index of drafts and check scope")
    parser.add_argument("observations", type=Path, help="Exact observation table named by its digest")
    args = parser.parse_args()
    make_server(Catalog.model_validate_json(args.catalog.read_bytes()), args.observations).run()
