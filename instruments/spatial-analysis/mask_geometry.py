"""Explicit binary-mask geometry; no subject segmentation or recognition."""
import hashlib
from collections import deque as pending_queue
from coordinate_registry import validate_dimensions, validate_digest, SpatialFailure

MAXIMUM_MASK_PIXELS = 1000000


def verify_mask(mask_payload, image_dimensions, expected_mask_digest):
    image_width,image_height = validate_dimensions(image_dimensions)
    validate_digest(expected_mask_digest)
    if image_width*image_height > MAXIMUM_MASK_PIXELS:
        raise SpatialFailure('MASK_PIXEL_BUDGET_EXHAUSTED')
    if type(mask_payload) is not bytes or len(mask_payload) != image_width*image_height or any(sample_value not in (0,1) for sample_value in mask_payload):
        raise SpatialFailure('BINARY_MASK_INVALID')
    mask_hasher = hashlib.sha256(b'visual_binary_mask_v1\x00' + image_width.to_bytes(8,'big') + image_height.to_bytes(8,'big') + mask_payload)
    if mask_hasher.hexdigest() != expected_mask_digest:
        raise SpatialFailure('MASK_PAYLOAD_IDENTITY_MISMATCH')
    return image_width,image_height


def measure_mask(mask_payload, image_dimensions, expected_mask_digest, connectivity_value):
    image_width,image_height = verify_mask(mask_payload,image_dimensions,expected_mask_digest)
    if type(connectivity_value) is not int or connectivity_value not in (4,8):
        raise SpatialFailure('CONNECTIVITY_INVALID')
    neighbor_offsets = ((-1,0),(1,0),(0,-1),(0,1))
    if connectivity_value == 8:
        neighbor_offsets += ((-1,-1),(1,-1),(-1,1),(1,1))
    remaining_pixels = bytearray(mask_payload)
    component_sizes = []
    boundary_count = 0
    area_count = sum(mask_payload)
    for pixel_index,sample_value in enumerate(mask_payload):
        if sample_value:
            vertical_position,horizontal_position = divmod(pixel_index,image_width)
            if any(not (0<=horizontal_position+horizontal_offset<image_width and 0<=vertical_position+vertical_offset<image_height) or not mask_payload[(vertical_position+vertical_offset)*image_width+horizontal_position+horizontal_offset] for horizontal_offset,vertical_offset in neighbor_offsets[:4]):
                boundary_count += 1
        if not remaining_pixels[pixel_index]:
            continue
        component_queue = pending_queue([pixel_index])
        remaining_pixels[pixel_index] = 0
        component_size = 0
        while component_queue:
            current_index = component_queue.popleft()
            component_size += 1
            vertical_position,horizontal_position = divmod(current_index,image_width)
            for horizontal_offset,vertical_offset in neighbor_offsets:
                neighbor_horizontal,neighbor_vertical = horizontal_position+horizontal_offset,vertical_position+vertical_offset
                if 0<=neighbor_horizontal<image_width and 0<=neighbor_vertical<image_height:
                    neighbor_index=neighbor_vertical*image_width+neighbor_horizontal
                    if remaining_pixels[neighbor_index]:
                        remaining_pixels[neighbor_index]=0
                        component_queue.append(neighbor_index)
        component_sizes.append(component_size)
    return {'outcome_state':'MEASURED','mask_object_digest':expected_mask_digest, 'mask_payload_digest':hashlib.sha256(mask_payload).hexdigest(),'image_dimensions':[image_width,image_height],'connectivity_value':connectivity_value,'foreground_pixel_count':area_count,'boundary_pixel_count':boundary_count,'boundary_connectivity':4,'component_sizes':sorted(component_sizes,reverse=True),'component_count':len(component_sizes),'recognition_state':'NOT_EVALUATED'}


def compare_masks(first_payload, second_payload, image_dimensions, first_digest, second_digest):
    verify_mask(first_payload,image_dimensions,first_digest)
    verify_mask(second_payload,image_dimensions,second_digest)
    intersection_count=sum(first_sample and second_sample for first_sample,second_sample in zip(first_payload,second_payload,strict=True))
    union_count=sum(first_sample or second_sample for first_sample,second_sample in zip(first_payload,second_payload,strict=True))
    if not union_count:
        return {'outcome_state':'NOT_APPLICABLE','failure_reason':'EMPTY_MASK_UNION','intersection_count':0,'union_count':0}
    return {'outcome_state':'MEASURED','intersection_count':intersection_count,'union_count':union_count,'intersection_over_union':intersection_count/union_count}
