"""Real signed synthetic review envelopes; no real trust or keys persisted."""
import base64 as base64_library
import copy as copy_library
import json as json_library
import unittest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import fact_admission as review_module
import contradiction_reconciliation as reconciliation_module


def serialize(record_value):
    return json_library.dumps(record_value, sort_keys=True).encode('utf-8')


def encode(payload_bytes):
    return base64_library.b64encode(payload_bytes).decode('ascii')


class ReconciliationTests(unittest.TestCase):
    def setUp(testcase):
        testcase.context = {'scope_digest': '1'*64, 'operation_digest': '2'*64, 'method_binding_digest': '3'*64, 'fact_identifier': 'stored_raster_verified'}
        testcase.manifest = {'schema_identifier': 'visual-review-population/0.1', **testcase.context, 'policy_epoch': 7, 'review_slots': []}
        testcase.envelopes = []
        testcase.add_review('first_slot', 'first_reviewer')
        testcase.add_review('second_slot', 'second_reviewer')

    def add_review(testcase, slot_identifier, reviewer_identifier, asserted_state='ESTABLISHED_WITHIN_SCOPE', disposition='ADMIT_ASSERTION', signing_key='GENERATE', context_override='UNCHANGED'):
        if signing_key == 'GENERATE':
            signing_key = Ed25519PrivateKey.generate()
        context = {**testcase.context, 'producer_identifier': 'synthetic_producer'}
        if context_override != 'UNCHANGED':
            context.update(context_override)
        evidence_bytes = ('synthetic evidence for ' + slot_identifier).encode('ascii')
        policy = {**context, 'schema_identifier': 'visual-review-grant/0.1', 'reviewer_identifier': reviewer_identifier, 'reviewer_public_key_base64': encode(signing_key.public_key().public_bytes_raw()), 'independence_evidence_digest': '4'*64, 'policy_epoch': 7, 'grant_state': 'ACTIVE_GRANT'}
        receipt = {**context, 'schema_identifier': 'visual-scoped-receipt/0.1', 'fact_state': asserted_state, 'evidence_digest': review_module.digest_bytes(evidence_bytes)}
        policy_bytes, receipt_bytes = serialize(policy), serialize(receipt)
        decision = {'schema_identifier': 'visual-review-decision/0.1', 'policy_digest': review_module.digest_bytes(policy_bytes), 'policy_epoch': 7, 'receipt_digest': review_module.digest_bytes(receipt_bytes), 'evidence_digest': receipt['evidence_digest'], 'reviewer_identifier': reviewer_identifier, 'review_disposition': disposition}
        decision_bytes = serialize(decision)
        signature_bytes = signing_key.sign(review_module.SIGNATURE_DOMAIN + decision_bytes)
        testcase.manifest['review_slots'].append({'slot_identifier': slot_identifier, 'policy_digest': decision['policy_digest'], 'decision_digest': review_module.digest_bytes(decision_bytes)})
        testcase.envelopes.append({'slot_identifier': slot_identifier, **dict(zip(reconciliation_module.PAYLOAD_FIELDS, map(encode, (policy_bytes, receipt_bytes, evidence_bytes, decision_bytes, signature_bytes)), strict=True))})
        return signing_key

    def invoke(testcase, expected_manifest='COMPUTE', expected_request='COMPUTE', epoch_value=7, raw_request='SERIALIZE'):
        manifest_bytes = serialize(testcase.manifest)
        if expected_manifest == 'COMPUTE':
            expected_manifest = review_module.digest_bytes(manifest_bytes)
        request_bytes = serialize({'schema_identifier': 'visual-review-reconciliation-request/0.1', 'manifest_digest': expected_manifest, 'review_envelopes': testcase.envelopes}) if raw_request == 'SERIALIZE' else raw_request
        if expected_request == 'COMPUTE':
            expected_request = review_module.digest_bytes(request_bytes)
        report, survivors = reconciliation_module.execute_reconciliation(manifest_bytes, request_bytes, expected_manifest, expected_request, epoch_value)
        testcase.assertIs(survivors[0], manifest_bytes)
        testcase.assertIs(survivors[1], request_bytes)
        for field_name, expected_value in {'trust_state':'EXTERNAL_POPULATION_CUSTODY_NOT_VERIFIED', 'independence_state':'INDEPENDENCE_NOT_ESTABLISHED', 'fact_authority':'NO_PLANNER_FACT_EMITTED', 'dispatch_state':'DISPATCH_DISABLED', 'authority_effect':'NO_AUTHORITY_GRANTED', 'acceptance_state':'NOT_EVALUATED'}.items():
            testcase.assertEqual(report[field_name], expected_value)
        return report

    def disposition(testcase, expected_value):
        report = testcase.invoke()
        testcase.assertEqual(report['outcome_state'], 'REVIEW_POPULATION_ACCOUNTED')
        testcase.assertEqual(report['reconciliation_disposition'], expected_value)
        testcase.assertEqual(len(report['slot_results']), len(testcase.manifest['review_slots']))
        return report

    def refuse(testcase, report, reason):
        testcase.assertEqual(report['outcome_state'], 'BLOCKED')
        testcase.assertEqual(report['failure_reason'], reason)
        testcase.assertEqual(report['slot_results'], [])

    def test_unanimous_candidate(testcase):
        testcase.disposition('CONCORDANT_SUPPORT_CANDIDATE')

    def test_one_contradiction_defeats_two_supports(testcase):
        testcase.add_review('third_slot', 'third_reviewer', 'CONTRADICTED_REQUIREMENT')
        report = testcase.disposition('CONFLICTING_ASSERTIONS')
        testcase.assertTrue(report['diagnostic_flags']['contradiction_present'])
        testcase.assertTrue(report['diagnostic_flags']['support_present'])
        testcase.assertEqual(len(report['slot_results']), 3)

    def test_only_contradictions(testcase):
        testcase.manifest['review_slots'].clear()
        testcase.envelopes.clear()
        testcase.add_review('first_slot', 'first_reviewer', 'CONTRADICTED_REQUIREMENT')
        testcase.add_review('second_slot', 'second_reviewer', 'CONTRADICTED_REQUIREMENT')
        testcase.disposition('CONTRADICTED_ASSERTIONS_PRESENT')

    def test_withheld_positive(testcase):
        testcase.add_review('third_slot', 'third_reviewer', disposition='WITHHOLD_ASSERTION')
        testcase.disposition('WITHHOLDING_DECISION_PRESENT')

    def test_withheld_contradiction_preserved(testcase):
        testcase.add_review('third_slot', 'third_reviewer', 'CONTRADICTED_REQUIREMENT', 'WITHHOLD_ASSERTION')
        report = testcase.disposition('WITHHOLDING_DECISION_PRESENT')
        testcase.assertEqual(report['slot_results'][-1]['verification_record']['asserted_fact_state'], 'CONTRADICTED_REQUIREMENT')

    def test_blocked_assertion(testcase):
        testcase.add_review('third_slot', 'third_reviewer', 'BLOCKED_REQUIREMENT')
        testcase.disposition('BLOCKED_ASSERTIONS_PRESENT')

    def test_unresolved_assertion(testcase):
        testcase.add_review('third_slot', 'third_reviewer', 'UNRESOLVED_REQUIREMENT')
        testcase.disposition('REVIEW_POPULATION_PENDING')

    def test_missing_pinned_decision(testcase):
        testcase.envelopes.pop()
        report = testcase.disposition('REVIEW_POPULATION_PENDING')
        testcase.assertEqual(report['slot_results'][-1]['slot_state'], 'EXPECTED_REVIEW_MISSING')

    def test_awaiting_slot(testcase):
        testcase.manifest['review_slots'].append({'slot_identifier':'third_slot','policy_digest':'5'*64,'decision_digest':reconciliation_module.AWAITING_DECISION})
        report = testcase.disposition('REVIEW_POPULATION_PENDING')
        testcase.assertEqual(report['slot_results'][-1]['slot_state'], 'AWAITING_SIGNED_REVIEW')

    def test_missing_contradictory_review_never_agreement(testcase):
        testcase.add_review('third_slot', 'third_reviewer', 'CONTRADICTED_REQUIREMENT')
        testcase.envelopes.pop()
        testcase.disposition('REVIEW_POPULATION_PENDING')

    def test_wrong_signature_keeps_other_reviews(testcase):
        testcase.envelopes[-1]['signature_base64'] = encode(bytes(64))
        report = testcase.disposition('REVIEW_VERIFICATION_BLOCKED')
        testcase.assertEqual(report['slot_results'][0]['slot_state'], 'SIGNED_REVIEW_VERIFIED')
        testcase.assertEqual(report['slot_results'][1]['failure_reason'], 'SIGNATURE_INVALID')

    def test_conflict_with_missing_slot(testcase):
        testcase.add_review('third_slot', 'third_reviewer', 'CONTRADICTED_REQUIREMENT')
        testcase.envelopes.pop(1)
        report = testcase.disposition('CONFLICTING_ASSERTIONS')
        testcase.assertTrue(report['diagnostic_flags']['incomplete_population'])

    def test_evidence_substitution(testcase):
        testcase.envelopes[-1]['evidence_base64'] = encode(b'altered')
        testcase.disposition('REVIEW_VERIFICATION_BLOCKED')

    def test_decision_substitution(testcase):
        testcase.envelopes[-1]['decision_base64'] = testcase.envelopes[0]['decision_base64']
        report = testcase.disposition('REVIEW_VERIFICATION_BLOCKED')
        testcase.assertEqual(report['slot_results'][1]['failure_reason'], 'DECISION_IDENTITY_MISMATCH')

    def test_scope_substitution(testcase):
        testcase.add_review('third_slot', 'third_reviewer', context_override={'scope_digest':'0'*64})
        report = testcase.disposition('REVIEW_VERIFICATION_BLOCKED')
        testcase.assertEqual(report['slot_results'][-1]['failure_reason'], 'REVIEW_CONTEXT_MISMATCH')

    def test_method_substitution(testcase):
        testcase.add_review('third_slot', 'third_reviewer', context_override={'method_binding_digest':'0'*64})
        testcase.disposition('REVIEW_VERIFICATION_BLOCKED')

    def test_same_reviewer_different_keys(testcase):
        testcase.add_review('third_slot', 'first_reviewer')
        testcase.disposition('REVIEWER_IDENTITY_OVERLAP')

    def test_same_key_different_reviewers(testcase):
        shared_key = testcase.add_review('third_slot', 'third_reviewer')
        testcase.add_review('fourth_slot', 'fourth_reviewer', signing_key=shared_key)
        testcase.disposition('REVIEWER_IDENTITY_OVERLAP')

    def test_duplicate_slot(testcase):
        testcase.manifest['review_slots'].append(copy_library.deepcopy(testcase.manifest['review_slots'][0]))
        testcase.refuse(testcase.invoke(), 'SLOT_IDENTITY_INVALID_OR_DUPLICATE')

    def test_duplicate_decision(testcase):
        slot_record = copy_library.deepcopy(testcase.manifest['review_slots'][0])
        slot_record['slot_identifier'] = 'third_slot'
        testcase.manifest['review_slots'].append(slot_record)
        testcase.refuse(testcase.invoke(), 'DECISION_IDENTITY_INVALID_OR_DUPLICATE')

    def test_duplicate_envelope(testcase):
        testcase.envelopes.append(copy_library.deepcopy(testcase.envelopes[0]))
        testcase.refuse(testcase.invoke(), 'ENVELOPE_SLOT_INVALID_OR_DUPLICATE')

    def test_unpinned_extra_envelope(testcase):
        testcase.envelopes[-1]['slot_identifier'] = 'unknown_slot'
        testcase.refuse(testcase.invoke(), 'ENVELOPE_SLOT_INVALID_OR_DUPLICATE')

    def test_awaiting_slot_cannot_receive_unpinned_decision(testcase):
        testcase.manifest['review_slots'][-1]['decision_digest'] = reconciliation_module.AWAITING_DECISION
        testcase.refuse(testcase.invoke(), 'UNPINNED_DECISION_REFUSED')

    def test_external_manifest_pin(testcase):
        testcase.refuse(testcase.invoke(expected_manifest='0'*64), 'INPUT_IDENTITY_MISMATCH')

    def test_request_pin(testcase):
        testcase.refuse(testcase.invoke(expected_request='0'*64), 'INPUT_IDENTITY_MISMATCH')

    def test_epoch_mismatch(testcase):
        testcase.refuse(testcase.invoke(epoch_value=8), 'EPOCH_MISMATCH')

    def test_authority_fact_refused(testcase):
        testcase.manifest['fact_identifier'] = 'operation_effect_authorized'
        testcase.refuse(testcase.invoke(), 'FACT_OUTSIDE_REVIEW_PROFILE')

    def test_null_request(testcase):
        testcase.refuse(testcase.invoke(raw_request=b'{"review_envelopes":null}'), 'NATIVE_NULL_PROHIBITED')

    def test_duplicate_json(testcase):
        testcase.refuse(testcase.invoke(raw_request=b'{"manifest_digest":"first","manifest_digest":"second"}'), 'DUPLICATE_JSON_PROPERTY')

    def test_request_order_invariance(testcase):
        testcase.add_review('third_slot', 'third_reviewer', 'CONTRADICTED_REQUIREMENT')
        first_report = testcase.invoke()
        testcase.envelopes.reverse()
        second_report = testcase.invoke()
        testcase.assertEqual(first_report['slot_results'], second_report['slot_results'])
        testcase.assertEqual(first_report['diagnostic_flags'], second_report['diagnostic_flags'])
        testcase.assertEqual(first_report['reconciliation_disposition'], second_report['reconciliation_disposition'])

    def test_population_minimum(testcase):
        testcase.manifest['review_slots'].pop()
        testcase.refuse(testcase.invoke(), 'REVIEW_POPULATION_LIMIT')


if __name__ == '__main__':
    unittest.main()
