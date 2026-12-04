"""Synthetic fixtures only, no external images or external side effects."""
import unittest
import io as stream_library
import json as json_library
from unittest.mock import patch as replace_attribute
from PIL import Image as raster_image
from PIL import ImageCms as color_management
import source_registration as registration


def make_request(expected_digest="UNKNOWN"):
    return json_library.dumps({"profile_name": registration.PROFILE_NAME, "expected_source_digest": expected_digest}).encode()


def make_fixture(image_size=(4, 2), image_mode="RGB", image_format="PNG", pixel_color=(10,20,30), **save_options):
    output_stream = stream_library.BytesIO()
    raster_image.new(image_mode, image_size, pixel_color).save(output_stream, format=image_format, **save_options)
    return output_stream.getvalue()


class RegistrationTests(unittest.TestCase):
    def run_fixture(test_instance, source_bytes, request_bytes=make_request()):
        result_record, retained_request, retained_source = registration.execute_registration(source_bytes, request_bytes)
        test_instance.assertEqual(retained_request, request_bytes)
        test_instance.assertEqual(retained_source, source_bytes)
        test_instance.assertIs(retained_request, request_bytes)
        test_instance.assertIs(retained_source, source_bytes)
        test_instance.assertEqual(result_record["acceptance_state"], "NOT_EVALUATED")
        registration.reject_native_null(result_record)
        return result_record

    def test_png(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(make_fixture())["source_record"]["actual_format"], "PNG")

    def test_jpeg(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(make_fixture(image_format="JPEG"))["source_record"]["actual_format"], "JPEG")

    def test_empty(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(b"")["outcome_state"], "BLOCKED")

    def test_truncated(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(make_fixture()[:25])["outcome_state"], "BLOCKED")

    def test_multiframe(test_instance):
        output_stream = stream_library.BytesIO()
        first_image = raster_image.new("RGB", (3,3), "red")
        second_image = raster_image.new("RGB", (3,3), "blue")
        first_image.save(output_stream, format="PNG", save_all=True, append_images=[second_image])
        test_instance.assertEqual(test_instance.run_fixture(output_stream.getvalue())["failure_reason"], "MULTIFRAME_SOURCE")

    def test_transparent_channels(test_instance):
        source_bytes = make_fixture((1,1), "RGBA", pixel_color=(31,42,53,0))
        result_record = test_instance.run_fixture(source_bytes)
        test_instance.assertEqual(result_record["raster_record"]["pixel_payload_digest"], registration.digest_bytes(bytes([31,42,53,0])))

    def test_geometry_binding(test_instance):
        first_record = test_instance.run_fixture(make_fixture((4,1)))["raster_record"]
        second_record = test_instance.run_fixture(make_fixture((2,2)))["raster_record"]
        test_instance.assertEqual(first_record["pixel_payload_digest"], second_record["pixel_payload_digest"])
        test_instance.assertNotEqual(first_record["raster_object_digest"], second_record["raster_object_digest"])

    def test_profile_present(test_instance):
        profile_bytes = color_management.ImageCmsProfile(color_management.createProfile("sRGB")).tobytes()
        result_record = test_instance.run_fixture(make_fixture(icc_profile=profile_bytes))["color_profile_record"]
        test_instance.assertEqual(result_record["profile_digest"], registration.digest_bytes(profile_bytes))
        test_instance.assertEqual(result_record["profile_validity"], "UNKNOWN")

    def test_profile_absent(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(make_fixture())["color_profile_record"]["presence_state"], "ABSENT")

    def test_orientation(test_instance):
        orientation_tags = raster_image.Exif()
        orientation_tags[274] = 6
        result_record = test_instance.run_fixture(make_fixture(exif=orientation_tags))
        test_instance.assertEqual(result_record["orientation_record"]["display_dimensions"], [2,4])
        test_instance.assertEqual(result_record["raster_record"]["raster_descriptor"]["image_width"], 4)

    def test_duplicate_property(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(make_fixture(), b'{"profile_name":"a","profile_name":"b"}')["failure_reason"], "DUPLICATE_JSON_PROPERTY")

    def test_native_null(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(make_fixture(), b'{"nested":[{"value":null}]}')["failure_reason"], "NATIVE_NULL_PROHIBITED")

    def test_nonfinite(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(make_fixture(), b'{"value":NaN}')["failure_reason"], "NONFINITE_JSON_NUMBER")

    def test_unknown_marker(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(make_fixture(), make_request("SENTINEL_INVENTED"))["failure_reason"], "EXPECTED_DIGEST_INVALID")

    def test_dimension_limit(test_instance):
        with replace_attribute.object(registration, "MAXIMUM_DIMENSION", 3):
            test_instance.assertEqual(test_instance.run_fixture(make_fixture())["outcome_state"], "BUDGET_EXHAUSTED")

    def test_raster_limit(test_instance):
        with replace_attribute.object(registration, "MAXIMUM_RASTER_BYTES", 10):
            test_instance.assertEqual(test_instance.run_fixture(make_fixture())["outcome_state"], "BUDGET_EXHAUSTED")

    def test_encoded_limit(test_instance):
        with replace_attribute.object(registration, "MAXIMUM_SOURCE_BYTES", 10):
            test_instance.assertEqual(test_instance.run_fixture(make_fixture())["outcome_state"], "BUDGET_EXHAUSTED")

    def test_digest_mismatch(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(make_fixture(), make_request("0"*64))["outcome_state"], "INTEGRITY_FAILURE")

    def test_digest_match(test_instance):
        source_bytes = make_fixture()
        test_instance.assertEqual(test_instance.run_fixture(source_bytes, make_request(registration.digest_bytes(source_bytes)))["source_record"]["identity_comparison"], "MATCHED_CALLER_EXPECTATION")

    def test_expected_unknown(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(make_fixture())["source_record"]["identity_comparison"], "UNKNOWN")

    def test_forced_exception(test_instance):
        with replace_attribute.object(registration, "register_source", side_effect=RuntimeError("synthetic fault")):
            result_record = test_instance.run_fixture(make_fixture())
            test_instance.assertTrue(result_record["exception_caught"])
            test_instance.assertEqual(result_record["outcome_state"], "BLOCKED")
            test_instance.assertEqual(result_record["survivor_state"], "AVAILABLE")

    def test_unsupported_format(test_instance):
        test_instance.assertEqual(test_instance.run_fixture(make_fixture(image_format="BMP"))["failure_reason"], "UNSUPPORTED_FORMAT")

    def test_stable_registration(test_instance):
        source_bytes = make_fixture()
        test_instance.assertEqual(test_instance.run_fixture(source_bytes), test_instance.run_fixture(source_bytes))

if __name__ == "__main__":
    unittest.main()
