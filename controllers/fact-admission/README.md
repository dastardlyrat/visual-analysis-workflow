# Signed review decision boundary — candidate 0.1

This component verifies a signed decision against one externally pinned review grant. It does **not** independently admit facts. It is a foundation for an independently governed admission system, not a trust root, credential issuer or acceptance mechanism.

The original immutable policy, receipt, evidence, decision and signature survive every result. The caller owns error handling and durable retention. No files, network or instruments are invoked.

## Interface

`execute_admission(policy_bytes, receipt_bytes, evidence_bytes, decision_bytes, signature_bytes, expected_policy_digest, expected_epoch)` returns an inert report and an ordered tuple of exact immutable input objects (invalid types are represented by INPUT_NOT_IMMUTABLE).

The expected policy digest and current epoch must originate outside the producer and reviewer, through independently governed custody. The implementation verifies equality, not the trustworthiness of their source.

### Grant and receipt

The flat JSON grant uses schema visual-review-grant/0.1 and binds scope_digest, operation_digest, method_binding_digest, fact_identifier and producer_identifier; reviewer_identifier, reviewer_public_key_base64 (canonical 32-byte Ed25519 public key), independence_evidence_digest, policy_epoch and grant_state. Only ACTIVE_GRANT is accepted. The scope and operation identities are opaque, externally derived digests. The grant and receipt must match all five context fields exactly. The receipt uses the existing visual-scoped-receipt/0.1 schema, including fact_state and evidence_digest.

The narrow initial review profile permits only source_integrity_verified, registration_receipt_verified, stored_raster_verified, coordinate_frame_verified and derivative_identity_verified. These names and digest correspondence do not prove that the asserted technical checks occurred. Authority, approval, delivery and acceptance facts cannot enter this profile.

### Signed decision

The flat JSON decision uses schema visual-review-decision/0.1 with policy_digest, policy_epoch, receipt_digest, evidence_digest, reviewer_identifier and review_disposition. The disposition is ADMIT_ASSERTION or WITHHOLD_ASSERTION. The signature is the raw 64-byte Ed25519 signature over ASCII domain prefix visual_fact_admission_decision_v1 followed by a zero byte and the exact decision bytes. No normalization or implicit reserialization is used.

A verified signature binds the precise bytes to the key in the grant. A different producer and reviewer identifier and a syntactically valid independence evidence reference are required, but do not prove real identity, separation, independence or factual truth. The output retains the signed disposition and asserted state, including negative and withheld assertions. Never treat the latter as established planner facts.

```text
producer receipt + exact evidence
                   |
externally pinned grant + epoch
                   |
reviewer's signed decision
                   |
       signature / scope verification
                   |
  SIGNED_REVIEW_VERIFIED or BLOCKED
                   |
      independent custody outstanding
```

## Limits and qualification

Each JSON record is at most 16 KiB, evidence at most 256 KiB, signature exactly 64 bytes. JSON records require exact flat field sets, no native null, booleans, duplicate members or floating/nonfinite numeric tokens. Epoch is an integer from 1 to 2147483647. Local bounds are not enforced CPU or memory isolation.

Tested using Python 3.13.5 and cryptography 46.0.4 with synthetic ephemeral Ed25519 keys. Twenty tests passed under ordinary and optimized Python. No private key is stored or distributed. Reproduce from this directory with a separately trusted installation of the tested dependency:

```sh
python -B -m unittest -v
python -B -O -m unittest -v
```

The exact source identities are in QUALIFICATION.json. Cryptography is a third-party dependency, not bundled or relicensed. This implementation does not enforce a library version or native build pin at runtime.

## Hardwalls

The grant and epoch must be supplied through independent trust custody; neither is authenticated by this checker alone. Different names do not establish independent controllers. A claimed independence evidence digest is not resolved. The actual receipt catalog membership is not rechecked; direct integration with the preceding receipt-reference resolver is outstanding. No live revocation service, monotonic epoch persistence, within-epoch replay prevention, multi-reviewer contradiction reconciliation, evidence semantic verification or planner admission is implemented. A signed and valid WITHHOLD_ASSERTION is not a successful factual admission. No planner facts, dispatch or acceptance authority are emitted.

All prior components remain unchanged. The new profile is a deliberately conservative candidate, not a replacement for external governance.
