"""Inert prerequisite evaluation; never dispatches or establishes evidence."""
import hashlib
import json as json_library

MAXIMUM_REGISTRY_BYTES = 262144
MAXIMUM_REQUEST_BYTES = 131072
MAXIMUM_FACT_KINDS = 128
MAXIMUM_NODES = 128
MAXIMUM_GROUPS = 64
MAXIMUM_ALTERNATIVES = 16
MAXIMUM_OPERATIONS = 64
MAXIMUM_FACTS_PER_OPERATION = 128
FACT_STATES = frozenset(('ESTABLISHED_WITHIN_SCOPE', 'UNRESOLVED_REQUIREMENT', 'BLOCKED_REQUIREMENT', 'CONTRADICTED_REQUIREMENT'))
ESTABLISHED = 'ESTABLISHED_WITHIN_SCOPE'
UNRESOLVED = 'UNRESOLVED_REQUIREMENT'
PENDING = 'PENDING_PREREQUISITES'
BLOCKED = 'BLOCKED_PREREQUISITES'
READY = 'PREREQUISITES_ESTABLISHED'


class PlanningFailure(ValueError):
    pass


def require(condition_value, failure_reason):
    if not condition_value:
        raise PlanningFailure(failure_reason)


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
    raise PlanningFailure('UNSUPPORTED_JSON_NUMBER')


def parse_bound(payload_bytes, expected_digest, maximum_bytes):
    require(type(payload_bytes) is bytes, 'IMMUTABLE_INPUT_REQUIRED')
    require(0 < len(payload_bytes) <= maximum_bytes, 'INPUT_LENGTH_LIMIT')
    require(valid_digest(expected_digest), 'EXPECTED_DIGEST_INVALID')
    require(digest_bytes(payload_bytes) == expected_digest, 'INPUT_IDENTITY_MISMATCH')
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


def index_registry(registry_record):
    require(registry_record.get('schema_identifier') == 'visual-dependency-resolution/0.1' and registry_record.get('dispatch_state') == 'DISPATCH_DISABLED' and registry_record.get('authority_effect') == 'NO_AUTHORITY_GRANTED', 'REGISTRY_PROFILE_INVALID')
    fact_identifiers = set()
    for fact_record in bounded_list(registry_record.get('fact_definitions'), MAXIMUM_FACT_KINDS, 1):
        require(type(fact_record) is dict, 'FACT_DEFINITION_INVALID')
        fact_identifier = fact_record.get('fact_identifier')
        require(valid_identifier(fact_identifier) and fact_identifier not in fact_identifiers, 'FACT_DEFINITION_INVALID')
        fact_identifiers.add(fact_identifier)
    node_index = {}
    for node_record in bounded_list(registry_record.get('node_records'), MAXIMUM_NODES, 1):
        require(type(node_record) is dict, 'NODE_INVALID')
        node_identifier = node_record.get('node_identifier')
        require(valid_identifier(node_identifier) and node_identifier not in node_index, 'NODE_IDENTIFIER_INVALID')
        groups = []
        for group_record in bounded_list(node_record.get('prerequisite_groups'), MAXIMUM_GROUPS, 1):
            exact_fields(group_record, ('any_of',))
            alternatives = []
            for alternative in bounded_list(group_record['any_of'], MAXIMUM_ALTERNATIVES, 1):
                exact_fields(alternative, ('fact_identifier',))
                fact_identifier = alternative['fact_identifier']
                require(valid_identifier(fact_identifier) and fact_identifier in fact_identifiers and fact_identifier not in alternatives, 'ALTERNATIVE_REFERENCE_INVALID')
                alternatives.append(fact_identifier)
            groups.append(tuple(alternatives))
        for output_identifier in bounded_list(node_record.get('output_candidates'), MAXIMUM_FACT_KINDS):
            require(valid_identifier(output_identifier) and output_identifier in fact_identifiers, 'OUTPUT_REFERENCE_INVALID')
        node_index[node_identifier] = tuple(groups)
    return fact_identifiers, node_index


def evaluate_operation(operation_record, fact_identifiers, node_index, scope_digest):
    exact_fields(operation_record, ('obligation_identifier', 'node_identifier', 'scope_digest', 'operation_digest', 'fact_records'))
    obligation_identifier = operation_record['obligation_identifier']
    node_identifier = operation_record['node_identifier']
    operation_digest = operation_record['operation_digest']
    require(valid_identifier(obligation_identifier) and valid_identifier(node_identifier) and node_identifier in node_index, 'OPERATION_REFERENCE_INVALID')
    require(operation_record['scope_digest'] == scope_digest and valid_digest(operation_digest), 'OPERATION_SCOPE_INVALID')
    fact_index = {}
    for fact_record in bounded_list(operation_record['fact_records'], MAXIMUM_FACTS_PER_OPERATION):
        exact_fields(fact_record, ('fact_identifier', 'scope_digest', 'operation_digest', 'fact_state', 'evidence_digest'))
        fact_identifier = fact_record['fact_identifier']
        require(valid_identifier(fact_identifier) and fact_identifier in fact_identifiers and fact_identifier not in fact_index, 'FACT_REFERENCE_OR_DUPLICATE')
        require(fact_record['scope_digest'] == scope_digest and fact_record['operation_digest'] == operation_digest, 'FACT_SCOPE_MISMATCH')
        fact_state = fact_record['fact_state']
        require(type(fact_state) is str and fact_state in FACT_STATES, 'FACT_STATE_INVALID')
        evidence_digest = fact_record['evidence_digest']
        require(valid_digest(evidence_digest) or (fact_state != ESTABLISHED and evidence_digest == 'EVIDENCE_UNAVAILABLE'), 'FACT_EVIDENCE_REFERENCE_INVALID')
        fact_index[fact_identifier] = fact_state
    group_results = []
    for alternatives in node_index[node_identifier]:
        observed_states = [fact_index.get(identifier, UNRESOLVED) for identifier in alternatives]
        group_state = READY if ESTABLISHED in observed_states else PENDING if UNRESOLVED in observed_states else BLOCKED
        group_results.append({'alternatives': list(alternatives), 'asserted_states': observed_states, 'planning_state': group_state})
    group_states = [group['planning_state'] for group in group_results]
    planning_state = BLOCKED if BLOCKED in group_states else PENDING if PENDING in group_states else READY
    return {'obligation_identifier': obligation_identifier, 'node_identifier': node_identifier, 'scope_digest': scope_digest, 'operation_digest': operation_digest, 'planning_state': planning_state, 'group_results': group_results}


def execute_planning(registry_bytes, request_bytes, expected_registry_digest, expected_request_digest):
    """Return an inert report and exact immutable inputs. Facts are caller assertions."""
    survivors = tuple(value if type(value) is bytes else 'INPUT_NOT_IMMUTABLE' for value in (registry_bytes, request_bytes))
    try:
        registry_record = parse_bound(registry_bytes, expected_registry_digest, MAXIMUM_REGISTRY_BYTES)
        request_record = parse_bound(request_bytes, expected_request_digest, MAXIMUM_REQUEST_BYTES)
        exact_fields(request_record, ('schema_identifier', 'scope_digest', 'operation_records'))
        require(request_record['schema_identifier'] == 'visual-planning-request/0.1' and valid_digest(request_record['scope_digest']), 'REQUEST_PROFILE_INVALID')
        fact_identifiers, node_index = index_registry(registry_record)
        obligation_identifiers = set()
        operation_digests = set()
        operation_results = []
        for operation_record in bounded_list(request_record['operation_records'], MAXIMUM_OPERATIONS, 1):
            result_record = evaluate_operation(operation_record, fact_identifiers, node_index, request_record['scope_digest'])
            obligation_identifier = result_record['obligation_identifier']
            operation_digest = result_record['operation_digest']
            require(obligation_identifier not in obligation_identifiers and operation_digest not in operation_digests, 'DUPLICATE_OPERATION_OR_OBLIGATION')
            obligation_identifiers.add(obligation_identifier)
            operation_digests.add(operation_digest)
            operation_results.append(result_record)
        report_record = {'outcome_state': 'PLAN_EVALUATED', 'registry_digest': expected_registry_digest, 'request_digest': expected_request_digest, 'scope_digest': request_record['scope_digest'], 'operation_results': operation_results, 'exception_caught': False}
    except PlanningFailure as caught_exception:
        report_record = {'outcome_state': 'BLOCKED', 'failure_reason': str(caught_exception), 'operation_results': [], 'exception_caught': True}
    except Exception as caught_exception:
        report_record = {'outcome_state': 'BLOCKED', 'failure_reason': 'OPERATION_EXCEPTION', 'exception_type': type(caught_exception).__name__, 'operation_results': [], 'exception_caught': True}
    report_record.update({'fact_authority': 'CALLER_ASSERTIONS_NOT_VERIFIED', 'dispatch_state': 'DISPATCH_DISABLED', 'authority_effect': 'NO_AUTHORITY_GRANTED', 'acceptance_state': 'NOT_EVALUATED', 'survivor_state': 'AVAILABLE' if all(type(value) is bytes for value in survivors) else 'PARTIAL_SURVIVORS'})
    return report_record, survivors
