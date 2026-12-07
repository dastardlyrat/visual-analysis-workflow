"""Conserve discipline obligations in a digest-bound candidate study. No dispatch."""
import hashlib
import json as json_library

EXAMINATIONS = tuple('visual_lexical_analysis visual_grammar composition_analysis anatomy_analysis morphology_analysis gesture_analysis chromatic_analysis tonal_analysis surface_analysis execution_analysis rhythm_analysis cadence_analysis meter_analysis perspective_analysis negative_space_analysis iconographic_analysis narrative_analysis technical_forensics mathematical_analysis preservation_analysis'.split())
PROFILES = frozenset('descriptive structural anatomical compositional stylistic comparative forensic preservation reconstruction comprehensive'.split())
MANDATORY = 'MANDATORY_REQUIREMENT'
OPTIONAL = 'OPTIONAL_REQUIREMENT'
EXCLUDED = 'NOT_APPLICABLE'
REQUIREMENT_RANKS = {EXCLUDED: 0, OPTIONAL: 1, MANDATORY: 2}
MAXIMUM_REGISTRY_BYTES = 524288
MAXIMUM_SCOPE_BYTES = 65536
MAXIMUM_LEDGER_BYTES = 131072


class ConservationFailure(ValueError):
    pass


def require(condition_value, failure_reason):
    if not condition_value:
        raise ConservationFailure(failure_reason)


def digest_bytes(payload_bytes):
    return hashlib.sha256(payload_bytes).hexdigest()


def valid_digest(digest_value):
    return type(digest_value) is str and len(digest_value) == 64 and all(character in '0123456789abcdef' for character in digest_value)


def valid_identifier(identifier_value):
    return type(identifier_value) is str and 5 <= len(identifier_value) <= 128 and identifier_value.isascii() and all(character.isalnum() or character in '_-.' for character in identifier_value)


def unique_members(member_pairs):
    object_record = {}
    for member_name, member_value in member_pairs:
        require(member_name not in object_record, 'DUPLICATE_JSON_PROPERTY')
        object_record[member_name] = member_value
    return object_record


def reject_number(number_token):
    raise ConservationFailure('UNSUPPORTED_JSON_NUMBER')


def parse_bound(payload_bytes, expected_digest, maximum_bytes):
    require(type(payload_bytes) is bytes, 'IMMUTABLE_INPUT_REQUIRED')
    require(0 < len(payload_bytes) <= maximum_bytes, 'INPUT_LENGTH_LIMIT')
    require(valid_digest(expected_digest) and digest_bytes(payload_bytes) == expected_digest, 'INPUT_IDENTITY_MISMATCH')
    parsed_record = json_library.loads(payload_bytes.decode('utf-8'), object_pairs_hook=unique_members, parse_float=reject_number, parse_constant=reject_number)
    pending_values = [parsed_record]
    while pending_values:
        current_value = pending_values.pop()
        require(current_value is not None, 'NATIVE_NULL_PROHIBITED')
        if type(current_value) is dict:
            pending_values.extend(current_value.values())
        elif type(current_value) is list:
            pending_values.extend(current_value)
    require(type(parsed_record) is dict, 'OBJECT_REQUIRED')
    return parsed_record


def exact_fields(record_value, expected_fields):
    require(type(record_value) is dict and set(record_value) == set(expected_fields), 'RECORD_FIELDS_INVALID')


def bounded_list(record_value, maximum_items, minimum_items=0):
    require(type(record_value) is list and minimum_items <= len(record_value) <= maximum_items, 'RECORD_COUNT_LIMIT_OR_TYPE')
    return record_value


def unique_identifiers(record_value, allowed_values, maximum_items, minimum_items=0):
    identifiers = bounded_list(record_value, maximum_items, minimum_items)
    require(all(valid_identifier(identifier) and identifier in allowed_values for identifier in identifiers), 'IDENTIFIER_REFERENCE_INVALID')
    require(len(set(identifiers)) == len(identifiers), 'DUPLICATE_IDENTIFIER')
    return identifiers


def valid_reason(reason_text):
    return type(reason_text) is str and 1 <= len(reason_text.strip()) <= 2048 and len(reason_text) <= 2048


def index_profiles(registry_record):
    require(registry_record.get('schema_identifier') == 'visual-examination-profile-registry/0.1' and registry_record.get('execution_state') == 'DISPATCH_DISABLED' and registry_record.get('authority_effect') == 'NO_AUTHORITY_GRANTED', 'REGISTRY_PROFILE_INVALID')
    profiles = {}
    for profile_record in bounded_list(registry_record.get('profile_records'), 10, 10):
        require(type(profile_record) is dict, 'PROFILE_RECORD_INVALID')
        profile_identifier = profile_record.get('profile_identifier')
        require(valid_identifier(profile_identifier) and profile_identifier in PROFILES and profile_identifier not in profiles, 'PROFILE_IDENTIFIER_INVALID')
        bindings = {}
        for binding_record in bounded_list(profile_record.get('examination_bindings'), 20, 20):
            require(type(binding_record) is dict, 'BINDING_RECORD_INVALID')
            examination_identifier = binding_record.get('examination_identifier')
            requirement_level = binding_record.get('default_requirement')
            require(valid_identifier(examination_identifier) and examination_identifier in EXAMINATIONS and examination_identifier not in bindings, 'EXAMINATION_REFERENCE_INVALID')
            require(type(requirement_level) is str and requirement_level in REQUIREMENT_RANKS, 'REQUIREMENT_INVALID')
            bindings[examination_identifier] = requirement_level
        require(set(bindings) == set(EXAMINATIONS), 'EXAMINATION_POPULATION_MISMATCH')
        profiles[profile_identifier] = bindings
    require(set(profiles) == PROFILES, 'PROFILE_POPULATION_MISMATCH')
    return profiles


def obligation_identity(study_identifier, examination_identifier):
    identity_bytes = json_library.dumps([study_identifier, examination_identifier], ensure_ascii=True, separators=(',', ':')).encode('ascii')
    return 'obligation-' + digest_bytes(b'visual_study_obligation_v1\x00' + identity_bytes)


def derive_obligations(scope_record, profile_index):
    exact_fields(scope_record, ('schema_identifier', 'study_identifier', 'generation_identifier', 'predecessor_scope_digest', 'source_population_digest', 'purpose_digest', 'profile_identifiers', 'promoted_examinations', 'exclusion_records'))
    require(scope_record['schema_identifier'] == 'visual-study-scope/0.1', 'SCOPE_PROFILE_INVALID')
    require(valid_identifier(scope_record['study_identifier']) and valid_identifier(scope_record['generation_identifier']), 'STUDY_IDENTITY_INVALID')
    require(scope_record['predecessor_scope_digest'] == 'ROOT_GENERATION' or valid_digest(scope_record['predecessor_scope_digest']), 'PREDECESSOR_REFERENCE_INVALID')
    require(valid_digest(scope_record['source_population_digest']) and valid_digest(scope_record['purpose_digest']), 'SCOPE_REFERENCE_INVALID')
    selected = unique_identifiers(scope_record['profile_identifiers'], PROFILES, 10, 1)
    promoted = unique_identifiers(scope_record['promoted_examinations'], EXAMINATIONS, 20)
    if 'comparative' in selected:
        require(any(identifier in EXAMINATIONS[:17] for identifier in promoted), 'COMPARATIVE_PROPERTY_PROMOTION_REQUIRED')
    expected = {identifier: max((profile_index[profile][identifier] for profile in selected), key=REQUIREMENT_RANKS.__getitem__) for identifier in EXAMINATIONS}
    for identifier in promoted:
        expected[identifier] = MANDATORY
    exclusions = {}
    for exclusion_record in bounded_list(scope_record['exclusion_records'], 20):
        exact_fields(exclusion_record, ('examination_identifier', 'reason_text', 'evidence_digest', 'approval_reference_digest'))
        identifier = exclusion_record['examination_identifier']
        require(valid_identifier(identifier) and identifier in expected and identifier not in exclusions, 'EXCLUSION_REFERENCE_INVALID')
        require(expected[identifier] != MANDATORY, 'MANDATORY_EXCLUSION_REFUSED')
        require(valid_reason(exclusion_record['reason_text']) and valid_digest(exclusion_record['evidence_digest']) and valid_digest(exclusion_record['approval_reference_digest']), 'EXCLUSION_EVIDENCE_REFERENCE_INVALID')
        exclusions[identifier] = exclusion_record
    for identifier in EXAMINATIONS:
        expected[identifier] = EXCLUDED if identifier in exclusions else OPTIONAL if expected[identifier] == EXCLUDED else expected[identifier]
    return expected, exclusions


def evaluate_ledger(ledger_record, scope_record, scope_digest, expected, exclusions):
    exact_fields(ledger_record, ('schema_identifier', 'scope_digest', 'obligation_records'))
    require(ledger_record['schema_identifier'] == 'visual-study-obligation-ledger/0.1' and ledger_record['scope_digest'] == scope_digest, 'LEDGER_SCOPE_MISMATCH')
    observed = {}
    for obligation_record in bounded_list(ledger_record['obligation_records'], 20):
        exact_fields(obligation_record, ('obligation_identifier', 'examination_identifier', 'requirement_level', 'disposition', 'reason_text'))
        identifier = obligation_record['examination_identifier']
        require(valid_identifier(identifier) and identifier in expected and identifier not in observed, 'OBLIGATION_REFERENCE_OR_DUPLICATE')
        require(obligation_record['obligation_identifier'] == obligation_identity(scope_record['study_identifier'], identifier), 'OBLIGATION_IDENTITY_MISMATCH')
        requirement_level = expected[identifier]
        require(obligation_record['requirement_level'] == requirement_level, 'REQUIREMENT_LEVEL_MISMATCH')
        admitted_dispositions = ('NOT_APPLICABLE',) if requirement_level == EXCLUDED else ('PENDING_EXAMINATION', 'BLOCKED', 'DEFERRED') if requirement_level == OPTIONAL else ('PENDING_EXAMINATION', 'BLOCKED')
        require(obligation_record['disposition'] in admitted_dispositions, 'DISPOSITION_NOT_ADMITTED')
        require(valid_reason(obligation_record['reason_text']), 'OBLIGATION_REASON_REQUIRED')
        if identifier in exclusions:
            require(obligation_record['reason_text'] == exclusions[identifier]['reason_text'], 'EXCLUSION_REASON_MISMATCH')
        observed[identifier] = obligation_record
    require(set(observed) == set(expected), 'OBLIGATION_POPULATION_MISMATCH')
    return [observed[identifier] for identifier in EXAMINATIONS]


def execute_conservation(registry_bytes, scope_bytes, ledger_bytes, expected_registry_digest, expected_scope_digest, expected_ledger_digest):
    """Return an inert population report and exact immutable input survivors."""
    survivors = tuple(value if type(value) is bytes else 'INPUT_NOT_IMMUTABLE' for value in (registry_bytes, scope_bytes, ledger_bytes))
    try:
        registry_record = parse_bound(registry_bytes, expected_registry_digest, MAXIMUM_REGISTRY_BYTES)
        scope_record = parse_bound(scope_bytes, expected_scope_digest, MAXIMUM_SCOPE_BYTES)
        ledger_record = parse_bound(ledger_bytes, expected_ledger_digest, MAXIMUM_LEDGER_BYTES)
        profile_index = index_profiles(registry_record)
        expected, exclusions = derive_obligations(scope_record, profile_index)
        obligation_records = evaluate_ledger(ledger_record, scope_record, expected_scope_digest, expected, exclusions)
        report_record = {'outcome_state': 'POPULATION_CONSERVED', 'registry_digest': expected_registry_digest, 'scope_digest': expected_scope_digest, 'ledger_digest': expected_ledger_digest, 'study_identifier': scope_record['study_identifier'], 'generation_identifier': scope_record['generation_identifier'], 'predecessor_scope_digest': scope_record['predecessor_scope_digest'], 'obligation_records': obligation_records, 'exception_caught': False}
    except ConservationFailure as caught_exception:
        report_record = {'outcome_state': 'BLOCKED', 'failure_reason': str(caught_exception), 'obligation_records': [], 'exception_caught': True}
    except Exception as caught_exception:
        report_record = {'outcome_state': 'BLOCKED', 'failure_reason': 'OPERATION_EXCEPTION', 'exception_type': type(caught_exception).__name__, 'obligation_records': [], 'exception_caught': True}
    report_record.update({'scope_authority': 'CALLER_REFERENCES_NOT_VERIFIED', 'revision_state': 'PREDECESSOR_NOT_RESOLVED', 'stage_obligation_state': 'NOT_EVALUATED', 'dispatch_state': 'DISPATCH_DISABLED', 'authority_effect': 'NO_AUTHORITY_GRANTED', 'acceptance_state': 'NOT_EVALUATED', 'survivor_state': 'AVAILABLE' if all(type(value) is bytes for value in survivors) else 'PARTIAL_SURVIVORS'})
    return report_record, survivors
