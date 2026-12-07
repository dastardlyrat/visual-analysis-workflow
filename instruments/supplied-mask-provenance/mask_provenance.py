"""Stored-frame supplied-mask provenance; no semantic recognition or dispatch."""
import hashlib
import json as json_library
import coordinate_registry as coordinate_module
import mask_geometry as geometry_module

MAXIMUM_RECORD_BYTES = 16384
MAXIMUM_MASK_PIXELS = 1000000
FRAME_CONVENTION = "STORED_PIXEL_TOP_LEFT_RIGHT_DOWN"
ANNOTATION_FIELDS = frozenset({"annotation_identifier", "producer_identifier", "method_identifier", "method_revision", "semantic_candidate", "scope_digest", "raster_object_digest", "frame_digest", "mask_object_digest"})


def digest_bytes(payload_bytes):
    return hashlib.sha256(payload_bytes).hexdigest()


def unique_members(member_pairs):
    result_record = {}
    for member_name, member_value in member_pairs:
        if member_name in result_record:
            raise ValueError("DUPLICATE_PROPERTY")
        result_record[member_name] = member_value
    return result_record


def refuse_number(number_token):
    raise ValueError("UNSUPPORTED_NUMBER")


def parse_record(record_bytes):
    if type(record_bytes) is not bytes or not 1 <= len(record_bytes) <= MAXIMUM_RECORD_BYTES:
        raise ValueError("RECORD_TYPE_OR_LIMIT")
    record_value = json_library.loads(record_bytes.decode("utf-8"), object_pairs_hook=unique_members, parse_float=refuse_number, parse_constant=refuse_number)
    if type(record_value) is not dict:
        raise ValueError("OBJECT_REQUIRED")
    return record_value


def frame_identity(scope_digest, raster_digest):
    coordinate_module.validate_digest(scope_digest)
    coordinate_module.validate_digest(raster_digest)
    return digest_bytes(b"visual_supplied_mask_frame_v1\x00" + bytes.fromhex(scope_digest) + bytes.fromhex(raster_digest) + FRAME_CONVENTION.encode("ascii"))


def verify_frame(pixel_payload, descriptor_bytes, expected_raster_digest, expected_scope_digest):
    if type(pixel_payload) is not bytes or len(pixel_payload) > MAXIMUM_MASK_PIXELS * 4:
        raise ValueError("RASTER_TYPE_OR_LIMIT")
    descriptor_record = parse_record(descriptor_bytes)
    image_dimensions = coordinate_module.verify_raster(pixel_payload, descriptor_record, expected_raster_digest)
    if image_dimensions[0] * image_dimensions[1] > MAXIMUM_MASK_PIXELS:
        raise ValueError("MASK_PIXEL_LIMIT")
    return image_dimensions, frame_identity(expected_scope_digest, expected_raster_digest)


def bind_annotation(mask_payload, annotation_bytes, expected_annotation_digest, image_dimensions, expected_frame_digest, expected_raster_digest, expected_scope_digest):
    coordinate_module.validate_digest(expected_annotation_digest)
    annotation_record = parse_record(annotation_bytes)
    if digest_bytes(annotation_bytes) != expected_annotation_digest:
        raise ValueError("ANNOTATION_DIGEST_MISMATCH")
    if set(annotation_record) != ANNOTATION_FIELDS:
        raise ValueError("ANNOTATION_FIELDS_INVALID")
    for field_name in ("annotation_identifier", "producer_identifier", "method_identifier", "method_revision", "semantic_candidate"):
        field_value = annotation_record[field_name]
        if type(field_value) is not str or not 5 <= len(field_value) <= 256 or not field_value.strip():
            raise ValueError("ANNOTATION_TEXT_INVALID")
    if (annotation_record["scope_digest"], annotation_record["raster_object_digest"], annotation_record["frame_digest"]) != (expected_scope_digest, expected_raster_digest, expected_frame_digest):
        raise ValueError("ANNOTATION_FRAME_MISMATCH")
    geometry_module.verify_mask(mask_payload, image_dimensions, annotation_record["mask_object_digest"])
    bound_digest = digest_bytes(b"visual_bound_mask_v1\x00" + bytes.fromhex(expected_annotation_digest) + bytes.fromhex(annotation_record["mask_object_digest"]))
    return {"annotation_record": annotation_record, "annotation_digest": expected_annotation_digest, "bound_mask_digest": bound_digest, "semantic_state": "CANDIDATE_UNVERIFIED"}


def finish_record(result_record, survivors, exception_caught):
    result_record.update({"exception_caught": exception_caught, "survivor_state": "AVAILABLE" if all(type(value) is bytes for value in survivors) else "PARTIAL_SURVIVORS", "recognition_state": "NOT_EVALUATED", "acceptance_state": "NOT_EVALUATED", "authority_effect": "NO_AUTHORITY_GRANTED"})
    return result_record, survivors


def retain_inputs(*input_values):
    return tuple(value if type(value) is bytes else "INPUT_NOT_IMMUTABLE" for value in input_values)


def execute_mask_measurement(pixel_payload, descriptor_bytes, expected_raster_digest, expected_scope_digest, mask_payload, annotation_bytes, expected_annotation_digest, connectivity_value):
    survivors = retain_inputs(pixel_payload, descriptor_bytes, mask_payload, annotation_bytes)
    try:
        image_dimensions, frame_digest = verify_frame(pixel_payload, descriptor_bytes, expected_raster_digest, expected_scope_digest)
        binding_record = bind_annotation(mask_payload, annotation_bytes, expected_annotation_digest, image_dimensions, frame_digest, expected_raster_digest, expected_scope_digest)
        measurement = geometry_module.measure_mask(mask_payload, image_dimensions, binding_record["annotation_record"]["mask_object_digest"], connectivity_value)
        return finish_record({"outcome_state": "MEASURED", "frame_digest": frame_digest, "binding_record": binding_record, "geometry_record": measurement}, survivors, False)
    except coordinate_module.SpatialFailure as caught_exception:
        return finish_record({"outcome_state": "BLOCKED", "failure_reason": caught_exception.failure_reason}, survivors, True)
    except ValueError as caught_exception:
        return finish_record({"outcome_state": "BLOCKED", "failure_reason": str(caught_exception) if type(caught_exception) is ValueError else "RECORD_PARSE_REFUSED"}, survivors, True)
    except Exception as caught_exception:
        return finish_record({"outcome_state": "BLOCKED", "failure_reason": "OPERATION_EXCEPTION", "exception_type": type(caught_exception).__name__}, survivors, True)


def execute_mask_comparison(pixel_payload, descriptor_bytes, expected_raster_digest, expected_scope_digest, first_mask, first_annotation, first_digest, second_mask, second_annotation, second_digest):
    survivors = retain_inputs(pixel_payload, descriptor_bytes, first_mask, first_annotation, second_mask, second_annotation)
    try:
        image_dimensions, frame_digest = verify_frame(pixel_payload, descriptor_bytes, expected_raster_digest, expected_scope_digest)
        first_binding = bind_annotation(first_mask, first_annotation, first_digest, image_dimensions, frame_digest, expected_raster_digest, expected_scope_digest)
        second_binding = bind_annotation(second_mask, second_annotation, second_digest, image_dimensions, frame_digest, expected_raster_digest, expected_scope_digest)
        if first_binding["annotation_record"]["annotation_identifier"] == second_binding["annotation_record"]["annotation_identifier"] and first_digest != second_digest:
            raise ValueError("ANNOTATION_IDENTIFIER_CONFLICT")
        comparison = geometry_module.compare_masks(first_mask, second_mask, image_dimensions, first_binding["annotation_record"]["mask_object_digest"], second_binding["annotation_record"]["mask_object_digest"])
        return finish_record({"outcome_state": comparison["outcome_state"], "frame_digest": frame_digest, "first_binding": first_binding, "second_binding": second_binding, "geometry_record": comparison, "comparison_basis": "SAME_STORED_FRAME_GEOMETRY_ONLY"}, survivors, False)
    except coordinate_module.SpatialFailure as caught_exception:
        return finish_record({"outcome_state": "BLOCKED", "failure_reason": caught_exception.failure_reason}, survivors, True)
    except ValueError as caught_exception:
        return finish_record({"outcome_state": "BLOCKED", "failure_reason": str(caught_exception) if type(caught_exception) is ValueError else "RECORD_PARSE_REFUSED"}, survivors, True)
    except Exception as caught_exception:
        return finish_record({"outcome_state": "BLOCKED", "failure_reason": "OPERATION_EXCEPTION", "exception_type": type(caught_exception).__name__}, survivors, True)
