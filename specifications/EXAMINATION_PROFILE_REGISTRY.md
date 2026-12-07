# Examination Profile Registry — candidate research specification

**Version 0.1 — non-executable, provisional bindings. No authority granted.**

The ten examination purposes are retained from the [original operational specification](VISUAL_WORKFLOW.md). The [machine-readable profile registry](EXAMINATION_PROFILE_REGISTRY.json) supplies proposed default obligations for all twenty [examination disciplines](EXAMINATION_CONTRACT_REGISTRY.md). This is newly authored, source-grounded design, not recovered canonical assignments or executable policy.

## Purpose, scope and obligations

```text
         declared purpose + authorized source
                          |
                   select profile
                          |
                  establish actual scope
                          |
             +------------+------------+
             |            |            |
         mandatory     optional    not applicable
             |            |            |
        fulfill or     perform or   justify scope
        retain block   account for  exclusion
             |            |            |
             +------------+------------+
                          |
                 conservation check
                          |
                  evidence and review
                          |
                 external acceptance
```

The registry is not a fixed linear workflow. A profile is an initial research obligation selection, not a capability list. It is independent of which instruments happen to be available. A source-specific profile instance must be recorded and independently reviewed before consequential execution.

## Original profiles and candidate default coverage

| Profile | Purpose | Mandatory | Optional | Default exclusions |
| --- | --- | ---: | ---: | ---: |
| descriptive | Comprehensive visual description | 10 | 10 | 0 |
| structural | Construction of represented forms | 9 | 9 | 2 |
| anatomical | Body frame, build and articulation | 9 | 6 | 5 |
| compositional | Organization of visual elements | 13 | 7 | 0 |
| stylistic | Recurring artistic characteristics | 15 | 5 | 0 |
| comparative | Similarities and differences | 3 | 17 | 0 |
| forensic | Evidence-supported findings | 3 | 17 | 0 |
| preservation | Retention of source and significant properties | 2 | 16 | 2 |
| reconstruction | Authorized reproduction or development of a construction | 3 | 17 | 0 |
| comprehensive | All applicable examinations | 20 | 0 | 0 |

The counts describe proposed defaults, not performed examinations. All 200 profile/discipline pairs are represented. The comprehensive profile starts with every discipline mandatory subject to a justified applicability assessment; it does not authorize every operation.

## Full candidate binding matrix

M = mandatory by default; O = optional by default; N = proposed exclusion for the narrow default purpose. N is not a universal inapplicability determination. Every binding, including N, needs review in the actual study.

| Examination | descriptive | structural | anatomical | compositional | stylistic | comparative | forensic | preservation | reconstruction | comprehensive |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| visual_lexical_analysis | M | M | M | M | M | O | O | O | O | M |
| visual_grammar | M | M | M | M | M | O | O | O | O | M |
| composition_analysis | M | M | O | M | M | O | O | O | O | M |
| anatomy_analysis | O | O | M | O | O | O | O | O | O | M |
| morphology_analysis | O | M | M | O | M | O | O | O | O | M |
| gesture_analysis | O | O | M | O | O | O | O | O | O | M |
| chromatic_analysis | M | O | O | M | M | O | O | O | O | M |
| tonal_analysis | M | O | O | M | M | O | O | O | O | M |
| surface_analysis | M | O | O | O | M | O | O | O | O | M |
| execution_analysis | M | O | O | O | M | O | O | O | O | M |
| rhythm_analysis | O | O | N | M | M | O | O | O | O | M |
| cadence_analysis | O | O | N | M | M | O | O | O | O | M |
| meter_analysis | O | O | N | M | M | O | O | O | O | M |
| perspective_analysis | O | M | M | M | O | O | O | O | O | M |
| negative_space_analysis | M | M | O | M | M | O | O | O | O | M |
| iconographic_analysis | O | N | N | O | O | O | O | N | O | M |
| narrative_analysis | O | N | N | O | O | O | O | N | O | M |
| technical_forensics | M | M | M | M | M | M | M | M | M | M |
| mathematical_analysis | O | M | M | M | M | M | M | O | M | M |
| preservation_analysis | M | M | M | M | M | M | M | M | M | M |

## Scope contracts

### descriptive

A complete visible description within declared granularity; contextual or specialized interpretations are optional. Record visible properties and unknowns without inventing recognition.

**Claim boundary:** No identification or authenticity claim.

### structural

Construction, assemblies and relationships of represented forms, with explicit geometry and occlusion limits.

**Claim boundary:** No unique hidden structure inferred from appearance.

### anatomical

Visible body frame, build, landmarks, articulation, viewpoint and occlusion. Establish that the target has relevant anatomy before selecting this profile.

**Claim boundary:** No body-frame inference from equipment silhouette; missing views remain limitations.

### compositional

Spatial hierarchy, emphasis, relationships, arrangement and visual intervals within the declared composition.

**Claim boundary:** No intended geometry or viewer response established merely by numerical resemblance.

### stylistic

Document recurring features in admitted works; distinguish recurrence, shared subject matter, rendering medium and independently evaluated specificity.

**Claim boundary:** Without a comparison population only descriptive findings are admissible; no discriminative signature or attribution.

### comparative

Compare declared properties across admitted works, views or derivatives using common definitions and coordinate conventions where relevant. Select at least one property-specific discipline as mandatory at scope establishment.

**Claim boundary:** Do not compare unmatched representations or conflate related variants with independent samples.

### forensic

Answer an explicit evidence question; promote every discipline necessary to support the particular forensic claim to mandatory before examination.

**Claim boundary:** Technical identity, content analysis, authenticity and rights are distinct; no unqualified forensic claim.

### preservation

Preserve exact encoded source and declared significant properties; promote all disciplines necessary for those properties. Verify recovery when required by the declared preservation contract.

**Claim boundary:** Retention of a hash or a decoded raster is not recovery of the original encoded artifact.

### reconstruction

Construct a separate authorized derivative from declared locked and permitted properties. Promote the disciplines needed for each property and its fidelity examination.

**Claim boundary:** No source replacement or unauthorized generation; aggregate similarity cannot compensate for alteration of a mandatory locked feature.

### comprehensive

Account for every discipline at a relevant granularity. Establish applicability for each; preserve justified exclusions and blocked obligations.

**Claim boundary:** All applicable examinations, not all possible operations; optional derivative creation never becomes authorized by selection.

## Cross-profile obligations

### scope establishment

Freeze declared purpose, claim class, source population, authorized effects, granularity, significant properties, and required acceptance before dispatch. Selecting a profile grants no authority.

### applicability resolution

Resolve every one of the twenty disciplines in the study-specific profile instance. A default NOT_APPLICABLE is a proposed scope exclusion, not a finding about a source. Every exclusion requires a source- and purpose-specific reason.

### mandatory promotion

Promote every discipline required by an explicit claim, a locked reconstruction property, a significant preservation property, or an independently imposed obligation. Optional does not mean omittable when a claim depends on the discipline.

### blocked not inapplicable

Missing capability, view, comparison material, profile, budget or authority is not evidence of inapplicability. Retain the mandatory obligation as blocked or pending; narrow the claim only through an explicitly revised scope.

### scope revision

Keep original profile instance and obligation record. A revised scope is a separate attributable generation with reason and predecessor identity. No silent weakening of required examinations.

### capability selection

Each admitted examination selects a method from an applicable, qualified binding; a candidate route alone is not qualification. Manual alternatives must support the actual claim. Record method, evidence and remaining prerequisites.

### obligation conservation

Every examination has exactly one requirement disposition in a profile instance. Optional examinations retain performed, deferred, blocked or excluded disposition; nonapplicable ones retain a reason. Preserve contradictory findings.

### composition

Combine multiple purposes by retaining the strongest applicable obligations, with mandatory taking precedence over optional. Conflicting scope or authority is not resolved by union; withhold the affected action until reviewed.

### acceptance separation

Execution outcome, evidentiary sufficiency, required independent review and externally governed acceptance are distinct. Mandatory blocked obligations prevent acceptance. Research may deliver unresolved findings with disclosed limitations.

### no implicit generation

Neither comprehensive nor reconstruction profile permits source modification, external provider invocation, publication or derivative production without separately established authority.

## Stage obligations are not examination disciplines

A profile may require a deliverable or a stage beyond a discipline selection. These conditional overlays do not turn the original seventeen editorial stages into a sequential execution plan.

| Stage | Candidate obligation | Boundary |
| --- | --- | --- |
| reference_comparison | comparative: MANDATORY_FOR_DECLARED_COMPARISON; stylistic: MANDATORY_FOR_DISCRIMINATIVE_OR_COMPARATIVE_STYLE_CLAIM | No reference material means comparison is blocked, not successfully omitted. Descriptive style findings may be retained separately. |
| fingerprint_assembly | stylistic, comprehensive: CONDITIONAL_ON_DECLARED_FINGERPRINT_DELIVERABLE | No profile selects proprietary release. Descriptive fingerprints and discriminative claims require different evidence. |
| preservation_packaging | preservation: MANDATORY_FOR_DECLARED_PRESERVATION_DELIVERABLE | Preserving original source is a cross-profile obligation; a preservation package has additional declared requirements. |
| controlled_reconstruction | reconstruction: MANDATORY_ONLY_FOR_SEPARATELY_AUTHORIZED_DERIVATIVE_DELIVERABLE | Withhold execution without explicit generation authority and constraints; no substitution for source. |
| fidelity_examination | reconstruction: MANDATORY_FOR_PRODUCED_DERIVATIVE | Check locked properties individually; unavailable required evidence prevents acceptance. |
| independent_qualification | descriptive, structural, anatomical, compositional, stylistic, comparative, forensic, preservation, reconstruction, comprehensive: REVIEW_OBLIGATIONS_REQUIRED_FOR_ACCEPTANCE | Independence remains external; this registry grants no acceptance authority. |

## Examples of correct routing

| Situation | Required disposition |
| --- | --- |
| Anatomy is a mandatory examination; a rear view is missing | Retain visible front-view evidence; record unresolved rear-view obligation if required. Do not silently mark anatomy inapplicable. |
| Color profile unavailable | Continue stored-channel measurements when admissible; block calibrated-color claim. |
| Preservation-only purpose with no authorized reconstruction | Preserve original bytes and required properties; no derivative creation. |
| Stylistic description with no comparison population | Retain descriptive findings; block discriminative or comparative signature claim. |
| Comparative profile with no declared property | Scope is incomplete; require at least one property-specific discipline to be selected as mandatory. |
| Reconstruction with a locked anatomical property | Promote anatomy to mandatory, independently assess fidelity, and withhold acceptance if the property cannot be verified. |
| Comprehensive examination of an abstract nonfigurative source | Anatomy may be excluded only with an explicit source- and purpose-specific reason; a missing anatomical recognition instrument is not that reason. |

These are illustrative candidate scenarios, not tested workflow executions.

## Qualification and next work

Construction checked the ten original profile identifiers and twenty original examination identifiers; every profile contains exactly twenty unique bindings and every discipline resolves to an existing capability-route record. All six stage overlays resolve to original stage identifiers. The registry contains no qualified callable binding, resource budget, executable instance evaluator or independent acceptance mechanism.

The [Capability Registry](CAPABILITY_REGISTRY.md) and [Evidence Contract](EVIDENCE_CONTRACT.md) remain separate. Next: define dependency resolution, instance conservation, candidate routes and scoped hardwall propagation. Only then qualify adapters, controller, verification harness and adversarial controls.

## Subsequent implementation — discipline obligation conservation

The [obligation conservation adapter](../controllers/obligation-conservation/README.md) implements an exact twenty-discipline membership check, strongest-default composition, explicit promotions, and stable candidate obligation identities. Local synthetic tests passed 24/24 per Python mode against a projection verified against all 200 binding values. The candidate is intentionally stricter about mandatory exclusion than the conceptual profile: all mandatory exclusion requests are withheld pending separately reviewed scope revision. Scope evidence, stage obligations, predecessor continuity and planner integration are not qualified. The original JSON registry remains unchanged.
