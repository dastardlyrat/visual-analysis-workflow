# Evidence contract fixtures

All contents of this directory are purpose-built synthetic procedure fixtures. No original artwork, proprietary fingerprint, manuscript or external corpus is included.

- `synthetic-grid.pgm`: ASCII PGM, 4 by 3 pixels; exact bytes included.
- `evidence-bundle.json`: example of the proposed evidence representation, not an instrument receipt.

## Construction checks

During assembly: the SHA-256 implementation passed known-answer checks for the empty string and abc; the source digest and byte length were computed from the included fixture text; all nine record-family identifiers resolve in the example; the declared rectangle is in bounds and its integer area is two; the examination identifier is present in the pinned twenty-discipline registry. A bounded structural check exercises the schema constructs used by the example. These checks are not a standards-compliant JSON Schema validator, runtime instrument test, image parser qualification or independent review.

## Proposed negative-control matrix (not executed as runtime tests)

| Control | Required result |
| --- | --- |
| Encoded byte changed without digest update | Integrity failure; retain prior source |
| Representation references missing source | Refuse dependent evidence |
| Parent representation cycle | Refuse lineage |
| Region maximum beyond frame bounds | Reject measurement scope |
| Region bound to a different representation without mapping | Reject coordinate substitution |
| Numeric evidence asserted by model assistance alone | Withhold deterministic claim |
| Unknown uncertainty silently converted to zero | Reject state coercion |
| Supported finding contains unresolved evidence only | Withhold supported disposition |
| Dependent review relabeled independent without evidence | Withhold independent acceptance |
| Mandatory obligation blocked but accepted result asserted | Refuse acceptance |
| Native null, duplicate keys or nonfinite numbers at ingress | Reject invalid representation |

The example intentionally remains provisional and unaccepted. A future qualified validator must exercise these controls independently; this directory grants no execution authority.
