"""Bounded stored-order raster materialization; research candidate only."""
import hashlib
import io as stream_library
import json as json_library
import warnings
import PIL as pillow_library
from PIL import Image as raster_image
import source_registration as registration_module
import coordinate_registry as coordinate_module

DECODER_VERSION = "12.3.0"
MAXIMUM_RECEIPT_BYTES = 65536
MAXIMUM_SOURCE_BYTES = 32 * 1024 * 1024
MAXIMUM_REQUEST_BYTES = 16384
MAXIMUM_DIMENSION = 10000
MAXIMUM_PIXELS = 16000000
DECODING_POLICY = "stored_order_pillow_rgba8_no_icc_transform"


class MaterializationFailure(ValueError):
    def __init__(failure_instance, failure_state, failure_reason):
        super().__init__(failure_reason)
        failure_instance.failure_state = failure_state
        failure_instance.failure_reason = failure_reason


def refuse(failure_reason, failure_state="BLOCKED"):
    raise MaterializationFailure(failure_state, failure_reason)


def digest_bytes(payload_bytes):
    return hashlib.sha256(payload_bytes).hexdigest()


def validate_digest(digest_value):
    if type(digest_value) is not str or len(digest_value) != 64 or any(character not in "0123456789abcdef" for character in digest_value):
        refuse("EXPECTED_DIGEST_INVALID")


def unique_members(member_pairs):
    result_record = {}
    for member_name, member_value in member_pairs:
        if member_name in result_record:
            refuse("DUPLICATE_JSON_PROPERTY")
        result_record[member_name] = member_value
    return result_record


def reject_number(number_token):
    refuse("UNSUPPORTED_JSON_NUMBER")


def check_native_null(record_value):
    if record_value is None:
        refuse("NATIVE_NULL_PROHIBITED")
    if type(record_value) is dict:
        for member_value in record_value.values():
            check_native_null(member_value)
    elif type(record_value) is list:
        for member_value in record_value:
            check_native_null(member_value)


def canonical_record(record_value):
    return json_library.dumps(record_value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def parse_receipt(receipt_bytes):
    receipt_record = json_library.loads(receipt_bytes.decode("utf-8"), object_pairs_hook=unique_members, parse_float=reject_number, parse_constant=reject_number)
    check_native_null(receipt_record)
    if type(receipt_record) is not dict or receipt_record.get("outcome_state") != "REGISTERED":
        refuse("REGISTERED_RECEIPT_REQUIRED")
    return receipt_record


def decode_stored_raster(source_bytes, descriptor_record):
    with warnings.catch_warnings():
        warnings.simplefilter("error", raster_image.DecompressionBombWarning)
        with raster_image.open(stream_library.BytesIO(source_bytes)) as opened_image:
            if opened_image.format not in ("JPEG", "PNG") or getattr(opened_image, "n_frames", 1) != 1:
                refuse("SOURCE_FORMAT_OR_FRAME_UNSUPPORTED")
            image_width, image_height = opened_image.size
            if not (1 <= image_width <= MAXIMUM_DIMENSION and 1 <= image_height <= MAXIMUM_DIMENSION) or image_width * image_height > MAXIMUM_PIXELS:
                refuse("RASTER_RESOURCE_LIMIT", "BUDGET_EXHAUSTED")
            if (image_width, image_height) != (descriptor_record["image_width"], descriptor_record["image_height"]):
                refuse("RASTER_DIMENSIONS_MISMATCH", "INTEGRITY_FAILURE")
            opened_image.load()
            with opened_image.convert("RGBA") as converted_image:
                return converted_image.tobytes()


def execute_materialization(source_bytes, request_bytes, receipt_bytes, expected_source_digest, expected_receipt_digest):
    """Return receipt, immutable input survivors, and exact pixels or BLOCKED.

    Expected digests must come from an admitted caller boundary. Matching them
    does not establish independence, authority or authenticity. No disk writes.
    """
    survivors = tuple(value if type(value) is bytes else "INPUT_NOT_IMMUTABLE" for value in (source_bytes, request_bytes, receipt_bytes))
    pixel_payload = "BLOCKED"
    exception_caught = False
    try:
        if any(type(value) is not bytes for value in (source_bytes, request_bytes, receipt_bytes)):
            refuse("IMMUTABLE_INPUTS_REQUIRED")
        if not 1 <= len(source_bytes) <= MAXIMUM_SOURCE_BYTES or not 1 <= len(request_bytes) <= MAXIMUM_REQUEST_BYTES or not 1 <= len(receipt_bytes) <= MAXIMUM_RECEIPT_BYTES:
            refuse("INPUT_LENGTH_LIMIT", "BUDGET_EXHAUSTED")
        validate_digest(expected_source_digest)
        validate_digest(expected_receipt_digest)
        if digest_bytes(source_bytes) != expected_source_digest or digest_bytes(receipt_bytes) != expected_receipt_digest:
            refuse("EXPECTED_INPUT_DIGEST_MISMATCH", "INTEGRITY_FAILURE")
        if pillow_library.__version__ != DECODER_VERSION:
            refuse("DECODER_VERSION_MISMATCH")
        request_record = registration_module.parse_request(request_bytes)
        if request_record["expected_source_digest"] != expected_source_digest:
            refuse("REQUEST_SOURCE_IDENTITY_MISMATCH", "INTEGRITY_FAILURE")
        receipt_record = parse_receipt(receipt_bytes)
        fresh_record, fresh_request, fresh_source = registration_module.execute_registration(source_bytes, request_bytes)
        if fresh_record.get("outcome_state") != "REGISTERED":
            refuse("FRESH_REGISTRATION_REFUSED", fresh_record.get("outcome_state", "BLOCKED"))
        if fresh_request is not request_bytes or fresh_source is not source_bytes:
            refuse("REGISTRATION_SURVIVOR_MISMATCH", "INTEGRITY_FAILURE")
        if canonical_record(receipt_record) != canonical_record(fresh_record):
            refuse("REGISTRATION_RECEIPT_MISMATCH", "INTEGRITY_FAILURE")
        raster_record = fresh_record["raster_record"]
        descriptor_record = raster_record["raster_descriptor"]
        if descriptor_record["decoder_version"] != DECODER_VERSION or descriptor_record["decoding_policy"] != DECODING_POLICY:
            refuse("DECODER_POLICY_MISMATCH", "INTEGRITY_FAILURE")
        candidate_payload = decode_stored_raster(source_bytes, descriptor_record)
        if digest_bytes(candidate_payload) != raster_record["pixel_payload_digest"]:
            refuse("PIXEL_DIGEST_MISMATCH", "INTEGRITY_FAILURE")
        dimensions = coordinate_module.verify_raster(candidate_payload, descriptor_record, raster_record["raster_object_digest"])
        if dimensions != (descriptor_record["image_width"], descriptor_record["image_height"]):
            refuse("VERIFIER_DIMENSIONS_MISMATCH", "INTEGRITY_FAILURE")
        result_record = {"outcome_state": "MATERIALIZED", "source_digest": expected_source_digest, "registration_receipt_digest": expected_receipt_digest, "raster_descriptor": descriptor_record, "pixel_payload_digest": raster_record["pixel_payload_digest"], "raster_object_digest": raster_record["raster_object_digest"], "pixel_byte_count": len(candidate_payload)}
        pixel_payload = candidate_payload
    except MaterializationFailure as caught_exception:
        exception_caught = True
        result_record = {"outcome_state": caught_exception.failure_state, "failure_reason": caught_exception.failure_reason}
    except registration_module.RegistrationFailure as caught_exception:
        exception_caught = True
        result_record = {"outcome_state": caught_exception.failure_state, "failure_reason": caught_exception.failure_reason}
    except coordinate_module.SpatialFailure:
        exception_caught = True
        result_record = {"outcome_state": "INTEGRITY_FAILURE", "failure_reason": "RASTER_VERIFIER_REFUSED"}
    except (raster_image.DecompressionBombError, raster_image.DecompressionBombWarning):
        exception_caught = True
        result_record = {"outcome_state": "BUDGET_EXHAUSTED", "failure_reason": "DECODER_DIMENSION_LIMIT"}
    except Exception as caught_exception:
        exception_caught = True
        result_record = {"outcome_state": "BLOCKED", "failure_reason": "OPERATION_EXCEPTION", "exception_type": type(caught_exception).__name__}
    result_record.update({"exception_caught": exception_caught, "survivor_state": "AVAILABLE" if all(type(value) is bytes for value in survivors) else "PARTIAL_SURVIVORS", "acceptance_state": "NOT_EVALUATED", "authority_effect": "NO_AUTHORITY_GRANTED"})
    return result_record, survivors, pixel_payload
