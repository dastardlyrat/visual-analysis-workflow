# Visual Capability Registry — candidate research specification

**Version 0.1. Non-executable. No dispatch or authority granted.**

The [examination registry](EXAMINATION_CONTRACT_REGISTRY.md) defines responsibilities; the [evidence contracts](EVIDENCE_CONTRACT.md) define claim representation. This registry identifies which capabilities could contribute to those responsibilities without implying that an available function completes an examination.

## Capability topology

```text
    EXAMINATION CONTRACT                     EVIDENCE CONTRACT
              |                                     |
              +---------- capability routing -------+
                                 |
           +---------------------+----------------------+
           |                     |                      |
   existing instruments    human examination     reasoning / expert /
   (deterministic)          (declared method)      model assistance
           |                     |                      |
           +------- qualified adapters (pending) -------+
                                 |
                         evidence contribution
                                 |
                    independently governed review
```

The registry identifies 11 deterministic capability groups in six inspected Python modules, 6 declared method classes and 1 missing adapter. Existing implementation is not current qualification. No callable binding is active.

## Existing deterministic capabilities

| Capability | Entry points (observed) | Contribution | Boundary |
| --- | --- | --- | --- |
| [Encoded and raster identity registration](../instruments/source-registration/source_registration.py) | `execute_registration` | Registration receipt with encoded identity, raster descriptor, pixel digest, geometry-bound raster object digest, orientation and profile observations; exact original input objects. | Single-frame PNG/JPEG; stored-order RGBA8 without ICC or EXIF transformation. Decoded raster bytes are not returned. No authenticity, independent attestation or durable custody. |
| [Bounded payload identity recovery](../instruments/bounded-recovery/bounded_recovery.py) | `execute_recovery` | Receipt, original request/archive objects and verified payload bytes or explicit BLOCKED state. | Expected identity is not independently authenticated by the function. No reinstatement, crash durability, independent readback or general archive ingestion. |
| [Coordinate frames and geometry](../instruments/spatial-analysis/coordinate_registry.py) | `validate_dimensions`, `validate_point`, `validate_box`, `display_dimensions`, `transform_point`, `inverse_point`, `transform_box`, `regular_grid`, `landmark_angle` | Validated coordinate geometry, orthogonal orientation mappings, regular regions and angle calculations. | Geometry does not establish semantic recognition, source identity, view registration or artist intention; angle is unsigned geometric angle between supplied vectors. |
| [Analyst-supplied landmark registration](../instruments/spatial-analysis/coordinate_registry.py) | `register_landmarks` | Validated and uniquely identified landmark records with point within declared region; recognition remains NOT_EVALUATED. | No landmark detection, anatomy verification or automatic labeling. |
| [Geometry-bound raster verification](../instruments/spatial-analysis/coordinate_registry.py) | `verify_raster` | Validated dimensions after descriptor, payload length and domain-separated object digest comparison. | Does not decode source or independently establish expected identity. Plain pixel digest cannot replace geometry-bound object digest. |
| [Stored-channel regional and grid measurement](../instruments/spatial-analysis/raster_measurements.py) | `execute_measurement`, `measure_regions` | Pixel count, channel sums, means and extrema for each rectangle; stored codes uncomposited. | No calibrated color, semantic recognition, physical area, global resource isolation or durable survival. |
| [Stored-channel point sampling](../instruments/spatial-analysis/raster_measurements.py) | `measure_points` | Exact four-channel sample values at validated points. | Samples are stored codes, not calibrated optical or perceptual values. |
| [Explicit ICC profile inspection](../instruments/spatial-analysis/raster_measurements.py) | `color_profile_probe` | Profile parsing receipt and profile name, or explicit blocked result. | Parsing and name extraction do not establish profile validity for a source, calibration accuracy or hostile-parser isolation. |
| [Explicit managed-color derivative](../instruments/spatial-analysis/color_representation.py) | `convert_registered_color` | Separate converted RGBA8 payload and conversion receipt, relative colorimetric intent, flags zero, preserved alpha. | Missing source profile blocks operation; no implicit assignment, calibrated display or optical validation. Returned pixel digest is not a registered derivative object identity. |
| [Supplied binary mask geometry](../instruments/spatial-analysis/mask_geometry.py) | `verify_mask`, `measure_mask` | Foreground area in pixels, four-neighbor boundary pixel count, component sizes/count and recognition state NOT_EVALUATED. | Not contour length or semantic segmentation; mask meaning is externally established. |
| [Registered supplied-mask comparison](../instruments/spatial-analysis/mask_geometry.py) | `compare_masks` | Intersection and union counts; intersection-over-union or NOT_APPLICABLE for empty union. | Equal dimensions do not establish coordinate registration; overlap is not semantic or stylistic fidelity. |

The detailed [JSON registry](CAPABILITY_REGISTRY.json) includes required input conditions, resource limits and side-effect boundaries. These are static inspections of the pinned parent revision `1a317ab1c07f20d53337b4ddfaec16cc6f1963c8`, not fresh Python execution. The historical test-group receipts reported 23, 26 and 32 tests per execution mode for registration, recovery and spatial instruments respectively; none establishes qualified composition or complete examination coverage.

### Critical composition gap

```text
 encoded source + request
            |
     execute_registration
            |
    receipt + preserved inputs
            |
   [missing materialization adapter]
            |
 exact RGBA8 + descriptor + expected object digest
            |
     verify_raster / spatial instruments
```

The registration API computes the decoded raster digest and geometry-bound object digest but returns metadata and original inputs, not the pixel payload. A future adapter must reproduce the exact pinned decode policy, independently verify both digest domains, and preserve the encoded original. It must not infer raster bytes from a receipt or substitute an EXIF-oriented or color-managed derivative.

The converted-color API likewise returns a new pixel payload and plain digest, not a qualified geometry-bound object identity for its new representation. The stored-order decoding descriptor cannot be reused for converted data. Supplied-mask instruments do not supply semantic segmentation. These are explicit composition blockers, not reasons to duplicate functioning instruments.

## Non-deterministic and external roles

| Method class | Permitted contribution | Boundary |
| --- | --- | --- |
| Human analytical examination | Attributable observation, annotation, competing interpretation and correction. | Human judgment is not automatically independent or correct; numeric calculations require applicable measurement evidence. |
| Formal relationship reasoning | Candidate or qualified logical relationships under declared assumptions. | No actual reasoner or valid relation ontology bound; inference cannot manufacture observations. |
| Expert method application | Method-scoped recognition or decision candidates. | No expert system, recognition qualification or automatic authority bound. |
| Language-model interpretive assistance | Candidate descriptions and interpretive synthesis. | No deterministic measurement or independent acceptance by model assertion; no external call authorized. |
| Visual-model annotation assistance | Candidate visual annotations, regions or descriptions. | No semantic segmentation, anatomical truth, or independent verification asserted; no external call authorized. |
| Independent evidence review | Scoped review disposition and unresolved obligations. | Different identifiers alone do not establish independence; reviewer role is not an instrument or automatically authorized. |

Use a conventional deterministic program wherever the required operation can be performed reliably without generative assistance. Manual examination remains a valid route where the corresponding claim permits it. A model cannot promote its own observation into independent evidence or acceptance.

## Examination routing matrix

All twenty original examination disciplines have candidate contribution routes. No row claims that the discipline is implemented in full. Every row retains an independent review requirement, with profile-specific mandatory or optional status still to be determined.

| Examination | Candidate contributors | Remaining requirements |
| --- | --- | --- |
| visual_lexical_analysis | Human analytical examination; Visual-model annotation assistance; Language-model interpretive assistance | Controlled descriptor registry and applicable recognition methods |
| visual_grammar | Human analytical examination; Formal relationship reasoning; Coordinate frames and geometry | Typed visual relation ontology and evidence-bound relation methods |
| composition_analysis | Human analytical examination; Coordinate frames and geometry; Analyst-supplied landmark registration; Stored-channel regional and grid measurement | Composition method and evaluation of emphasis/hierarchy |
| anatomy_analysis | Human analytical examination; Analyst-supplied landmark registration; Coordinate frames and geometry; Visual-model annotation assistance | View-specific anatomical landmarks, body-frame/occlusion contract and independently reviewed labels |
| morphology_analysis | Human analytical examination; Supplied binary mask geometry; Analyst-supplied landmark registration | Qualified contour/mask semantics and morphology methods |
| gesture_analysis | Human analytical examination; Analyst-supplied landmark registration; Coordinate frames and geometry | Gesture and support interpretation method; actual motion not inferred |
| chromatic_analysis | Human analytical examination; Stored-channel regional and grid measurement; Stored-channel point sampling; Explicit ICC profile inspection; Explicit managed-color derivative | Profile applicability, representation-specific color metrics and optical calibration where required |
| tonal_analysis | Human analytical examination; Stored-channel regional and grid measurement; Stored-channel point sampling | Explicit tonal conversion and value/contrast method; channel statistics alone insufficient |
| surface_analysis | Human analytical examination; Visual-model annotation assistance; Stored-channel regional and grid measurement | Scale-dependent texture and material-depiction methods |
| execution_analysis | Human analytical examination; Visual-model annotation assistance; Expert method application | Qualified mark/edge/stroke descriptors; execution technique evidence |
| rhythm_analysis | Human analytical examination; Coordinate frames and geometry; Analyst-supplied landmark registration; Formal relationship reasoning | Feature recurrence, grouping and comparative controls |
| cadence_analysis | Human analytical examination; Formal relationship reasoning; Language-model interpretive assistance | Declared traversal and emphasis method |
| meter_analysis | Human analytical examination; Coordinate frames and geometry; Analyst-supplied landmark registration | Interval or periodicity measurement and comparison controls |
| perspective_analysis | Human analytical examination; Coordinate frames and geometry; Analyst-supplied landmark registration | Projection assumptions and perspective-specific method |
| negative_space_analysis | Human analytical examination; Supplied binary mask geometry; Registered supplied-mask comparison; Coordinate frames and geometry | Qualified subject/background boundary and correspondence |
| iconographic_analysis | Human analytical examination; Expert method application; Language-model interpretive assistance | Appropriate contextual sources and motif-recognition method |
| narrative_analysis | Human analytical examination; Formal relationship reasoning; Language-model interpretive assistance | Evidence-supported represented-event relationships and contextual sources |
| technical_forensics | Encoded and raster identity registration; Geometry-bound raster verification; Explicit ICC profile inspection; Human analytical examination | Independent evidence custody and applicable forensic claim verification |
| mathematical_analysis | Coordinate frames and geometry; Analyst-supplied landmark registration; Stored-channel regional and grid measurement; Stored-channel point sampling; Supplied binary mask geometry; Registered supplied-mask comparison | Method-specific numerical tolerances, admissibility and controls |
| preservation_analysis | Encoded and raster identity registration; Bounded payload identity recovery; Geometry-bound raster verification; Human analytical examination | Significant-property contracts, external custody and independently verified restoration |

## Binding and qualification

A callable binding must declare its pinned implementation, input and output contract, data/digest mapping, evidence mapping, actual resource budget, survivor and exception response, side-effect authorization and independent qualification. Direct internal helpers are not public ingress interfaces. The surrounding controller owns exception response. Recovery defaults to an explicitly memory-only candidate route; its available exclusive-write mode is withheld until separately authorized and qualified. No external model invocation or source mutation is permitted by this document.

A capability may be unavailable while an examination proceeds through a valid alternative. A hardwall prohibits an affected operation or claim. Do not treat a partially supported examination as completed, or a historical unit test as independent acceptance. Current qualification remains absent.

## Next dependency

The examination profile registry must assign mandatory, optional or inapplicable responsibilities under a declared purpose. Profile selection does not grant authority. Then build dependency resolution, exact adapters and separate runtime qualification. The evidence contract remains inert; no controller or receipt resolver is implemented here.

References: [operational workflow](VISUAL_WORKFLOW.md), [programming profile](../governance/PROGRAMMING_PROFILE.md), [evidence contracts](EVIDENCE_CONTRACT.md).

## Materialization adapter — subsequent development

The historical gap described above now has a [separate implementation](../instruments/raster-materialization/README.md). Fresh local synthetic testing passed 22 adapter tests and five actual instrument-composition tests in ordinary and optimized Python. The JSON registry now records the implementation; its controller binding is still not qualified. The preceding inventory and diagrams describe their earlier pinned source-inspection baseline. Existing instruments remain unchanged.

## Managed-color identity — subsequent development

The [managed-color identity adapter](../instruments/managed-color-identity/README.md) establishes a separate descriptor-bound identity for transformed pixels. It composes the existing materialization and color converter and refuses cross-domain digest substitution. Local synthetic tests passed 12/12 in both Python modes. Only same-profile sRGB transformation is exercised by the positive fixture. No controller binding or independent acceptance is qualified.

## Supplied-mask provenance — subsequent development

The [supplied-mask provenance adapter](../instruments/supplied-mask-provenance/README.md) binds a caller-supplied mask to exact annotation bytes, study scope and verified stored raster. Both measurement and same-frame comparison passed local synthetic qualification (15/15 in each Python mode). This does not resolve semantic segmentation, independently verified annotation provenance or operational binding. Cross-frame comparisons remain outside the profile.
