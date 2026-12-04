"""Stored-pixel geometry and EXIF coordinate transforms; no source mutation."""
import hashlib
import json as json_library
import math as math_library

MAXIMUM_DIMENSION = 10000
MAXIMUM_PIXELS = 16000000
MAXIMUM_GRID_DIVISIONS = 64
DECODING_POLICY = 'stored_order_pillow_rgba8_no_icc_transform'

class SpatialFailure(ValueError):
    def __init__(failure_instance, failure_reason):
        super().__init__(failure_reason)
        failure_instance.failure_reason = failure_reason


def validate_dimensions(image_dimensions):
    if type(image_dimensions) not in (tuple, list) or len(image_dimensions) != 2:
        raise SpatialFailure('DIMENSIONS_INVALID')
    image_width, image_height = image_dimensions
    if any(type(dimension_value) is not int or not 1 <= dimension_value <= MAXIMUM_DIMENSION for dimension_value in image_dimensions) or image_width * image_height > MAXIMUM_PIXELS:
        raise SpatialFailure('DIMENSIONS_INVALID')
    return image_width, image_height


def validate_coordinates(coordinate_values, expected_count):
    if type(coordinate_values) not in (tuple, list) or len(coordinate_values) != expected_count or any(type(coordinate_value) is not int for coordinate_value in coordinate_values):
        raise SpatialFailure('COORDINATES_INVALID')
    return tuple(coordinate_values)


def validate_point(point_coordinates, image_dimensions):
    image_width, image_height = validate_dimensions(image_dimensions)
    horizontal_position, vertical_position = validate_coordinates(point_coordinates, 2)
    if not (0 <= horizontal_position < image_width and 0 <= vertical_position < image_height):
        raise SpatialFailure('POINT_OUT_OF_BOUNDS')
    return horizontal_position, vertical_position


def validate_box(box_coordinates, image_dimensions):
    image_width, image_height = validate_dimensions(image_dimensions)
    left_edge, top_edge, right_edge, bottom_edge = validate_coordinates(box_coordinates, 4)
    if not (0 <= left_edge < right_edge <= image_width and 0 <= top_edge < bottom_edge <= image_height):
        raise SpatialFailure('BOX_OUT_OF_BOUNDS_OR_DEGENERATE')
    return left_edge, top_edge, right_edge, bottom_edge


def display_dimensions(image_dimensions, orientation_value):
    image_width, image_height = validate_dimensions(image_dimensions)
    if type(orientation_value) is not int or not 1 <= orientation_value <= 8:
        raise SpatialFailure('ORIENTATION_UNRESOLVED')
    return (image_height, image_width) if orientation_value in (5, 6, 7, 8) else (image_width, image_height)


def transform_point(point_coordinates, image_dimensions, orientation_value):
    image_width, image_height = validate_dimensions(image_dimensions)
    horizontal_position, vertical_position = validate_point(point_coordinates, image_dimensions)
    destination_dimensions = display_dimensions(image_dimensions, orientation_value)
    last_column, last_row = image_width - 1, image_height - 1
    transformations = (
        (horizontal_position, vertical_position),
        (last_column - horizontal_position, vertical_position),
        (last_column - horizontal_position, last_row - vertical_position),
        (horizontal_position, last_row - vertical_position),
        (vertical_position, horizontal_position),
        (last_row - vertical_position, horizontal_position),
        (last_row - vertical_position, last_column - horizontal_position),
        (vertical_position, last_column - horizontal_position),
    )
    return validate_point(transformations[orientation_value - 1], destination_dimensions)


def inverse_point(point_coordinates, image_dimensions, orientation_value):
    destination_dimensions = display_dimensions(image_dimensions, orientation_value)
    inverse_orientation = (1, 2, 3, 4, 5, 8, 7, 6)[orientation_value - 1]
    return transform_point(point_coordinates, destination_dimensions, inverse_orientation)


def transform_box(box_coordinates, image_dimensions, orientation_value):
    left_edge, top_edge, right_edge, bottom_edge = validate_box(box_coordinates, image_dimensions)
    corners = ((left_edge, top_edge), (right_edge - 1, top_edge), (left_edge, bottom_edge - 1), (right_edge - 1, bottom_edge - 1))
    transformed_corners = tuple(transform_point(corner_coordinates, image_dimensions, orientation_value) for corner_coordinates in corners)
    horizontal_positions, vertical_positions = zip(*transformed_corners)
    return validate_box((min(horizontal_positions), min(vertical_positions), max(horizontal_positions) + 1, max(vertical_positions) + 1), display_dimensions(image_dimensions, orientation_value))


def regular_grid(image_dimensions, column_count, row_count):
    image_width, image_height = validate_dimensions(image_dimensions)
    if type(column_count) is not int or type(row_count) is not int or not 1 <= column_count <= min(image_width, MAXIMUM_GRID_DIVISIONS) or not 1 <= row_count <= min(image_height, MAXIMUM_GRID_DIVISIONS):
        raise SpatialFailure('GRID_DIVISIONS_INVALID')
    return [(column_index * image_width // column_count, row_index * image_height // row_count, (column_index + 1) * image_width // column_count, (row_index + 1) * image_height // row_count) for row_index in range(row_count) for column_index in range(column_count)]


def landmark_angle(first_point, vertex_point, final_point, image_dimensions):
    first_horizontal, first_vertical = validate_point(first_point, image_dimensions)
    vertex_horizontal, vertex_vertical = validate_point(vertex_point, image_dimensions)
    final_horizontal, final_vertical = validate_point(final_point, image_dimensions)
    first_vector = (first_horizontal - vertex_horizontal, first_vertical - vertex_vertical)
    final_vector = (final_horizontal - vertex_horizontal, final_vertical - vertex_vertical)
    if first_vector == (0, 0) or final_vector == (0, 0):
        raise SpatialFailure('DEGENERATE_VECTOR')
    cross_product = first_vector[0] * final_vector[1] - first_vector[1] * final_vector[0]
    scalar_product = first_vector[0] * final_vector[0] + first_vector[1] * final_vector[1]
    return math_library.degrees(math_library.atan2(abs(cross_product), scalar_product))


def validate_digest(digest_value):
    if type(digest_value) is not str or len(digest_value) != 64 or any(hex_character not in '0123456789abcdef' for hex_character in digest_value):
        raise SpatialFailure('EXPECTED_IDENTITY_REQUIRED')
    return digest_value


def verify_raster(pixel_payload, raster_descriptor, expected_object_digest):
    validate_digest(expected_object_digest)
    if type(pixel_payload) is not bytes or type(raster_descriptor) is not dict or set(raster_descriptor) != {'image_width', 'image_height', 'channel_layout', 'sample_encoding', 'storage_order', 'decoding_policy', 'decoder_version'}:
        raise SpatialFailure('RASTER_CONTRACT_INVALID')
    image_width, image_height = validate_dimensions((raster_descriptor['image_width'], raster_descriptor['image_height']))
    if raster_descriptor['channel_layout'] != 'RGBA8' or raster_descriptor['sample_encoding'] != 'UNSIGNED_INTEGER' or raster_descriptor['storage_order'] != 'ROW_MAJOR_INTERLEAVED' or raster_descriptor['decoding_policy'] != DECODING_POLICY or type(raster_descriptor['decoder_version']) is not str or not raster_descriptor['decoder_version'] or len(raster_descriptor['decoder_version']) > 128:
        raise SpatialFailure('RASTER_CONTRACT_INVALID')
    if len(pixel_payload) != image_width * image_height * 4:
        raise SpatialFailure('RASTER_LENGTH_MISMATCH')
    descriptor_bytes = json_library.dumps(raster_descriptor, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode('ascii')
    object_hasher = hashlib.sha256()
    object_hasher.update(b'visual_raster_object_v1\x00')
    object_hasher.update(len(descriptor_bytes).to_bytes(8, 'big'))
    object_hasher.update(descriptor_bytes)
    object_hasher.update(pixel_payload)
    if object_hasher.hexdigest() != expected_object_digest:
        raise SpatialFailure('RASTER_OBJECT_IDENTITY_MISMATCH')
    return image_width, image_height


def register_landmarks(landmark_records, image_dimensions):
    if type(landmark_records) is not list or len(landmark_records) > 4096:
        raise SpatialFailure('ANNOTATION_LIMIT_OR_TYPE')
    known_identifiers = set()
    registered_records = []
    for landmark_record in landmark_records:
        if type(landmark_record) is not dict or set(landmark_record) != {'landmark_identifier', 'point_coordinates', 'region_coordinates'}:
            raise SpatialFailure('ANNOTATION_FIELDS_INVALID')
        landmark_identifier = landmark_record['landmark_identifier']
        if type(landmark_identifier) is not str or not 5 <= len(landmark_identifier) <= 256 or landmark_identifier in known_identifiers:
            raise SpatialFailure('ANNOTATION_IDENTIFIER_INVALID')
        point_coordinates = validate_point(landmark_record['point_coordinates'], image_dimensions)
        left_edge, top_edge, right_edge, bottom_edge = validate_box(landmark_record['region_coordinates'], image_dimensions)
        if not (left_edge <= point_coordinates[0] < right_edge and top_edge <= point_coordinates[1] < bottom_edge):
            raise SpatialFailure('POINT_OUTSIDE_DECLARED_REGION')
        known_identifiers.add(landmark_identifier)
        registered_records.append({'landmark_identifier': landmark_identifier, 'point_coordinates': list(point_coordinates), 'region_coordinates': [left_edge, top_edge, right_edge, bottom_edge], 'recognition_state': 'NOT_EVALUATED'})
    return registered_records
