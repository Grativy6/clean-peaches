# Claim Window · Source and verification map

[Guide](README.md) · [Offline page](index.html) · [Recipient exercise](recipient/README.md)

21 December 2026 · Christopher D. Pang and Hearthline. The public reader combines the 1.8 calculations, Room A's independent recipient choices and the joint mathematical work from Rooms A and B. The bundled data are teaching examples.

## Quick checks

Run these from `pilots/claim-window`. We used Python 3.12 and Node 24. All inputs for the ordinary checks are in this directory.

```sh
python3 -B build.py --check
python3 -B recipient/check.py
python3 -B check.py
```

The first command rebuilds the reader in memory and checks its bytes. The second uses standard-library fractions to check four answers. The third adds Node comparisons, program execution, exact numerical checks and replay controls. Add `--browser` to the third for Playwright with Chrome. The sender and recipient tests run in separate contexts and compare every saved example to the retained fingerprints.

| Layer | Inspect |
| --- | --- |
| Assembly | [Page source](app/layout.html.in), [script order](app/reader.in), [data references](app/data.json) and [assembler](build.py). To build a separate copy, redirect the output of `python3 -B build.py` to a new HTML file. |
| Original request | [PAL inventory](work/claim-window-requests/PAL-v2.request.json), [input templates](work/claim-window-requests/request), [file reader](work/claim-window-requests/reader.js) |
| Meaning and domain | [Comparison rules](work/claim-window-meaning/Meaning.lean), [domain theorem](work/claim-window-domains/Domains.lean), [domain reader](work/claim-window-domains/domains.js) and [recipient controls](app/domain-ui.js) |
| Formula | [Polynomial expansion](work/claim-window-formulas/polynomial.js), [proof generation](work/claim-window-formulas/jobs.cjs), [reparse](replay/formulas/independent.py) |
| Tolerance | [Intervals](work/claim-window-tolerance/Tolerance.lean), [line boundary](work/claim-window-tolerance/LineBoundary.lean), [candidate proof](work/claim-window-candidate/Candidate.lean) and [calculation](work/claim-window-candidate/candidate.js) |
| Execution | [Original room](work/claim-window/PAL-Workshop-0.1.0/release/PAL-Room-00.html), [word comparison](work/claim-window-runtime/execution.js), [twelve inputs](work/claim-window-runtime/BinaryCircle.lean), [observed values](work/claim-window-runtime/Observed.lean) |
| Differences | [Diagnostic copy](replay/divergence/instrument.py), [native trace](replay/divergence/native_trace.py), [trig bounds](replay/divergence/audit.py), [degree reference](replay/divergence/degrees.py), [two turns](work/claim-window-divergence/TwoTurns.lean) |
| Full-circle check | [Shared angle chart](replay/room-a-circle-tolerance/PALChords.lean), [signed bounds](replay/room-b-error-budget/ErrorBudget.lean), [enclosures](work/claim-window-divergence/FirstDifference.lean) |

## Verify a particular answer

Use your own separately kept fingerprints in real exchanges. The neighboring files here are exercise controls.

```sh
d=replay/domains
node work/claim-window-domains/domain.cjs verify "$d/circle.request.json" "$(cat "$d/circle.request.sha256")" "$d/circle.comparison.json" "$(cat "$d/circle.comparison.sha256")"
python3 -B recipient/check.py --node
node work/claim-window-divergence/diagnose.cjs verify "$d/circle.request.json" "$(cat "$d/circle.request.sha256")" @pal replay/divergence/trace.json "$(cat replay/divergence/trace.sha256)"
```

## Optional kernel replay

Use a Linux environment with Lean 4.37.0-rc1, leanexport, leanchecker and lean4lean on PATH. Put the compiled library directories for Mathlib `31ce06eaadf4a200c0e1407c5f10953cf606b8f8` and its dependencies on LEAN_PATH. Keep assertions enabled and run only trusted sources. Each driver creates a temporary build directory.

```sh
python3 -B recipient/replay.py
python3 -B replay/domains/integration.py proof
python3 -B replay/candidate/certify.py --batch
python3 -B replay/runtime/kernel.py
python3 -B replay/runtime/observed.py
python3 -B replay/divergence/prove.py
python3 -B replay/divergence/twins.py
```

For one new tolerance check use `python3 -B replay/candidate/certify.py REQUEST REQUEST_PIN COMPARISON COMPARISON_PIN CANDIDATE CANDIDATE_PIN`. The generator rechecks the data and builds a fresh Lean file. A returned Lean export is read as structured data. Untrusted proof source is never passed directly to a compiler.

## Boundaries

The small-program reader accepts a single pure three-input binary64 function under [its instruction restrictions](work/claim-window-runtime/straight.js) or the exact bundled PAL module. Twelve signed inputs exhaust the exact binary64 points of this particular circle for that function interface. The 365 room runs are a finite measurement. The original room and the diagnostic copy must give identical responses before substitutions. The first differing result is relative to the measured shared stages. It does not identify the first instruction inside a math library. A fresh native capture requires the exact recorded Linux Rust toolchain and stops on build drift.

The trig interval comparison assumes the bounds from the rational Python programs. The browser presents recorded Lean results and performs its own arithmetic. It does not run a Lean kernel. Results for one input set, procedure or formula cannot silently approve another.
