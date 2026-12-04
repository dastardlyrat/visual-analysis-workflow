# Visual Source Registration — research prototype 01

Status: local draft, research only. No publication or repository changes. Newly authored implementation; no acquired repository code executed.

## Run

Python 3.13.5 and Pillow 12.3.0 were exercised. Install the pinned dependency into an isolated environment if needed.

```sh
python -m pip install -r requirements.txt
python -m unittest -q
python -O -m unittest -q
python verify_mutations.py
```

`execute_registration(source_bytes, request_bytes)` returns a result record, the original request bytes and original source bytes. Inputs must be immutable bytes; the caller must retain them for durable preservation. It performs no filesystem writes. Example request:

```json
{"profile_name":"visual_source_registration_research_v1","expected_source_digest":"UNKNOWN"}
```

A supplied digest must be 64 lowercase hexadecimal characters. UNKNOWN is permitted only as a field-specific state here. Matching a caller expectation establishes correspondence, not independent authority. REGISTERED is an operation outcome, not approval. BLOCKED, BUDGET_EXHAUSTED and INTEGRITY_FAILURE are scoped responses; UNKNOWN is an unresolved evidence state. PRESENT and ABSENT are observation states. NOT_EVALUATED is a local qualification/acceptance state. AVAILABLE denotes the presence of the designated immutable input objects. No universal sentinel spelling or rollback policy is selected.

## Local contract

- Internal requests/results disallow native JSON null; reject duplicate keys and unknown request fields and nonfinite constants. Python None is inspected at the parser boundary, not serialized. This does not repeal native-null endpoints in other doctrine profiles.
- Preserve exact caller request bytes and source bytes across ordinary handled exceptions; no rollback or persistence implied. The controller owns the response. Separate outcome, catch occurrence, survivor availability and acceptance.
- No source mutation. Decoder reads a separate BytesIO object. Resource profile: 16 KiB request, 32 MiB encoded source, 10,000 pixels per dimension, 16 million pixels, 64 million decoded RGBA bytes. These are provisional design choices, not measured peak memory limits. Caller reads, decoder internals, native faults, time, and process isolation are not bounded by this interface.
- Single-frame PNG/JPEG only. Stored-order RGBA8, no ICC conversion, no EXIF transformation. Orientation metadata and proposed display dimensions recorded separately. ICC presence and digest do not prove profile validity. Raster object identity binds canonical descriptor (including decoder version), length-framed descriptor bytes and pixel payload to a domain prefix. Pixel payload digest remains compatible with the supplied legacy fingerprint.
- Naming: minimum five characters for authored identifiers; external APIs and file-format terms are compatibility exceptions. Meaningfulness needs review. Resource budgets, strict parser, and return conventions are prototype decisions, not canonical doctrine.

## Source basis

- https://github.com/alia-june/ethical-and-intellectual-theory/tree/7cdbca9815e6823e47012203435b202e657cd855/programming-doctrine — C03, C06-C08, M06, M16, K-SENTINEL, EX-SAFE; local profile selected, no universal policy claimed.
- https://github.com/alia-june/xOSG-prototype/blob/0e76a71299c488998e2caead90da0a1f51c5cca5/mill-factory/templates/SENTINEL_REGISTRY.json — working contract reference, not universal authority.
- https://github.com/dastardlyrat/workflows/blob/6296d94a1b9550eea64c4d3ca4135ec75bad6511/graphic-media/forensic-image-reconstruction/raster.py — prior source inspection, compatible stored RGBA8 convention.

## Evidence

23/23 synthetic tests passed in ordinary and optimized Python. Seven deliberate mutants detected by assertion failures. `mutation_results.json` records the mutation results. `corpus_registration_summary.json` records a read-only pass over all 90 named Cathon image records; source digest, dimensions, and legacy pixel digest matched for every image. No original images are bundled. The corpus runner used an ad hoc inspection script; the aggregate receipt is retained but the exact script is not bundled.

Remaining: independent validation, strict serialization schema, stronger resource isolation, malformed metadata fixtures, bounded recovery, coordinate mappings, color management, and broader mutation coverage. The tests do not establish malicious-image safety, production crash durability, authenticity, or artistic fidelity. `register_source` and `parse_request` are internal functions, not separately qualified public entrypoints. Direct calls bypass the controller contract.
