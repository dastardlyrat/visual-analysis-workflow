# Scoped receipt-reference resolution — candidate 0.1

This module is a bounded, memory-only correspondence checker, not a trust provider. It bridges the gap between a syntactically valid digest and the actual referenced bytes. An externally supplied catalog pins exactly one receipt per (scope, operation, method binding, fact identifier) context. A caller cannot add a receipt to that catalog without changing its expected digest. The expected catalog digest must be established independently of the claimant; this module cannot establish that independence.

```text
 external catalog digest + exact catalog bytes
                     |
 request digest + exact reference request
                     |
 match scope / operation / method binding / fact
                     |
 exact receipt bytes + exact evidence bytes
                     |
 verify admitted receipt digest and evidence digest
                     |
 inert resolved assertion (not verified truth)
```

## Interface and records

`execute_resolution(catalog_bytes, request_bytes, expected_catalog_digest, expected_request_digest)` returns an inert report and original immutable catalog/request objects. No disk, network, imports of supplied code, provider invocation, instrument execution or acceptance action.

The catalog has schema_identifier visual-receipt-catalog/0.1 and admission_records. Every admission record has scope_digest, operation_digest, method_binding_digest, fact_identifier and receipt_digest. The request has schema_identifier visual-receipt-request/0.1, scope_digest, catalog_digest and reference_records. Each reference has the same five admission fields plus canonical Base64 receipt_base64 and evidence_base64. Receipts have schema_identifier visual-scoped-receipt/0.1, the four context fields, producer_identifier, fact_state and evidence_digest. No source literal is interpreted as an instruction. The four existing prerequisite states are retained as **asserted_fact_state**, not admitted planning facts.

The resolver checks exact membership, identity and scope, rejects duplicate context records, and preserves negative assertions. Any invalid record blocks the batch and returns no partial resolutions; immutable inputs survive. An empty list resolves no references and creates no facts. It does not check that a request includes all required references. No evidence or method qualification is inferred.

## Local limits

Catalog 256 KiB; request 1 MiB; at most 128 admissions/references per array; each receipt 16 KiB and evidence payload 256 KiB, subject to total request bound. Strict JSON parsing rejects duplicate members, native null and floating/nonfinite numbers. Binary payloads require canonical Base64. These are local structural limits, not enforced CPU/memory isolation.

## Reproduction

Python 3.13.5, standard library only. From this directory:

```sh
python -B -m unittest -v
python -B -O -m unittest -v
```

16/16 synthetic tests passed in both modes. Cases include exact correspondence, negative assertion preservation, changed catalog/request digests, missing catalog membership, changed receipt/evidence bytes, cross-scope and cross-method substitutions, receipt context mismatch, duplicates, invalid fact state, prohibited null, and empty references.

## Remaining boundary

This is reference resolution, not independent evidence admission. The catalog is caller-supplied and its expected digest must come from a separately governed source. No signatures, trust anchors, producer independence, freshness, revocation, semantic correctness, full fact-registry membership, multi-method contradiction reconciliation, or complete obligation membership are verified. A forged catalog with a caller-chosen matching digest is not rejected by hash correspondence alone. Multiple receipts for different method bindings can concern the same fact; they must be reconciled before any planner input is formed. The existing evidence schema's identifier-based receipt references still need explicit adapters. The output is not directly a planner fact record. No dispatch or acceptance is enabled. Prior instrument/controller suites were not rerun. Full naming scan, resource isolation and independent harness remain outstanding.
