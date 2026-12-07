"""Verify scoped signed review decisions against an externally pinned grant."""
import base64 as base64_library
import hashlib
import json as json_library
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

SIGNATURE_DOMAIN = b'visual_fact_admission_decision_v1\x00'
MAXIMUM_RECORD_BYTES = 16384
MAXIMUM_EVIDENCE_BYTES = 262144
CONTEXT_FIELDS = ('scope_digest', 'operation_digest', 'method_binding_digest', 'fact_identifier', 'producer_identifier')
REVIEWABLE_FACTS = frozenset(('source_integrity_verified', 'registration_receipt_verified', 'stored_raster_verified', 'coordinate_frame_verified', 'derivative_identity_verified'))
FACT_STATES = frozenset(('ESTABLISHED_WITHIN_SCOPE', 'UNRESOLVED_REQUIREMENT', 'BLOCKED_REQUIREMENT', 'CONTRADICTED_REQUIREMENT'))


class AdmissionFailure(ValueError):
    pass


def require(condition_value, failure_reason):
    if not condition_value:
        raise AdmissionFailure(failure_reason)


def digest_bytes(payload_bytes):
    return hashlib.sha256(payload_bytes).hexdigest()


def valid_digest(digest_value):
    return type(digest_value) is str and len(digest_value) == 64 and all(character in '0123456789abcdef' for character in digest_value)


def valid_identifier(identifier_value):
    return type(identifier_value) is str and 5 <= len(identifier_value) <= 128 and identifier_value.isascii() and all(character.isalnum() or character in '_.-' for character in identifier_value)


def unique_members(member_pairs):
    result_record = {}
    for member_name, member_value in member_pairs:
        require(member_name not in result_record, 'DUPLICATE_JSON_PROPERTY')
        result_record[member_name] = member_value
    return result_record


def reject_number(number_token):
    raise AdmissionFailure('UNSUPPORTED_JSON_NUMBER')


def parse_record(payload_bytes, expected_fields):
    require(type(payload_bytes) is bytes and 0 < len(payload_bytes) <= MAXIMUM_RECORD_BYTES, 'RECORD_TYPE_OR_LENGTH')
    record_value = json_library.loads(payload_bytes.decode('utf-8'), object_pairs_hook=unique_members, parse_float=reject_number, parse_constant=reject_number)
    require(type(record_value) is dict and set(record_value) == set(expected_fields), 'RECORD_FIELDS_INVALID')
    require(all(type(value) in (str, int) for value in record_value.values()), 'RECORD_VALUE_TYPE_INVALID')
    return record_value


def validate_context(record_value):
    require(all(valid_digest(record_value[field_name]) for field_name in CONTEXT_FIELDS[:3]), 'CONTEXT_DIGEST_INVALID')
    require(type(record_value['fact_identifier']) is str and record_value['fact_identifier'] in REVIEWABLE_FACTS, 'FACT_OUTSIDE_REVIEW_PROFILE')
    require(valid_identifier(record_value['producer_identifier']), 'PRODUCER_IDENTIFIER_INVALID')


def execute_admission(policy_bytes, receipt_bytes, evidence_bytes, decision_bytes, signature_bytes, expected_policy_digest, expected_epoch):
    """Check an external grant and signature; no planner fact or authority emitted."""
    survivors = tuple(value if type(value) is bytes else 'INPUT_NOT_IMMUTABLE' for value in (policy_bytes, receipt_bytes, evidence_bytes, decision_bytes, signature_bytes))
    try:
        require(all(type(value) is bytes for value in survivors), 'IMMUTABLE_INPUTS_REQUIRED')
        require(valid_digest(expected_policy_digest) and 0 < len(policy_bytes) <= MAXIMUM_RECORD_BYTES and digest_bytes(policy_bytes) == expected_policy_digest, 'POLICY_IDENTITY_OR_LIMIT')
        require(type(expected_epoch) is int and 1 <= expected_epoch <= 2147483647, 'EPOCH_INVALID')
        require(0 < len(evidence_bytes) <= MAXIMUM_EVIDENCE_BYTES and len(signature_bytes) == 64, 'EVIDENCE_OR_SIGNATURE_LIMIT')
        policy = parse_record(policy_bytes, (*CONTEXT_FIELDS, 'schema_identifier', 'reviewer_identifier', 'reviewer_public_key_base64', 'independence_evidence_digest', 'policy_epoch', 'grant_state'))
        receipt = parse_record(receipt_bytes, (*CONTEXT_FIELDS, 'schema_identifier', 'fact_state', 'evidence_digest'))
        decision = parse_record(decision_bytes, ('schema_identifier', 'policy_digest', 'policy_epoch', 'receipt_digest', 'evidence_digest', 'reviewer_identifier', 'review_disposition'))
        require(policy['schema_identifier'] == 'visual-review-grant/0.1' and receipt['schema_identifier'] == 'visual-scoped-receipt/0.1' and decision['schema_identifier'] == 'visual-review-decision/0.1', 'PROFILE_INVALID')
        validate_context(policy)
        validate_context(receipt)
        require(all(policy[field_name] == receipt[field_name] for field_name in CONTEXT_FIELDS), 'RECEIPT_CONTEXT_MISMATCH')
        require(policy['grant_state'] == 'ACTIVE_GRANT', 'GRANT_NOT_ACTIVE')
        require(type(policy['policy_epoch']) is int and type(decision['policy_epoch']) is int and policy['policy_epoch'] == decision['policy_epoch'] == expected_epoch, 'EPOCH_MISMATCH')
        require(valid_identifier(policy['reviewer_identifier']) and policy['reviewer_identifier'] != policy['producer_identifier'] and valid_digest(policy['independence_evidence_digest']), 'REVIEWER_BOUNDARY_INVALID')
        require(type(receipt['fact_state']) is str and receipt['fact_state'] in FACT_STATES, 'FACT_STATE_INVALID')
        require(decision['review_disposition'] in ('ADMIT_ASSERTION', 'WITHHOLD_ASSERTION'), 'REVIEW_DISPOSITION_INVALID')
        require(decision['policy_digest'] == expected_policy_digest and decision['reviewer_identifier'] == policy['reviewer_identifier'] and decision['receipt_digest'] == digest_bytes(receipt_bytes), 'DECISION_BINDING_MISMATCH')
        require(valid_digest(receipt['evidence_digest']) and decision['evidence_digest'] == receipt['evidence_digest'] == digest_bytes(evidence_bytes), 'EVIDENCE_IDENTITY_MISMATCH')
        encoded_key = policy['reviewer_public_key_base64']
        require(type(encoded_key) is str and len(encoded_key) == 44, 'REVIEWER_KEY_INVALID')
        public_key_bytes = base64_library.b64decode(encoded_key, validate=True)
        require(len(public_key_bytes) == 32 and base64_library.b64encode(public_key_bytes).decode('ascii') == encoded_key, 'REVIEWER_KEY_INVALID')
        Ed25519PublicKey.from_public_bytes(public_key_bytes).verify(signature_bytes, SIGNATURE_DOMAIN + decision_bytes)
        report = {'outcome_state': 'SIGNED_REVIEW_VERIFIED', 'review_disposition': decision['review_disposition'], 'policy_digest': expected_policy_digest, 'policy_epoch': expected_epoch, 'decision_digest': digest_bytes(decision_bytes), 'receipt_digest': decision['receipt_digest'], 'evidence_digest': receipt['evidence_digest'], **{field_name: receipt[field_name] for field_name in CONTEXT_FIELDS}, 'reviewer_identifier': policy['reviewer_identifier'], 'asserted_fact_state': receipt['fact_state']}
    except AdmissionFailure as caught_exception:
        report = {'outcome_state': 'BLOCKED', 'failure_reason': str(caught_exception)}
    except InvalidSignature:
        report = {'outcome_state': 'BLOCKED', 'failure_reason': 'SIGNATURE_INVALID'}
    except Exception as caught_exception:
        report = {'outcome_state': 'BLOCKED', 'failure_reason': 'OPERATION_EXCEPTION', 'exception_type': type(caught_exception).__name__}
    report.update({'trust_state': 'EXTERNAL_GRANT_CUSTODY_NOT_VERIFIED', 'independence_state': 'INDEPENDENCE_NOT_ESTABLISHED', 'fact_authority': 'NO_PLANNER_FACT_EMITTED', 'dispatch_state': 'DISPATCH_DISABLED', 'authority_effect': 'NO_AUTHORITY_GRANTED', 'acceptance_state': 'NOT_EVALUATED'})
    return report, survivors
