import unittest
import hashlib
import json as json_library
from unittest.mock import patch as patch_function
from PIL import Image as raster_image
from PIL import ImageCms as color_management
from coordinate_registry import *
from raster_measurements import *


def fixture_raster():
    pixel_payload = bytes(range(24))
    raster_descriptor = {'image_width': 3, 'image_height': 2, 'channel_layout': 'RGBA8', 'sample_encoding': 'UNSIGNED_INTEGER', 'storage_order': 'ROW_MAJOR_INTERLEAVED', 'decoding_policy': DECODING_POLICY, 'decoder_version': 'fixture-version'}
    descriptor_bytes = json_library.dumps(raster_descriptor, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('ascii')
    expected_digest = hashlib.sha256(b'visual_raster_object_v1\x00' + len(descriptor_bytes).to_bytes(8,'big') + descriptor_bytes + pixel_payload).hexdigest()
    return pixel_payload, raster_descriptor, expected_digest


class SpatialTests(unittest.TestCase):
    def test_point_bounds(test_instance):
        test_instance.assertEqual(validate_point([2,1], [3,2]), (2,1))
        for invalid_point in ([3,1],[-1,0],[True,0],[0.0,1]):
            with test_instance.assertRaises(SpatialFailure): validate_point(invalid_point,[3,2])
    def test_box_exclusive(test_instance):
        test_instance.assertEqual(validate_box([0,0,3,2],[3,2]),(0,0,3,2))
        for invalid_box in ([0,0,4,2],[1,1,1,2],[0,0,3,False]):
            with test_instance.assertRaises(SpatialFailure): validate_box(invalid_box,[3,2])
    def test_orientation_oracle(test_instance):
        image_dimensions = (3,2)
        source_raster = raster_image.new('L',image_dimensions)
        source_raster.putdata(list(range(6)))
        operations = ('IDENTITY','FLIP_LEFT_RIGHT','ROTATE_180','FLIP_TOP_BOTTOM','TRANSPOSE','ROTATE_270','TRANSVERSE','ROTATE_90')
        for orientation_value, operation_name in enumerate(operations,1):
            target_raster = source_raster if operation_name == 'IDENTITY' else source_raster.transpose(getattr(raster_image.Transpose,operation_name))
            test_instance.assertEqual(display_dimensions(image_dimensions,orientation_value),target_raster.size)
            for vertical_position in range(2):
                for horizontal_position in range(3):
                    point_coordinates=(horizontal_position,vertical_position)
                    transformed_point=transform_point(point_coordinates,image_dimensions,orientation_value)
                    test_instance.assertEqual(source_raster.getpixel(point_coordinates),target_raster.getpixel(transformed_point))
                    test_instance.assertEqual(inverse_point(transformed_point,image_dimensions,orientation_value),point_coordinates)
    def test_orientation_boxes(test_instance):
        for orientation_value in range(1,9):
            for box_coordinates in ([0,0,3,2],[1,0,3,1],[0,1,1,2]):
                left_edge,top_edge,right_edge,bottom_edge=box_coordinates
                transformed_points={transform_point((horizontal_position,vertical_position),(3,2),orientation_value) for horizontal_position in range(left_edge,right_edge) for vertical_position in range(top_edge,bottom_edge)}
                left_edge,top_edge,right_edge,bottom_edge=transform_box(box_coordinates,(3,2),orientation_value)
                test_instance.assertEqual(transformed_points,{(horizontal_position,vertical_position) for horizontal_position in range(left_edge,right_edge) for vertical_position in range(top_edge,bottom_edge)})
    def test_unknown_orientation(test_instance):
        with test_instance.assertRaises(SpatialFailure): display_dimensions((3,2),'UNKNOWN')
    def test_grid_partition(test_instance):
        regions=regular_grid((7,5),3,2)
        covered_points=[(horizontal_position,vertical_position) for left_edge,top_edge,right_edge,bottom_edge in regions for horizontal_position in range(left_edge,right_edge) for vertical_position in range(top_edge,bottom_edge)]
        test_instance.assertEqual(len(covered_points),35)
        test_instance.assertEqual(len(set(covered_points)),35)
    def test_grid_invalid(test_instance):
        for divisions in ((8,1),(1,0),(True,1)):
            with test_instance.assertRaises(SpatialFailure): regular_grid((7,5),*divisions)
    def test_angle(test_instance):
        test_instance.assertEqual(landmark_angle((1,0),(0,0),(0,1),(3,2)),90)
        test_instance.assertEqual(landmark_angle((0,0),(1,0),(2,0),(3,2)),180)
    def test_degenerate_angle(test_instance):
        with test_instance.assertRaises(SpatialFailure): landmark_angle((0,0),(0,0),(2,0),(3,2))
    def test_identity(test_instance):
        test_instance.assertEqual(verify_raster(*fixture_raster()),(3,2))
    def test_geometry_identity(test_instance):
        pixel_payload,raster_descriptor,expected_digest=fixture_raster()
        raster_descriptor.update(image_width=2,image_height=3)
        with test_instance.assertRaises(SpatialFailure): verify_raster(pixel_payload,raster_descriptor,expected_digest)
    def test_payload_identity(test_instance):
        pixel_payload,raster_descriptor,expected_digest=fixture_raster()
        with test_instance.assertRaises(SpatialFailure): verify_raster(bytes(reversed(pixel_payload)),raster_descriptor,expected_digest)
    def test_unknown_identity(test_instance):
        pixel_payload,raster_descriptor,expected_digest=fixture_raster()
        with test_instance.assertRaises(SpatialFailure): verify_raster(pixel_payload,raster_descriptor,'UNKNOWN')
    def test_landmarks(test_instance):
        landmark_record={'landmark_identifier':'landmark_first','point_coordinates':[1,0],'region_coordinates':[0,0,2,1]}
        test_instance.assertEqual(register_landmarks([landmark_record],(3,2))[0]['recognition_state'],'NOT_EVALUATED')
        with test_instance.assertRaises(SpatialFailure): register_landmarks([landmark_record,landmark_record],(3,2))
    def test_point_region(test_instance):
        with test_instance.assertRaises(SpatialFailure): register_landmarks([{'landmark_identifier':'landmark_first','point_coordinates':[2,0],'region_coordinates':[0,0,2,1]}],(3,2))
    def test_point_measurement(test_instance):
        test_instance.assertEqual(measure_points(*fixture_raster(),[(2,1)])[0]['channel_values'],[20,21,22,23])
    def test_region_measurement(test_instance):
        region_result=measure_regions(*fixture_raster(),[[0,0,3,2]])['regions'][0]
        test_instance.assertEqual(region_result['channel_sums'],[60,66,72,78])
        test_instance.assertEqual(region_result['channel_means'],[10,11,12,13])
    def test_region_budget(test_instance):
        with patch_function('raster_measurements.MAXIMUM_TOTAL_REGION_PIXELS',5):
            with test_instance.assertRaises(SpatialFailure): measure_regions(*fixture_raster(),[[0,0,3,2]])
    def test_missing_profile(test_instance):
        test_instance.assertEqual(color_profile_probe('UNKNOWN','UNKNOWN')['outcome_state'],'BLOCKED')
    def test_profile_digest(test_instance):
        profile_payload=color_management.ImageCmsProfile(color_management.createProfile('sRGB')).tobytes()
        test_instance.assertEqual(color_profile_probe(profile_payload,hashlib.sha256(profile_payload).hexdigest())['outcome_state'],'PROFILE_PARSED')
        with test_instance.assertRaises(SpatialFailure): color_profile_probe(profile_payload,'0'*64)
    def test_controller_success(test_instance):
        request_bytes=b'{"column_count":3,"row_count":2}'
        result_record,preserved_request,preserved_payload=execute_measurement(*fixture_raster(),request_bytes)
        test_instance.assertEqual(result_record['outcome_state'],'MEASURED')
        test_instance.assertEqual(len(result_record['regions']),6)
        test_instance.assertIs(preserved_request,request_bytes)
    def test_controller_failure(test_instance):
        pixel_payload,raster_descriptor,expected_digest=fixture_raster()
        for request_bytes in (b'{"column_count":1,"column_count":2,"row_count":1}',b'{"column_count":null,"row_count":1}',b'{"column_count":NaN,"row_count":1}',b'{"column_count":"UNKNOWN","row_count":1}'):
            result_record,preserved_request,preserved_payload=execute_measurement(pixel_payload,raster_descriptor,expected_digest,request_bytes)
            test_instance.assertEqual(result_record['outcome_state'],'BLOCKED')
            test_instance.assertTrue(result_record['exception_caught'])
            test_instance.assertIs(preserved_request,request_bytes)
            test_instance.assertIs(preserved_payload,pixel_payload)

if __name__ == '__main__': unittest.main()
