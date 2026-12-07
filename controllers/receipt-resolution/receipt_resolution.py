"""Resolve scoped receipt references against an externally pinned catalog; no authority."""
import hashlib
import json as json_library
import base64 as base64_library

MAXIMUM_CATALOG_BYTES = 262144
MAXIMUM_REQUEST_BYTES = 1048576
MAXIMUM_RECORDS = 128
MAXIMUM_RECEIPT_BYTES = 16384
MAXIMUM_EVIDENCE_BYTES = 262144
STATES = frozenset(('ESTABLISHED_WITHIN_SCOPE', 'UNRESOLVED_REQUIREMENT', 'BLOCKED_REQUIREMENT', 'CONTRADICTED_REQUIREMENT'))

class ResolutionFailure(ValueError):
    pass


def require(condition_value, failure_reason):
    if not condition_value:
        raise ResolutionFailure(failure_reason)


def digest_bytes(payload_bytes):
    return hashlib.sha256(payload_bytes).hexdigest()


def valid_digest(digest_value):
    return type(digest_value) is str and len(digest_value) == 64 and all(character in '0123456789abcdef' for character in digest_value)


def valid_identifier(identifier_value):
    return type(identifier_value) is str and 5 <= len(identifier_value) <= 128 and identifier_value.isascii() and all(character.isalnum() or character in '_.-' for character in identifier_value)


def exact_fields(record_value, fields):
    require(type(record_value) is dict and set(record_value) == set(fields), 'RECORD_FIELDS_INVALID')


def unique_members(member_pairs):
    result_record = {}
    for member_name, member_value in member_pairs:
        require(member_name not in result_record, 'DUPLICATE_JSON_PROPERTY')
        result_record[member_name] = member_value
    return result_record


def reject_number(number_token):
    raise ResolutionFailure('UNSUPPORTED_JSON_NUMBER')


def parse_bound(payload_bytes, expected_digest, maximum_bytes):
    require(type(payload_bytes) is bytes and 0 < len(payload_bytes) <= maximum_bytes, 'INPUT_TYPE_OR_LENGTH')
    require(valid_digest(expected_digest) and digest_bytes(payload_bytes) == expected_digest, 'INPUT_IDENTITY_MISMATCH')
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


def bounded_records(record_value):
    require(type(record_value) is list and len(record_value) <= MAXIMUM_RECORDS, 'RECORD_COUNT_LIMIT_OR_TYPE')
    return record_value


def decode_payload(encoded_value, maximum_bytes):
    require(type(encoded_value) is str and 0 < len(encoded_value) <= 4 * ((maximum_bytes + 2) // 3), 'PAYLOAD_LENGTH_LIMIT')
    decoded_bytes = base64_library.b64decode(encoded_value, validate=True)
    require(0 < len(decoded_bytes) <= maximum_bytes and base64_library.b64encode(decoded_bytes).decode('ascii') == encoded_value, 'PAYLOAD_ENCODING_INVALID')
    return decoded_bytes


def context_key(record_value):
    for field_name in ('scope_digest', 'operation_digest', 'method_binding_digest'):
        require(valid_digest(record_value[field_name]), 'CONTEXT_DIGEST_INVALID')
    require(valid_identifier(record_value['fact_identifier']), 'FACT_IDENTIFIER_INVALID')
    return tuple(record_value[field_name] for field_name in ('scope_digest', 'operation_digest', 'method_binding_digest', 'fact_identifier'))


def execute_resolution(catalog_bytes, request_bytes, expected_catalog_digest, expected_request_digest):
    """Catalog admission is external. Resolve exact bytes only; never authenticate trust."""
    survivors = tuple(value if type(value) is bytes else 'INPUT_NOT_IMMUTABLE' for value in (catalog_bytes, request_bytes))
    try:
        catalog_record = parse_bound(catalog_bytes, expected_catalog_digest, MAXIMUM_CATALOG_BYTES)
        request_record = parse_bound(request_bytes, expected_request_digest, MAXIMUM_REQUEST_BYTES)
        exact_fields(catalog_record, ('schema_identifier', 'admission_records'))
        exact_fields(request_record, ('schema_identifier', 'scope_digest', 'catalog_digest', 'reference_records'))
        require(catalog_record['schema_identifier'] == 'visual-receipt-catalog/0.1' and request_record['schema_identifier'] == 'visual-receipt-request/0.1', 'PROFILE_INVALID')
        require(valid_digest(request_record['scope_digest']) and request_record['catalog_digest'] == expected_catalog_digest, 'REQUEST_CONTEXT_INVALID')
        catalog_index = {}
        context_fields = ('scope_digest', 'operation_digest', 'method_binding_digest', 'fact_identifier')
        for admission in bounded_records(catalog_record['admission_records']):
            exact_fields(admission, (*context_fields, 'receipt_digest'))
            context_identity = context_key(admission)
            require(valid_digest(admission['receipt_digest']) and context_identity not in catalog_index, 'CATALOG_ENTRY_INVALID_OR_DUPLICATE')
            catalog_index[context_identity] = admission['receipt_digest']
        seen_contexts = set()
        resolved_records = []
        for reference in bounded_records(request_record['reference_records']):
            exact_fields(reference, (*context_fields, 'receipt_digest', 'receipt_base64', 'evidence_base64'))
            context_identity = context_key(reference)
            require(reference['scope_digest'] == request_record['scope_digest'] and context_identity not in seen_contexts, 'REFERENCE_SCOPE_OR_DUPLICATE')
            seen_contexts.add(context_identity)
            require(context_identity in catalog_index and reference['receipt_digest'] == catalog_index[context_identity], 'RECEIPT_NOT_ADMITTED')
            receipt_bytes = decode_payload(reference['receipt_base64'], MAXIMUM_RECEIPT_BYTES)
            receipt = parse_bound(receipt_bytes, reference['receipt_digest'], MAXIMUM_RECEIPT_BYTES)
            exact_fields(receipt, (*context_fields, 'schema_identifier', 'producer_identifier', 'fact_state', 'evidence_digest'))
            require(receipt['schema_identifier'] == 'visual-scoped-receipt/0.1' and context_key(receipt) == context_identity, 'RECEIPT_CONTEXT_MISMATCH')
            require(valid_identifier(receipt['producer_identifier']) and type(receipt['fact_state']) is str and receipt['fact_state'] in STATES, 'RECEIPT_STATE_OR_PRODUCER_INVALID')
            evidence_bytes = decode_payload(reference['evidence_base64'], MAXIMUM_EVIDENCE_BYTES)
            require(valid_digest(receipt['evidence_digest']) and digest_bytes(evidence_bytes) == receipt['evidence_digest'], 'EVIDENCE_IDENTITY_MISMATCH')
            resolved_records.append({**{field_name: receipt[field_name] for field_name in context_fields}, 'producer_identifier': receipt['producer_identifier'], 'asserted_fact_state': receipt['fact_state'], 'evidence_digest': receipt['evidence_digest'], 'receipt_digest': reference['receipt_digest'], 'resolution_state': 'CATALOG_CORRESPONDENCE_VERIFIED'})
        report = {'outcome_state': 'REFERENCES_RESOLVED', 'catalog_digest': expected_catalog_digest, 'request_digest': expected_request_digest, 'resolved_records': resolved_records}
    except ResolutionFailure as caught_exception:
        report = {'outcome_state': 'BLOCKED', 'failure_reason': str(caught_exception), 'resolved_records': []}
    except Exception as caught_exception:
        report = {'outcome_state': 'BLOCKED', 'failure_reason': 'OPERATION_EXCEPTION', 'exception_type': type(caught_exception).__name__, 'resolved_records': []}
    report.update({'trust_state': 'EXTERNAL_CATALOG_TRUST_NOT_VERIFIED', 'fact_authority': 'ASSERTIONS_NOT_INDEPENDENTLY_VERIFIED', 'dispatch_state': 'DISPATCH_DISABLED', 'authority_effect': 'NO_AUTHORITY_GRANTED', 'acceptance_state': 'NOT_EVALUATED'})
    return report, survivors
