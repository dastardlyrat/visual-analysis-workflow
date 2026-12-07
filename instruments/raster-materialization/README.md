# Raster materialization adapter

**Research candidate 0.1 — local synthetic qualification passed; not an admitted production binding.**

This adapter fills the registration-to-spatial payload gap identified by the [Capability Registry](../../specifications/CAPABILITY_REGISTRY.md). It does not change either existing instrument.

```text
 immutable source + original registration request
                    |
       original registration receipt
                    |
       verify externally supplied digests
                    |
       re-run original registration
                    |
       compare complete receipt
                    |
       decode stored-order RGBA8
                    |
        +-----------+-----------+
        |                       |
   plain pixel digest    existing raster verifier
        |                geometry-bound identity
        +-----------+-----------+
                    |
     verified pixels + descriptor + receipt
                    |
       existing spatial measurement
```

## Interface

`execute_materialization(source_bytes, request_bytes, receipt_bytes, expected_source_digest, expected_receipt_digest)` returns a result record, an ordered tuple of original immutable source/request/receipt objects (or INPUT_NOT_IMMUTABLE for an invalid input), and exact raster bytes or BLOCKED.

The expected source and receipt SHA-256 digests must be supplied through an admitted caller boundary. The request must identify the source explicitly; UNKNOWN is refused. The adapter verifies both input digests, rejects duplicate JSON properties, native null and floating/nonfinite numbers in receipts, repeats the original registration and compares the entire canonical receipt. Receipt whitespace/order may differ but each supplied serialized receipt is bound to its own expected digest.

The adapter then decodes the same source in stored order, without ICC transformation or EXIF transpose. It verifies the plain payload digest and calls the unchanged spatial verifier for descriptor-bound identity. Source bytes remain unchanged. A failure exposes no candidate pixels. Result acceptance is NOT_EVALUATED.

## Bounds and explicit exclusions

The selected local profile requires Pillow 12.3.0, single-frame JPEG/PNG, encoded source at most 32 MiB, request at most 16 KiB, receipt at most 64 KiB, dimensions at most 10000, pixel count at most 16000000, and stored RGBA8. It performs two decodes during materialization (re-registration and payload reproduction) in addition to the caller's earlier registration. These are input/representation limits, not an OS-enforced CPU, peak-memory or native decoder isolation contract. No source mutation or filesystem write occurs through the adapter.

Imports must resolve to trusted, pinned modules before execution. The adapter is not a sandbox or a verifier of imported code. The caller is responsible for authority, independent digest custody, trusted runtime, durable source retention and scoped resource admission. Do not confuse matching digests with authenticity, ownership, permission or independent qualification.

## Reproduction

Use an isolated trusted checkout of this repository, Python 3.13.5 and the existing Pillow 12.3.0 dependency. Inspect the [qualification record](QUALIFICATION.json) and verify dependency hashes before importing. From this instrument directory on POSIX:

```sh
PYTHONPATH=../source-registration:../spatial-analysis python -B -m unittest -v
PYTHONPATH=../source-registration:../spatial-analysis python -B -O -m unittest -v
```

On Windows, use the platform's PYTHONPATH path separator. All image fixtures are generated synthetically in memory.

## Fresh local evidence

| Suite | Ordinary Python | Optimized Python |
| --- | ---: | ---: |
| Materialization | 22/22 | 22/22 |
| Composition with actual spatial instruments | 5/5 | 5/5 |
| Total | 27/27 | 27/27 |

The three existing dependency files were retrieved from the pinned parent revision and their local copies matched the remote Git blob identities exactly. The Python files included here were checked against the exact SHA-256 of the tested files before publication. The composition tests check known regional channel sums, transparent stored-channel samples, grid coverage and survivor identity, tampered pixel rejection and plain-versus-geometry-bound digest substitution refusal.

The separate local AST scan found no names shorter than five characters in the scanned stored-name, function/class and argument categories (53, 61 and 20 distinct names per new file). This does not establish full naming or semantic compliance; external APIs, attribute names and other classes need separate review.

## Remaining obligations

Independent acceptance, hostile image/receipt coverage, native codec/environment identity, enforced memory/time budgets, trusted import isolation, runtime fact and receipt resolver, and adversarial harness/harness-of-harness remain outstanding. The existing instrument suites were not rerun. The adapter and its tested synthetic composition are now available for review; automatic dispatch and operational binding remain disabled.
