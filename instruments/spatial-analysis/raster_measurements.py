"""Bounded source-code raster measurements, not calibrated color or semantic recognition."""
import hashlib
import json as json_library
from PIL import Image as raster_image
from PIL import ImageCms as color_management
import io as stream_library
from coordinate_registry import SpatialFailure, verify_raster, validate_box, validate_point, regular_grid, validate_digest

MAXIMUM_REGIONS = 4096
MAXIMUM_TOTAL_REGION_PIXELS = 64000000
MAXIMUM_PROFILE_BYTES = 1048576


def measure_regions(pixel_payload, raster_descriptor, expected_object_digest, region_records):
    image_dimensions = verify_raster(pixel_payload, raster_descriptor, expected_object_digest)
    if type(region_records) is not list or len(region_records) > MAXIMUM_REGIONS:
        raise SpatialFailure('REGION_COUNT_LIMIT_OR_TYPE')
    validated_regions = []
    total_region_pixels = 0
    for region_coordinates in region_records:
        left_edge, top_edge, right_edge, bottom_edge = validate_box(region_coordinates, image_dimensions)
        total_region_pixels += (right_edge - left_edge) * (bottom_edge - top_edge)
        if total_region_pixels > MAXIMUM_TOTAL_REGION_PIXELS:
            raise SpatialFailure('REGION_PIXEL_BUDGET_EXHAUSTED')
        validated_regions.append((left_edge, top_edge, right_edge, bottom_edge))
    measured_regions = []
    with raster_image.frombytes('RGBA', image_dimensions, pixel_payload) as source_raster:
        for region_coordinates in validated_regions:
            with source_raster.crop(region_coordinates) as region_raster:
                pixel_count = region_raster.width * region_raster.height
                channel_histograms = region_raster.histogram()
                channel_sums = [sum(sample_value * channel_histograms[channel_index * 256 + sample_value] for sample_value in range(256)) for channel_index in range(4)]
                measured_regions.append({'region_coordinates': list(region_coordinates), 'pixel_count': pixel_count, 'channel_sums': channel_sums, 'channel_means': [channel_sum / pixel_count for channel_sum in channel_sums], 'channel_extrema': [list(extrema_pair) for extrema_pair in region_raster.getextrema()]})
    return {'outcome_state': 'MEASURED', 'raster_object_digest': expected_object_digest, 'measurement_basis': 'STORED_RGBA8_CODES_UNCOMPOSITED', 'regions': measured_regions, 'qualification_state': 'NOT_EVALUATED'}


def measure_points(pixel_payload, raster_descriptor, expected_object_digest, point_records):
    image_width, image_height = verify_raster(pixel_payload, raster_descriptor, expected_object_digest)
    if type(point_records) is not list or len(point_records) > MAXIMUM_REGIONS:
        raise SpatialFailure('POINT_COUNT_LIMIT_OR_TYPE')
    measured_points = []
    for point_coordinates in point_records:
        horizontal_position, vertical_position = validate_point(point_coordinates, (image_width, image_height))
        pixel_offset = (vertical_position * image_width + horizontal_position) * 4
        measured_points.append({'point_coordinates': [horizontal_position, vertical_position], 'channel_values': list(pixel_payload[pixel_offset:pixel_offset+4])})
    return measured_points


def color_profile_probe(profile_payload, expected_profile_digest):
    """Inspect only explicitly supplied embedded bytes. Do not infer an absent profile."""
    if profile_payload == 'UNKNOWN':
        if expected_profile_digest != 'UNKNOWN':
            raise SpatialFailure('PROFILE_IDENTITY_MISMATCH')
        return {'outcome_state': 'BLOCKED', 'failure_reason': 'SOURCE_COLOR_PROFILE_UNAVAILABLE'}
    validate_digest(expected_profile_digest)
    if type(profile_payload) is not bytes or not 1 <= len(profile_payload) <= MAXIMUM_PROFILE_BYTES:
        raise SpatialFailure('PROFILE_PAYLOAD_INVALID_OR_LIMIT')
    if hashlib.sha256(profile_payload).hexdigest() != expected_profile_digest:
        raise SpatialFailure('PROFILE_IDENTITY_MISMATCH')
    with stream_library.BytesIO(profile_payload) as profile_stream:
        profile_object = color_management.getOpenProfile(profile_stream)
        profile_name = color_management.getProfileName(profile_object).strip()
    return {'outcome_state': 'PROFILE_PARSED', 'profile_digest': expected_profile_digest, 'profile_name': profile_name, 'qualification_state': 'NOT_EVALUATED'}


def execute_measurement(pixel_payload, raster_descriptor, expected_object_digest, request_bytes):
    """Preserve exact immutable request and pixel payload; controller owns response."""
    preserved_request, preserved_payload = request_bytes, pixel_payload
    exception_caught = False
    def unique_members(member_pairs):
        parsed_record = {}
        for member_name, member_value in member_pairs:
            if member_name in parsed_record:
                raise SpatialFailure('DUPLICATE_JSON_PROPERTY')
            parsed_record[member_name] = member_value
        return parsed_record
    def invalid_constant(number_token):
        raise SpatialFailure('NONFINITE_JSON_NUMBER')
    try:
        if type(request_bytes) is not bytes or len(request_bytes) > 65536:
            raise SpatialFailure('REQUEST_LIMIT_OR_TYPE')
        request_record = json_library.loads(request_bytes.decode('utf-8'), object_pairs_hook=unique_members, parse_constant=invalid_constant)
        if type(request_record) is not dict or set(request_record) != {'column_count', 'row_count'}:
            raise SpatialFailure('REQUEST_FIELDS_INVALID')
        image_dimensions = verify_raster(pixel_payload, raster_descriptor, expected_object_digest)
        region_records = regular_grid(image_dimensions, request_record['column_count'], request_record['row_count'])
        result_record = measure_regions(pixel_payload, raster_descriptor, expected_object_digest, region_records)
    except SpatialFailure as caught_exception:
        exception_caught = True
        result_record = {'outcome_state': 'BLOCKED', 'failure_reason': caught_exception.failure_reason}
    except Exception as caught_exception:
        exception_caught = True
        result_record = {'outcome_state': 'BLOCKED', 'failure_reason': 'OPERATION_EXCEPTION', 'exception_type': type(caught_exception).__name__}
    result_record['exception_caught'] = exception_caught
    result_record['survivor_state'] = 'AVAILABLE' if type(preserved_request) is bytes and type(preserved_payload) is bytes else 'UNKNOWN'
    result_record['acceptance_state'] = 'NOT_EVALUATED'
    return result_record, preserved_request, preserved_payload
