"""Conserve and reconcile signed review assertions; no fact admission."""
import base64 as base64_library
import hashlib
import json as json_library
import fact_admission as review_module

MAXIMUM_MANIFEST_BYTES = 65536
MAXIMUM_REQUEST_BYTES = 8388608
MAXIMUM_REVIEW_SLOTS = 16
CONTEXT_FIELDS = ('scope_digest', 'operation_digest', 'method_binding_digest', 'fact_identifier')
PAYLOAD_FIELDS = ('policy_base64', 'receipt_base64', 'evidence_base64', 'decision_base64', 'signature_base64')
AWAITING_DECISION = 'AWAITING_SIGNED_DECISION'


class ReconciliationFailure(ValueError):
    pass


def require(condition_value, failure_reason):
    if not condition_value:
        raise ReconciliationFailure(failure_reason)


def digest_bytes(payload_bytes):
    return hashlib.sha256(payload_bytes).hexdigest()


def unique_members(member_pairs):
    object_record = {}
    for member_name, member_value in member_pairs:
        require(member_name not in object_record, 'DUPLICATE_JSON_PROPERTY')
        object_record[member_name] = member_value
    return object_record


def reject_number(number_token):
    raise ReconciliationFailure('UNSUPPORTED_JSON_NUMBER')


def exact_fields(record_value, field_names):
    require(type(record_value) is dict and set(record_value) == set(field_names), 'RECORD_FIELDS_INVALID')


def parse_bound(payload_bytes, expected_digest, maximum_bytes):
    require(type(payload_bytes) is bytes and 0 < len(payload_bytes) <= maximum_bytes, 'INPUT_TYPE_OR_LENGTH')
    require(review_module.valid_digest(expected_digest) and digest_bytes(payload_bytes) == expected_digest, 'INPUT_IDENTITY_MISMATCH')
    record_value = json_library.loads(payload_bytes.decode('utf-8'), object_pairs_hook=unique_members, parse_float=reject_number, parse_constant=reject_number)
    require(type(record_value) is dict, 'OBJECT_REQUIRED')
    pending_values = [record_value]
    while pending_values:
        current_value = pending_values.pop()
        require(current_value is not None, 'NATIVE_NULL_PROHIBITED')
        if type(current_value) is dict:
            pending_values.extend(current_value.values())
        elif type(current_value) is list:
            pending_values.extend(current_value)
    return record_value


def decode_payload(encoded_value, maximum_bytes):
    require(type(encoded_value) is str and 0 < len(encoded_value) <= 4 * ((maximum_bytes + 2) // 3), 'PAYLOAD_LENGTH_LIMIT')
    payload_bytes = base64_library.b64decode(encoded_value, validate=True)
    require(0 < len(payload_bytes) <= maximum_bytes and base64_library.b64encode(payload_bytes).decode('ascii') == encoded_value, 'PAYLOAD_ENCODING_INVALID')
    return payload_bytes


def index_population(manifest_record, expected_epoch):
    exact_fields(manifest_record, ('schema_identifier', *CONTEXT_FIELDS, 'policy_epoch', 'review_slots'))
    require(manifest_record['schema_identifier'] == 'visual-review-population/0.1', 'MANIFEST_PROFILE_INVALID')
    require(type(expected_epoch) is int and 1 <= expected_epoch <= 2147483647 and type(manifest_record['policy_epoch']) is int and manifest_record['policy_epoch'] == expected_epoch, 'EPOCH_MISMATCH')
    require(all(review_module.valid_digest(manifest_record[field_name]) for field_name in CONTEXT_FIELDS[:3]), 'CONTEXT_DIGEST_INVALID')
    require(type(manifest_record['fact_identifier']) is str and manifest_record['fact_identifier'] in review_module.REVIEWABLE_FACTS, 'FACT_OUTSIDE_REVIEW_PROFILE')
    slots = manifest_record['review_slots']
    require(type(slots) is list and 2 <= len(slots) <= MAXIMUM_REVIEW_SLOTS, 'REVIEW_POPULATION_LIMIT')
    slot_index, decision_digests = {}, set()
    for slot_record in slots:
        exact_fields(slot_record, ('slot_identifier', 'policy_digest', 'decision_digest'))
        identifier = slot_record['slot_identifier']
        decision_digest = slot_record['decision_digest']
        require(review_module.valid_identifier(identifier) and identifier not in slot_index and review_module.valid_digest(slot_record['policy_digest']), 'SLOT_IDENTITY_INVALID_OR_DUPLICATE')
        require(decision_digest == AWAITING_DECISION or (review_module.valid_digest(decision_digest) and decision_digest not in decision_digests), 'DECISION_IDENTITY_INVALID_OR_DUPLICATE')
        if decision_digest != AWAITING_DECISION:
            decision_digests.add(decision_digest)
        slot_index[identifier] = slot_record
    return slot_index


def inspect_review(slot_record, envelope_record, manifest_record):
    slot_identifier = slot_record['slot_identifier']
    if slot_record['decision_digest'] == AWAITING_DECISION:
        return {'slot_identifier': slot_identifier, 'slot_state': 'AWAITING_SIGNED_REVIEW'}
    if envelope_record == 'ENVELOPE_UNAVAILABLE':
        return {'slot_identifier': slot_identifier, 'slot_state': 'EXPECTED_REVIEW_MISSING'}
    try:
        limits = (review_module.MAXIMUM_RECORD_BYTES, review_module.MAXIMUM_RECORD_BYTES, review_module.MAXIMUM_EVIDENCE_BYTES, review_module.MAXIMUM_RECORD_BYTES, 64)
        payloads = tuple(decode_payload(envelope_record[field_name], maximum_bytes) for field_name, maximum_bytes in zip(PAYLOAD_FIELDS, limits, strict=True))
        require(digest_bytes(payloads[3]) == slot_record['decision_digest'], 'DECISION_IDENTITY_MISMATCH')
        verification, survivors = review_module.execute_admission(*payloads, slot_record['policy_digest'], manifest_record['policy_epoch'])
        require(all(original is survivor for original, survivor in zip(payloads, survivors, strict=True)), 'VERIFIER_SURVIVOR_MISMATCH')
        if verification['outcome_state'] != 'SIGNED_REVIEW_VERIFIED':
            return {'slot_identifier': slot_identifier, 'slot_state': 'REVIEW_VERIFICATION_REFUSED', 'failure_reason': verification['failure_reason']}
        require(all(verification[field_name] == manifest_record[field_name] for field_name in CONTEXT_FIELDS), 'REVIEW_CONTEXT_MISMATCH')
        policy_record = json_library.loads(payloads[0])
        reviewer_key_digest = digest_bytes(base64_library.b64decode(policy_record['reviewer_public_key_base64'], validate=True))
        return {'slot_identifier': slot_identifier, 'slot_state': 'SIGNED_REVIEW_VERIFIED', 'reviewer_key_digest': reviewer_key_digest, 'verification_record': verification}
    except ReconciliationFailure as caught_exception:
        return {'slot_identifier': slot_identifier, 'slot_state': 'REVIEW_VERIFICATION_REFUSED', 'failure_reason': str(caught_exception)}
    except Exception as caught_exception:
        return {'slot_identifier': slot_identifier, 'slot_state': 'REVIEW_VERIFICATION_REFUSED', 'failure_reason': 'OPERATION_EXCEPTION', 'exception_type': type(caught_exception).__name__}


def summarize_reviews(slot_results):
    verified_slots = [slot_record for slot_record in slot_results if slot_record['slot_state'] == 'SIGNED_REVIEW_VERIFIED']
    verified_records = [slot_record['verification_record'] for slot_record in verified_slots]
    admitted_states = [record_value['asserted_fact_state'] for record_value in verified_records if record_value['review_disposition'] == 'ADMIT_ASSERTION']
    reviewer_identifiers = [record_value['reviewer_identifier'] for record_value in verified_records]
    key_digests = [slot_record['reviewer_key_digest'] for slot_record in verified_slots]
    support_present = 'ESTABLISHED_WITHIN_SCOPE' in admitted_states
    contradiction_present = 'CONTRADICTED_REQUIREMENT' in admitted_states
    flags = {'support_present': support_present, 'contradiction_present': contradiction_present, 'withholding_present': any(record_value['review_disposition'] == 'WITHHOLD_ASSERTION' for record_value in verified_records), 'blocked_assertion_present': 'BLOCKED_REQUIREMENT' in admitted_states, 'unresolved_assertion_present': 'UNRESOLVED_REQUIREMENT' in admitted_states, 'reviewer_identity_overlap': len(set(reviewer_identifiers)) != len(reviewer_identifiers) or len(set(key_digests)) != len(key_digests), 'verification_refusal_present': any(slot_record['slot_state'] == 'REVIEW_VERIFICATION_REFUSED' for slot_record in slot_results), 'incomplete_population': len(verified_records) != len(slot_results)}
    if contradiction_present:
        disposition = 'CONFLICTING_ASSERTIONS' if support_present else 'CONTRADICTED_ASSERTIONS_PRESENT'
    elif flags['verification_refusal_present']:
        disposition = 'REVIEW_VERIFICATION_BLOCKED'
    elif flags['reviewer_identity_overlap']:
        disposition = 'REVIEWER_IDENTITY_OVERLAP'
    elif flags['withholding_present']:
        disposition = 'WITHHOLDING_DECISION_PRESENT'
    elif flags['blocked_assertion_present']:
        disposition = 'BLOCKED_ASSERTIONS_PRESENT'
    elif flags['incomplete_population'] or flags['unresolved_assertion_present']:
        disposition = 'REVIEW_POPULATION_PENDING'
    elif support_present and len(admitted_states) == len(slot_results):
        disposition = 'CONCORDANT_SUPPORT_CANDIDATE'
    else:
        disposition = 'REVIEW_POPULATION_PENDING'
    return disposition, flags


def execute_reconciliation(manifest_bytes, request_bytes, expected_manifest_digest, expected_request_digest, expected_epoch):
    """Recheck signed envelopes; never emit planner facts or infer reviewer independence."""
    survivors = tuple(value if type(value) is bytes else 'INPUT_NOT_IMMUTABLE' for value in (manifest_bytes, request_bytes))
    try:
        manifest_record = parse_bound(manifest_bytes, expected_manifest_digest, MAXIMUM_MANIFEST_BYTES)
        request_record = parse_bound(request_bytes, expected_request_digest, MAXIMUM_REQUEST_BYTES)
        slot_index = index_population(manifest_record, expected_epoch)
        exact_fields(request_record, ('schema_identifier', 'manifest_digest', 'review_envelopes'))
        require(request_record['schema_identifier'] == 'visual-review-reconciliation-request/0.1' and request_record['manifest_digest'] == expected_manifest_digest, 'REQUEST_CONTEXT_INVALID')
        envelopes = request_record['review_envelopes']
        require(type(envelopes) is list and len(envelopes) <= MAXIMUM_REVIEW_SLOTS, 'REVIEW_ENVELOPE_LIMIT')
        envelope_index = {}
        for envelope_record in envelopes:
            exact_fields(envelope_record, ('slot_identifier', *PAYLOAD_FIELDS))
            identifier = envelope_record['slot_identifier']
            require(review_module.valid_identifier(identifier) and identifier in slot_index and identifier not in envelope_index, 'ENVELOPE_SLOT_INVALID_OR_DUPLICATE')
            require(slot_index[identifier]['decision_digest'] != AWAITING_DECISION, 'UNPINNED_DECISION_REFUSED')
            envelope_index[identifier] = envelope_record
        slot_results = [inspect_review(slot_record, envelope_index.get(identifier, 'ENVELOPE_UNAVAILABLE'), manifest_record) for identifier, slot_record in sorted(slot_index.items())]
        disposition, flags = summarize_reviews(slot_results)
        report = {'outcome_state': 'REVIEW_POPULATION_ACCOUNTED', 'manifest_digest': expected_manifest_digest, 'request_digest': expected_request_digest, 'reconciliation_disposition': disposition, 'diagnostic_flags': flags, 'slot_results': slot_results}
    except ReconciliationFailure as caught_exception:
        report = {'outcome_state': 'BLOCKED', 'failure_reason': str(caught_exception), 'slot_results': []}
    except Exception as caught_exception:
        report = {'outcome_state': 'BLOCKED', 'failure_reason': 'OPERATION_EXCEPTION', 'exception_type': type(caught_exception).__name__, 'slot_results': []}
    report.update({'trust_state': 'EXTERNAL_POPULATION_CUSTODY_NOT_VERIFIED', 'independence_state': 'INDEPENDENCE_NOT_ESTABLISHED', 'fact_authority': 'NO_PLANNER_FACT_EMITTED', 'dispatch_state': 'DISPATCH_DISABLED', 'authority_effect': 'NO_AUTHORITY_GRANTED', 'acceptance_state': 'NOT_EVALUATED'})
    return report, survivors
