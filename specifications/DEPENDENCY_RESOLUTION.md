# Dependency Resolution — candidate planning contract

**Version 0.1. Non-executable research specification. No dispatch, production or acceptance authority.**

This layer connects the [original workflow](VISUAL_WORKFLOW.md), [examination profiles](EXAMINATION_PROFILE_REGISTRY.md), [capabilities](CAPABILITY_REGISTRY.md) and [evidence contract](EVIDENCE_CONTRACT.md). It is new candidate design grounded in those specifications, not a recovered runtime implementation.

## Architecture

```text
        declared purpose + approved scope
                       |
               profile obligations
                       |
       +---------------+----------------+
       |                                |
   examination                      deliverable
    instances                        obligations
       |                                |
       +-------- prerequisite ----------+
                    groups
                       |
         +-------------+--------------+
         |             |              |
     established    unresolved       blocked
         |             |              |
   eligible for     retain work     retain reason
   next review      obligation      and survivors
         |             |              |
         +-------------+--------------+
                       |
             truthful research dossier
                       |
       external acceptance (separate gate)
```

A prerequisite group represents alternative ways of establishing a particular requirement. Every group must be satisfied; a group is satisfied when one applicable alternative is established. This is not a claim that arbitrary contributing capabilities are interchangeable. Select the exact claim and method, then establish its scope, qualification, evidence and effects independently.

## Inventory

| Record | Count |
| --- | ---: |
| Workflow stage planning nodes | 17 |
| Capability planning nodes | 18 |
| Illustrative alternative/claim routes | 4 |
| External acceptance gate | 1 |
| Scoped prerequisite fact kinds | 45 |
| Semantic rules | 10 |

All 17 original stages and 18 capability records are referenced. The [machine-readable contract](DEPENDENCY_RESOLUTION.json) contains the complete group conditions, candidate outputs and limitations. The original seventeen stage descriptions are not rewritten into a compulsory linear schedule.

## Fact and result semantics

| Fact state | Meaning |
| --- | --- |
| ESTABLISHED_WITHIN_SCOPE | Required evidence has established the fact for the exact context |
| UNRESOLVED_REQUIREMENT | Fact not established; more evidence or definition needed |
| BLOCKED_REQUIREMENT | Required operation or evidence unavailable or refused |
| CONTRADICTED_REQUIREMENT | Contrary evidence defeats the claimed prerequisite |

| Planning result | Meaning |
| --- | --- |
| PREREQUISITES_ESTABLISHED | All baseline groups satisfied; eligible for separate next review only |
| PENDING_PREREQUISITES | At least one group unresolved; no fully blocked group |
| BLOCKED_PREREQUISITES | At least one group has only blocked or contradicted alternatives |

Absent facts are unresolved. Contradictions are preserved. All facts must be scoped to an exact source, study generation, method and operation as applicable. Fact names alone are not evidence. A method qualification fact for a manual observation cannot qualify color conversion or a missing adapter.

## Localized dependency routing

```text
                     stored RGBA8 verified
                               |
             +-----------------+------------------+
             |                                    |
    stored-code measurement             managed-color conversion
             |                                    |
     coordinate + region                source/target ICC + RGB
             |                                    |
        contribution                      missing profile?
                                                  |
                                      block affected conversion
```

The stored-channel branch may proceed under its own applicable contract; it cannot claim calibrated color. A missing registration-to-raster adapter similarly blocks dependent materialization, not automatically every human examination. A missing semantic mask producer does not justify treating geometry as recognition.

```text
    candidate descriptive method
                 |
        +--------+---------+
        |                  |
  applicable human    applicable model
    examination         assistance
        |                  |
   observation       candidate annotation
        +--------+---------+
                 |
       claim-specific evidence review
```

The two alternatives are eligible for different evidentiary contributions. A candidate annotation cannot independently satisfy an observation or deterministic measurement requirement that demands stronger evidence. The route is illustrative; the future resolver must bind qualification to each selected alternative individually.

## Stage planning inventory

| Stage | Boundary |
| --- | --- |
| scope_establishment | Scope approval is external; planning may record unresolved scope, never infer approval. |
| source_acquisition | Original preservation is distinct from permission to publish. |
| source_registration | Do not treat metadata as decoded pixel bytes. |
| representation_creation | Output candidates depend on the actual qualified method; stored, display and managed domains are distinct. |
| complete_survey | Manual survey remains possible without automatic recognition. |
| regional_decomposition | A grid or rectangle is not semantic segmentation. |
| parallel_examination | Instantiate each applicable examination separately; require region facts only for region-bound claims. |
| evidence_assembly | Planning/accounting can record blocked or absent evidence. No analytical dispatch or source access inferred. |
| contradiction_review | Accounting for contradictions is not resolving them; independent review separately qualified. |
| reference_comparison | A blocked comparative claim does not invalidate unrelated descriptive evidence. |
| fingerprint_assembly | For a discriminative or comparative fingerprint also require an admitted comparison population and method; no proprietary release. |
| preservation_properties | Record candidate properties and their verification conditions; unknown properties remain unresolved. |
| preservation_packaging | Verification must be independently evidenced; a package or digest alone is not recovery. |
| controlled_reconstruction | Separate derivative; original mutation forbidden. Do not execute without explicit authority. |
| fidelity_examination | Each mandatory property verified separately; failures and unresolved results retained. |
| independent_qualification | Review can conclude blocked, contradicted or inconclusive; output candidate is not automatically established. |
| final_delivery | Deliver a truthful research dossier including blocked work; no acceptance or public-release inference. |

## Semantic rules

### fact scope

Facts are bound to an exact study generation, source or representation identity, operation, method revision and scope as applicable. A matching name in another context cannot satisfy a prerequisite.

### fact state

Use ESTABLISHED_WITHIN_SCOPE, UNRESOLVED_REQUIREMENT, BLOCKED_REQUIREMENT or CONTRADICTED_REQUIREMENT. Omitted facts are unresolved. Duplicate or conflicting declarations require refusal or explicit contradiction; never last-write-wins.

### all any semantics

Every prerequisite group must have at least one established alternative. An established alternative satisfies only that group, not the entire examination. No selected alternative inherits another alternative's authority or qualification.

### route status

All groups established yields PREREQUISITES_ESTABLISHED, not execution or acceptance. A group with no established alternative and at least one unresolved alternative remains PENDING_PREREQUISITES; a group with all alternatives blocked or contradicted is BLOCKED_PREREQUISITES. Any fully blocked group blocks the node. Global source or authority integrity failures override alternatives within the affected scope.

### no automatic fact creation

Output candidates are possible results only. Neither readiness, execution, a receipt name nor a dependency edge can automatically establish an output fact; require attributable evidence and applicable verification.

### conditional overlay

Instantiate profile requirements, claim-specific evidence and stage overlays before selection. This registry supplies baseline conditions only; method qualification and resource admission are operation-specific. Conditional overlays and callable input contracts add requirements, never remove them.

### bounded planning

Future resolver must declare finite graph, maximum nodes, edges, candidate routes, passes and resource budget. Reject unresolved references, cyclic producer dependencies without an admitted external starting fact, and unbounded recursive expansion. No automatic retries or traversal of arbitrary runtime paths.

### local wall propagation

Propagate blocks through actual scoped dependencies, not global method names. Retain unaffected independent routes, prior evidence and obligation identifiers. A shared required prerequisite may legitimately block every dependent route.

### obligation conservation

Record every profile obligation, attempted alternative, unresolved prerequisite, exclusion rationale and superseding scope generation. No block may become NOT_APPLICABLE solely to allow completion.

### acceptance boundary

Delivery of a partial dossier does not require mandatory obligations to be satisfied, but does require truthful accounting and delivery authority. External acceptance requires independently verified mandatory obligations and reviews plus authority. No acceptance flag is emitted by the resolver.

## Synthetic planning examples

The [synthetic fixtures](../fixtures/dependency-resolution/SCENARIOS.json) include 10 scenarios and 15 expected node dispositions. They exercise the abstract all-of/any-of truth table during construction. No instrument or independent reviewer was invoked; every established fact in a fixture is a hypothetical assumption for the specific operation.

| Scenario | Expected dispositions |
| --- | --- |
| Missing ICC profile blocks managed color but not stored codes. | route_managed_color_conversion: BLOCKED_PREREQUISITES; route_stored_channel_measurement: PREREQUISITES_ESTABLISHED |
| Unavailable model method does not block an admitted manual route. | route_descriptive_observation: PREREQUISITES_ESTABLISHED |
| Neither alternative supports the descriptive route. | route_descriptive_observation: BLOCKED_PREREQUISITES |
| No established alternative; one remains unresolved. | route_descriptive_observation: PENDING_PREREQUISITES |
| Source integrity contradiction blocks all affected source-bound routes even with available methods. | route_descriptive_observation: BLOCKED_PREREQUISITES; route_stored_channel_measurement: BLOCKED_PREREQUISITES |
| Registration receipt is not a pixel payload; existing spatial measurement remains pending. | capability_regional_raster_measurement: PENDING_PREREQUISITES; capability_registered_raster_materialization: PREREQUISITES_ESTABLISHED |
| No admitted adapter method binding; cannot declare ready for the missing materializer. | capability_registered_raster_materialization: BLOCKED_PREREQUISITES |
| Dossier can be delivered with authorization even while mandatory acceptance is blocked. | stage_final_delivery: PREREQUISITES_ESTABLISHED; gate_external_acceptance: BLOCKED_PREREQUISITES |
| A reconstruction request does not confer derivative authority. | stage_controlled_reconstruction: BLOCKED_PREREQUISITES |
| No comparison population: discriminative claim blocked, descriptive contribution still eligible. | route_discriminative_style_claim: BLOCKED_PREREQUISITES; route_descriptive_observation: PREREQUISITES_ESTABLISHED |

The fixture that assumes a qualified materialization method is a hypothetical readiness case, not a claim that the missing adapter exists. The separate missing-adapter fixture demonstrates a blocked qualification prerequisite. A later harness must reject forged or mis-scoped qualification receipts, duplicate/conflicting facts and automatic output promotion.

## Remaining implementation obligations

- A study-instance representation with stable obligation identity and revision lineage.
- A scoped fact/receipt resolver with provenance and contradiction handling.
- Exact, method-specific callable bindings and effect boundaries.
- A bounded producer graph and dependency evaluator, with cycle rejection and explicit resource ceilings.
- Registration-to-raster materialization adapter; separate managed-color derivative identity and supplied-mask contracts.
- Independent tests of obligation conservation, alternative admissibility and localized hardwall propagation.

The present contract checks references and finite abstract truth-table cases only. It does not implement the full semantic rules, resolve receipts, prove producer graph acyclicity, establish resource limits, execute instruments or qualify external acceptance. All original and restricted materials remain unchanged.

## Subsequent implementation — planning-only controller

The [planning controller foundation](../controllers/planning/README.md) implements bounded evaluation of already-declared prerequisite groups with scoped caller assertions. 20 synthetic tests passed per Python mode. It does not implement the full dependency contract: independent fact resolution, complete obligation membership, producer traversal, operational binding and acceptance remain outstanding. The original JSON planning contract is retained unchanged as the baseline.
