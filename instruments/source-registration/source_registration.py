"""Research prototype: bounded JPEG/PNG registration; no filesystem mutations."""
import hashlib
import json as json_library
import io as stream_library
import warnings
import PIL as pillow_library
from PIL import Image as raster_image

PROFILE_NAME = "visual_source_registration_research_v1"
DECODING_POLICY = "stored_order_pillow_rgba8_no_icc_transform"
MAXIMUM_REQUEST_BYTES = 16384
MAXIMUM_SOURCE_BYTES = 32 * 1024 * 1024
MAXIMUM_DIMENSION = 10000
MAXIMUM_PIXELS = 16000000
MAXIMUM_RASTER_BYTES = 64000000
SUPPORTED_FORMATS = ("JPEG", "PNG")

class RegistrationFailure(Exception):
    def __init__(failure_instance, failure_state, failure_reason):
        super().__init__(failure_reason)
        failure_instance.failure_state = failure_state
        failure_instance.failure_reason = failure_reason


def digest_bytes(source_bytes):
    return hashlib.sha256(source_bytes).hexdigest()


def reject_native_null(record_value):
    if record_value is None:
        raise RegistrationFailure("BLOCKED", "NATIVE_NULL_PROHIBITED")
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
            raise RegistrationFailure("BLOCKED", "DUPLICATE_JSON_PROPERTY")
        object_record[member_name] = member_value
    return object_record


def reject_nonfinite(number_token):
    raise RegistrationFailure("BLOCKED", "NONFINITE_JSON_NUMBER")


def parse_request(request_bytes):
    if type(request_bytes) is not bytes or len(request_bytes) > MAXIMUM_REQUEST_BYTES:
        raise RegistrationFailure("BUDGET_EXHAUSTED", "REQUEST_TYPE_OR_LENGTH")
    request_record = json_library.loads(request_bytes.decode("utf-8"), object_pairs_hook=unique_object_pairs, parse_constant=reject_nonfinite)
    reject_native_null(request_record)
    if type(request_record) is not dict or set(request_record) != {"profile_name", "expected_source_digest"}:
        raise RegistrationFailure("BLOCKED", "REQUEST_FIELDS_INVALID")
    if request_record["profile_name"] != PROFILE_NAME:
        raise RegistrationFailure("BLOCKED", "PROFILE_UNRECOGNIZED")
    expected_digest = request_record["expected_source_digest"]
    if expected_digest != "UNKNOWN" and not (type(expected_digest) is str and len(expected_digest) == 64 and all(hexadecimal_character in "0123456789abcdef" for hexadecimal_character in expected_digest)):
        raise RegistrationFailure("BLOCKED", "EXPECTED_DIGEST_INVALID")
    return request_record


def register_source(source_bytes, request_record):
    if type(source_bytes) is not bytes:
        raise RegistrationFailure("BLOCKED", "IMMUTABLE_SOURCE_REQUIRED")
    if len(source_bytes) > MAXIMUM_SOURCE_BYTES:
        raise RegistrationFailure("BUDGET_EXHAUSTED", "ENCODED_SOURCE_LIMIT")
    source_digest = digest_bytes(source_bytes)
    expected_digest = request_record["expected_source_digest"]
    identity_comparison = "UNKNOWN"
    if expected_digest != "UNKNOWN":
        if source_digest != expected_digest:
            raise RegistrationFailure("INTEGRITY_FAILURE", "EXPECTED_SOURCE_DIGEST_MISMATCH")
        identity_comparison = "MATCHED_CALLER_EXPECTATION"
    with warnings.catch_warnings():
        warnings.simplefilter("error", raster_image.DecompressionBombWarning)
        with raster_image.open(stream_library.BytesIO(source_bytes)) as opened_image:
            actual_format = opened_image.format
            if actual_format not in SUPPORTED_FORMATS:
                raise RegistrationFailure("BLOCKED", "UNSUPPORTED_FORMAT")
            if getattr(opened_image, "n_frames", 1) != 1:
                raise RegistrationFailure("BLOCKED", "MULTIFRAME_SOURCE")
            image_width, image_height = opened_image.size
            pixel_count = image_width * image_height
            if not (1 <= image_width <= MAXIMUM_DIMENSION and 1 <= image_height <= MAXIMUM_DIMENSION) or pixel_count > MAXIMUM_PIXELS or pixel_count * 4 > MAXIMUM_RASTER_BYTES:
                raise RegistrationFailure("BUDGET_EXHAUSTED", "RASTER_RESOURCE_LIMIT")
            original_mode = opened_image.mode
            profile_record = {"presence_state": "ABSENT"}
            if "icc_profile" in opened_image.info:
                profile_bytes = opened_image.info["icc_profile"]
                if type(profile_bytes) is bytes and profile_bytes:
                    profile_record = {"presence_state": "PRESENT", "byte_length": len(profile_bytes), "profile_digest": digest_bytes(profile_bytes), "profile_validity": "UNKNOWN"}
                else:
                    profile_record = {"presence_state": "UNKNOWN", "profile_validity": "UNKNOWN"}
            orientation_tags = opened_image.getexif()
            orientation_value = orientation_tags.get(274, "UNKNOWN")
            orientation_record = {"orientation_state": "UNKNOWN", "display_dimensions": "UNKNOWN"}
            if type(orientation_value) is int and 1 <= orientation_value <= 8:
                orientation_record = {"orientation_state": "PRESENT", "orientation_value": orientation_value, "display_dimensions": [image_height, image_width] if orientation_value in (5,6,7,8) else [image_width, image_height]}
            elif 274 not in orientation_tags:
                orientation_record = {"orientation_state": "ABSENT", "display_dimensions": [image_width, image_height], "display_assumption": "NO_ORIENTATION_TRANSFORM"}
            opened_image.load()
            raster_bytes = opened_image.convert("RGBA").tobytes()
    if len(raster_bytes) != pixel_count * 4:
        raise RegistrationFailure("INTEGRITY_FAILURE", "RASTER_LENGTH_MISMATCH")
    raster_descriptor = {"image_width": image_width, "image_height": image_height, "channel_layout": "RGBA8", "sample_encoding": "UNSIGNED_INTEGER", "storage_order": "ROW_MAJOR_INTERLEAVED", "decoding_policy": DECODING_POLICY, "decoder_version": pillow_library.__version__}
    descriptor_bytes = json_library.dumps(raster_descriptor, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")
    object_hasher = hashlib.sha256()
    object_hasher.update(b"visual_raster_object_v1\x00")
    object_hasher.update(len(descriptor_bytes).to_bytes(8, "big"))
    object_hasher.update(descriptor_bytes)
    object_hasher.update(raster_bytes)
    result_record = {"outcome_state": "REGISTERED", "source_record": {"source_digest": source_digest, "byte_length": len(source_bytes), "actual_format": actual_format, "identity_comparison": identity_comparison}, "raster_record": {"raster_descriptor": raster_descriptor, "pixel_payload_digest": digest_bytes(raster_bytes), "raster_object_digest": object_hasher.hexdigest(), "original_mode": original_mode}, "orientation_record": orientation_record, "color_profile_record": profile_record, "qualification_state": "NOT_EVALUATED", "limitations": ["NO_COLOR_MANAGEMENT", "NO_AUTHENTICITY_CLAIM", "NO_EXTERNAL_IDENTITY_ATTESTATION", "NO_ARTISTIC_ANALYSIS"]}
    return result_record


def execute_registration(source_bytes, request_bytes):
    """Controller owns ordinary exception response; caller retains exact input bytes."""
    preserved_source = source_bytes
    preserved_request = request_bytes
    exception_caught = False
    try:
        request_record = parse_request(request_bytes)
        result_record = register_source(source_bytes, request_record)
    except RegistrationFailure as caught_exception:
        exception_caught = True
        result_record = {"outcome_state": caught_exception.failure_state, "failure_reason": caught_exception.failure_reason}
    except (raster_image.DecompressionBombError, raster_image.DecompressionBombWarning):
        exception_caught = True
        result_record = {"outcome_state": "BUDGET_EXHAUSTED", "failure_reason": "DECODER_DIMENSION_LIMIT"}
    except Exception as caught_exception:
        exception_caught = True
        result_record = {"outcome_state": "BLOCKED", "failure_reason": "OPERATION_EXCEPTION", "exception_type": type(caught_exception).__name__}
    result_record["exception_caught"] = exception_caught
    result_record["acceptance_state"] = "NOT_EVALUATED"
    result_record["survivor_state"] = "AVAILABLE" if type(preserved_request) is bytes and type(preserved_source) is bytes else "UNKNOWN"
    reject_native_null(result_record)
    return result_record, preserved_request, preserved_source
