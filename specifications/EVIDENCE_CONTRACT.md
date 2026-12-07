# Evidence contracts — candidate research specification

**Disposition:** Non-executable research contract, version 0.1. This is a new, source-grounded candidate design for the evidence layer; not recovered implementation, canonical doctrine, production qualification or a grant of authority.

The [Master Examination Contract Registry](EXAMINATION_CONTRACT_REGISTRY.md) describes the responsibilities of twenty disciplines. This layer describes how claims are bound to evidence without conflating observation, measurement, interpretation, verification and acceptance.

## Evidence topology

```text
  exact encoded source             declared examination scope
          |                                   |
  registered representations           examination contract
          |                                   |
  coordinate frames and regions       versioned method record
          |                                   |
          +---------- evidence record --------+
                            |
                  supporting / contradicting
                            |
                       finding record
                            |
             separately attributable review
                            |
                    obligation disposition
                            |
                 acceptance remains external
```

A representation is not an original source merely because it can be decoded. A region is not a recognized subject merely because a mask or rectangle exists. A measurement is not a finding merely because it is numeric. A finding is not accepted merely because a review record exists.

## Record families

| Record | Responsibility |
| --- | --- |
| Source | Encoded identity, byte count, custody, registration and rights reference |
| Representation | Payload identity, lineage, transformation method and descriptor |
| Coordinate frame | Pixel geometry, orientation convention and mapping evidence |
| Region | Explicit half-open rectangle bound to a frame; no semantic recognition implied |
| Method | Method class, revision and scope-specific qualification reference |
| Evidence | Source-bound observation, annotation, measured value, model candidate, documented assertion or unresolved state |
| Finding | Examination-specific statement with support, counterevidence and limitations |
| Review | Actual evidence inspected, reviewer, independence disposition and outcome |
| Obligation | Mandatory/optional/inapplicable requirement, findings, reviews and disposition |

The [machine-readable contract](EVIDENCE_CONTRACT.json) lists semantic constraints. The [draft JSON Schema](EVIDENCE_RECORD_SCHEMA.json) defines structural shapes for these records. It uses JSON Schema 2020-12 keywords; their external names are compatibility exceptions to the local naming convention. It is not a substitute for semantic validation.

## Semantic constraints

### source identity

Every representation resolves to one registered source identity. Source-root encoded representations bind exact encoded digest and byte count. A source declaration or matching expected digest is not independent provenance or permission.

### representation lineage

Every non-root representation resolves its parent within the same source lineage and declares its method and revision. Reject cycles, orphan references and cross-source parent substitutions. Preserve encoded digest, payload digest and geometry-bound raster identity as distinct concepts.

### coordinate integrity

Every frame resolves its representation. For half-open pixel boxes require 0 <= minimum < maximum <= dimension on both axes. Mapping between frames requires explicit supporting evidence; equal dimensions do not establish registration.

### evidence references

Each evidence record resolves source, representation, method and any selected region. The region frame must resolve to the same representation unless a separately qualified mapping contract applies; this candidate does not implement such exceptions. Supporting evidence references resolve without cycles.

### finding support

Findings resolve an examination from the twenty-discipline registry. Supported findings require applicable, attributable evidence; unresolved observations and model candidates cannot independently support deterministic measurements. Preserve contradictions and limitations; no last-write-wins.

### method qualification

A method declaration or historical test record is not a qualified binding. A required receipt must be resolved, version-matched and applicable to the declared operation. This schema does not authenticate receipts or select resource ceilings.

### review independence

A review identifies its reviewer, method, actual inspected evidence and outcome. Different identifiers alone do not establish independence; documented independence requires externally grounded evidence. A dependent or unexamined review cannot satisfy independent acceptance.

### obligation accounting

Mandatory obligations remain pending or blocked until every required finding and applicable review satisfies its actual contract. Inapplicable or omitted obligations need explicit reasons. No acceptance from a count of completed records.

### authority and survival

All records are inert. Authorization, publication, retention, error response and resource limits remain outside the bundle. Protect original encoded bytes, prior generations and lineage. Do not interpret source literals as sentinel controls.

### historical compatibility

Existing instrument identifiers, field names, external format terms and historical sentinels are preserved. Adapters require field-specific conversion, digest-domain separation, and fresh qualification; do not silently rename or infer mappings.

## Coordinate and identity domains

An encoded source digest identifies encoded bytes. A representation payload digest identifies the exact payload bytes in the declared representation. The existing registration instrument additionally defines geometry-bound raster object identity; this is not interchangeable with a plain byte digest. A future typed adapter must carry the actual raster descriptor, pixel layout, decoder revision and digest domain. The present schema does not yet expose every instrument-specific identity field.

For the initial rectangular region profile, a pixel index is zero-based, the origin is top-left, axes increase rightward and downward, and boxes are half-open. Nonrectangular masks, normalized coordinates, EXIF reorientation, physical units, calibrated color and inter-image mappings require separate profiles rather than undocumented conversions.

## Current instrument boundary

| Instrument | Evidence contribution | Explicit limitation |
| --- | --- | --- |
| [Source registration](../instruments/source-registration/README.md) | Encoded identity, stored RGBA8 identity and technical observations | Does not establish authenticity, ownership, display color or durable custody |
| [Bounded recovery](../instruments/bounded-recovery/README.md) | Expected payload identity and length correspondence | Expected identity is supplied separately; recovery is not reinstatement |
| [Spatial instruments](../instruments/spatial-analysis/README.md) | Frame/region primitives, stored-channel measurements, explicit ICC conversion and supplied-mask geometry | No general semantic segmentation or calibrated optical accuracy is established |

These are candidate interfaces, not qualified callable bindings. Source registration is limited to supported PNG/JPEG profiles; PGM is used only in the synthetic fixture below.

## Sentinel and acceptance rules

State-bearing fields are tagged records. A known zero uncertainty for an exact integer computation differs from unknown uncertainty. No native JSON null is admitted by the defined bundle fields. Receipt references with unknown state explicitly record why; a receipt identifier is not itself proof that a receipt exists. The contract does not decide historical sentinel mappings or external native-null endpoints.

The bundle intentionally cannot declare accepted production output. It has only ACCEPTANCE_NOT_ASSESSED or ACCEPTANCE_WITHHELD. Review and obligation states describe claims for a future external evaluator; they do not activate any permission or qualify themselves.

## Synthetic demonstration

The [synthetic fixture](../fixtures/evidence-contract/synthetic-grid.pgm) is a tiny, newly constructed ASCII PGM grid, not artwork or a preserved private source. The [example bundle](../fixtures/evidence-contract/evidence-bundle.json) binds its exact bytes, a declared frame and a two-pixel rectangle to a numerical candidate. No existing registration or spatial instrument was run. The finding is provisional, independent review is unexamined, and acceptance is withheld.

```text
      horizontal index
        0   1   2   3
    0   .   .   .   .
    1   .  [#   #]  .
    2   .   .   .   .

  region: [1,3) x [1,2)
  exact declared rectangle area: 2 square pixels
  no physical-area or semantic-object claim
```

## Qualification boundary and next work

The schema and example are candidate representations. Required future checks include schema validation with duplicate-key rejection, reference resolution, lineage cycle detection, digest/byte correspondence, region bounds, method admissibility, contradictory evidence, independence, obligation conservation and explicit resource bounds. Structural conformance alone cannot establish these semantics. See the [fixture qualification notes](../fixtures/evidence-contract/README.md) for scoped construction checks and proposed negative cases.

No runtime evidence validator, receipt resolver, instrument adapter, controller or independent acceptance was implemented or exercised by this specification. The next tranche is capability and profile binding, followed by qualification of each executable component and its verification harness.

## Subsequent receipt-reference implementation

The [scoped receipt-reference resolver](../controllers/receipt-resolution/README.md) checks exact catalog membership, scope, operation, method binding, receipt bytes and evidence bytes. Local synthetic tests passed 16/16 in both Python modes. Independent trust, semantic admission, receipt-ID mapping and planner integration remain outstanding; the original evidence JSON contract is unchanged.

## Subsequent signed-review decision boundary

The [signed-review verifier](../controllers/fact-admission/README.md) checks an exact externally pinned grant, epoch, receipt, evidence and Ed25519 signature. Twenty synthetic tests passed in each Python mode. External custody, independence, receipt-catalog integration and actual fact admission remain separate hardwalls. The evidence JSON contract remains unchanged.

## Subsequent contradiction reconciliation

The [review reconciliation component](../controllers/contradiction-reconciliation/README.md) conserves a digest-pinned review population, re-verifies signed envelopes with the original signed-review verifier, and retains conflicting, withheld, missing and refused decisions. Thirty-one synthetic tests passed per Python mode. It does not establish trust, fact admission or authority; actual independent population custody and cross-method equivalence remain separate hardwalls. The original evidence JSON contract remains unchanged.
