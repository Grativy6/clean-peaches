"""Read selected Lean PEACHES lookup records locally, in a terminal or over MCP."""

import argparse
from copy import deepcopy
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
from pathlib import Path
import re
import sys


PROFILE = "clean-peaches.lookup/1"
MAP_URI = "peaches://math"
ORIENTATION = (
    "This local math shelf contains named questions, assumptions, answers, limits and source pointers. "
    "find_math searches the shelf. read_math reopens one key or a list of keys from one edition. "
    "An index lookup does not replay a proof or grant permission. "
    f"The shelf identity and size are at {MAP_URI}."
)


class ShelfError(ValueError):
    """An unavailable or mismatched record leaves the question open."""


def _distinct(pairs):
    obj = {}
    for name, value in pairs:
        if name in obj:
            raise ShelfError("Repeated JSON field in math shelf")
        obj[name] = value
    return obj


def _invalid_number(_):
    raise ShelfError("Non-finite number in math shelf")


def _text(obj, field):
    value = obj.get(field) if isinstance(obj, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ShelfError(f"Expected nonempty {field} in lookup record")
    return value


def _digest(obj, field):
    if not re.fullmatch(r"sha256:[a-f0-9]{64}", _text(obj, field)):
        raise ShelfError(f"Invalid {field} in lookup record")


def _words(text):
    return set(re.findall(r"[^\W_]+", text.casefold()))


def _finite(text):
    value = float(text)
    if not math.isfinite(value):
        _invalid_number(text)
    if Decimal(text) != Decimal(str(value)):
        raise ShelfError("Use a string for exact decimals outside the supported precision")
    return value


def _index(record):
    if not isinstance(record, dict) or record.get("profile") != PROFILE:
        raise ShelfError(f"Expected {PROFILE} records")
    _text(record, "index")
    _digest(record, "index_sha256")
    if "checkpoint" in record:
        _text(record["checkpoint"], "file")
        _digest(record["checkpoint"], "sha256")
    chapter = record.get("chapter")
    title = _text(chapter, "chapter")
    revision = chapter.get("revision")
    if type(revision) is not int or not 0 <= revision < 2**32:
        raise ShelfError("Invalid chapter revision")
    entry = record.get("entry")
    terms = [title] + [_text(entry, name) for name in
                       ("key", "question", "given", "answer", "limit", "source")]
    if entry.get("declaration") is not None:
        terms.append(_text(entry, "declaration"))
    route = entry.get("route")
    if isinstance(route, dict):
        terms.extend(route[k] for k in ("guard", "guard_origin", "reopen")
                     if isinstance(route.get(k), str))
    tags = entry.get("tags", [])
    if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
        raise ShelfError("Invalid entry tags")
    return entry["key"], _words(" ".join(terms + tags))


def _read(path):
    try:
        return path.read_bytes()
    except OSError:
        raise ShelfError("Math shelf unavailable") from None


def fingerprint(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


class Shelf:
    """One host-selected file per session. Only this file is opened."""

    def __init__(self, path: Path, expected=None):
        self._path = path.absolute()
        data = _read(self._path)
        self.digest = fingerprint(data)
        if expected is not None and expected != self.digest:
            raise ShelfError("Math shelf digest mismatch")
        try:
            rows = json.loads(data.decode("utf-8-sig"), object_pairs_hook=_distinct,
                              parse_constant=_invalid_number, parse_float=_finite)
            json.dumps(rows, ensure_ascii=False).encode("utf-8")
        except ShelfError:
            raise
        except (ValueError, RecursionError, InvalidOperation):
            raise ShelfError("Invalid UTF-8 JSON math shelf") from None
        if isinstance(rows, dict):
            rows = [rows]
        if not isinstance(rows, list) or not rows:
            raise ShelfError("Expected a lookup record or a nonempty array of records")
        self._records = {}
        self._terms = {}
        for row in rows:
            key, terms = _index(row)
            if key in self._records:
                raise ShelfError("Two entries use the same question key")
            self._records[key] = row
            self._terms[key] = terms

    def _check(self, expected=None):
        if expected is not None and expected != self.digest:
            raise ShelfError("Math shelf digest mismatch")
        if fingerprint(_read(self._path)) != self.digest:
            raise ShelfError("Math shelf changed. Reopen the selected edition.")

    def describe(self):
        self._check()
        return {"orientation": ORIENTATION, "questions": len(self._records),
                "shelf_sha256": self.digest, "format": PROFILE}

    def find(self, query: str, offset: int = 0):
        self._check()
        words = _words(query)
        if not words or type(offset) is not int or offset < 0:
            raise ShelfError("Use search terms and a nonnegative offset")
        keys = [key for key, terms in self._terms.items() if words <= terms]
        hits = [{"key": key, "question": self._records[key]["entry"]["question"]}
                for key in keys[offset:offset + 8]]
        end = offset + len(hits)
        return {"shelf_sha256": self.digest, "total": len(keys), "hits": hits,
                "next_offset": end if end < len(keys) else None}

    def read(self, key: str | list[str], expected=None):
        """Resolve all requested keys against a single checked snapshot."""
        self._check(expected)
        single = isinstance(key, str)
        keys = [key] if single else key
        if not isinstance(keys, list) or not keys or not all(isinstance(k, str) for k in keys):
            raise ShelfError("Expected a key or a nonempty list of question keys")
        if len(set(keys)) != len(keys):
            raise ShelfError("Supply each question key once")
        if any(k not in self._records for k in keys):
            raise ShelfError("Unknown question key on this shelf")
        # Callers can edit the returned data without changing the pinned copy.
        rows = [deepcopy(self._records[k]) for k in keys]
        payload = {"record": rows[0]} if single else {"records": rows}
        return {"shelf_sha256": self.digest, "basis": "index lookup",
                "proof_replayed": False, "authorization": "not evaluated", **payload}


def _same(row, reference):
    # Field order and whitespace can differ. Retain JSON types, even for true vs 1.
    def encoded(obj):
        return json.dumps(obj, sort_keys=True, separators=(",", ":"))

    if encoded(row) != encoded(reference):
        for section, fields in (("entry", ("given", "question", "answer", "limit", "source",
                                           "declaration")), ("chapter", ("revision", "chapter"))):
            for field in fields:
                a, b = row[section], reference[section]
                if (field in a) != (field in b) or encoded(a.get(field)) != encoded(b.get(field)):
                    raise ShelfError(f"Lookup mismatch in {section}.{field}")
        left, right = row["entry"].get("route"), reference["entry"].get("route")
        if isinstance(left, dict) and isinstance(right, dict):
            for field in ("guard_origin", "guard", "reopen"):
                if (field in left) != (field in right) or encoded(left.get(field)) != encoded(right.get(field)):
                    raise ShelfError(f"Lookup mismatch in entry.route.{field}")
        if encoded(row["entry"]) != encoded(reference["entry"]):
            raise ShelfError("Lookup mismatch in additional entry fields")
        raise ShelfError("Lookup mismatch in index, checkpoint or other metadata")


def compare(result, other):
    """Compare the selected records against another local file in one read."""
    rows = [result["record"]] if "record" in result else result["records"]
    keys = [row["entry"]["key"] for row in rows]
    references = other.read(keys)["records"]
    for row, reference in zip(rows, references, strict=True):
        try:
            _same(row, reference)
        except ShelfError as error:
            raise ShelfError(f"{error} for {row['entry']['key']!r}") from None
    return {**result, "matching_record_in": other.digest}


def serve(shelf: Shelf):
    # The standard-library command line also works without an MCP installation.
    from mcp.server.fastmcp import FastMCP
    from mcp.types import ToolAnnotations

    readonly = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False)

    server = FastMCP("CLEAN PEACHES · Math", instructions=ORIENTATION)

    @server.resource(MAP_URI, name="math_map", mime_type="application/json")
    def math_map() -> dict:
        return shelf.describe()

    @server.tool(annotations=readonly)
    def find_math(query: str, offset: int = 0) -> dict[str, object]:
        """Matches all words in a question or its explanation and returns up to eight keys."""
        return shelf.find(query, offset)

    @server.tool(annotations=readonly)
    def read_math(key: str | list[str], shelf_sha256: str | None = None) -> dict[str, object]:
        """One key returns record. A nonempty list returns records in request order, all or none."""
        return shelf.read(key, shelf_sha256)

    return server


def human(result):
    if "hits" in result:
        lines = [f"{r['key']}  {r['question']}" for r in result["hits"]]
        if result["next_offset"] is not None:
            lines.append(f"More matches with --offset {result['next_offset']}")
        return "\n".join(lines) or "No matches on this shelf."
    if "record" not in result and "records" not in result:
        return f"{result['questions']} questions · {result['shelf_sha256']}\n{ORIENTATION}"
    rows = [result["record"]] if "record" in result else result["records"]
    note = "Index lookup only. No proof ran here."
    if "matching_record_in" in result:
        label = "Same record in " if len(rows) == 1 else "Same records in "
        note += "\n" + label + result["matching_record_in"]
    return "\n\n".join([*(_render(r) for r in rows), note])


def _render(r):
    e = r["entry"]
    source = e["source"]
    if e.get("declaration"):
        source += " · " + e["declaration"]
    route = e.get("route")
    if isinstance(route, dict):
        condition = route.get("guard")
        origin = route.get("guard_origin")
        if isinstance(condition, str) and condition.strip():
            label = origin.strip() if isinstance(origin, str) and origin.strip() else "origin unreported"
            source += f"\n\nCondition described by the source ({label})\n{condition}"
        reopen = route.get("reopen")
        if isinstance(reopen, str) and reopen.strip():
            source += "\n\nWhat could change this reasoning\n" + reopen
    chapter = r["chapter"]
    # This is a note by the source author, distinct from this session's status.
    evidence = e.get("evidence")
    if isinstance(evidence, str) and evidence.strip():
        source += "\n\nEvidence described by the source\n" + evidence
    return "\n\n".join([e["question"], "Given\n" + e["given"], e["answer"],
                         "Limit\n" + e["limit"],
                         f"Source\n{chapter['chapter']} · revision {chapter['revision']}\n{source}"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shelf", type=Path, help="Rust --shelf or --record output")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--find", metavar="WORDS")
    action.add_argument("--read", action="append", metavar="KEY", help="Repeat for a group of keys")
    action.add_argument("--mcp", action="store_true", help="Serve this file over MCP stdio")
    parser.add_argument("--offset", type=int, help="Skip matches in --find")
    parser.add_argument("--against", type=Path, help="Compare --read with another local record or shelf")
    parser.add_argument("--expect", help="Pin this file by its sha256:… digest")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.against is not None and args.read is None:
        parser.error("--against needs --read")
    if args.offset is not None and args.find is None:
        parser.error("--offset needs --find")
    if args.mcp and args.json:
        parser.error("The MCP transport supplies its own structured results")
    try:
        shelf = Shelf(args.shelf, args.expect)
        if args.mcp:
            try:
                serve(shelf).run()
            except ModuleNotFoundError as exc:
                if exc.name != "mcp":
                    raise
                parser.error("Install requirements.txt for --mcp or read the shelf without --mcp")
            return
        if args.find is not None:
            answer = shelf.find(args.find, args.offset or 0)
        elif args.read is not None:
            answer = shelf.read(args.read[0] if len(args.read) == 1 else args.read)
            if args.against is not None:
                answer = compare(answer, Shelf(args.against))
        else:
            answer = shelf.describe()
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps(answer, ensure_ascii=False, indent=2) if args.json else human(answer))
    except ShelfError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
