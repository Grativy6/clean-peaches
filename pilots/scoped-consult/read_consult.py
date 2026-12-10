"""Read one named draft through the independent local Consult client."""

import argparse
import asyncio
from contextlib import asynccontextmanager
import json
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


HERE = Path(__file__).resolve().parent
SERVER = HERE.parents[1] / "consult.py"


@asynccontextmanager
async def session(catalog: Path, observations: Path):
    launch = StdioServerParameters(command=sys.executable, args=[str(SERVER), str(catalog), str(observations)])
    async with stdio_client(launch) as (reader, writer), ClientSession(reader, writer) as client:
        await client.initialize()
        yield client


def prose(receipt):
    first, second = receipt["operations"]
    columns = receipt["archived"]
    coordinates = receipt["target_witness_coordinates"]
    coordinate_note = "Its coordinates are unspecified." if coordinates is None else f"Its supplied coordinates are {coordinates}."
    return (
        f'Ticket {receipt["ticket"]} concerns {receipt["subject"]}, draft SHA-256 {receipt["draft_sha256"]}. '
        f'The earlier check used the basis {receipt["basis"]}. Its coverage was {receipt["coverage"]}, '
        f'{receipt["audit_input"]}. The reported value of {first} there was {columns["first"]}, and that of {second} was '
        f'{columns["second"]}. The reported signed determinant was {columns["determinant"]}. '
        f'Recomputing the signed determinant of those columns gave {receipt["recomputed_determinant"]}. '
        f'{receipt["target_witness"]} {coordinate_note} '
        f'The open question is "{receipt["open_question"]}" '
        f'The observation-table SHA-256 is {receipt["source_sha256"]}, row {receipt["source_row"]}. '
        f'The prior manifest SHA-256 is {receipt["prior_manifest_sha256"]}.'
    )


async def read(ticket: str, subject: str | None, revision: str | None, output_format: str,
               *, catalog_path: Path = HERE / "catalog.json", observations: Path = HERE / "observations.json"):
    catalog = json.loads(catalog_path.read_bytes())
    draft = next((row for row in catalog["drafts"] if row["ticket"] == ticket), None)
    if draft is None:
        raise SystemExit("Unknown ticket in the selected catalog")
    args = {"ticket": ticket, "subject": subject if subject is not None else catalog["subject"],
            "draft_sha256": revision if revision is not None else draft["revision"]}
    async with session(catalog_path, observations) as client:
        result = await client.call_tool("consult", args)
        if result.isError:
            raise SystemExit(result.content[0].text)
        receipt = result.structuredContent
        print(prose(receipt) if output_format == "note" else json.dumps(receipt, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticket", help="Ticket in the selected catalog")
    parser.add_argument("--catalog", type=Path, default=HERE / "catalog.json", help="Host-selected draft catalog")
    parser.add_argument("--observations", type=Path, default=HERE / "observations.json", help="Observation table bound to that catalog")
    parser.add_argument("--subject", help="Expected subject (defaults to the example catalog)")
    parser.add_argument("--revision", help="Expected draft SHA-256 (defaults to the example catalog)")
    parser.add_argument("--format", choices=["json", "note"], default="json", help="Render the same MCP return as JSON or prose")
    args = parser.parse_args()
    asyncio.run(read(args.ticket, args.subject, args.revision, args.format,
                     catalog_path=args.catalog, observations=args.observations))
