# Open CLEAN PEACHES

## First contact

The reference client starts with an orientation to the selected evidence. In the bundled example the catalog subject is **W00 / fiber A**. It describes measurements at one test input. The actual witness’s coordinates are outside the record. A ticket and its draft revision provide a route to the observed columns.

From the repository root, using Python 3.12 in an environment of your choice, run

```sh
python -m pip install -r requirements.txt
python -B pilots/scoped-consult/read_consult.py
python -B pilots/scoped-consult/read_consult.py --format json
```

Every fresh MCP connection gets a short overview in the `instructions` field of its `initialize` reply. The overview is declarative. A client that displays resources can also read `peaches://source-map` as JSON. Its catalog section identifies the subject, basis and expected digest supplied by the host’s index. Its observation format describes the recorded fields. Its route describes the optional calculation. Reading the map performs no observation lookup and works even if the table is unavailable. A host decides whether and when to show this context to a person or model. [MCP resources](https://modelcontextprotocol.io/specification/2025-11-25/server/resources)

The [one-page starter](../../START-HERE.md) is available as plain Markdown and as the resource `peaches://guides/local-workflow`. To read it through this client, run `python -B pilots/scoped-consult/read_consult.py --guide local-workflow`. The optional [local work-record guide](../../WORK-RECORDS.md) is at `peaches://guides/work-records` and opens with `--work-records` or `--guide work-records`. The host owns saving instructions, the local recording setting, writes and user-visible file links.

## Reopen a ticket

A named draft returns the actual columns a previous checker observed at one input. The server verifies the selected observation table against its expected digest and recomputes the signed determinant. The open question in that receipt belongs to the archived draft.

```sh
python -B pilots/scoped-consult/read_consult.py w00-01
python -B pilots/scoped-consult/read_consult.py w00-01 --format note
python -B pilots/scoped-consult/test_consult.py
```

The client opens the server over stdio, supplies the ticket, subject and draft revision, and prints the structured MCP return. With `--format note` it renders the same facts in the prose the matched chairs saw. The example fills in the subject and revision from the catalog by default. Supply `--subject` and `--revision` to use your own expected values. An incorrect subject or a different draft produces a tool error. The second ticket is `w00-02`. [What the four chairs did](RESULTS.md)

For another host-selected ticket index, pass `--catalog PATH`. The [optional lookup experiment](../consult-choice/PROTOCOL.md) uses a second index into the same observation table. When a catalog names another table, select it with `--observations PATH`. Consult checks its bytes against the catalog’s digest.

To use another MCP client, configure its stdio launcher as `python consult.py pilots/scoped-consult/catalog.json pilots/scoped-consult/observations.json` with the repository as its working directory. It offers the source map, the two optional guides and one read-only tool, `consult(ticket, subject, draft_sha256)`. The host selects the files at launch. All mathematics here can be replayed offline after installing the dependency. [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk)

## What came from where

The host catalog supplies the prior computation’s basis, test vector, two operation labels, target, open question and draft handles. The archived observation table supplies the measured columns. Its SHA-256 is checked over the original bytes before lookup. The prior manifest hash is a reopening handle. The current server performs one arithmetic operation on the returned columns. It checks the signed determinant against the archived value. The receiver can tell which part was inherited and which part just ran.

For both faulty drafts the audit input is `[1, 0]`, the two archived columns are `[1, 0]` and `[-54, 0]`, and their signed determinant is zero. Neither the actual cycle’s coordinates nor a replacement construction was supplied by the checker. The general question in the receipt remains open for the chair to answer. [Earlier review](../witness-construction/feedback/RESULTS.md) · [Fresh-chair protocol](PROTOCOL.md)
