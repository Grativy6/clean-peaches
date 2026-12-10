"""Small independent MCP client for the two archived W00 drafts."""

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


async def read(ticket: str, subject: str | None, revision: str | None):
    catalog_path = HERE / "catalog.json"
    catalog = json.loads(catalog_path.read_bytes())
    draft = next((row for row in catalog["drafts"] if row["ticket"] == ticket), None)
    if draft is None:
        raise SystemExit("Unknown ticket in this fixture")
    args = {"ticket": ticket, "subject": subject if subject is not None else catalog["subject"],
            "draft_sha256": revision if revision is not None else draft["revision"]}
    async with session(catalog_path, HERE / "observations.json") as client:
        result = await client.call_tool("consult", args)
        if result.isError:
            raise SystemExit(result.content[0].text)
        print(json.dumps(result.structuredContent, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticket", choices=["w00-01", "w00-02"])
    parser.add_argument("--subject", help="Expected subject (defaults to the example catalog)")
    parser.add_argument("--revision", help="Expected draft SHA-256 (defaults to the example catalog)")
    args = parser.parse_args()
    asyncio.run(read(args.ticket, args.subject, args.revision))
