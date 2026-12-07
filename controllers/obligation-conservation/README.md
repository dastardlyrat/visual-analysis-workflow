# Study-instance obligation conservation — research candidate 0.1

This adapter closes one omission boundary: a ledger must contain the full twenty-discipline population derived from the selected profiles and explicit promotions. It checks an exact profile registry, a separately identified candidate scope and a submitted ledger. It is not an evidence resolver, scope approval system or execution controller.

```text
 pinned profile registry + candidate scope
                      |
         verify 10 x 20 binding population
                      |
     strongest profile requirement per discipline
                      |
            explicit mandatory promotions
                      |
     conservative applicability / exclusion rules
                      |
         derive 20 stable obligation identities
                      |
      compare against entire submitted ledger
                      |
        conserved population or batch refusal
                      |
       independent planning integration pending
```

## Interface

`execute_conservation(registry_bytes, scope_bytes, ledger_bytes, expected_registry_digest, expected_scope_digest, expected_ledger_digest)` returns an inert report and the original immutable input objects, or INPUT_NOT_IMMUTABLE for invalid inputs. Each digest is supplied by the caller and compared with the exact input bytes. No files, network, providers or instruments are invoked.

The study scope has schema identifier visual-study-scope/0.1, study and generation identifiers, predecessor_scope_digest (ROOT_GENERATION or a digest), source_population_digest, purpose_digest, profile_identifiers, promoted_examinations, and exclusion_records. The latter each name an examination, reason_text, evidence_digest and approval_reference_digest.

The ledger has schema identifier visual-study-obligation-ledger/0.1, scope_digest and obligation_records. Every record has obligation_identifier, examination_identifier, requirement_level, disposition and reason_text. The adapter requires exact membership of all twenty discipline identifiers and derives each obligation identity independently of the ledger. It retains the strongest selected default, applies explicit promotions, and requires at least one explicitly promoted property discipline for the comparative profile. Other claim-specific promotions remain externally established.

A mandatory requirement cannot be weakened, deferred or excluded by this candidate adapter. An optional exclusion requires an explicit scope record, reason and syntactically valid evidence and approval references; the submitted reason must match. An unreviewed default exclusion is conservatively treated as optional, not erased. A later reviewed scope-revision component must implement justified mandatory inapplicability separately; this is stricter than the conceptual profile registry.

| Requirement | Admitted planning dispositions |
| --- | --- |
| Mandatory | PENDING_EXAMINATION, BLOCKED |
| Optional | PENDING_EXAMINATION, BLOCKED, DEFERRED |
| Explicit candidate exclusion | NOT_APPLICABLE |

No satisfied disposition is admitted. No missing obligation can be treated as completed. A valid report describes population conservation, not truth or acceptance. A malformed batch returns no partial report and preserves immutable inputs.

## Identity and revision

Stable obligation identity is the ASCII string obligation- followed by SHA-256 over domain prefix visual_study_obligation_v1 plus a zero byte and the canonical JSON array [study_identifier, examination_identifier]. Scope identity binds exact generation bytes; the ledger must reference that exact digest. Stable identifiers permit comparison across generations, but neither caller study identity uniqueness nor predecessor continuity is independently established. No history is automatically altered.

## Bounds

Profile registry at most 512 KiB; scope 64 KiB; ledger 128 KiB. Exactly ten known profiles and twenty known disciplines per profile; up to ten selected profiles, twenty promotions and twenty exclusions; exactly twenty ledger obligations. Identifier fields are bounded, reason strings at most 2048 characters, digest fields require lowercase SHA-256 spelling, native JSON null and duplicate object keys are refused. These are local structural limits, not OS-enforced resource containment.

## Qualification

Python 3.13.5, standard library only. From this directory in a reviewed checkout:

```sh
python -B -m unittest -v
python -B -O -m unittest -v
```

24/24 test methods passed in ordinary Python and 24/24 in optimized Python. All ten profiles are exercised via subtests. The synthetic fixture projection was checked against all 200 binding values in the pinned remote registry. The initial preservation profile transcription was corrected before the final runs. Full registry document execution, actual scope admission, stage obligation conservation, region-level expansion, and coupling to the planning controller remain outstanding. See QUALIFICATION.json.

## Remaining integration

A future layer must verify scope and exclusion references, resolve predecessor generations, conserve stage and region obligations, and compare the independently admitted obligation set with the planning request. It must prevent untrusted candidate scope records from elevating authority or redefining an approved study. This adapter emits CALLER_REFERENCES_NOT_VERIFIED, PREDECESSOR_NOT_RESOLVED, DISPATCH_DISABLED and NOT_EVALUATED. Do not treat it as acceptance or an authorized scope. No proprietary material is included.
