import base64
import copy
import json
import unittest
import receipt_resolution as resolver


def serialize(record_value):
    return json.dumps(record_value, sort_keys=True).encode('utf-8')


def encode(payload_bytes):
    return base64.b64encode(payload_bytes).decode('ascii')


class ResolutionTests(unittest.TestCase):
    def setUp(testcase):
        testcase.context = {'scope_digest': '1'*64, 'operation_digest': '2'*64, 'method_binding_digest': '3'*64, 'fact_identifier': 'source_integrity_verified'}
        testcase.evidence = b'synthetic evidence fixture'
        testcase.receipt = {**testcase.context, 'schema_identifier': 'visual-scoped-receipt/0.1', 'producer_identifier': 'synthetic_producer', 'fact_state': 'ESTABLISHED_WITHIN_SCOPE', 'evidence_digest': resolver.digest_bytes(testcase.evidence)}
        testcase.catalog = {'schema_identifier': 'visual-receipt-catalog/0.1', 'admission_records': []}
        testcase.request = {'schema_identifier': 'visual-receipt-request/0.1', 'scope_digest': testcase.context['scope_digest'], 'catalog_digest': 'PENDING', 'reference_records': []}
        testcase.bind_receipt()

    def bind_receipt(testcase):
        receipt_bytes = serialize(testcase.receipt)
        receipt_digest = resolver.digest_bytes(receipt_bytes)
        testcase.catalog['admission_records'] = [{**testcase.context, 'receipt_digest': receipt_digest}]
        testcase.request['reference_records'] = [{**testcase.context, 'receipt_digest': receipt_digest, 'receipt_base64': encode(receipt_bytes), 'evidence_base64': encode(testcase.evidence)}]

    def invoke(testcase, expected_catalog='DEFAULT', expected_request='DEFAULT', raw_request='DEFAULT'):
        catalog_bytes = serialize(testcase.catalog)
        testcase.request['catalog_digest'] = resolver.digest_bytes(catalog_bytes)
        request_bytes = serialize(testcase.request) if raw_request == 'DEFAULT' else raw_request
        if expected_catalog == 'DEFAULT':
            expected_catalog = resolver.digest_bytes(catalog_bytes)
        if expected_request == 'DEFAULT':
            expected_request = resolver.digest_bytes(request_bytes)
        report, survivors = resolver.execute_resolution(catalog_bytes, request_bytes, expected_catalog, expected_request)
        testcase.assertIs(survivors[0], catalog_bytes)
        testcase.assertIs(survivors[1], request_bytes)
        testcase.assertEqual(report['dispatch_state'], 'DISPATCH_DISABLED')
        testcase.assertEqual(report['acceptance_state'], 'NOT_EVALUATED')
        testcase.assertEqual(report['fact_authority'], 'ASSERTIONS_NOT_INDEPENDENTLY_VERIFIED')
        return report

    def refused(testcase, report, reason):
        testcase.assertEqual(report['outcome_state'], 'BLOCKED')
        testcase.assertEqual(report['failure_reason'], reason)
        testcase.assertEqual(report['resolved_records'], [])

    def test_exact_correspondence(testcase):
        report = testcase.invoke()
        testcase.assertEqual(report['outcome_state'], 'REFERENCES_RESOLVED')
        testcase.assertEqual(report['resolved_records'][0]['asserted_fact_state'], 'ESTABLISHED_WITHIN_SCOPE')

    def test_negative_assertion_retained(testcase):
        testcase.receipt['fact_state'] = 'CONTRADICTED_REQUIREMENT'
        testcase.bind_receipt()
        testcase.assertEqual(testcase.invoke()['resolved_records'][0]['asserted_fact_state'], 'CONTRADICTED_REQUIREMENT')

    def test_catalog_digest(testcase):
        testcase.refused(testcase.invoke(expected_catalog='0'*64), 'INPUT_IDENTITY_MISMATCH')

    def test_request_digest(testcase):
        testcase.refused(testcase.invoke(expected_request='0'*64), 'INPUT_IDENTITY_MISMATCH')

    def test_catalog_missing(testcase):
        testcase.catalog['admission_records'] = []
        testcase.refused(testcase.invoke(), 'RECEIPT_NOT_ADMITTED')

    def test_changed_receipt(testcase):
        testcase.request['reference_records'][0]['receipt_base64'] = encode(b'{}')
        testcase.refused(testcase.invoke(), 'INPUT_IDENTITY_MISMATCH')

    def test_changed_evidence(testcase):
        testcase.request['reference_records'][0]['evidence_base64'] = encode(b'altered')
        testcase.refused(testcase.invoke(), 'EVIDENCE_IDENTITY_MISMATCH')

    def test_cross_scope(testcase):
        testcase.request['reference_records'][0]['scope_digest'] = '0'*64
        testcase.refused(testcase.invoke(), 'REFERENCE_SCOPE_OR_DUPLICATE')

    def test_cross_method(testcase):
        testcase.request['reference_records'][0]['method_binding_digest'] = '0'*64
        testcase.refused(testcase.invoke(), 'RECEIPT_NOT_ADMITTED')

    def test_receipt_context_mismatch(testcase):
        testcase.receipt['operation_digest'] = '0'*64
        testcase.bind_receipt()
        testcase.refused(testcase.invoke(), 'RECEIPT_CONTEXT_MISMATCH')

    def test_duplicate_catalog(testcase):
        testcase.catalog['admission_records'].append(copy.deepcopy(testcase.catalog['admission_records'][0]))
        testcase.refused(testcase.invoke(), 'CATALOG_ENTRY_INVALID_OR_DUPLICATE')

    def test_duplicate_reference(testcase):
        testcase.request['reference_records'].append(copy.deepcopy(testcase.request['reference_records'][0]))
        testcase.refused(testcase.invoke(), 'REFERENCE_SCOPE_OR_DUPLICATE')

    def test_unknown_state(testcase):
        testcase.receipt['fact_state'] = 'APPROVED'
        testcase.bind_receipt()
        testcase.refused(testcase.invoke(), 'RECEIPT_STATE_OR_PRODUCER_INVALID')

    def test_duplicate_json(testcase):
        testcase.refused(testcase.invoke(raw_request=b'{"scope_digest":"first","scope_digest":"second"}'), 'DUPLICATE_JSON_PROPERTY')

    def test_null_json(testcase):
        testcase.refused(testcase.invoke(raw_request=b'{"scope_digest":null}'), 'NATIVE_NULL_PROHIBITED')

    def test_empty_references_do_not_create_facts(testcase):
        testcase.request['reference_records'] = []
        testcase.assertEqual(testcase.invoke()['resolved_records'], [])


if __name__ == '__main__':
    unittest.main()
