# Planning controller — research candidate 0.1

This is the first executable foundation of the workflow controller. It evaluates already-declared prerequisite groups against caller-asserted operation facts. It does not dispatch instruments, produce evidence, resolve receipts, authorize actions or establish acceptance.

```text
 exact dependency registry + expected digest
                      |
 exact request + expected digest
                      |
 bounded parse / identity correspondence
                      |
 study scope + distinct operation records
                      |
 validate scoped fact references
                      |
 all-of / any-of evaluation
                      |
 inert report + original immutable inputs
                      |
 independent evidence resolution (outstanding)
```

## Interface

`execute_planning(registry_bytes, request_bytes, expected_registry_digest, expected_request_digest)` returns an inert report and the two original immutable input objects (or INPUT_NOT_IMMUTABLE for invalid input types). No files, network, model providers, dynamic imports or instruments are invoked.

The request uses schema identifier visual-planning-request/0.1 and includes a scope_digest and operation_records. Each operation contains a unique obligation_identifier, node_identifier, matching scope_digest, unique operation_digest and fact_records. Each fact record declares its fact_identifier, matching scope/operation digests, fact_state and evidence_digest. Established facts require a syntactically valid SHA-256 reference; other states may explicitly use EVIDENCE_UNAVAILABLE. The evidence reference is not resolved by this component. Scope and operation digests must be derived and admitted externally; the present code compares their declared values only.

Every prerequisite group must have an established alternative. Omitted facts remain unresolved. A group with no established or unresolved alternative is blocked. A blocked group takes precedence over an unresolved group. Candidate outputs are never automatically inserted as facts. Different operations do not share a mutable fact table. The output states PREREQUISITES_ESTABLISHED, PENDING_PREREQUISITES and BLOCKED_PREREQUISITES describe the supplied assertions, not actual execution readiness.

## Resource and refusal boundaries

Registry <= 256 KiB; request <= 128 KiB; 128 fact kinds and 128 nodes; 64 groups per node; 16 alternatives per group; 64 operations and 128 facts per operation. No recursive producer traversal. Duplicate JSON properties, native null, floating/nonfinite JSON numbers, unrecognized request/operation/fact fields, unresolved node/fact references, invalid scopes, repeated operation or obligation identities and mismatched expected input digests are refused. A structurally invalid batch returns no partial result; exact immutable input survivors remain available for correction. A valid batch retains each submitted operation's disposition, even if blocked.

These are local bounds, not process-level resource isolation. Only the registry fields needed for the truth table are interpreted; full registry schema and trust admission remain external. This component does not yet establish profile completeness, prove graph acyclicity, derive a source-bound operation identity, resolve contradictions between different operations, or propagate a cross-operation hardwall. Actual evidence, authority and resource admission require later independently governed components.

## Reproduction and qualification

Python 3.13.5, standard library only. From this directory:

```sh
python -B -m unittest -v
python -B -O -m unittest -v
```

20/20 tests passed in each mode using a reduced synthetic registry. The actual pinned dependency registry was inspected separately: 40 nodes, 45 fact kinds, up to ten groups per node, up to two alternatives per group; its inspected fields fit the selected limits. It was not executed against this Python controller during this tranche. See QUALIFICATION.json for exact tested source identities and limitations.

The report always states CALLER_ASSERTIONS_NOT_VERIFIED, DISPATCH_DISABLED, NO_AUTHORITY_GRANTED and NOT_EVALUATED. A future controller must not promote this report into an execution or acceptance receipt.

## Next integration

Bind the exact complete profile obligation population to a study generation; independently resolve scoped evidence receipts and method/authority bindings. Run the complete actual registry and its synthetic scenarios through a separately reproduced harness. Then implement bounded producer/dependency traversal and instrument invocation only at independently admitted boundaries. No acceptance authority belongs to this planner.
