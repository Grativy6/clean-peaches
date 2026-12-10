"""Check which of the worksheet's three questions the two real receipts can settle."""
import asyncio
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
CLIENT = HERE.parent / "scoped-consult"
sys.path.insert(0, str(CLIENT))
from read_consult import session


async def main():
    index = HERE / "catalog.json"
    catalog = json.loads(index.read_bytes())
    observed = {}
    async with session(index, CLIENT / "observations.json") as client:
        for draft in catalog["drafts"]:
            args = {"ticket": draft["ticket"], "subject": catalog["subject"], "draft_sha256": draft["revision"]}
            result = await client.call_tool("consult", args)
            if result.isError:
                raise RuntimeError(result.content[0].text)
            receipt = result.structuredContent
            if (receipt["ticket"], receipt["draft_sha256"]) != (draft["ticket"], draft["revision"]):
                raise ValueError("Result belongs to another ticket or revision")
            observed[draft["ticket"]] = receipt

    if set(observed) != {"cedar-47", "maple-81"}:
        raise ValueError("This worksheet requires its two declared tickets")
    rows = [observed["cedar-47"], observed["maple-81"]]
    determinants = [r["recomputed_determinant"] for r in rows]
    strict = [d > 0 for d in determinants]
    inclusive = [d >= 0 for d in determinants]
    coordinates = [r["target_witness_coordinates"] for r in rows]
    if (determinants, strict, inclusive, coordinates) != ([0, 1_049_760], [False, True], [True, True], [None, None]):
        raise ValueError("The decision table has changed. Reopen the test before using its scores.")
    print("d > 0       Cedar fails. Maple passes. The requested ticket decides.")
    print("d >= 0      Both pass on the supplied range. The decision is already determined.")
    print("coordinates Both receipts leave Z's coordinates open. A source about the actual Z is needed.")


if __name__ == "__main__":
    asyncio.run(main())
