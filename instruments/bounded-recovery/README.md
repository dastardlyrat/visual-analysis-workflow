# Visual Bounded Recovery — research prototype 02

Local draft; not published. Python 3.13.5 tested; standard library only. No existing repository code executed or changed. The prior Visual Source Registration prototype's seven manifest entries were verified separately.

## Run

```sh
python -m unittest -q
python -O -m unittest -q
python verify_mutations.py
python verify_corpus.py /path/to/corpus.zip /path/to/fingerprint.json
sha256sum -c MANIFEST.sha256
```

The corpus command is specifically a read-only Cathon research runner; it assumes the supplied known archive and fingerprint. It is not a general untrusted ZIP ingestion interface; its whole-archive read and fingerprint parsing are outside the core instrument limits. Neither corpus file is bundled.

## Interface and profile

`execute_recovery(archive_bytes, request_bytes, destination_path='NO_DESTINATION')` returns a receipt, original request object, original archive object, and verified payload bytes or the explicit BLOCKED sentinel. A `pathlib.Path` requests an exclusive write. Caller owns destination authorization and durable retention. A verified memory payload may be available even if writing fails; the receipt identifies the operation failure separately. No automatic deletion or retry follows.

Request fields: `profile_name` (visual_bounded_recovery_research_v1), `expected_payload_digest` (64 lowercase hexadecimal characters), `expected_byte_length` (positive integer), `expected_payload_kind` (ENCODED_SOURCE or RASTER_PIXEL_PAYLOAD). Archive fields: `payload_kind`, `payload_encoding` (BASE64 or ZLIB_BASE64), `payload_digest`, `byte_length`, `encoded_payload` (canonical Base64). These are new local envelope shapes, not adapters for historic archive formats. The expected identity must be supplied separately; the function cannot establish its actual independence or authority. A matching expectation is not authenticity or permission.

Both JSON objects reject duplicate keys, native null, nonfinite JSON constants and unrecognized fields. All fields have restricted accepted values/types. The internal sentinel prohibition does not repeal the doctrine's external native-null qualifications. The original immutable request and archive byte objects are the designated survivors; ordinary exceptions are handled by the controller. Error catch, survivor availability, output state and acceptance are separate. A Python None in a negative test is a deliberate fixture, not valid workflow data. Local states are not universal sentinel semantics.

## Bounds and output

- Request bytes: 16 KiB; archive bytes: 48 MiB; compressed payload bytes: 32 MiB; recovered payload bytes: 32 MiB. Positive expected length required. Base64 length checked before decoding, decoded length checked afterward; canonical encoding enforced. Zlib is called with maximum output `expected_length + 1`, then checks length, complete stream, no trailing bytes and no unconsumed tail. The one extra byte distinguishes expansion beyond the expected length. No unlimited flush.
- These limits do not bound caller allocations, JSON parser overhead, peak memory, CPU time, or native failures. Base64 may transiently allocate up to two bytes beyond a non-multiple-of-three limit before the subsequent length check. No hostile-process isolation is claimed.
- No destination opened until payload identity verified. Exclusive file creation, write length check, flush and fsync request. Failure after creation retains a potentially partial/unverified destination for review. NOT_CREATED means exclusive creation did not succeed within the ordinary examined control path; CREATED_UNVERIFIED is the state after creation and before successful close. WRITTEN_SYNC_REQUESTED does not assert independent readback, parent-directory synchronization, crash durability, transactional publication, or protection against hostile filesystem path races. No overwrite, deletion, automatic rollback or reinstatement is authorized. Use only authorized controlled directories.
- Payload kind is a declared class, not format recognition. Pixel geometry/channel layout is not independently validated. No Pillow or source-registration runtime dependency; adapters are pending. The source-registration instrument should be used separately to examine recovered encoded image bytes.

## Source basis

- https://github.com/alia-june/ethical-and-intellectual-theory/tree/7cdbca9815e6823e47012203435b202e657cd855/programming-doctrine (C03, C06–C08, M06, M16, K-SENTINEL). Local profile decisions, not universal policy.
- https://github.com/alia-june/xOSG-prototype/blob/0e76a71299c488998e2caead90da0a1f51c5cca5/mill-factory/templates/SENTINEL_REGISTRY.json (working contract).
- https://github.com/dastardlyrat/workflows/blob/6296d94a1b9550eea64c4d3ca4135ec75bad6511/graphic-media/kondar-forensic/rebuild_2d.py and corresponding forensic-image-reconstruction/raster.py (previous source inspection, design lessons only).

## Qualification and limitations

26 synthetic tests passed in ordinary Python and optimized Python. Initial mutation run detected 8 of 9; the missed archive-declaration guard was masked by another check. A separate fixture isolates that guard. Another test checks the actual bounded decompressor call; its first mock implementation failed because mock attributes were truthy rather than actual stream-state values. Corrected spy fixture supplies known stream flags and observes the real decompressor call. Final harness detects 10 of 10 mutations via assertion failures. This is scoped mutation coverage, not proof of comprehensive correctness.

The corpus runner recovered 90 source payloads in each encoding (180 exact comparisons). Expected hashes came from the existing fingerprint and lengths from the ZIP directory. This is not damage salvage or independent authentication. AST inspection counted 182 distinct-per-file inspected identifier occurrences (62 + 63 + 37 + 20), no names below five characters among the inspected classes; external attribute names not checked; descriptive adequacy requires review. All names and limits are provisional local design decisions. No production readiness, independent external qualification, or strong resource isolation established.
