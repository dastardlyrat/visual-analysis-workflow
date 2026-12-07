"""Synthetic ledgers, with the pinned registry's binding matrix projected verbatim."""
import copy as copy_library
import json as json_library
import unittest
from unittest import mock
import obligation_conservation as conservation

# Each row follows EXAMINATIONS. M mandatory, O optional, N default exclusion.
MATRIX = {
    'descriptive': 'MMMOOOMMMMOOOOMOOMOM',
    'structural': 'MMMOMOOOOOOOOMMNNMMM',
    'anatomical': 'MMOMMMOOOONNNMONNMMM',
    'compositional': 'MMMOOOMMOOMMMMMOOMMM',
    'stylistic': 'MMMOMOMMMMMMMOMOOMMM',
    'comparative': 'O' * 17 + 'MMM',
    'forensic': 'O' * 17 + 'MMM',
    'preservation': 'O' * 15 + 'NNMOM',
    'reconstruction': 'O' * 17 + 'MMM',
    'comprehensive': 'M' * 20,
}
LEVELS = {'M': conservation.MANDATORY, 'O': conservation.OPTIONAL, 'N': conservation.EXCLUDED}


def serialize(record_value):
    return json_library.dumps(record_value, sort_keys=True).encode('utf-8')


def project_registry():
    return {'schema_identifier': 'visual-examination-profile-registry/0.1', 'execution_state': 'DISPATCH_DISABLED', 'authority_effect': 'NO_AUTHORITY_GRANTED', 'profile_records': [{'profile_identifier': profile, 'examination_bindings': [{'examination_identifier': identifier, 'default_requirement': LEVELS[level]} for identifier, level in zip(conservation.EXAMINATIONS, row, strict=True)]} for profile, row in MATRIX.items()]}


class ConservationTests(unittest.TestCase):
    def setUp(testcase):
        testcase.registry = project_registry()
        testcase.scope = {'schema_identifier': 'visual-study-scope/0.1', 'study_identifier': 'study-synthetic', 'generation_identifier': 'generation-first', 'predecessor_scope_digest': 'ROOT_GENERATION', 'source_population_digest': '1' * 64, 'purpose_digest': '2' * 64, 'profile_identifiers': ['descriptive'], 'promoted_examinations': [], 'exclusion_records': []}
        testcase.ledger = testcase.create_ledger()

    def create_ledger(testcase):
        selected = testcase.scope['profile_identifiers']
        excluded = {record['examination_identifier']: record['reason_text'] for record in testcase.scope['exclusion_records']}
        records = []
        for position, identifier in enumerate(conservation.EXAMINATIONS):
            candidates = [MATRIX[profile][position] for profile in selected]
            level = 'M' if 'M' in candidates or identifier in testcase.scope['promoted_examinations'] else 'N' if identifier in excluded else 'O'
            identity_bytes = json_library.dumps([testcase.scope['study_identifier'], identifier], ensure_ascii=True, separators=(',', ':')).encode('ascii')
            expected_identity = 'obligation-' + conservation.digest_bytes(b'visual_study_obligation_v1\x00' + identity_bytes)
            records.append({'obligation_identifier': expected_identity, 'examination_identifier': identifier, 'requirement_level': LEVELS[level], 'disposition': 'NOT_APPLICABLE' if level == 'N' else 'PENDING_EXAMINATION', 'reason_text': excluded.get(identifier, 'Await examination.')})
        return {'schema_identifier': 'visual-study-obligation-ledger/0.1', 'scope_digest': conservation.digest_bytes(serialize(testcase.scope)), 'obligation_records': records}

    def invoke(testcase, registry_bytes='DEFAULT', scope_bytes='DEFAULT', ledger_bytes='DEFAULT', expected_scope='DEFAULT'):
        if registry_bytes == 'DEFAULT':
            registry_bytes = serialize(testcase.registry)
        if scope_bytes == 'DEFAULT':
            scope_bytes = serialize(testcase.scope)
        if ledger_bytes == 'DEFAULT':
            ledger_bytes = serialize(testcase.ledger)
        if expected_scope == 'DEFAULT':
            expected_scope = conservation.digest_bytes(scope_bytes)
        report, survivors = conservation.execute_conservation(registry_bytes, scope_bytes, ledger_bytes, conservation.digest_bytes(registry_bytes), expected_scope, conservation.digest_bytes(ledger_bytes))
        testcase.assertEqual(report['dispatch_state'], 'DISPATCH_DISABLED')
        testcase.assertEqual(report['acceptance_state'], 'NOT_EVALUATED')
        testcase.assertEqual(report['authority_effect'], 'NO_AUTHORITY_GRANTED')
        for original, survivor in zip((registry_bytes, scope_bytes, ledger_bytes), survivors, strict=True):
            testcase.assertIs(original, survivor)
        return report

    def assert_refusal(testcase, reason, **arguments):
        report = testcase.invoke(**arguments)
        testcase.assertEqual(report['outcome_state'], 'BLOCKED')
        testcase.assertEqual(report['failure_reason'], reason)
        testcase.assertEqual(report['obligation_records'], [])

    def exclusion(testcase, identifier):
        return {'examination_identifier': identifier, 'reason_text': 'Synthetic declared scope exclusion; not a verified fact.', 'evidence_digest': '3' * 64, 'approval_reference_digest': '4' * 64}

    def test_all_ten_profiles(testcase):
        for profile in MATRIX:
            with testcase.subTest(profile=profile):
                testcase.scope['profile_identifiers'] = [profile]
                testcase.scope['promoted_examinations'] = ['anatomy_analysis'] if profile == 'comparative' else []
                testcase.ledger = testcase.create_ledger()
                report = testcase.invoke()
                testcase.assertEqual(report['outcome_state'], 'POPULATION_CONSERVED')
                testcase.assertEqual(len(report['obligation_records']), 20)

    def test_profile_union_and_promotion(testcase):
        testcase.scope['profile_identifiers'] = ['structural', 'anatomical']
        testcase.scope['promoted_examinations'] = ['chromatic_analysis']
        testcase.ledger = testcase.create_ledger()
        report = testcase.invoke()
        levels = {record['examination_identifier']: record['requirement_level'] for record in report['obligation_records']}
        for identifier in ('anatomy_analysis', 'composition_analysis', 'chromatic_analysis'):
            testcase.assertEqual(levels[identifier], conservation.MANDATORY)
        testcase.assertEqual(levels['narrative_analysis'], conservation.OPTIONAL)

    def test_missing_obligation(testcase):
        testcase.ledger['obligation_records'].pop()
        testcase.assert_refusal('OBLIGATION_POPULATION_MISMATCH')

    def test_duplicate_obligation(testcase):
        testcase.ledger['obligation_records'][-1] = copy_library.deepcopy(testcase.ledger['obligation_records'][0])
        testcase.assert_refusal('OBLIGATION_REFERENCE_OR_DUPLICATE')

    def test_substitute_obligation(testcase):
        testcase.ledger['obligation_records'][0]['examination_identifier'] = 'unknown_examination'
        testcase.assert_refusal('OBLIGATION_REFERENCE_OR_DUPLICATE')

    def test_wrong_obligation_identity(testcase):
        testcase.ledger['obligation_records'][0]['obligation_identifier'] = 'forged-obligation'
        testcase.assert_refusal('OBLIGATION_IDENTITY_MISMATCH')

    def test_mandatory_downgrade(testcase):
        testcase.ledger['obligation_records'][0]['requirement_level'] = conservation.OPTIONAL
        testcase.assert_refusal('REQUIREMENT_LEVEL_MISMATCH')

    def test_mandatory_deferred(testcase):
        testcase.ledger['obligation_records'][0]['disposition'] = 'DEFERRED'
        testcase.assert_refusal('DISPOSITION_NOT_ADMITTED')

    def test_mandatory_exclusion(testcase):
        testcase.scope['exclusion_records'] = [testcase.exclusion('visual_lexical_analysis')]
        testcase.ledger = testcase.create_ledger()
        testcase.assert_refusal('MANDATORY_EXCLUSION_REFUSED')

    def test_promoted_exclusion(testcase):
        testcase.scope['promoted_examinations'] = ['anatomy_analysis']
        testcase.scope['exclusion_records'] = [testcase.exclusion('anatomy_analysis')]
        testcase.ledger = testcase.create_ledger()
        testcase.assert_refusal('MANDATORY_EXCLUSION_REFUSED')

    def test_explicit_optional_exclusion(testcase):
        testcase.scope['exclusion_records'] = [testcase.exclusion('anatomy_analysis')]
        testcase.ledger = testcase.create_ledger()
        report = testcase.invoke()
        testcase.assertEqual(report['obligation_records'][3]['disposition'], 'NOT_APPLICABLE')
        testcase.assertEqual(report['scope_authority'], 'CALLER_REFERENCES_NOT_VERIFIED')

    def test_exclusion_without_evidence(testcase):
        exclusion = testcase.exclusion('anatomy_analysis')
        exclusion['evidence_digest'] = 'UNKNOWN'
        testcase.scope['exclusion_records'] = [exclusion]
        testcase.ledger = testcase.create_ledger()
        testcase.assert_refusal('EXCLUSION_EVIDENCE_REFERENCE_INVALID')

    def test_exclusion_reason_substitution(testcase):
        testcase.scope['exclusion_records'] = [testcase.exclusion('anatomy_analysis')]
        testcase.ledger = testcase.create_ledger()
        testcase.ledger['obligation_records'][3]['reason_text'] = 'Different reason'
        testcase.assert_refusal('EXCLUSION_REASON_MISMATCH')

    def test_blocked_retained(testcase):
        testcase.ledger['obligation_records'][0]['disposition'] = 'BLOCKED'
        testcase.assertEqual(testcase.invoke()['obligation_records'][0]['disposition'], 'BLOCKED')

    def test_self_satisfaction_refused(testcase):
        testcase.ledger['obligation_records'][0]['disposition'] = 'SATISFIED_WITHIN_SCOPE'
        testcase.assert_refusal('DISPOSITION_NOT_ADMITTED')

    def test_comparative_promotion_required(testcase):
        testcase.scope['profile_identifiers'] = ['comparative']
        testcase.ledger = testcase.create_ledger()
        testcase.assert_refusal('COMPARATIVE_PROPERTY_PROMOTION_REQUIRED')

    def test_stale_scope(testcase):
        testcase.scope['generation_identifier'] = 'generation-second'
        testcase.assert_refusal('LEDGER_SCOPE_MISMATCH')

    def test_stable_obligation_identity_across_generation(testcase):
        first_report = testcase.invoke()
        testcase.scope['predecessor_scope_digest'] = first_report['scope_digest']
        testcase.scope['generation_identifier'] = 'generation-second'
        testcase.ledger = testcase.create_ledger()
        second_report = testcase.invoke()
        testcase.assertEqual(second_report['revision_state'], 'PREDECESSOR_NOT_RESOLVED')
        testcase.assertEqual([record['obligation_identifier'] for record in first_report['obligation_records']], [record['obligation_identifier'] for record in second_report['obligation_records']])
        testcase.assertNotEqual(first_report['scope_digest'], second_report['scope_digest'])

    def test_missing_profile_record(testcase):
        testcase.registry['profile_records'].pop()
        testcase.assert_refusal('RECORD_COUNT_LIMIT_OR_TYPE')

    def test_duplicate_discipline_in_registry(testcase):
        records = testcase.registry['profile_records'][0]['examination_bindings']
        records[-1] = copy_library.deepcopy(records[0])
        testcase.assert_refusal('EXAMINATION_REFERENCE_INVALID')

    def test_scope_digest_mismatch(testcase):
        testcase.assert_refusal('INPUT_IDENTITY_MISMATCH', expected_scope='0' * 64)

    def test_duplicate_json_property(testcase):
        scope_bytes = serialize(testcase.scope)[:-1] + b', "purpose_digest": "duplicate"}'
        testcase.assert_refusal('DUPLICATE_JSON_PROPERTY', scope_bytes=scope_bytes)

    def test_native_null(testcase):
        testcase.scope['purpose_digest'] = None
        testcase.assert_refusal('NATIVE_NULL_PROHIBITED')

    def test_bound(testcase):
        with mock.patch.object(conservation, 'MAXIMUM_LEDGER_BYTES', 10):
            testcase.assert_refusal('INPUT_LENGTH_LIMIT')


if __name__ == '__main__':
    unittest.main()
