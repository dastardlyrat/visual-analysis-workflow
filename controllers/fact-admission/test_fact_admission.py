"""Synthetic signed-review controls using ephemeral reviewer keys."""
import base64 as base64_library
import json as json_library
import unittest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import fact_admission as admission_module


def serialize(record_value):
    return json_library.dumps(record_value, sort_keys=True).encode('utf-8')


class AdmissionTests(unittest.TestCase):
    def setUp(testcase):
        testcase.private_key = Ed25519PrivateKey.generate()
        testcase.context = {'scope_digest': '1'*64, 'operation_digest': '2'*64, 'method_binding_digest': '3'*64, 'fact_identifier': 'stored_raster_verified', 'producer_identifier': 'synthetic_producer'}
        testcase.evidence = b'synthetic evidence bytes'
        testcase.policy = {**testcase.context, 'schema_identifier': 'visual-review-grant/0.1', 'reviewer_identifier': 'synthetic_reviewer', 'reviewer_public_key_base64': base64_library.b64encode(testcase.private_key.public_key().public_bytes_raw()).decode('ascii'), 'independence_evidence_digest': '4'*64, 'policy_epoch': 7, 'grant_state': 'ACTIVE_GRANT'}
        testcase.receipt = {**testcase.context, 'schema_identifier': 'visual-scoped-receipt/0.1', 'fact_state': 'ESTABLISHED_WITHIN_SCOPE', 'evidence_digest': admission_module.digest_bytes(testcase.evidence)}
        testcase.disposition = 'ADMIT_ASSERTION'

    def invoke(testcase, expected_policy='DEFAULT', expected_epoch=7, changes='DEFAULT', signing_key='DEFAULT', signature_override='DEFAULT', evidence_override='DEFAULT'):
        policy_bytes = serialize(testcase.policy)
        receipt_bytes = serialize(testcase.receipt)
        decision = {'schema_identifier': 'visual-review-decision/0.1', 'policy_digest': admission_module.digest_bytes(policy_bytes), 'policy_epoch': 7, 'receipt_digest': admission_module.digest_bytes(receipt_bytes), 'evidence_digest': testcase.receipt['evidence_digest'], 'reviewer_identifier': testcase.policy['reviewer_identifier'], 'review_disposition': testcase.disposition}
        if changes != 'DEFAULT':
            decision.update(changes)
        decision_bytes = serialize(decision)
        if signing_key == 'DEFAULT':
            signing_key = testcase.private_key
        signature_bytes = signing_key.sign(admission_module.SIGNATURE_DOMAIN + decision_bytes) if signature_override == 'DEFAULT' else signature_override
        if expected_policy == 'DEFAULT':
            expected_policy = admission_module.digest_bytes(policy_bytes)
        evidence_bytes = testcase.evidence if evidence_override == 'DEFAULT' else evidence_override
        report, survivors = admission_module.execute_admission(policy_bytes, receipt_bytes, evidence_bytes, decision_bytes, signature_bytes, expected_policy, expected_epoch)
        for original, survivor in zip((policy_bytes, receipt_bytes, evidence_bytes, decision_bytes, signature_bytes), survivors, strict=True):
            testcase.assertIs(original, survivor)
        testcase.assertEqual(report['fact_authority'], 'NO_PLANNER_FACT_EMITTED')
        testcase.assertEqual(report['independence_state'], 'INDEPENDENCE_NOT_ESTABLISHED')
        testcase.assertEqual(report['dispatch_state'], 'DISPATCH_DISABLED')
        testcase.assertEqual(report['acceptance_state'], 'NOT_EVALUATED')
        return report

    def refused(testcase, report, reason):
        testcase.assertEqual(report['outcome_state'], 'BLOCKED')
        testcase.assertEqual(report['failure_reason'], reason)
        testcase.assertNotIn('asserted_fact_state', report)

    def test_valid_signature(testcase):
        report = testcase.invoke()
        testcase.assertEqual(report['outcome_state'], 'SIGNED_REVIEW_VERIFIED')
        testcase.assertEqual(report['review_disposition'], 'ADMIT_ASSERTION')

    def test_signed_withhold(testcase):
        testcase.disposition = 'WITHHOLD_ASSERTION'
        testcase.assertEqual(testcase.invoke()['review_disposition'], 'WITHHOLD_ASSERTION')

    def test_contradicted_state_retained(testcase):
        testcase.receipt['fact_state'] = 'CONTRADICTED_REQUIREMENT'
        testcase.assertEqual(testcase.invoke()['asserted_fact_state'], 'CONTRADICTED_REQUIREMENT')

    def test_wrong_key(testcase):
        testcase.refused(testcase.invoke(signing_key=Ed25519PrivateKey.generate()), 'SIGNATURE_INVALID')

    def test_signature_tampering(testcase):
        testcase.refused(testcase.invoke(signature_override=bytes(64)), 'SIGNATURE_INVALID')

    def test_policy_pin(testcase):
        testcase.refused(testcase.invoke(expected_policy='0'*64), 'POLICY_IDENTITY_OR_LIMIT')

    def test_stale_epoch(testcase):
        testcase.refused(testcase.invoke(expected_epoch=8), 'EPOCH_MISMATCH')

    def test_invalid_epoch_type(testcase):
        testcase.refused(testcase.invoke(expected_epoch=True), 'EPOCH_INVALID')

    def test_revoked_grant(testcase):
        testcase.policy['grant_state'] = 'REVOKED_GRANT'
        testcase.refused(testcase.invoke(), 'GRANT_NOT_ACTIVE')

    def test_same_producer_reviewer(testcase):
        testcase.policy['reviewer_identifier'] = testcase.context['producer_identifier']
        testcase.refused(testcase.invoke(), 'REVIEWER_BOUNDARY_INVALID')

    def test_scope_substitution(testcase):
        testcase.receipt['scope_digest'] = '0'*64
        testcase.refused(testcase.invoke(), 'RECEIPT_CONTEXT_MISMATCH')

    def test_method_substitution(testcase):
        testcase.receipt['method_binding_digest'] = '0'*64
        testcase.refused(testcase.invoke(), 'RECEIPT_CONTEXT_MISMATCH')

    def test_authority_fact_refused(testcase):
        testcase.policy['fact_identifier'] = testcase.receipt['fact_identifier'] = 'operation_effect_authorized'
        testcase.refused(testcase.invoke(), 'FACT_OUTSIDE_REVIEW_PROFILE')

    def test_receipt_substitution(testcase):
        testcase.refused(testcase.invoke(changes={'receipt_digest': '0'*64}), 'DECISION_BINDING_MISMATCH')

    def test_evidence_substitution(testcase):
        testcase.refused(testcase.invoke(evidence_override=b'altered'), 'EVIDENCE_IDENTITY_MISMATCH')

    def test_decision_policy_substitution(testcase):
        testcase.refused(testcase.invoke(changes={'policy_digest': '0'*64}), 'DECISION_BINDING_MISMATCH')

    def test_unknown_disposition(testcase):
        testcase.refused(testcase.invoke(changes={'review_disposition': 'EXECUTE_NOW'}), 'REVIEW_DISPOSITION_INVALID')

    def test_missing_independence_reference(testcase):
        testcase.policy['independence_evidence_digest'] = 'UNKNOWN'
        testcase.refused(testcase.invoke(), 'REVIEWER_BOUNDARY_INVALID')

    def test_boolean_epoch_in_policy(testcase):
        testcase.policy['policy_epoch'] = True
        testcase.refused(testcase.invoke(), 'RECORD_VALUE_TYPE_INVALID')

    def test_invalid_fact_state(testcase):
        testcase.receipt['fact_state'] = 'APPROVED'
        testcase.refused(testcase.invoke(), 'FACT_STATE_INVALID')


if __name__ == '__main__':
    unittest.main()
