"""Read-only round trip of separately supplied Cathon ZIP and fingerprint."""
import base64 as base_encoding
import hashlib
import json as json_library
import pathlib
import sys as system_library
import zipfile
import zlib as compression_library
import bounded_recovery as recovery_module


def encode_record(record_value):
    return json_library.dumps(record_value, separators=(',', ':')).encode('utf-8')


def main_function():
    if len(system_library.argv) != 3:
        raise SystemExit('Supply archive path and fingerprint path.')
    archive_path = pathlib.Path(system_library.argv[1])
    fingerprint_path = pathlib.Path(system_library.argv[2])
    fingerprint_bytes = fingerprint_path.read_bytes()
    fingerprint_record = json_library.loads(fingerprint_bytes)
    archive_digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    if archive_digest != fingerprint_record['source_archive']['sha256_of_examined_copy']:
        raise RuntimeError('Corpus archive digest mismatch')
    expected_records = fingerprint_record['images']
    plain_count = 0
    compressed_count = 0
    payload_total = 0
    with zipfile.ZipFile(archive_path) as archive_object:
        member_records = [member_record for member_record in archive_object.infolist() if not member_record.is_dir()]
        member_mapping = {pathlib.PurePosixPath(member_record.filename).name: member_record for member_record in member_records}
        expected_names = {image_record['filename'] for image_record in expected_records}
        if len(member_records) != len(member_mapping) or len(expected_names) != len(expected_records) or expected_names != set(member_mapping):
            raise RuntimeError('Corpus membership mismatch or ambiguity')
        for image_record in expected_records:
            member_record = member_mapping[image_record['filename']]
            if not 0 < member_record.file_size <= recovery_module.MAXIMUM_PAYLOAD_BYTES:
                raise RuntimeError('Corpus member size outside profile')
            payload_bytes = archive_object.read(member_record)
            expected_digest = image_record['source_sha256']
            expected_length = member_record.file_size
            request_bytes = encode_record({'profile_name': recovery_module.PROFILE_NAME, 'expected_payload_digest': expected_digest, 'expected_byte_length': expected_length, 'expected_payload_kind': 'ENCODED_SOURCE'})
            for encoding_name in ('BASE64', 'ZLIB_BASE64'):
                encoded_bytes = payload_bytes if encoding_name == 'BASE64' else compression_library.compress(payload_bytes)
                archive_bytes = encode_record({'payload_kind': 'ENCODED_SOURCE', 'payload_encoding': encoding_name, 'payload_digest': expected_digest, 'byte_length': expected_length, 'encoded_payload': base_encoding.b64encode(encoded_bytes).decode('ascii')})
                result_record, preserved_request, preserved_archive, recovered_payload = recovery_module.execute_recovery(archive_bytes, request_bytes)
                if result_record['outcome_state'] != 'RECOVERED' or recovered_payload != payload_bytes or preserved_request is not request_bytes or preserved_archive is not archive_bytes:
                    raise RuntimeError('Recovery failure: ' + image_record['filename'])
                if encoding_name == 'BASE64':
                    plain_count += 1
                else:
                    compressed_count += 1
            payload_total += expected_length
    print(json_library.dumps({'archive_digest': archive_digest, 'fingerprint_digest': hashlib.sha256(fingerprint_bytes).hexdigest(), 'member_count': len(expected_records), 'base64_exact_recovery_count': plain_count, 'zlib_base64_exact_recovery_count': compressed_count, 'encoded_source_bytes_total': payload_total, 'destination_writes': 0, 'identity_basis': 'EXISTING_FINGERPRINT_SOURCE_DIGESTS_AND_ZIP_MEMBER_LENGTHS', 'acceptance_state': 'NOT_EVALUATED'}, indent=2))


if __name__ == '__main__':
    main_function()
