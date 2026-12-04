"""Bounded in-memory payload recovery and explicitly requested exclusive output."""
import base64 as base_encoding
import binascii as binary_encoding
import hashlib
import json as json_library
import os as operating_system
import pathlib
import zlib as compression_library

PROFILE_NAME = 'visual_bounded_recovery_research_v1'
MAXIMUM_REQUEST_BYTES = 16384
MAXIMUM_ARCHIVE_BYTES = 48 * 1024 * 1024
MAXIMUM_PAYLOAD_BYTES = 32 * 1024 * 1024
MAXIMUM_COMPRESSED_BYTES = 32 * 1024 * 1024


class RecoveryFailure(Exception):
    def __init__(failure_instance, failure_state, failure_reason):
        super().__init__(failure_reason)
        failure_instance.failure_state = failure_state
        failure_instance.failure_reason = failure_reason


def digest_bytes(payload_bytes):
    return hashlib.sha256(payload_bytes).hexdigest()


def reject_native_null(record_value):
    if record_value is None:
        raise RecoveryFailure('BLOCKED', 'NATIVE_NULL_PROHIBITED')
    if isinstance(record_value, dict):
        for member_value in record_value.values():
            reject_native_null(member_value)
    elif isinstance(record_value, list):
        for member_value in record_value:
            reject_native_null(member_value)


def unique_object_pairs(member_pairs):
    object_record = {}
    for member_name, member_value in member_pairs:
        if member_name in object_record:
            raise RecoveryFailure('BLOCKED', 'DUPLICATE_JSON_PROPERTY')
        object_record[member_name] = member_value
    return object_record


def reject_nonfinite(number_token):
    raise RecoveryFailure('BLOCKED', 'NONFINITE_JSON_NUMBER')


def parse_record(record_bytes, maximum_bytes, required_fields):
    if type(record_bytes) is not bytes:
        raise RecoveryFailure('BLOCKED', 'IMMUTABLE_INPUT_REQUIRED')
    if len(record_bytes) > maximum_bytes:
        raise RecoveryFailure('BUDGET_EXHAUSTED', 'JSON_INPUT_LIMIT')
    record_value = json_library.loads(record_bytes.decode('utf-8'), object_pairs_hook=unique_object_pairs, parse_constant=reject_nonfinite)
    reject_native_null(record_value)
    if type(record_value) is not dict or set(record_value) != required_fields:
        raise RecoveryFailure('BLOCKED', 'RECORD_FIELDS_INVALID')
    return record_value


def validate_identity(expected_digest, expected_length):
    if not (type(expected_digest) is str and len(expected_digest) == 64 and all(hexadecimal_character in '0123456789abcdef' for hexadecimal_character in expected_digest)):
        raise RecoveryFailure('BLOCKED', 'EXPECTED_DIGEST_REQUIRED')
    if type(expected_length) is not int or expected_length <= 0:
        raise RecoveryFailure('BLOCKED', 'EXPECTED_LENGTH_INVALID')
    if expected_length > MAXIMUM_PAYLOAD_BYTES:
        raise RecoveryFailure('BUDGET_EXHAUSTED', 'PAYLOAD_LENGTH_LIMIT')


def decode_base64(encoded_text, maximum_bytes):
    if type(encoded_text) is not str:
        raise RecoveryFailure('BLOCKED', 'ENCODED_PAYLOAD_TYPE_INVALID')
    if len(encoded_text) > 4 * ((maximum_bytes + 2) // 3):
        raise RecoveryFailure('BUDGET_EXHAUSTED', 'BASE64_LENGTH_LIMIT')
    try:
        decoded_bytes = base_encoding.b64decode(encoded_text, validate=True)
    except (ValueError, binary_encoding.Error) as caught_exception:
        raise RecoveryFailure('BLOCKED', 'BASE64_INVALID') from caught_exception
    if len(decoded_bytes) > maximum_bytes:
        raise RecoveryFailure('BUDGET_EXHAUSTED', 'DECODED_LENGTH_LIMIT')
    if base_encoding.b64encode(decoded_bytes).decode('ascii') != encoded_text:
        raise RecoveryFailure('BLOCKED', 'BASE64_NONCANONICAL')
    return decoded_bytes


def decode_compressed(compressed_bytes, expected_length):
    decoder_object = compression_library.decompressobj()
    try:
        recovered_bytes = decoder_object.decompress(compressed_bytes, expected_length + 1)
    except compression_library.error as caught_exception:
        raise RecoveryFailure('BLOCKED', 'COMPRESSED_STREAM_INVALID') from caught_exception
    if len(recovered_bytes) > expected_length or decoder_object.unconsumed_tail:
        raise RecoveryFailure('BUDGET_EXHAUSTED', 'DECOMPRESSION_OUTPUT_LIMIT')
    if not decoder_object.eof:
        raise RecoveryFailure('BLOCKED', 'COMPRESSED_STREAM_INCOMPLETE')
    if decoder_object.unused_data:
        raise RecoveryFailure('BLOCKED', 'COMPRESSED_TRAILING_DATA')
    return recovered_bytes


def verify_payload(archive_bytes, request_bytes):
    request_record = parse_record(request_bytes, MAXIMUM_REQUEST_BYTES, {'profile_name', 'expected_payload_digest', 'expected_byte_length', 'expected_payload_kind'})
    if request_record['profile_name'] != PROFILE_NAME:
        raise RecoveryFailure('BLOCKED', 'PROFILE_UNRECOGNIZED')
    expected_digest = request_record['expected_payload_digest']
    expected_length = request_record['expected_byte_length']
    expected_kind = request_record['expected_payload_kind']
    validate_identity(expected_digest, expected_length)
    if expected_kind not in ('ENCODED_SOURCE', 'RASTER_PIXEL_PAYLOAD'):
        raise RecoveryFailure('BLOCKED', 'PAYLOAD_KIND_UNRECOGNIZED')
    archive_record = parse_record(archive_bytes, MAXIMUM_ARCHIVE_BYTES, {'payload_kind', 'payload_encoding', 'payload_digest', 'byte_length', 'encoded_payload'})
    if (archive_record['payload_digest'] != expected_digest or type(archive_record['byte_length']) is not int or archive_record['byte_length'] != expected_length or archive_record['payload_kind'] != expected_kind):
        raise RecoveryFailure('INTEGRITY_FAILURE', 'ARCHIVE_EXPECTATION_MISMATCH')
    encoding_name = archive_record['payload_encoding']
    if encoding_name == 'BASE64':
        recovered_bytes = decode_base64(archive_record['encoded_payload'], expected_length)
    elif encoding_name == 'ZLIB_BASE64':
        compressed_bytes = decode_base64(archive_record['encoded_payload'], MAXIMUM_COMPRESSED_BYTES)
        recovered_bytes = decode_compressed(compressed_bytes, expected_length)
    else:
        raise RecoveryFailure('BLOCKED', 'ENCODING_UNRECOGNIZED')
    if len(recovered_bytes) != expected_length or digest_bytes(recovered_bytes) != expected_digest:
        raise RecoveryFailure('INTEGRITY_FAILURE', 'RECOVERED_IDENTITY_MISMATCH')
    return recovered_bytes, {'payload_digest': expected_digest, 'byte_length': expected_length, 'payload_kind': expected_kind, 'identity_comparison': 'MATCHED_CALLER_EXPECTATION'}


def execute_recovery(archive_bytes, request_bytes, destination_path='NO_DESTINATION'):
    """Return receipt, exact input objects, and verified payload (or sentinel).

    A pathlib.Path explicitly requests an exclusive write; no other path form is accepted.
    The caller is responsible for external trust, destination authority and durable input retention.
    """
    preserved_archive = archive_bytes
    preserved_request = request_bytes
    recovered_payload = 'BLOCKED'
    output_state = 'NOT_REQUESTED'
    exception_caught = False
    try:
        if destination_path != 'NO_DESTINATION' and not isinstance(destination_path, pathlib.Path):
            raise RecoveryFailure('BLOCKED', 'DESTINATION_TYPE_INVALID')
        if destination_path != 'NO_DESTINATION':
            output_state = 'NOT_CREATED'
        recovered_bytes, identity_record = verify_payload(archive_bytes, request_bytes)
        recovered_payload = recovered_bytes
        if destination_path != 'NO_DESTINATION':
            with destination_path.open('xb') as output_stream:
                output_state = 'CREATED_UNVERIFIED'
                written_length = output_stream.write(recovered_bytes)
                if written_length != len(recovered_bytes):
                    raise RecoveryFailure('INTEGRITY_FAILURE', 'OUTPUT_SHORT_WRITE')
                output_stream.flush()
                operating_system.fsync(output_stream.fileno())
            # Do not claim independent readback or directory durability.
            output_state = 'WRITTEN_SYNC_REQUESTED'
        result_record = {'outcome_state': 'RECOVERED', 'identity_record': identity_record}
    except RecoveryFailure as caught_exception:
        exception_caught = True
        result_record = {'outcome_state': caught_exception.failure_state, 'failure_reason': caught_exception.failure_reason}
    except FileExistsError:
        exception_caught = True
        result_record = {'outcome_state': 'BLOCKED', 'failure_reason': 'DESTINATION_EXISTS'}
    except Exception as caught_exception:
        exception_caught = True
        result_record = {'outcome_state': 'BLOCKED', 'failure_reason': 'OPERATION_EXCEPTION', 'exception_type': type(caught_exception).__name__}
    result_record.update({'exception_caught': exception_caught, 'output_state': output_state, 'survivor_state': 'AVAILABLE' if type(preserved_archive) is bytes and type(preserved_request) is bytes else 'UNKNOWN', 'acceptance_state': 'NOT_EVALUATED', 'limitations': ['NO_EXTERNAL_IDENTITY_ATTESTATION', 'NO_RASTER_GEOMETRY_VALIDATION', 'NO_INDEPENDENT_OUTPUT_READBACK', 'NO_CRASH_DURABILITY_CLAIM']})
    reject_native_null(result_record)
    return result_record, preserved_request, preserved_archive, recovered_payload
