# Contradiction reconciliation — research candidate 0.1

This component conserves the externally declared review population, re-verifies each supplied signed review envelope using the unchanged signed-review verifier, and reports candidate dispositions without admitting facts. No majority vote, last-write-wins, positive-count threshold, trust restoration, or authority transfer is performed.

```text
 external population manifest + expected digest / current epoch
                              |
          exact expected grant and decision per review slot
                              |
            actual signed review envelopes (when available)
                              |
       existing Ed25519 verifier + exact context correspondence
                              |
    every expected slot represented, including missing or refused
                              |
       contradiction / withholding / uncertainty retained
                              |
               inert reconciliation candidate report
                              |
                 independent admission outstanding
```

## Contract

`execute_reconciliation(manifest_bytes, request_bytes, expected_manifest_digest, expected_request_digest, expected_epoch)` returns an inert report and original immutable manifest/request objects, or INPUT_NOT_IMMUTABLE for invalid input types. The caller retains originals durably and owns error response. No filesystem writes, network calls, instrument dispatch or acceptance actions occur.

The manifest uses schema visual-review-population/0.1, scope_digest, operation_digest, method_binding_digest, fact_identifier, policy_epoch and review_slots. Each slot declares slot_identifier, policy_digest and decision_digest. A decision digest is either a lowercase SHA-256 of exact decision bytes or AWAITING_SIGNED_DECISION. Between two and sixteen slots are required. Slot identities and pinned decision digests must be unique; a pending slot cannot receive an unpinned decision. The expected manifest digest and epoch must come from independently governed custody. The module does not create, authorize, authenticate or prove completeness of that population outside the submitted manifest.

The request uses schema visual-review-reconciliation-request/0.1, manifest_digest and review_envelopes. Each envelope declares slot_identifier, policy_base64, receipt_base64, evidence_base64, decision_base64 and signature_base64. Each supplied payload is canonical Base64. Extra or duplicate slots are refused. For each declared slot the report retains the verified review or a distinct missing/awaiting/refused disposition. A syntactically malformed manifest/request blocks the batch; exact input survivors remain available. A cryptographically refused envelope is retained as a slot-level refusal; other valid reviews are preserved.

The unchanged verifier authenticates the Ed25519 signature relative to the pinned grant, epoch, receipt and evidence. The reconciler additionally checks decision digest and exact shared scope, operation, method and fact. The producer identifier remains individually bound within each grant and receipt. Only the five technical fact types already allowed by the verifier are admitted to this candidate review profile. Cross-method reconciliation is deliberately outside scope; different methods require an independently admitted equivalence contract.

## Dispositions

| Condition in the declared population | Candidate disposition |
| --- | --- |
| Admitted support and admitted contradiction | CONFLICTING_ASSERTIONS |
| Admitted contradiction without admitted support | CONTRADICTED_ASSERTIONS_PRESENT |
| Otherwise, refused envelope | REVIEW_VERIFICATION_BLOCKED |
| Otherwise, repeated reviewer identity or public key | REVIEWER_IDENTITY_OVERLAP |
| Otherwise, signed withholding | WITHHOLDING_DECISION_PRESENT |
| Otherwise, admitted blocked assertion | BLOCKED_ASSERTIONS_PRESENT |
| Otherwise, missing review or admitted unresolved assertion | REVIEW_POPULATION_PENDING |
| All slots verified, all assert support, no overlap | CONCORDANT_SUPPORT_CANDIDATE |

All diagnostic flags and each verified review record remain present. A WITHHOLD_ASSERTION is never transformed into support; a withheld contradictory assertion is preserved but is not treated as an admitted contradiction. A contradiction takes priority over a missing review, but the incomplete-population flag is retained. Duplicate reviewer names or public-key digests prevent concordance; different keys and names do not establish independence. Sorting by slot identifier produces stable per-slot results regardless of request envelope ordering. The request digest still records exact serialized request order.

## Resource contract and reproduction

Manifest <= 64 KiB; request <= 8 MiB; 2–16 slots, at most 16 envelopes; policy, receipt and decision <= 16 KiB each; evidence <= 256 KiB; signature exactly 64 bytes at the existing verifier. Input digests, strict field sets, duplicate members, native null, floating/nonfinite JSON values, canonical Base64 and the verifier's existing rules are checked. These are local bounds, not OS-enforced resource isolation.

Python 3.13.5, cryptography 46.0.4. From this directory in a trusted reviewed checkout after verifying dependency hashes:

```sh
PYTHONPATH=../fact-admission python -B -m unittest -v
PYTHONPATH=../fact-admission python -B -O -m unittest -v
```

Use the platform-appropriate path separator on Windows. The original fact_admission.py was reconstructed from its pinned remote source and matched its SHA-256 and Git blob before both local runs. Thirty-one test methods passed in each mode. The fixtures use ephemeral Ed25519 keys generated in memory. They include two support versus one contradiction, suppression of an expected contrary decision, invalid signature with valid neighboring reviews retained, shared key aliasing, scope and method substitution, pinned decision replacement, missing and awaiting slots, and order invariance. No existing suite was rerun in this tranche.

## Hardwalls

External custody and population completeness, independent reviewer identity and governance, actual receipt-catalog integration, live revocation, durable monotonic epoch and within-epoch replay controls, semantic truth, independently admitted operation identity, cross-method equivalence, full study membership, resource isolation, comprehensive naming qualification and independently qualified harness remain outstanding. The component does not prove that a supplied population is the full real review population; an externally mis-pinned or compromised manifest can omit real evidence. No trust or acceptance authority is emitted; all dispatch remains disabled. Cryptography is an externally installed third-party dependency, not bundled or relicensed. No proprietary artwork, actual evidence or private keys are included.
