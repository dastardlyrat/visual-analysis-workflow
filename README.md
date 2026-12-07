# Visual Analysis Workflow - UNDER RECONSTRUCTION WIP

**Preserve the work. Examine its construction. Measure what can be measured. Keep interpretation accountable to evidence.**

A human-assisted research workflow for the analysis, preservation and controlled reconstruction of visual expression. It brings artistic examination and deterministic image measurement together without treating either as a substitute for the other.

**Status:** Public repository under reconstruction (research preview). Public visibility is not technical acceptance, production qualification, or blanket admission of restricted material. Historical release-candidate records retain their original dispositions.

## What is here

| Research area | Available material |
| --- | --- |
| Visual methodology | Seventeen-stage operational specification, research projection and examination framework |
| Source registration | Prototype for encoded and decoded image identity, preservation and provenance |
| Bounded recovery | Prototype for verifying and recovering explicitly identified payloads |
| Spatial analysis | Prototype instruments for coordinate systems, raster measurement, color representation and mask geometry |
| Worked study | Source-bound descriptive examination, measurements and raster atlas; release review required |

```text
Preserved source
      |
      +--> Registration and provenance
      |
      +--> Artistic examination
      |
      +--> Deterministic measurement
                 |
                 v
       Evidence-bound description
                 |
      +----------+----------+
      |                     |
  Preservation        Controlled reconstruction
```

The diagram is a conceptual orientation, not an executable controller.

## Scope of examination

The research is organized into twenty examination disciplines, from visual vocabulary, grammar and artistic construction to color, tone, anatomy, mathematical measurement, technical forensics and preservation. The workflow supports manual, deterministic and interpretive branches without confusing their evidence.

- [Master Examination Contract Registry](specifications/EXAMINATION_CONTRACT_REGISTRY.md): twenty candidate contracts with evidence and claim boundaries.
- [Machine-readable contract registry](specifications/EXAMINATION_CONTRACT_REGISTRY.json): inert research data; qualified callable and study-specific profile bindings remain outstanding.

## Evidence and qualification architecture

- [Evidence contracts](specifications/EVIDENCE_CONTRACT.md): source identity, representation lineage, coordinate frames, region-bound evidence, findings, counterevidence, review and obligations.
- [Machine-readable evidence contract](specifications/EVIDENCE_CONTRACT.json) and [draft structural schema](specifications/EVIDENCE_RECORD_SCHEMA.json): proposed data contracts, not a runtime validator.
- [Synthetic evidence example](fixtures/evidence-contract/README.md): exact source bytes, a declared two-pixel region and a deliberately unaccepted finding.

## Capability architecture

- [Capability Registry](specifications/CAPABILITY_REGISTRY.md) and [machine-readable routing map](specifications/CAPABILITY_REGISTRY.json): 12 deterministic capability groups, including the new raster materialization adapter, and 6 declared analytical method classes, and candidate routes for all twenty examination disciplines.
- The [raster materialization adapter](instruments/raster-materialization/README.md) now bridges registration metadata to verified pixel payloads. Fresh local synthetic testing: 22 adapter and 5 composition tests passed per Python mode. Scoped controller bindings and independent acceptance remain outstanding; automatic dispatch is disabled.

- [Managed-color identity adapter](instruments/managed-color-identity/README.md): separate identity domain for explicitly transformed pixels; 12/12 local synthetic tests per Python mode. Stored-raster identity remains distinct.

- [Supplied-mask provenance adapter](instruments/supplied-mask-provenance/README.md): verified stored-frame geometric measurement and comparison with bound annotation identity; 15/15 synthetic tests in both modes. Semantic recognition is unqualified.

## Examination profiles

- [Examination Profile Registry](specifications/EXAMINATION_PROFILE_REGISTRY.md) and [machine-readable profile matrix](specifications/EXAMINATION_PROFILE_REGISTRY.json): ten original research purposes, twenty examination disciplines and 200 proposed default obligation bindings.
- Study-specific applicability, explicit scope exclusions, mandatory promotion and blocked-obligation retention are required. Profile choice grants no execution, publication or acceptance authority.

## Dependency resolution

- [Dependency Resolution](specifications/DEPENDENCY_RESOLUTION.md) and [machine-readable prerequisite contract](specifications/DEPENDENCY_RESOLUTION.json): 40 planning nodes, 45 scoped fact kinds and explicit all-of/any-of prerequisite groups. Blocked branches retain their obligations without automatically blocking unrelated examinations.
- [Synthetic planning scenarios](fixtures/dependency-resolution/README.md): 10 cases and 15 construction-time truth-table checks. No callable dispatch, receipt resolution or acceptance authority is implemented.

## Planning controller foundation

- [Planning-only controller](controllers/planning/README.md): bounded, digest-bound evaluation of declared prerequisite groups against operation-scoped caller assertions. 20/20 synthetic tests in ordinary and optimized Python. No receipt resolution, automatic dispatch or acceptance.
- Submitted obligations are retained; complete study-profile conservation and independently admitted evidence remain outstanding.

## Study-instance obligation conservation

- [Obligation conservation adapter](controllers/obligation-conservation/README.md): derive the complete twenty-discipline population from the pinned profile matrix and candidate scope; refuse omissions, duplicates, stale scope and mandatory downgrades. 24/24 local synthetic tests per Python mode.
- Scope approval, exclusion evidence, predecessor continuity, stage obligations and planning-controller integration remain outstanding. No execution or acceptance authority is granted.

## Scoped receipt-reference resolution

- [Receipt-reference resolver](controllers/receipt-resolution/README.md): exact catalog membership, context binding, receipt and evidence byte verification; 16/16 local synthetic tests in each Python mode. External trust, factual admission and planner integration remain unverified. No dispatch or acceptance.

## Signed review decision boundary

- [Signed-review verification](controllers/fact-admission/README.md): scoped Ed25519 reviewer decisions against an externally pinned grant and epoch. Twenty synthetic tests passed per Python mode. Actual independent grant custody, evidence truth, receipt-catalog integration and fact admission remain outstanding; no dispatch or acceptance.

## Contradiction reconciliation

- [Contradiction reconciliation](controllers/contradiction-reconciliation/README.md): exact review-population accounting, unchanged Ed25519 verifier composition, missing/withheld/contradictory decision retention, and no majority override. 31/31 synthetic tests per Python mode. External trust custody and actual fact admission remain outstanding; dispatch disabled.

## Begin examining

- [Operational specification](specifications/VISUAL_WORKFLOW.md) and [structured representation](specifications/VISUAL_WORKFLOW.json)
- [Foundational research projection](research/RESEARCH_TRANCHE_01.md)
- [Source registration instrument](instruments/source-registration/README.md)
- [Bounded recovery instrument](instruments/bounded-recovery/README.md)
- [Spatial instruments](instruments/spatial-analysis/README.md)
- [Programming profile](governance/PROGRAMMING_PROFILE.md)

Each instrument has its own implementation, tests and scope. The specification is not an executable visual recognition engine. The examination controller and independent acceptance remain outstanding.

## Qualification and publication

Historical local qualification reported 81 tests per Python mode across the three instrument groups. Those are inherited results, not fresh tests of this transferred revision. The executable implementations and worked study now exist in the repository.

See [publication preparation](documentation/PUBLICATION_PREPARATION.md) for the current release boundary and blockers. The [original project status](PROJECT_STATUS.md), [transfer notes](documentation/TRANSFER_NOTES.md) and transfer manifest remain preserved as historical evidence.

Actual artistic fingerprints and restricted source corpora remain withheld unless expressly released. Worked-study asset admission and public visibility remain separate release gates.

## License and permitted use

**Procedures and tools: MIT. Creative materials and proprietary fingerprints: all rights reserved.**

General analytical methods, original instruments and blank generic templates are permissively licensed for independent use, modification and redistribution, including commercial use. Artwork and source-specific studies remain private-use materials; visual fingerprints are limited to private testing of synthetic derivatives, not original works. Embedded profile notices are retained separately. Redistribution of expressly released protected materials is permitted on the restricted license's terms. See [license scope](LICENSE.md), [MIT](licenses/MIT.txt), [restricted materials](licenses/RESTRICTED-MATERIALS.md) and [rights filter](licenses/RIGHTS_FILTER.json).

The [Graphic Media collection](https://github.com/dastardlyrat/workflows/tree/6296d94a1b9550eea64c4d3ca4135ec75bad6511/graphic-media) remains a separate resource; reuse through qualified adapters.
