# Master Examination Contract Registry — research candidate

This companion to the [operational specification](VISUAL_WORKFLOW.md) makes the examination responsibilities individually inspectable. The [machine-readable registry](EXAMINATION_CONTRACT_REGISTRY.json) is inert data, not a controller, executable schema, authorization mechanism or independent acceptance receipt. The examination identifiers and principal outputs are transcribed from section 7 of the operational specification; evidence requirements and claim boundaries are editorial candidate elaborations of the existing research, not newly adopted doctrine.

## Scope and composition

A study begins with an explicit examination purpose, authorized source, scope and preservation obligation. The controller eventually selects an appropriate profile, identifies applicable examinations, resolves qualified capabilities and records outstanding obligations. Examination disciplines are not mandatory execution steps in a fixed order.

```text
       preserved source + examination purpose
                         |
                  profile selection
                         |
                  contract selection
                         |
            +------------+------------+
            |            |            |
         manual      deterministic   assisted
       examination    measurement    interpretation
            |            |            |
            +------------+------------+
                         |
               evidence-linked findings
                         |
              independent review / refusal
                         |
             dossier and remaining obligations
```

An examination may use multiple methods. An available method is not necessarily an admissible substitute: it must support the precise claim being made. Automatic recognition is not mandatory. Manual annotation is valid when its origin, limitations and evidence are explicit. Models may assist description but cannot establish deterministic measurement by assertion.

## Examination coverage

| Examination | Principal output | Evidentiary limitation |
| --- | --- | --- |
| visual_lexical_analysis | Descriptor compendium | Do not infer production technique from appearance. |
| visual_grammar | Relationships and constructions | A relationship candidate is not automatically an established meaning. |
| composition_analysis | Spatial hierarchy and organization | A preferred compositional grid does not establish intentional use. |
| anatomy_analysis | Framework, proportions and articulation | Do not equate clothing or armor silhouette with underlying body structure. |
| morphology_analysis | Generalized forms and assemblies | Inferred or hidden components remain hypotheses. |
| gesture_analysis | Directional movement and posture | Implied motion or weight is interpretation, not directly measured motion. |
| chromatic_analysis | Color distributions and relationships | Stored channel values are not calibrated color without an applicable transform. |
| tonal_analysis | Values, contrast and modeling | Image tone does not uniquely identify lighting or material. |
| surface_analysis | Texture and material depiction | Depicted material and physical substrate require separate evidence. |
| execution_analysis | Visible marks and rendering characteristics | Do not claim actual artist tools or stroke order from visual appearance alone. |
| rhythm_analysis | Repetition and variation | Repeated subject geometry does not establish a stylistic signature. |
| cadence_analysis | Progression of visual emphasis | No universal viewing order or perceptual effect is assumed. |
| meter_analysis | Recurring spatial intervals | Spatial periodicity is not evidence of deliberate mathematical construction. |
| perspective_analysis | Projective organization | A single view does not establish unique three-dimensional geometry. |
| negative_space_analysis | Unoccupied spatial relationships | A threshold mask is not a qualified semantic segmentation. |
| iconographic_analysis | Represented subjects and motifs | Recognition does not establish cultural or intentional meaning. |
| narrative_analysis | Relationships between depicted events | Do not manufacture events or assign undocumented intentions. |
| technical_forensics | Encoded and processing evidence | Hashes do not establish artistic authenticity, authorship or permission. |
| mathematical_analysis | Repeatable measurements | Specify numerical tolerance and controls before drawing comparative conclusions. |
| preservation_analysis | Significant properties and vulnerabilities | A retained digest is not proof of recoverability. |

## Capability boundary

Existing source-registration and bounded-recovery prototypes support evidence custody and recoverability. Spatial instruments provide coordinate, raster, color-representation and mask-geometry primitives. They do not automatically satisfy complete composition, anatomy, grammar, stylistic or forensic examination contracts. The existence of a prototype or historical test record does not establish a qualified binding to a particular contract.

A future capability binding must specify the exact method and version, input representation, coordinate convention, permissible side effects, required observations, resource limits, failure handling, output schema and independent verification method. A profile binding must separately establish whether the examination is mandatory, optional or inapplicable. Both bindings remain outstanding.

## Evidence and qualification

Keep source facts, measurements, manual annotations, interpretation, generated candidates, independent verification and acceptance separately recorded. Retain competing interpretations and explicit unresolved states. Preserve originals and earlier examination generations. An ordinary zero or empty result is not an unknown result.

Qualify each selected capability before using it to satisfy a mandatory obligation. Check coordinate correspondence, source identity, region coverage, independent measurement or observation, applicable tolerances, preservation and resource limits. Exercise negative controls: mismatched source identity, invalid coordinate frame, missing prerequisites, fabricated evidence, conflicting results and unqualified method substitution. These are proposed test requirements, not executed tests.

Missing automatic recognition, incomplete view coverage or an unavailable method may permit a qualified alternative or a narrower finding. Source-integrity failure or absent authority withholds the affected operation. Do not silently omit a mandatory examination and report completion.

## Development disposition

All twenty examination disciplines have candidate evidence and claim-boundary descriptions. No profile bindings, callable bindings, controller, harness or independent qualification are implemented by this document. Next: choose field-level contracts and capabilities, then qualify the registry and the controller separately. Historical specifications and receipts remain unchanged.

References: [Foundational research](../research/RESEARCH_TRANCHE_01.md), [operational specification](VISUAL_WORKFLOW.md), [programming profile](../governance/PROGRAMMING_PROFILE.md).
