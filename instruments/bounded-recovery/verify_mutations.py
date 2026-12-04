"""Use isolated synthetic copies; require assertion failure rather than execution error."""
import json as json_library
import pathlib
import subprocess
import sys as system_library
import tempfile

MUTATION_CASES = (
    ('ignore_expected_archive_identity', "if (archive_record['payload_digest'] != expected_digest or", "if (False or", 'test_false_archive_declaration'),
    ('ignore_recovered_digest', 'or digest_bytes(recovered_bytes) != expected_digest:', ':', 'test_altered_payload'),
    ('accept_duplicate_property', 'if member_name in object_record:', 'if False:', 'test_duplicate_property'),
    ('accept_native_null', 'if record_value is None:', 'if False:', 'test_native_null'),
    ('ignore_payload_budget', 'if expected_length > MAXIMUM_PAYLOAD_BYTES:', 'if False:', 'test_length_budget'),
    ('unbounded_decompress_call', 'decoder_object.decompress(compressed_bytes, expected_length + 1)', 'decoder_object.decompress(compressed_bytes)', 'test_decompression_call_bound'),
    ('accept_trailing_data', 'if decoder_object.unused_data:', 'if False:', 'test_trailing_compressed'),
    ('accept_noncanonical_base64', "if base_encoding.b64encode(decoded_bytes).decode('ascii') != encoded_text:", 'if False:', 'test_noncanonical_base64'),
    ('overwrite_destination', "destination_path.open('xb')", "destination_path.open('wb')", 'test_exclusive_destination'),
    ('hide_sync_failure_state', "output_state = 'CREATED_UNVERIFIED'", "output_state = 'WRITTEN_SYNC_REQUESTED'", 'test_sync_failure'),
)


def main_function():
    source_directory = pathlib.Path(__file__).resolve().parent
    implementation_text = (source_directory / 'bounded_recovery.py').read_text()
    test_text = (source_directory / 'test_bounded_recovery.py').read_text()
    results_records = []
    for mutation_name, original_fragment, replacement_fragment, test_name in MUTATION_CASES:
        if implementation_text.count(original_fragment) != 1:
            raise RuntimeError('Mutation anchor ambiguous: ' + mutation_name)
        with tempfile.TemporaryDirectory() as temporary_directory:
            isolated_directory = pathlib.Path(temporary_directory)
            (isolated_directory / 'bounded_recovery.py').write_text(implementation_text.replace(original_fragment, replacement_fragment))
            (isolated_directory / 'test_bounded_recovery.py').write_text(test_text)
            process_result = subprocess.run([system_library.executable, '-m', 'unittest', 'test_bounded_recovery.RecoveryTests.' + test_name], cwd=isolated_directory, capture_output=True, text=True, timeout=15)
            detection_state = process_result.returncode != 0 and 'AssertionError:' in process_result.stderr and 'FAILED (failures=1)' in process_result.stderr
            results_records.append({'mutation_name': mutation_name, 'test_name': test_name, 'detected_by_assertion': detection_state})
    print(json_library.dumps({'mutation_count': len(results_records), 'detected_count': sum(record_value['detected_by_assertion'] for record_value in results_records), 'results': results_records}, indent=2))
    if not all(record_value['detected_by_assertion'] for record_value in results_records):
        raise SystemExit(1)


if __name__ == '__main__':
    main_function()
