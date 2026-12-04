import hashlib
import unittest
from PIL import ImageCms as color_management
from coordinate_registry import SpatialFailure
from color_representation import convert_registered_color
from mask_geometry import measure_mask,compare_masks
from test_spatial_instruments import fixture_raster


def digest_payload(payload_bytes):
    return hashlib.sha256(payload_bytes).hexdigest()


def fixture_mask_digest(mask_payload, image_dimensions):
    image_width,image_height=image_dimensions
    return hashlib.sha256(b'visual_binary_mask_v1\x00'+image_width.to_bytes(8,'big')+image_height.to_bytes(8,'big')+mask_payload).hexdigest()


class ColorMaskTests(unittest.TestCase):
    def test_color_missing(test_instance):
        result_record,converted_payload=convert_registered_color(*fixture_raster(),'UNKNOWN','UNKNOWN','UNKNOWN','UNKNOWN')
        test_instance.assertEqual(result_record['outcome_state'],'BLOCKED')
        test_instance.assertEqual(converted_payload,'BLOCKED')
    def test_identity_profile(test_instance):
        profile_payload=color_management.ImageCmsProfile(color_management.createProfile('sRGB')).tobytes()
        profile_digest=digest_payload(profile_payload)
        source_payload,raster_descriptor,raster_digest=fixture_raster()
        result_record,converted_payload=convert_registered_color(source_payload,raster_descriptor,raster_digest,profile_payload,profile_digest,profile_payload,profile_digest)
        test_instance.assertEqual(result_record['outcome_state'],'DERIVED')
        test_instance.assertEqual(source_payload,converted_payload)
    def test_wrong_profile_digest(test_instance):
        profile_payload=color_management.ImageCmsProfile(color_management.createProfile('sRGB')).tobytes()
        with test_instance.assertRaises(SpatialFailure): convert_registered_color(*fixture_raster(),profile_payload,'0'*64,profile_payload,digest_payload(profile_payload))
    def test_mask_connectivity(test_instance):
        mask_payload=bytes([1,0,0,1])
        test_instance.assertEqual(measure_mask(mask_payload,(2,2),fixture_mask_digest(mask_payload,(2,2)),4)['component_sizes'],[1,1])
        test_instance.assertEqual(measure_mask(mask_payload,(2,2),fixture_mask_digest(mask_payload,(2,2)),8)['component_sizes'],[2])
    def test_mask_boundary(test_instance):
        mask_payload=bytes([1]*9)
        result_record=measure_mask(mask_payload,(3,3),fixture_mask_digest(mask_payload,(3,3)),4)
        test_instance.assertEqual(result_record['boundary_pixel_count'],8)
        test_instance.assertEqual(result_record['foreground_pixel_count'],9)
    def test_mask_bad_payload(test_instance):
        mask_payload=bytes([1,2])
        with test_instance.assertRaises(SpatialFailure): measure_mask(mask_payload,(2,1),fixture_mask_digest(mask_payload,(2,1)),4)
    def test_mask_digest(test_instance):
        with test_instance.assertRaises(SpatialFailure): measure_mask(bytes([1,0]),(2,1),'0'*64,4)
    def test_mask_comparison(test_instance):
        first_payload=bytes([1,1,0,0]);second_payload=bytes([0,1,1,0])
        test_instance.assertAlmostEqual(compare_masks(first_payload,second_payload,(2,2),fixture_mask_digest(first_payload,(2,2)),fixture_mask_digest(second_payload,(2,2)))['intersection_over_union'],1/3)
    def test_empty_masks(test_instance):
        mask_payload=bytes([0,0])
        test_instance.assertEqual(compare_masks(mask_payload,mask_payload,(2,1),fixture_mask_digest(mask_payload,(2,1)),fixture_mask_digest(mask_payload,(2,1)))['outcome_state'],'NOT_APPLICABLE')

    def test_mask_geometry_identity(test_instance):
        mask_payload=bytes([1,0,0,1])
        with test_instance.assertRaises(SpatialFailure): measure_mask(mask_payload,(4,1),fixture_mask_digest(mask_payload,(2,2)),4)
