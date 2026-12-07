"""Memory-only managed-color identity; no stored-raster substitution."""
import hashlib
import io as stream_library
import json as json_library
from PIL import Image as raster_image, ImageCms as color_management
import PIL as pillow_library
import color_representation as conversion_module
import raster_materialization as materialization_module

DOMAIN_PREFIX = b"visual_managed_color_object_v1\x00"
DECODER_VERSION = "12.3.0"
COLOR_ENGINE_VERSION = "2.19"
MAXIMUM_PROFILE_BYTES = 1048576
MAXIMUM_PIXELS = 16000000
DESCRIPTOR_FIELDS = frozenset({"source_digest", "source_raster_object_digest", "source_profile_digest", "target_profile_digest", "image_width", "image_height", "channel_layout", "rendering_intent", "conversion_flags", "decoder_version", "littlecms_version", "representation_kind"})


def digest_bytes(payload_bytes):
    return hashlib.sha256(payload_bytes).hexdigest()


def validate_digest(digest_value):
    if type(digest_value) is not str or len(digest_value) != 64 or any(character not in "0123456789abcdef" for character in digest_value):
        raise ValueError("DIGEST_INVALID")


def managed_object_digest(pixel_payload, descriptor_record):
    if type(descriptor_record) is not dict or set(descriptor_record) != DESCRIPTOR_FIELDS:
        raise ValueError("MANAGED_DESCRIPTOR_INVALID")
    for field_name in ("source_digest", "source_raster_object_digest", "source_profile_digest", "target_profile_digest"):
        validate_digest(descriptor_record[field_name])
    image_width, image_height = descriptor_record["image_width"], descriptor_record["image_height"]
    if any(type(dimension) is not int or not 1 <= dimension <= 10000 for dimension in (image_width, image_height)) or image_width * image_height > MAXIMUM_PIXELS:
        raise ValueError("DIMENSIONS_INVALID")
    expected_fields = {"channel_layout": "RGBA8", "rendering_intent": "RELATIVE_COLORIMETRIC", "conversion_flags": 0, "decoder_version": DECODER_VERSION, "littlecms_version": COLOR_ENGINE_VERSION, "representation_kind": "COLOR_MANAGED_RASTER"}
    if any(type(descriptor_record[field_name]) is not type(expected_value) or descriptor_record[field_name] != expected_value for field_name, expected_value in expected_fields.items()):
        raise ValueError("MANAGED_PROFILE_INVALID")
    if type(pixel_payload) is not bytes or len(pixel_payload) != image_width * image_height * 4:
        raise ValueError("PAYLOAD_INVALID")
    descriptor_bytes = json_library.dumps(descriptor_record, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")
    identity_hasher = hashlib.sha256()
    identity_hasher.update(DOMAIN_PREFIX)
    identity_hasher.update(len(descriptor_bytes).to_bytes(8, "big"))
    identity_hasher.update(descriptor_bytes)
    identity_hasher.update(pixel_payload)
    return identity_hasher.hexdigest()


def verify_managed_raster(pixel_payload, descriptor_record, expected_object_digest):
    validate_digest(expected_object_digest)
    if managed_object_digest(pixel_payload, descriptor_record) != expected_object_digest:
        raise ValueError("MANAGED_OBJECT_MISMATCH")
    return descriptor_record["image_width"], descriptor_record["image_height"]


def execute_managed_color(source_bytes, request_bytes, receipt_bytes, expected_source_digest, expected_receipt_digest, target_profile_bytes, expected_target_digest):
    """Return receipt, immutable survivors and derivative or BLOCKED. No writes."""
    survivors = tuple(value if type(value) is bytes else "INPUT_NOT_IMMUTABLE" for value in (source_bytes, request_bytes, receipt_bytes, target_profile_bytes))
    derivative_payload = "BLOCKED"
    exception_caught = False
    try:
        if any(type(value) is not bytes for value in survivors):
            raise ValueError("IMMUTABLE_INPUTS_REQUIRED")
        validate_digest(expected_target_digest)
        if not 1 <= len(target_profile_bytes) <= MAXIMUM_PROFILE_BYTES or digest_bytes(target_profile_bytes) != expected_target_digest:
            raise ValueError("TARGET_PROFILE_IDENTITY_OR_LIMIT")
        if pillow_library.__version__ != DECODER_VERSION or color_management.core.littlecms_version != COLOR_ENGINE_VERSION:
            raise ValueError("COLOR_RUNTIME_MISMATCH")
        materialized_record, materialized_survivors, stored_payload = materialization_module.execute_materialization(source_bytes, request_bytes, receipt_bytes, expected_source_digest, expected_receipt_digest)
        if materialized_record["outcome_state"] != "MATERIALIZED":
            raise ValueError("MATERIALIZATION_REFUSED")
        if any(actual is not original for actual, original in zip(materialized_survivors, survivors[:3], strict=True)):
            raise ValueError("MATERIALIZATION_SURVIVOR_MISMATCH")
        registered_record = json_library.loads(receipt_bytes)
        with raster_image.open(stream_library.BytesIO(source_bytes)) as source_image:
            if source_image.mode not in ("RGB", "RGBA"):
                raise ValueError("RGB_SOURCE_REQUIRED")
            source_profile_bytes = source_image.info.get("icc_profile", "UNKNOWN")
        if type(source_profile_bytes) is not bytes or not 1 <= len(source_profile_bytes) <= MAXIMUM_PROFILE_BYTES:
            raise ValueError("EMBEDDED_PROFILE_UNAVAILABLE_OR_LIMIT")
        source_profile_digest = digest_bytes(source_profile_bytes)
        profile_record = registered_record["color_profile_record"]
        if profile_record.get("presence_state") != "PRESENT" or profile_record.get("profile_digest") != source_profile_digest or profile_record.get("byte_length") != len(source_profile_bytes):
            raise ValueError("EMBEDDED_PROFILE_RECEIPT_MISMATCH")
        stored_descriptor = materialized_record["raster_descriptor"]
        source_object_digest = materialized_record["raster_object_digest"]
        conversion_record, candidate_payload = conversion_module.convert_registered_color(stored_payload, stored_descriptor, source_object_digest, source_profile_bytes, source_profile_digest, target_profile_bytes, expected_target_digest)
        image_width, image_height = stored_descriptor["image_width"], stored_descriptor["image_height"]
        if type(candidate_payload) is not bytes or len(candidate_payload) != len(stored_payload) or candidate_payload[3::4] != stored_payload[3::4]:
            raise ValueError("DERIVATIVE_LENGTH_OR_ALPHA_MISMATCH")
        expected_conversion = {"outcome_state": "DERIVED", "source_raster_object_digest": source_object_digest, "source_profile_digest": source_profile_digest, "target_profile_digest": expected_target_digest, "rendering_intent": "RELATIVE_COLORIMETRIC", "conversion_flags": 0, "littlecms_version": COLOR_ENGINE_VERSION, "pixel_payload_digest": digest_bytes(candidate_payload), "image_dimensions": [image_width, image_height], "channel_layout": "RGBA8", "qualification_state": "NOT_EVALUATED"}
        if json_library.dumps(conversion_record, sort_keys=True, allow_nan=False) != json_library.dumps(expected_conversion, sort_keys=True, allow_nan=False):
            raise ValueError("CONVERSION_RECEIPT_MISMATCH")
        descriptor_record = {"source_digest": expected_source_digest, "source_raster_object_digest": source_object_digest, "source_profile_digest": source_profile_digest, "target_profile_digest": expected_target_digest, "image_width": image_width, "image_height": image_height, "channel_layout": "RGBA8", "rendering_intent": "RELATIVE_COLORIMETRIC", "conversion_flags": 0, "decoder_version": DECODER_VERSION, "littlecms_version": COLOR_ENGINE_VERSION, "representation_kind": "COLOR_MANAGED_RASTER"}
        result_record = {"outcome_state": "DERIVED_IDENTITY_BOUND", "descriptor_record": descriptor_record, "managed_object_digest": managed_object_digest(candidate_payload, descriptor_record), "pixel_payload_digest": digest_bytes(candidate_payload), "registration_receipt_digest": expected_receipt_digest}
        derivative_payload = candidate_payload
    except ValueError as caught_exception:
        exception_caught = True
        result_record = {"outcome_state": "BLOCKED", "failure_reason": str(caught_exception) if type(caught_exception) is ValueError else "DEPENDENCY_REFUSED"}
    except Exception as caught_exception:
        exception_caught = True
        result_record = {"outcome_state": "BLOCKED", "failure_reason": "OPERATION_EXCEPTION", "exception_type": type(caught_exception).__name__}
    result_record.update({"exception_caught": exception_caught, "survivor_state": "AVAILABLE" if all(type(value) is bytes for value in survivors) else "PARTIAL_SURVIVORS", "authority_effect": "NO_AUTHORITY_GRANTED", "acceptance_state": "NOT_EVALUATED"})
    return result_record, survivors, derivative_payload
