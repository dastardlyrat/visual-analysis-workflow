import base64 as base_encoding
import hashlib
import json as json_library
import pathlib
import tempfile
import unittest
from unittest import mock as mock_library
import zlib as compression_library
import bounded_recovery as recovery_module


def encode_record(record_value):
    return json_library.dumps(record_value, separators=(',', ':')).encode('utf-8')


def make_records(payload_bytes=b'known synthetic payload', compressed_state=False, payload_kind='ENCODED_SOURCE'):
    payload_digest = hashlib.sha256(payload_bytes).hexdigest()
    request_record = {'profile_name': recovery_module.PROFILE_NAME, 'expected_payload_digest': payload_digest, 'expected_byte_length': len(payload_bytes), 'expected_payload_kind': payload_kind}
    encoded_bytes = compression_library.compress(payload_bytes) if compressed_state else payload_bytes
    archive_record = {'payload_kind': payload_kind, 'payload_encoding': 'ZLIB_BASE64' if compressed_state else 'BASE64', 'payload_digest': payload_digest, 'byte_length': len(payload_bytes), 'encoded_payload': base_encoding.b64encode(encoded_bytes).decode('ascii')}
    return archive_record, request_record


class RecoveryTests(unittest.TestCase):
    def check_outcome(test_case, archive_record, request_record, expected_outcome, expected_reason='NO_FAILURE', destination_path='NO_DESTINATION'):
        archive_bytes = archive_record if type(archive_record) is bytes else encode_record(archive_record)
        request_bytes = request_record if type(request_record) is bytes else encode_record(request_record)
        result_record, preserved_request, preserved_archive, recovered_payload = recovery_module.execute_recovery(archive_bytes, request_bytes, destination_path)
        test_case.assertEqual(result_record['outcome_state'], expected_outcome)
        test_case.assertIs(preserved_request, request_bytes)
        test_case.assertIs(preserved_archive, archive_bytes)
        test_case.assertEqual(result_record['survivor_state'], 'AVAILABLE')
        test_case.assertEqual(result_record['acceptance_state'], 'NOT_EVALUATED')
        test_case.assertEqual(result_record['exception_caught'], expected_outcome != 'RECOVERED')
        if expected_reason != 'NO_FAILURE':
            test_case.assertEqual(result_record['failure_reason'], expected_reason)
        return result_record, recovered_payload

    def test_plain_recovery(test_case):
        archive_record, request_record = make_records()
        result_record, recovered_payload = test_case.check_outcome(archive_record, request_record, 'RECOVERED')
        test_case.assertEqual(recovered_payload, b'known synthetic payload')
        test_case.assertEqual(result_record['output_state'], 'NOT_REQUESTED')

    def test_compressed_recovery(test_case):
        archive_record, request_record = make_records(bytes(range(256))*100, True, 'RASTER_PIXEL_PAYLOAD')
        result_record, recovered_payload = test_case.check_outcome(archive_record, request_record, 'RECOVERED')
        test_case.assertEqual(recovered_payload, bytes(range(256))*100)

    def test_substituted_archive(test_case):
        archive_record, request_record = make_records()
        altered_archive, altered_request = make_records(b'changed synthetic payload')
        test_case.check_outcome(altered_archive, request_record, 'INTEGRITY_FAILURE', 'ARCHIVE_EXPECTATION_MISMATCH')

    def test_false_archive_declaration(test_case):
        archive_record, request_record = make_records()
        archive_record['payload_digest'] = '0'*64
        test_case.check_outcome(archive_record, request_record, 'INTEGRITY_FAILURE', 'ARCHIVE_EXPECTATION_MISMATCH')

    def test_decompression_call_bound(test_case):
        archive_record, request_record = make_records(b'abcde', True)
        actual_decoder = compression_library.decompressobj()
        decoder_spy = mock_library.Mock(wraps=actual_decoder)
        decoder_spy.eof = True
        decoder_spy.unused_data = b''
        decoder_spy.unconsumed_tail = b''
        with mock_library.patch.object(recovery_module.compression_library, 'decompressobj', return_value=decoder_spy) as decoder_factory:
            test_case.check_outcome(archive_record, request_record, 'RECOVERED')
            decoder_factory.return_value.decompress.assert_called_once_with(base_encoding.b64decode(archive_record['encoded_payload']), 6)

    def test_altered_payload(test_case):
        archive_record, request_record = make_records(b'aaaaa')
        archive_record['encoded_payload'] = 'YmJiYmI='
        test_case.check_outcome(archive_record, request_record, 'INTEGRITY_FAILURE', 'RECOVERED_IDENTITY_MISMATCH')

    def test_unknown_digest(test_case):
        archive_record, request_record = make_records()
        request_record['expected_payload_digest'] = 'UNKNOWN'
        test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'EXPECTED_DIGEST_REQUIRED')

    def test_boolean_length(test_case):
        archive_record, request_record = make_records(b'a')
        request_record['expected_byte_length'] = True
        test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'EXPECTED_LENGTH_INVALID')

    def test_empty_payload(test_case):
        archive_record, request_record = make_records(b'')
        test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'EXPECTED_LENGTH_INVALID')

    def test_length_budget(test_case):
        archive_record, request_record = make_records()
        with mock_library.patch.object(recovery_module, 'MAXIMUM_PAYLOAD_BYTES', 1):
            test_case.check_outcome(archive_record, request_record, 'BUDGET_EXHAUSTED', 'PAYLOAD_LENGTH_LIMIT')

    def test_archive_budget(test_case):
        archive_record, request_record = make_records()
        with mock_library.patch.object(recovery_module, 'MAXIMUM_ARCHIVE_BYTES', 10):
            test_case.check_outcome(archive_record, request_record, 'BUDGET_EXHAUSTED', 'JSON_INPUT_LIMIT')

    def test_invalid_base64(test_case):
        archive_record, request_record = make_records(b'abc')
        archive_record['encoded_payload'] = '!!!!'
        test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'BASE64_INVALID')

    def test_noncanonical_base64(test_case):
        archive_record, request_record = make_records(b'a')
        archive_record['encoded_payload'] = 'YR=='
        test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'BASE64_NONCANONICAL')

    def test_decompression_expansion(test_case):
        archive_record, request_record = make_records(b'a', True)
        archive_record['encoded_payload'] = base_encoding.b64encode(compression_library.compress(b'a'*1000000)).decode('ascii')
        test_case.check_outcome(archive_record, request_record, 'BUDGET_EXHAUSTED', 'DECOMPRESSION_OUTPUT_LIMIT')

    def test_truncated_compressed(test_case):
        archive_record, request_record = make_records(b'aaaaa', True)
        archive_record['encoded_payload'] = base_encoding.b64encode(compression_library.compress(b'aaaaa')[:-1]).decode('ascii')
        test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'COMPRESSED_STREAM_INCOMPLETE')

    def test_trailing_compressed(test_case):
        archive_record, request_record = make_records(b'aaaaa', True)
        archive_record['encoded_payload'] = base_encoding.b64encode(compression_library.compress(b'aaaaa')+b'extra').decode('ascii')
        test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'COMPRESSED_TRAILING_DATA')

    def test_concatenated_streams(test_case):
        archive_record, request_record = make_records(b'aaaaa', True)
        archive_record['encoded_payload'] = base_encoding.b64encode(compression_library.compress(b'aaaaa')+compression_library.compress(b'bbbb')).decode('ascii')
        test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'COMPRESSED_TRAILING_DATA')

    def test_duplicate_property(test_case):
        archive_record, request_record = make_records()
        altered_request = encode_record(request_record)[:-1]+b',"profile_name":"visual_bounded_recovery_research_v1"}'
        test_case.check_outcome(archive_record, altered_request, 'BLOCKED', 'DUPLICATE_JSON_PROPERTY')

    def test_native_null(test_case):
        archive_record, request_record = make_records()
        request_record['expected_payload_digest'] = [None]
        test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'NATIVE_NULL_PROHIBITED')

    def test_nonfinite_json(test_case):
        archive_record, request_record = make_records()
        request_record['expected_byte_length'] = float('nan')
        test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'NONFINITE_JSON_NUMBER')

    def test_unknown_encoding(test_case):
        archive_record, request_record = make_records()
        archive_record['payload_encoding'] = 'UNKNOWN'
        test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'ENCODING_UNRECOGNIZED')

    def test_exclusive_destination(test_case):
        archive_record, request_record = make_records()
        with tempfile.TemporaryDirectory() as temporary_directory:
            destination_path = pathlib.Path(temporary_directory)/'restored.bin'
            result_record, recovered_payload = test_case.check_outcome(archive_record, request_record, 'RECOVERED', destination_path=destination_path)
            test_case.assertEqual(destination_path.read_bytes(), b'known synthetic payload')
            test_case.assertEqual(result_record['output_state'], 'WRITTEN_SYNC_REQUESTED')
            test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'DESTINATION_EXISTS', destination_path)
            test_case.assertEqual(destination_path.read_bytes(), b'known synthetic payload')

    def test_failure_before_write(test_case):
        archive_record, request_record = make_records()
        archive_record['payload_digest'] = '0'*64
        with tempfile.TemporaryDirectory() as temporary_directory:
            destination_path = pathlib.Path(temporary_directory)/'restored.bin'
            result_record, recovered_payload = test_case.check_outcome(archive_record, request_record, 'INTEGRITY_FAILURE', 'ARCHIVE_EXPECTATION_MISMATCH', destination_path)
            test_case.assertEqual(result_record['output_state'], 'NOT_CREATED')
            test_case.assertFalse(destination_path.exists())

    def test_sync_failure(test_case):
        archive_record, request_record = make_records()
        with tempfile.TemporaryDirectory() as temporary_directory:
            destination_path = pathlib.Path(temporary_directory)/'restored.bin'
            with mock_library.patch.object(recovery_module.operating_system, 'fsync', side_effect=OSError('synthetic fault')):
                result_record, recovered_payload = test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'OPERATION_EXCEPTION', destination_path)
            test_case.assertEqual(result_record['output_state'], 'CREATED_UNVERIFIED')
            test_case.assertEqual(recovered_payload, b'known synthetic payload')
            test_case.assertTrue(destination_path.exists())

    def test_controller_exception(test_case):
        archive_record, request_record = make_records()
        with mock_library.patch.object(recovery_module, 'verify_payload', side_effect=RuntimeError('synthetic fault')):
            result_record, recovered_payload = test_case.check_outcome(archive_record, request_record, 'BLOCKED', 'OPERATION_EXCEPTION')
        test_case.assertEqual(recovered_payload, 'BLOCKED')

    def test_wrong_payload_kind(test_case):
        archive_record, request_record = make_records()
        request_record['expected_payload_kind'] = 'RASTER_PIXEL_PAYLOAD'
        test_case.check_outcome(archive_record, request_record, 'INTEGRITY_FAILURE', 'ARCHIVE_EXPECTATION_MISMATCH')


if __name__ == '__main__':
    unittest.main()
