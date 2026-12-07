# Supplied-mask provenance adapter — research candidate 0.1

Bind a supplied binary mask to an exact verified stored raster, a caller-bound study scope and a declared annotation record before using the existing mask geometry instrument. The adapter cannot establish that a mask correctly identifies any represented subject or material.

```text
 exact stored RGBA8 + descriptor + expected raster identity
                        |
             existing raster verifier
                        |
 scope digest ---> stored coordinate frame digest
                        |
 supplied mask + exact annotation bytes + expected annotation digest
                        |
      check frame, raster, scope and mask geometry identity
                        |
        provenance-bound candidate annotation
                        |
 existing geometry measurement / same-frame comparison
                        |
          independent semantic review outstanding
```

## Interfaces

- `execute_mask_measurement` accepts immutable stored raster payload, serialized raster descriptor, expected raster and scope digests, explicit binary mask, exact annotation bytes, expected annotation digest and connectivity. It returns a result record and ordered immutable input survivors.
- `execute_mask_comparison` accepts the same raster/frame inputs and two masks with individual exact annotation records and expected digests. It only compares masks bound to the same verified stored frame. Reused annotation identifiers with differing serialized digests are refused within the comparison.

The nine annotation fields bind annotation identifier, producer identifier, method identifier, method revision, semantic candidate, scope digest, raster object digest, frame digest and existing geometry-bound mask object digest. A label remains CANDIDATE_UNVERIFIED. Recognition and acceptance remain NOT_EVALUATED.

## Identity domains

Frame identity is SHA-256 over domain prefix `visual_supplied_mask_frame_v1` and a zero byte, the 32-byte scope digest, 32-byte stored raster digest and the fixed ASCII coordinate convention STORED_PIXEL_TOP_LEFT_RIGHT_DOWN. The scope digest must refer to the caller's admitted study/source-generation context; this adapter does not resolve or authenticate it. Encoded source correspondence belongs to an upstream source-registration/materialization receipt.

The mask geometry identity retains the original instrument's domain and geometry checks. The new bound-mask identity is SHA-256 over `visual_bound_mask_v1` and a zero byte, the exact annotation-byte digest and the geometry-bound mask digest. The raw serialized annotation is intentional: reserialization may change identity. A digest verifies correspondence, not a declaration's truth or ownership.

The adapter selects a local cap of 1,000,000 pixels for the raster and masks, with descriptor/annotation records at most 16 KiB each. Strict accepted field types reject native null in those admitted records; duplicate fields and nonintegral JSON numeric tokens are refused. Connectivity is 4 or 8; boundary pixel count is not contour length. No filesystem writes or source mutation. No claims of process-level resource containment.

## Synthetic qualification

Python 3.13.5; 15/15 tests passed in ordinary Python and 15/15 in optimized Python. The two upstream source files match the pinned Git blob identities. The test raster is synthesized directly, not decoded from a source image. It exercises the actual raster verifier and mask geometry module. The positive first mask has four foreground pixels, two components under four-connectivity and one under eight-connectivity. The two mask intersection is 2 pixels and union is 5, giving an IoU of 0.4. Empty union remains NOT_APPLICABLE, not zero. Negative tests include substituted scope/frame/mask, changed raster, duplicate annotation properties, null label, conflicting annotation identity, invalid binary values and invalid connectivity.

From this directory in a trusted reviewed checkout:

```sh
PYTHONPATH=../spatial-analysis python -B -m unittest -v
PYTHONPATH=../spatial-analysis python -B -O -m unittest -v
```

Use the platform-appropriate path separator. Verify hashes in QUALIFICATION.json before imports.

## Remaining boundaries

This is local candidate composition, not a qualified semantic segmentation instrument. Producer declarations and scope digests remain unverified external claims. Managed-color/display-coordinate or cross-image comparisons require separately admitted correspondence. The adapter does not automatically admit evidence records, set acceptance, or dispatch anything. Existing suites were not rerun; independent qualification and broader adversarial checks remain outstanding.
