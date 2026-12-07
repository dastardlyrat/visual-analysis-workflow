"""Synthetic managed-color composition and identity-domain tests."""
import copy as copy_library
import io as stream_library
import json as json_library
import unittest
from unittest import mock
from PIL import Image as raster_image, ImageCms as color_management
import source_registration as registration_module
import coordinate_registry as coordinate_module
import raster_materialization as materialization_module
import managed_color_identity as managed_module


def serialize(record_value):
    return json_library.dumps(record_value, sort_keys=True).encode("utf-8")


class ManagedTests(unittest.TestCase):
    def setUp(testcase):
        testcase.profile_bytes = color_management.ImageCmsProfile(color_management.createProfile("sRGB")).tobytes()
        testcase.source_bytes = testcase.make_source()
        testcase.request_bytes, testcase.receipt_bytes = testcase.register(testcase.source_bytes)

    def make_source(testcase, mode_name="RGBA", embedded=True):
        with raster_image.new(mode_name, (2, 1)) as source_image, stream_library.BytesIO() as output_stream:
            if mode_name == "RGBA":
                source_image.putdata([(12, 34, 56, 0), (210, 120, 45, 127)])
            options = {"icc_profile": testcase.profile_bytes} if embedded else {}
            source_image.save(output_stream, format="PNG", **options)
            return output_stream.getvalue()

    def register(testcase, source_bytes):
        request_bytes = serialize({"profile_name": registration_module.PROFILE_NAME, "expected_source_digest": managed_module.digest_bytes(source_bytes)})
        receipt_record, preserved_request, preserved_source = registration_module.execute_registration(source_bytes, request_bytes)
        testcase.assertEqual(receipt_record["outcome_state"], "REGISTERED")
        return request_bytes, serialize(receipt_record)

    def invoke(testcase, source_bytes="DEFAULT", target_bytes="DEFAULT", expected_target="DEFAULT"):
        if source_bytes == "DEFAULT":
            source_bytes = testcase.source_bytes
            request_bytes, receipt_bytes = testcase.request_bytes, testcase.receipt_bytes
        else:
            request_bytes, receipt_bytes = testcase.register(source_bytes)
        if target_bytes == "DEFAULT":
            target_bytes = testcase.profile_bytes
        if expected_target == "DEFAULT":
            expected_target = managed_module.digest_bytes(target_bytes)
        result, survivors, payload = managed_module.execute_managed_color(source_bytes, request_bytes, receipt_bytes, managed_module.digest_bytes(source_bytes), managed_module.digest_bytes(receipt_bytes), target_bytes, expected_target)
        testcase.assertEqual(result["acceptance_state"], "NOT_EVALUATED")
        testcase.assertEqual(result["authority_effect"], "NO_AUTHORITY_GRANTED")
        for original, survivor in zip((source_bytes, request_bytes, receipt_bytes, target_bytes), survivors, strict=True):
            testcase.assertIs(original, survivor)
        return result, payload

    def assert_blocked(testcase, result_pair, reason):
        result, payload = result_pair
        testcase.assertEqual(result["outcome_state"], "BLOCKED")
        testcase.assertEqual(result["failure_reason"], reason)
        testcase.assertEqual(payload, "BLOCKED")

    def test_identity_and_alpha(testcase):
        result, payload = testcase.invoke()
        testcase.assertEqual(result["outcome_state"], "DERIVED_IDENTITY_BOUND")
        testcase.assertEqual(payload[3::4], bytes([0, 127]))
        testcase.assertEqual(managed_module.verify_managed_raster(payload, result["descriptor_record"], result["managed_object_digest"]), (2, 1))
        testcase.assertNotEqual(result["managed_object_digest"], result["descriptor_record"]["source_raster_object_digest"])
        testcase.assertEqual(result["pixel_payload_digest"], managed_module.digest_bytes(payload))

    def test_cross_domain_refusal(testcase):
        result, payload = testcase.invoke()
        stored_descriptor = json_library.loads(testcase.receipt_bytes)["raster_record"]["raster_descriptor"]
        with testcase.assertRaises(coordinate_module.SpatialFailure):
            coordinate_module.verify_raster(payload, stored_descriptor, result["managed_object_digest"])
        with testcase.assertRaises(ValueError):
            managed_module.verify_managed_raster(payload, result["descriptor_record"], result["descriptor_record"]["source_raster_object_digest"])
        with testcase.assertRaises(ValueError):
            managed_module.verify_managed_raster(payload, stored_descriptor, result["managed_object_digest"])

    def test_payload_tampering(testcase):
        result, payload = testcase.invoke()
        with testcase.assertRaises(ValueError):
            managed_module.verify_managed_raster(bytes([payload[0] ^ 1]) + payload[1:], result["descriptor_record"], result["managed_object_digest"])

    def test_descriptor_tampering(testcase):
        result, payload = testcase.invoke()
        for field_name, replacement in [("target_profile_digest", "0" * 64), ("source_digest", "0" * 64), ("conversion_flags", False), ("image_width", 1)]:
            with testcase.subTest(field_name=field_name):
                descriptor_record = copy_library.deepcopy(result["descriptor_record"])
                descriptor_record[field_name] = replacement
                with testcase.assertRaises(ValueError):
                    managed_module.verify_managed_raster(payload, descriptor_record, result["managed_object_digest"])

    def test_missing_profile(testcase):
        testcase.assert_blocked(testcase.invoke(testcase.make_source(embedded=False)), "EMBEDDED_PROFILE_UNAVAILABLE_OR_LIMIT")

    def test_non_rgb_source(testcase):
        testcase.assert_blocked(testcase.invoke(testcase.make_source(mode_name="L")), "RGB_SOURCE_REQUIRED")

    def test_target_digest_mismatch(testcase):
        testcase.assert_blocked(testcase.invoke(expected_target="0" * 64), "TARGET_PROFILE_IDENTITY_OR_LIMIT")

    def test_target_limit(testcase):
        with mock.patch.object(managed_module, "MAXIMUM_PROFILE_BYTES", 10):
            testcase.assert_blocked(testcase.invoke(), "TARGET_PROFILE_IDENTITY_OR_LIMIT")

    def test_codec_version_drift(testcase):
        with mock.patch.object(managed_module, "COLOR_ENGINE_VERSION", "99.9"):
            testcase.assert_blocked(testcase.invoke(), "COLOR_RUNTIME_MISMATCH")

    def test_materialization_refusal(testcase):
        with mock.patch.object(materialization_module, "execute_materialization", return_value=({"outcome_state": "BLOCKED"}, (), "BLOCKED")):
            testcase.assert_blocked(testcase.invoke(), "MATERIALIZATION_REFUSED")

    def test_forged_conversion_receipt(testcase):
        original_conversion = managed_module.conversion_module.convert_registered_color
        def corrupt_receipt(*arguments):
            record, payload = original_conversion(*arguments)
            record["target_profile_digest"] = "0" * 64
            return record, payload
        with mock.patch.object(managed_module.conversion_module, "convert_registered_color", side_effect=corrupt_receipt):
            testcase.assert_blocked(testcase.invoke(), "CONVERSION_RECEIPT_MISMATCH")

    def test_alpha_mutation(testcase):
        original_conversion = managed_module.conversion_module.convert_registered_color
        def corrupt_alpha(*arguments):
            record, payload = original_conversion(*arguments)
            return record, payload[:3] + bytes([255]) + payload[4:]
        with mock.patch.object(managed_module.conversion_module, "convert_registered_color", side_effect=corrupt_alpha):
            testcase.assert_blocked(testcase.invoke(), "DERIVATIVE_LENGTH_OR_ALPHA_MISMATCH")


if __name__ == "__main__":
    unittest.main()
