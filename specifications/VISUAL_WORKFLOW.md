# Visual Workflow — Operational Specification

**Development tranche:** 15  
**Status:** Research draft; non-executable specification  
**Purpose:** Human-assisted visual examination, forensic analysis, artistic fingerprinting, preservation and controlled reconstruction.  
**Publication:** Withheld; local draft only.

## 1. Governing architecture

The product is a workflow, not an autonomous visual recognition engine. Instruments serve the workflow; an unavailable instrument does not necessarily prevent an examination using another qualified method. A human-assisted workflow is valid. Automatic recognition must not be confused with a prerequisite for all visual analysis.

```text
                     VISUAL WORKFLOW
                            |
                   workflow controller
                            |
        +-------------------+-------------------+
        |                   |                   |
  human examination    expert reasoning    instrumentation
        |                   |                   |
        +-------------------+-------------------+
                            |
                     evidence assembly
                            |
                    independent review
                            |
                     visual deliverables
```

Prefer deterministic programs for repeatable measurements, formal reasoning for relationships, qualified interpretive assistance for candidate observations, and human examination where appropriate. Preserve distinctions between observation, calculation, interpretation, proposal, verification and acceptance.

## 2. Master operational flow

Stages identify responsibilities, not a compulsory linear execution order. Profiles select applicable branches; examination stages can recur, operate in parallel, or be omitted with explicit dispositions.

| Stage identifier | Responsibility | Principal output |
|---|---|---|
| scope_establishment | Establish purpose and examination scope | Examination profile and obligations |
| source_acquisition | Acquire and preserve source material | Acquisition record and preserved source |
| source_registration | Register identity and technical properties | Source registration record |
| representation_creation | Establish analytical representations | Registered derivative representations |
| complete_survey | Survey the complete visual work | Initial observations |
| regional_decomposition | Decompose into analytical regions | Region and granularity records |
| parallel_examination | Conduct applicable visual examinations | Evidence-linked observations |
| evidence_assembly | Assemble observations and relationships | Integrated evidence structure |
| contradiction_review | Examine contradictions and uncertainty | Conflict and limitation records |
| reference_comparison | Compare against relevant reference works | Scoped comparative findings |
| fingerprint_assembly | Construct multidimensional fingerprint | Appropriate fingerprint products |
| preservation_properties | Establish significant preservation properties | Preservation requirements |
| preservation_packaging | Construct preservation package | Source, evidence, manifest and lineage |
| controlled_reconstruction | Optionally produce constrained derivative | Separately identified derivative |
| fidelity_examination | Examine derivative against applicable constraints | Fidelity findings |
| independent_qualification | Independently assess required results | Qualification and acceptance dispositions |
| final_delivery | Deliver findings, limitations and unresolved work | Dossier and handoff |

```text
scope -> acquisition -> registration -> representations
   -> survey -> decomposition -> parallel examinations
   -> evidence assembly <-> contradiction review
   -> comparison (when applicable) -> fingerprint (when applicable)
   -> significant properties -> preservation package
   -> optional reconstruction -> fidelity examination
   -> independent qualification -> delivery
```

Preservation begins at acquisition, not at the final packaging stage. Independent qualification applies throughout; the named stage consolidates the required review. Reconstruction and its fidelity examination are not mandatory for a preservation-only profile.

## 3. Examination ingress and profiles

Establish intended result, authority, source boundary, output destination, permitted effects, required examinations and acceptance obligations before consequential work. Select a profile according to purpose rather than available technology.

| Profile | Primary objective |
|---|---|
| descriptive | Comprehensive visual description |
| structural | Construction of represented forms |
| anatomical | Body frame, build and articulation |
| compositional | Organization of visual elements |
| stylistic | Recurring artistic characteristics |
| comparative | Similarities and differences |
| forensic | Evidence-supported findings |
| preservation | Retention of source and significant properties |
| reconstruction | Authorized reproduction or development of a construction |
| comprehensive | All applicable examinations |

The exact required/optional examination set must be selected under the receiving project contract. No profile grants authority by itself.

## 4. Acquisition and preservation

Use existing Data Acquisition methodology and candidate adapters for the source-registration and bounded-recovery prototypes. Register original encoded bytes, accompanying documentation, attribution, reference material and prior analytical records. Preserve original source identity and create independent working representations. Establish a safe fallback before copying where the selected copy contract requires it.

Distinguish original artwork, physical manifestation, photographic or digital reproduction, derivative, generated interpretation and analytical representation. A recovered derivative is not necessarily recovery of the original artwork. Hash correspondence does not establish authorship or permission.

## 5. Analytical representation factory

Candidate representations include native raster, display-oriented raster, color-managed raster, grayscale, quantized tone, edge response, traced contour, binary or semantic mask, landmark overlay, directional field, fixed/adaptive spatial grid and localized magnification. Record source identity, coordinate frame, transformation, method, parameters and limitations for each. A derivative does not supersede the source. A filter response is not an independently recognized contour; an inferred mask is not an observed anatomical boundary.

## 6. Granularity and decomposition

| Resolution | Analytical target |
|---|---|
| Collection | Relationships between works |
| Complete artwork | Overall artistic expression |
| Composition | Major visual arrangements |
| Subjects | Represented entities and objects |
| Structural assemblies | Anatomy, clothing and equipment |
| Local components | Individual forms and relationships |
| Surface construction | Texture, material depiction and shading |
| Visual marks | Lines, strokes, points and edges |
| Raster samples | Pixels and encoded measurements |

Decompose downward; examine constituents; establish relationships; construct descriptive assemblies; synthesize upward. Permit overlapping decompositions and alternative interpretations. Do not impose a single exclusive segmentation tree.

## 7. Parallel examination matrix

| Examination identifier | Principal output |
|---|---|
| visual_lexical_analysis | Descriptor compendium |
| visual_grammar | Relationships and constructions |
| composition_analysis | Spatial hierarchy and organization |
| anatomy_analysis | Framework, proportions and articulation |
| morphology_analysis | Generalized forms and assemblies |
| gesture_analysis | Directional movement and posture |
| chromatic_analysis | Color distributions and relationships |
| tonal_analysis | Values, contrast and modeling |
| surface_analysis | Texture and material depiction |
| execution_analysis | Visible marks and rendering characteristics |
| rhythm_analysis | Repetition and variation |
| cadence_analysis | Progression of visual emphasis |
| meter_analysis | Recurring spatial intervals |
| perspective_analysis | Projective organization |
| negative_space_analysis | Unoccupied spatial relationships |
| iconographic_analysis | Represented subjects and motifs |
| narrative_analysis | Relationships between depicted events |
| technical_forensics | Encoded and processing evidence |
| mathematical_analysis | Repeatable measurements |
| preservation_analysis | Significant properties and vulnerabilities |

## 8. Examination microflow and capability routing

```text
receive examination request
  -> establish target region
  -> select applicable method
  -> check prerequisites
       |-- available: perform examination
       |-- unavailable: consider valid alternative
       |       |-- available: perform alternative
       |       +-- unavailable: record unresolved limitation
       +-- integrity/authority violation: withhold affected operation
  -> record observations
  -> associate evidence
  -> examine contradictions
  -> qualify supported findings
  -> return result and outstanding obligations
```

| Capability | Role |
|---|---|
| Deterministic program | Repeatable calculations and transformations |
| Formal reasoning engine | Relationships and logical constraints |
| Expert system | Established recognition and decision contracts |
| Language model | Descriptive synthesis and interpretive assistance |
| Visual model | Candidate visual observations and annotations |
| Human analyst | Examination, interpretation and correction |
| Independent reviewer | Evidence and acceptance assessment |

An alternative must satisfy the actual claim requirements. Manual tracing may substitute for automatic contour extraction in a descriptive study, but must be recorded as manual tracing. Model interpretations cannot be reported as deterministic measurements.

## 9. Recursive examination

Observations may generate follow-up requests. An apparently asymmetric shoulder silhouette can trigger examination of underlying body frame, equipment, viewpoint and occlusion, followed by comparison with corresponding views. Record competing supported explanations or unresolved state rather than selecting a cause without evidence.

Every recursive request requires its parent, purpose, applicable method, resource allowance and stopping condition. Account for lifetime creation, active occupancy, depth, retries, waiting, retained resources and cleanup under the selected budget contract. No unlimited recursion or automatic authority escalation.

## 10. Visual expression compendium

| Field | Responsibility |
|---|---|
| concept_identifier | Recognized visual concept |
| preferred_descriptor | Human-readable terminology |
| source_reference | Source artifact identity |
| region_reference | Applicable image region |
| observation_method | Examination method |
| recognition_state | Evidentiary disposition |
| descriptive_properties | Applicable visual characteristics |
| measured_properties | Qualified numerical observations |
| related_constructions | Structural and perceptual relations |
| evidence_references | Supporting material |
| contradictory_evidence | Conflicting observations |
| interpretive_limits | Constraints on the finding |

Include ordinary, exceptional, recurring and ambiguous characteristics. Do not discard features merely because their stylistic significance has not been established. Separate recognition of appearance from verified production technique.

## 11. Comparative examination

Compare within a region, between regions, subjects, views, related designs, individual artworks, collections and artistic traditions as applicable. Select the comparison method by purpose.

| Purpose | Required distinctions |
|---|---|
| Exact duplication | Byte and raster identity |
| Same-view fidelity | Framing, geometry and significant details |
| Multiview correspondence | Viewpoint and shared design |
| Anatomical comparison | Corresponding body structures |
| Compositional comparison | Spatial arrangements |
| Stylistic comparison | Recurrence beyond subject identity |
| Forensic comparison | Evidence quality and suitable controls |

Kondar and African Grey studies are candidate precedents for distinct comparison branches. Related design variants must not inflate independent evidence. A missing comparison population limits distinctiveness claims, not the construction of descriptive records.

## 12. Fingerprint assembly

The fingerprint is an accumulated knowledge product, not a single instrument output. Preserve evidence and separate lexical characteristics, grammar, composition, anatomy, morphology, color and tone, line and contour, material depiction, texture and execution, rhythm and cadence, and comparative evidence.

| Product | Scope |
|---|---|
| Individual fingerprint | One visual artifact |
| Design fingerprint | Recurring subject or design construction |
| Collection fingerprint | Shared characteristics across a collection |
| Stylistic fingerprint | Cross-work consistency and evaluated specificity |

For P.L.S.SYN.01, descriptive individual and collection fingerprints can proceed without a discriminative stylistic fingerprint. Do not claim authorship or specificity from prevalence alone. Preserve the existing fingerprint and record any subsequent version separately.

## 13. Preservation and controlled reconstruction

```text
qualified observations -> significant properties
                               |
                 +-------------+-------------+
                 |                           |
             preservation                reconstruction
             exact source                declared intent
             evidence                    locked properties
             lineage                     permitted changes
             recovery                    separate derivative
                 |                           |
                 |                      fidelity review
                 +-------------+-------------+
                               |
                      independent review
```

Preservation retains original material and knowledge about it. Reconstruction consumes selected knowledge under explicit constraints. Compare at corresponding levels of granularity and use noncompensatory criteria for mandatory locked features. A high aggregate similarity cannot override an unauthorized alteration. Recovery does not confer permission to reinstate, replace or publish.

## 14. Workflow state and sentinel handling

The following markers are drawn from the previously examined Mill Factory working registry; they are candidate local mappings, not newly canonized universal doctrine.

| Marker | Workflow meaning |
|---|---|
| `PENDING_DEFINITION` | Required examination definition is missing or unaccepted |
| `UNKNOWN` | Evidence does not establish a result |
| `NOT_APPLICABLE` | Examination does not apply in scope |
| `BLOCKED` | Required capability or authority unavailable |
| `INTEGRITY_FAILURE` | Integrity failure; quarantine affected work |
| `OWNERSHIP_AMBIGUOUS` | Withhold affected mutation or transition |
| `BUDGET_EXHAUSTED` | Stop affected autonomous execution |
| `TERMINAL_FINISHED` | Declared completion conditions satisfied |
| `TERMINAL_PROBLEM` | Run cannot safely continue within scope |
| `__CANNOT_NULL__` | Declared boundary requires resolution or refusal |

Internal JSON in this draft uses no native null. Preserve legitimate zero, false, empty strings, empty collections and omissions where field contracts permit. Do not silently coerce sentinel values or invent unknown values. Historical doctrine markers `__NULL_BY_PROXY__`, `__NULL_LIKE__`, `__ZERO_NON_NULL__`, `__MUST_NULL__`, and `__CANNOT_NULL__` retain their original profile-dependent semantics; the native-null endpoint qualification of `__MUST_NULL__` is not erased. No such endpoint is authorized by this specification.

The actual field encoding, collisions, boundary transitions and required JSON survivor must be selected before dependent implementation. The surrounding system owns exception handling. Assess survivor availability, catch occurrence and response compliance separately. No automatic rollback or continuation is implied.

## 15. Softwall and hardwall routing

| Encountered condition | Disposition |
|---|---|
| Automatic recognition unavailable | Manual or assisted examination |
| Segmentation uncertain | Retain candidate annotations |
| Missing color profile | Continue stored-channel analysis; withhold calibrated claim |
| Missing anatomical view | Retain view-specific observations |
| Missing comparison corpus | Descriptive fingerprint only |
| Insufficient resolution | Restrict granularity |
| Instrument unavailable | Select another applicable method |
| Interpretation unresolved | Preserve competing explanations |
| Source integrity failure | Quarantine affected source branch |
| Required authority unavailable | Withhold affected operation |
| Mandatory acceptance failure | Withhold acceptance |
| Resource budget exhausted | Stop affected execution |

A softwall changes available methods; a hardwall prohibits dependent operations or claims. Continue independent branches only when their prerequisites remain valid. Manual intervention does not waive a hardwall.

## 16. Deliverable organization

```text
visual-study/
|-- examination-scope/
|-- acquisition-records/
|-- preserved-sources/
|-- technical-registration/
|-- analytical-representations/
|-- raster-atlas/
|-- visual-compendium/
|-- structural-decomposition/
|-- anatomical-examination/
|-- morphological-examination/
|-- compositional-examination/
|-- chromatic-examination/
|-- execution-examination/
|-- relational-graphs/
|-- mathematical-measurements/
|-- comparative-examination/
|-- forensic-findings/
|-- visual-fingerprints/
|-- preservation-properties/
|-- reconstruction-constraints/
|-- reconstruction-derivatives/
|-- fidelity-examination/
|-- uncertainty-register/
|-- qualification-records/
|-- workflow-history/
+-- final-report/
```

Create applicable deliverables; account explicitly for omitted and blocked branches. This is an illustrative organization, not a requirement to create empty directories.

## 17. Controller responsibilities

Scope selection; dependency resolution; capability selection; bounded dispatch; state preservation; evidence registration; recursive examination; softwall routing; hardwall enforcement; result integration; completion assessment; handoff. The controller needs to understand how to request, execute, record and qualify examinations, not every discipline's substantive semantics.

## 18. Completion contract

Completion requires accounting for the examination scope, retaining source identities, completing required preservation, accounting for applicable examinations, linking observations to evidence, retaining contradictions, disclosing limitations, satisfying required qualification, registering deliverables and identifying outstanding obligations. Unresolved questions may be acceptable research results when resolution is not a mandatory condition. A mandatory blocked obligation prevents acceptance. Report execution outcome and acceptance separately.

## 19. Current development status

Foundational research and operational flow are specified. Source registration, bounded recovery and spatial instruments were previously reported locally qualified in tranches 12–14; no runtime requalification is performed by this artifact. Color-managed analysis remains restricted to supported profiled material; semantic segmentation remains unqualified, but manual examination is available as a workflow route. Controller implementation, integrated workflow qualification, independent acceptance and actual profile bindings remain pending.

## 20. Development sequence and handoff

```text
workflow specification
    -> examination contracts
    -> capability registry
    -> dependency graph
    -> workflow controller
    -> manual examination adapter
    -> instrument adapters
    -> evidence assembly
    -> report and dossier generation
    -> end-to-end qualification
```

Next target: Master Examination Contract Registry and Workflow Controller. Do not halt the entire workflow for missing automated recognition. Replace manual operations progressively only when the replacement is qualified against the corresponding contract.

### Governing programming constraints

All newly authored identifiers and contractions must be descriptive and at least five characters. Retain mandated external identifiers at compatibility boundaries. Initialize variables to known states; bound iterations; preserve originals and separate working copies; establish safe fallback before copying where required. Use field-specific sentinel contracts, safe fall-through, explicit authority, and independent verification. Keep proposed design, actual implementation, observed outcome and acceptance distinct. No posting or publication on the user's behalf.

### Source and status notes

This artifact consolidates the preceding tranche 15 operational specification into portable Markdown. The machine companion is a newly structured, inert representation of that specification, not an executable workflow or a validated controller schema. Stage identifiers and output labels are editorial additions; profile bindings, resource limits, field-level sentinel encoding and detailed dependency predicates remain unselected. No external research or runtime qualification was performed for this packaging step.

Previously inspected reference revisions (not re-fetched in this packaging step):

- [Programming doctrine, human edition](https://github.com/alia-june/ethical-and-intellectual-theory/blob/7cdbca9815e6823e47012203435b202e657cd855/programming-doctrine/HUMAN_DOCTRINE.md)
- [Programming doctrine, machine edition](https://github.com/alia-june/ethical-and-intellectual-theory/blob/7cdbca9815e6823e47012203435b202e657cd855/programming-doctrine/DOCTRINE.json)
- [Programming Verification Invariants](https://github.com/alia-june/ethical-and-intellectual-theory/blob/7cdbca9815e6823e47012203435b202e657cd855/blue-prints/gates/gate-0/PROGRAMMING_INVARIANTS.md)
- [Mill Factory working sentinel registry](https://github.com/alia-june/xOSG-prototype/blob/0e76a71299c488998e2caead90da0a1f51c5cca5/mill-factory/templates/SENTINEL_REGISTRY.json)
- [Dastardlyrat Workflows](https://github.com/dastardlyrat/workflows/tree/6296d94a1b9550eea64c4d3ca4135ec75bad6511)

No repository or source artwork has been modified. This draft grants no execution, release or production authority.
