# Managed-color derivative identity — research candidate 0.1

The stored-raster identity domain identifies decoded source codes. A color transform creates a different representation, even when the output pixel bytes happen to match the input. This adapter composes the existing raster materialization and color conversion instruments without modifying them.

```text
 encoded source + registration receipt
                |
   verified stored raster identity
                |
 embedded source ICC + explicit target ICC
                |
 existing RGB ICC transform (relative colorimetric)
                |
 verify receipt, dimensions and exact alpha
                |
 managed descriptor + derivative pixels
                |
 separate managed-color object digest
```

## Interface and scope

`execute_managed_color(source_bytes, request_bytes, receipt_bytes, expected_source_digest, expected_receipt_digest, target_profile_bytes, expected_target_digest)` returns a result record, original immutable input survivors and derivative bytes or BLOCKED. No files are written. The adapter only accepts actual embedded source profiles in an originally RGB/RGBA image; no assumed source profile. It uses the previous materialization adapter for source and receipt validation, reopens the same immutable encoded source, matches embedded ICC identity and length to the registered receipt, calls the unchanged converter and verifies its metadata and alpha preservation. Target profile bytes require a separately supplied matching digest.

The local profile pins Pillow 12.3.0, LittleCMS 2.19, relative colorimetric intent, flags zero and stored-order RGBA8. Source and target ICC profiles are limited to 1 MiB each; prior source and raster limits apply. No resource-isolation guarantee follows from these bounds.

## Identity format

The managed object digest is SHA-256 over the ASCII domain prefix `visual_managed_color_object_v1` followed by a zero byte, the 8-byte unsigned big-endian length of the canonical JSON descriptor, that descriptor, then exact derivative pixel bytes. The descriptor binds the encoded source digest, source raster object digest, source and target profile digests, dimensions, channel layout, rendering intent, flags, decoder and LittleCMS versions and representation kind. The plain payload digest remains separately available.

`verify_managed_raster` checks the complete descriptor and payload against an expected managed-object digest. It does not reconstruct provenance, repeat the ICC transform or establish external trust. A matching expected digest is not proof of a legitimate conversion. Consumers must preserve the identity domain and not mislabel a derivative as stored-raster data; identical bytes alone cannot distinguish histories.

## Reproduction

From this directory in a reviewed checkout, with Python 3.13.5 and Pillow 12.3.0:

```sh
PYTHONPATH=../source-registration:../spatial-analysis:../raster-materialization python -B -m unittest -v
PYTHONPATH=../source-registration:../spatial-analysis:../raster-materialization python -B -O -m unittest -v
```

Use the platform-appropriate path separator on Windows. Verify pinned dependency hashes in QUALIFICATION.json before import.

## Fresh local evidence

12/12 tests passed in ordinary Python and 12/12 in optimized Python. The actual pinned upstream modules were used, with newly generated synthetic PNG and sRGB profile fixtures. Checks cover managed identity, alpha, cross-domain refusal, descriptor and payload tampering, absent source ICC, non-RGB source, target mismatch and bounds, version mismatch, refusal propagation, forged conversion receipt and alpha mutation. The last two inject faults into the existing converter for refusal testing.

The synthetic transform is sRGB-to-sRGB: no arbitrary ICC numerical accuracy or calibrated display claim. Native binary build identity, hostile decoding/ICC parsing, resource isolation, independent verifier qualification and operational binding remain outstanding. No new artistic material, external profiles or private corpora are included. All dispatch remains disabled.
