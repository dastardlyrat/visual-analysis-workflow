"""Synthetic truth-table and scoped-identity controls; no dispatch."""
import copy as copy_library
import json as json_library
import unittest
from unittest import mock
import planning_controller as planner_module


def serialize(record_value):
    return json_library.dumps(record_value, sort_keys=True).encode('utf-8')


class PlanningTests(unittest.TestCase):
    def setUp(testcase):
        testcase.scope_digest = '1' * 64
        testcase.registry = {'schema_identifier': 'visual-dependency-resolution/0.1', 'dispatch_state': 'DISPATCH_DISABLED', 'authority_effect': 'NO_AUTHORITY_GRANTED', 'fact_definitions': [{'fact_identifier': identifier} for identifier in ('source_integrity', 'manual_method', 'model_method', 'output_evidence')], 'node_records': [{'node_identifier': 'route_descriptive', 'prerequisite_groups': [{'any_of': [{'fact_identifier': 'source_integrity'}]}, {'any_of': [{'fact_identifier': 'manual_method'}, {'fact_identifier': 'model_method'}]}], 'output_candidates': ['output_evidence']}, {'node_identifier': 'route_followup', 'prerequisite_groups': [{'any_of': [{'fact_identifier': 'output_evidence'}]}], 'output_candidates': []}]}
        testcase.request = {'schema_identifier': 'visual-planning-request/0.1', 'scope_digest': testcase.scope_digest, 'operation_records': [testcase.operation('obligation_first', 'route_descriptive', '2' * 64, [('source_integrity', planner_module.ESTABLISHED), ('manual_method', planner_module.ESTABLISHED)])]}

    def operation(testcase, obligation_identifier, node_identifier, operation_digest, states):
        return {'obligation_identifier': obligation_identifier, 'node_identifier': node_identifier, 'scope_digest': testcase.scope_digest, 'operation_digest': operation_digest, 'fact_records': [{'fact_identifier': identifier, 'scope_digest': testcase.scope_digest, 'operation_digest': operation_digest, 'fact_state': state, 'evidence_digest': '3' * 64 if state == planner_module.ESTABLISHED else 'EVIDENCE_UNAVAILABLE'} for identifier, state in states]}

    def invoke(testcase, registry_bytes='DEFAULT', request_bytes='DEFAULT', expected_registry='DEFAULT', expected_request='DEFAULT'):
        if registry_bytes == 'DEFAULT':
            registry_bytes = serialize(testcase.registry)
        if request_bytes == 'DEFAULT':
            request_bytes = serialize(testcase.request)
        if expected_registry == 'DEFAULT':
            expected_registry = planner_module.digest_bytes(registry_bytes)
        if expected_request == 'DEFAULT':
            expected_request = planner_module.digest_bytes(request_bytes)
        report, survivors = planner_module.execute_planning(registry_bytes, request_bytes, expected_registry, expected_request)
        testcase.assertEqual(report['dispatch_state'], 'DISPATCH_DISABLED')
        testcase.assertEqual(report['authority_effect'], 'NO_AUTHORITY_GRANTED')
        testcase.assertEqual(report['acceptance_state'], 'NOT_EVALUATED')
        testcase.assertEqual(report['fact_authority'], 'CALLER_ASSERTIONS_NOT_VERIFIED')
        for original, survivor in zip((registry_bytes, request_bytes), survivors, strict=True):
            if type(original) is bytes:
                testcase.assertIs(survivor, original)
            else:
                testcase.assertEqual(survivor, 'INPUT_NOT_IMMUTABLE')
        return report

    def assert_blocked(testcase, report, reason):
        testcase.assertEqual(report['outcome_state'], 'BLOCKED')
        testcase.assertEqual(report['failure_reason'], reason)
        testcase.assertEqual(report['operation_results'], [])

    def test_manual_alternative(testcase):
        report = testcase.invoke()
        testcase.assertEqual(report['operation_results'][0]['planning_state'], planner_module.READY)

    def test_unresolved_alternative(testcase):
        testcase.request['operation_records'][0]['fact_records'][1]['fact_state'] = 'BLOCKED_REQUIREMENT'
        testcase.assertEqual(testcase.invoke()['operation_results'][0]['planning_state'], planner_module.PENDING)

    def test_all_alternatives_blocked(testcase):
        testcase.request['operation_records'][0] = testcase.operation('obligation_first', 'route_descriptive', '2' * 64, [('source_integrity', planner_module.ESTABLISHED), ('manual_method', 'BLOCKED_REQUIREMENT'), ('model_method', 'CONTRADICTED_REQUIREMENT')])
        testcase.assertEqual(testcase.invoke()['operation_results'][0]['planning_state'], planner_module.BLOCKED)

    def test_integrity_block_overrides_alternative(testcase):
        testcase.request['operation_records'][0]['fact_records'][0]['fact_state'] = 'CONTRADICTED_REQUIREMENT'
        testcase.assertEqual(testcase.invoke()['operation_results'][0]['planning_state'], planner_module.BLOCKED)

    def test_no_output_promotion_and_obligation_conservation(testcase):
        testcase.request['operation_records'].append(testcase.operation('obligation_second', 'route_followup', '4' * 64, []))
        results = testcase.invoke()['operation_results']
        testcase.assertEqual([record['obligation_identifier'] for record in results], ['obligation_first', 'obligation_second'])
        testcase.assertEqual([record['planning_state'] for record in results], [planner_module.READY, planner_module.PENDING])

    def test_wrong_scope(testcase):
        testcase.request['operation_records'][0]['fact_records'][0]['scope_digest'] = '4' * 64
        testcase.assert_blocked(testcase.invoke(), 'FACT_SCOPE_MISMATCH')

    def test_wrong_operation(testcase):
        testcase.request['operation_records'][0]['fact_records'][0]['operation_digest'] = '4' * 64
        testcase.assert_blocked(testcase.invoke(), 'FACT_SCOPE_MISMATCH')

    def test_duplicate_fact(testcase):
        facts = testcase.request['operation_records'][0]['fact_records']
        facts.append(copy_library.deepcopy(facts[0]))
        testcase.assert_blocked(testcase.invoke(), 'FACT_REFERENCE_OR_DUPLICATE')

    def test_duplicate_obligation(testcase):
        testcase.request['operation_records'].append(testcase.operation('obligation_first', 'route_followup', '4' * 64, []))
        testcase.assert_blocked(testcase.invoke(), 'DUPLICATE_OPERATION_OR_OBLIGATION')

    def test_duplicate_operation(testcase):
        testcase.request['operation_records'].append(testcase.operation('obligation_second', 'route_followup', '2' * 64, []))
        testcase.assert_blocked(testcase.invoke(), 'DUPLICATE_OPERATION_OR_OBLIGATION')

    def test_expected_digest_mismatch(testcase):
        testcase.assert_blocked(testcase.invoke(expected_registry='0' * 64), 'INPUT_IDENTITY_MISMATCH')
        testcase.assert_blocked(testcase.invoke(expected_request='0' * 64), 'INPUT_IDENTITY_MISMATCH')

    def test_duplicate_json_key(testcase):
        request_bytes = serialize(testcase.request)[:-1] + b', "scope_digest": "duplicate"}'
        testcase.assert_blocked(testcase.invoke(request_bytes=request_bytes), 'DUPLICATE_JSON_PROPERTY')

    def test_native_null(testcase):
        testcase.request['operation_records'][0]['fact_records'][0]['evidence_digest'] = None
        testcase.assert_blocked(testcase.invoke(), 'NATIVE_NULL_PROHIBITED')

    def test_invalid_evidence_reference(testcase):
        testcase.request['operation_records'][0]['fact_records'][0]['evidence_digest'] = 'EVIDENCE_UNAVAILABLE'
        testcase.assert_blocked(testcase.invoke(), 'FACT_EVIDENCE_REFERENCE_INVALID')

    def test_missing_node_reference(testcase):
        testcase.request['operation_records'][0]['node_identifier'] = 'route_unknown'
        testcase.assert_blocked(testcase.invoke(), 'OPERATION_REFERENCE_INVALID')

    def test_missing_fact_reference(testcase):
        testcase.registry['node_records'][0]['prerequisite_groups'][0]['any_of'][0]['fact_identifier'] = 'fact_unknown'
        testcase.assert_blocked(testcase.invoke(), 'ALTERNATIVE_REFERENCE_INVALID')

    def test_size_limit(testcase):
        with mock.patch.object(planner_module, 'MAXIMUM_REQUEST_BYTES', 10):
            testcase.assert_blocked(testcase.invoke(), 'INPUT_LENGTH_LIMIT')

    def test_operation_limit(testcase):
        with mock.patch.object(planner_module, 'MAXIMUM_OPERATIONS', 0):
            testcase.assert_blocked(testcase.invoke(), 'RECORD_COUNT_LIMIT_OR_TYPE')

    def test_registry_cannot_enable_dispatch(testcase):
        testcase.registry['dispatch_state'] = 'DISPATCH_ENABLED'
        testcase.assert_blocked(testcase.invoke(), 'REGISTRY_PROFILE_INVALID')

    def test_invalid_extra_request_field(testcase):
        testcase.request['dispatch_state'] = 'DISPATCH_ENABLED'
        testcase.assert_blocked(testcase.invoke(), 'RECORD_FIELDS_INVALID')


if __name__ == '__main__':
    unittest.main()
