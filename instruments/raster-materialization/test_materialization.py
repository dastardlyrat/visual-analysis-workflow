"""Synthetic qualification of exact source-to-raster correspondence."""
import copy as copy_library
import io as stream_library
import json as json_library
import unittest
from unittest import mock
from PIL import Image as raster_image
import source_registration as registration_module
import coordinate_registry as coordinate_module
import raster_materialization as materialization_module


def serialize(record_value):
    return json_library.dumps(record_value, sort_keys=True, allow_nan=False).encode("utf-8")


def create_image(format_name="PNG", oriented=False):
    with raster_image.new("RGBA", (3, 2)) as source_image:
        source_image.putdata([(10, 20, 30, 0), (40, 50, 60, 127), (70, 80, 90, 255), (100, 110, 120, 255), (130, 140, 150, 64), (160, 170, 180, 255)])
        with stream_library.BytesIO() as output_stream:
            if format_name == "JPEG":
                with source_image.convert("RGB") as converted_image:
                    orientation_tags = raster_image.Exif()
                    if oriented:
                        orientation_tags[274] = 6
                    converted_image.save(output_stream, format=format_name, exif=orientation_tags)
            else:
                source_image.save(output_stream, format=format_name)
            return output_stream.getvalue()


def registration_inputs(source_bytes):
    source_digest = materialization_module.digest_bytes(source_bytes)
    request_bytes = serialize({"profile_name": registration_module.PROFILE_NAME, "expected_source_digest": source_digest})
    receipt_record, preserved_request, preserved_source = registration_module.execute_registration(source_bytes, request_bytes)
    if preserved_request is not request_bytes or preserved_source is not source_bytes:
        raise RuntimeError("Registration did not retain inputs")
    return request_bytes, receipt_record


class MaterializationTests(unittest.TestCase):
    def setUp(testcase):
        testcase.source_bytes = create_image()
        testcase.request_bytes, testcase.receipt_record = registration_inputs(testcase.source_bytes)
        testcase.receipt_bytes = serialize(testcase.receipt_record)
        testcase.source_digest = materialization_module.digest_bytes(testcase.source_bytes)

    def invoke(testcase, source_bytes, request_bytes, receipt_bytes, expected_source_digest="COMPUTE", expected_receipt_digest="COMPUTE"):
        if expected_source_digest == "COMPUTE":
            expected_source_digest = materialization_module.digest_bytes(source_bytes)
        if expected_receipt_digest == "COMPUTE":
            expected_receipt_digest = materialization_module.digest_bytes(receipt_bytes)
        result_record, survivors, pixel_payload = materialization_module.execute_materialization(source_bytes, request_bytes, receipt_bytes, expected_source_digest, expected_receipt_digest)
        testcase.assertEqual(result_record["acceptance_state"], "NOT_EVALUATED")
        testcase.assertEqual(result_record["authority_effect"], "NO_AUTHORITY_GRANTED")
        for original, survivor in zip((source_bytes, request_bytes, receipt_bytes), survivors, strict=True):
            if type(original) is bytes:
                testcase.assertIs(survivor, original)
            else:
                testcase.assertEqual(survivor, "INPUT_NOT_IMMUTABLE")
        return result_record, pixel_payload

    def assert_refusal(testcase, result_pair, reason):
        result_record, payload = result_pair
        testcase.assertNotEqual(result_record["outcome_state"], "MATERIALIZED")
        testcase.assertEqual(result_record["failure_reason"], reason)
        testcase.assertEqual(payload, "BLOCKED")
        testcase.assertTrue(result_record["exception_caught"])

    def test_png_exact_alpha_and_stored_order(testcase):
        record, payload = testcase.invoke(testcase.source_bytes, testcase.request_bytes, testcase.receipt_bytes)
        testcase.assertEqual(record["outcome_state"], "MATERIALIZED")
        testcase.assertEqual(payload, bytes([10, 20, 30, 0, 40, 50, 60, 127, 70, 80, 90, 255, 100, 110, 120, 255, 130, 140, 150, 64, 160, 170, 180, 255]))
        testcase.assertEqual(record["pixel_byte_count"], 24)
        testcase.assertEqual(coordinate_module.verify_raster(payload, record["raster_descriptor"], record["raster_object_digest"]), (3, 2))

    def test_jpeg_exif_stored_not_display(testcase):
        source_bytes = create_image("JPEG", oriented=True)
        request_bytes, receipt_record = registration_inputs(source_bytes)
        testcase.assertEqual(receipt_record["orientation_record"]["display_dimensions"], [2, 3])
        record, payload = testcase.invoke(source_bytes, request_bytes, serialize(receipt_record))
        testcase.assertEqual(record["outcome_state"], "MATERIALIZED")
        testcase.assertEqual(coordinate_module.verify_raster(payload, record["raster_descriptor"], record["raster_object_digest"]), (3, 2))
        testcase.assertEqual(payload[3::4], bytes([255] * 6))

    def test_receipt_serialization_order_independent(testcase):
        record, payload = testcase.invoke(testcase.source_bytes, testcase.request_bytes, json_library.dumps(testcase.receipt_record, indent=2).encode())
        testcase.assertEqual(record["outcome_state"], "MATERIALIZED")
        testcase.assertEqual(len(payload), 24)

    def test_external_source_digest_mismatch(testcase):
        testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, testcase.receipt_bytes, expected_source_digest="0" * 64), "EXPECTED_INPUT_DIGEST_MISMATCH")

    def test_external_receipt_digest_mismatch(testcase):
        testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, testcase.receipt_bytes, expected_receipt_digest="0" * 64), "EXPECTED_INPUT_DIGEST_MISMATCH")

    def test_wrong_registration_request(testcase):
        request_bytes = serialize({"profile_name": registration_module.PROFILE_NAME, "expected_source_digest": "UNKNOWN"})
        testcase.assert_refusal(testcase.invoke(testcase.source_bytes, request_bytes, testcase.receipt_bytes), "REQUEST_SOURCE_IDENTITY_MISMATCH")

    def test_substituted_source(testcase):
        source_bytes = create_image("JPEG")
        request_bytes, receipt_record = registration_inputs(source_bytes)
        testcase.assert_refusal(testcase.invoke(source_bytes, request_bytes, testcase.receipt_bytes), "REGISTRATION_RECEIPT_MISMATCH")

    def test_forged_receipt_fields(testcase):
        for field_name, replacement in [("pixel_payload_digest", "0" * 64), ("raster_object_digest", "0" * 64), ("original_mode", "FORGED")]:
            with testcase.subTest(field_name=field_name):
                forged_record = copy_library.deepcopy(testcase.receipt_record)
                forged_record["raster_record"][field_name] = replacement
                testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, serialize(forged_record)), "REGISTRATION_RECEIPT_MISMATCH")

    def test_forged_geometry_and_decoder(testcase):
        for field_name, replacement in [("image_width", 2), ("decoder_version", "11.0.0"), ("decoding_policy", "DISPLAY_ORDER"), ("channel_layout", "RGB8")]:
            with testcase.subTest(field_name=field_name):
                forged_record = copy_library.deepcopy(testcase.receipt_record)
                forged_record["raster_record"]["raster_descriptor"][field_name] = replacement
                testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, serialize(forged_record)), "REGISTRATION_RECEIPT_MISMATCH")

    def test_duplicate_receipt_property(testcase):
        receipt_bytes = testcase.receipt_bytes[:-1] + b', "outcome_state": "REGISTERED"}'
        testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, receipt_bytes), "DUPLICATE_JSON_PROPERTY")

    def test_native_null_receipt(testcase):
        receipt_bytes = testcase.receipt_bytes[:-1] + b', "unexpected_field": null}'
        testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, receipt_bytes), "NATIVE_NULL_PROHIBITED")

    def test_float_nonfinite_receipt(testcase):
        for number_literal in (b"1.0", b"NaN", b"1e9999"):
            with testcase.subTest(number_literal=number_literal):
                receipt_bytes = testcase.receipt_bytes[:-1] + b', "unexpected_field": ' + number_literal + b'}'
                testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, receipt_bytes), "UNSUPPORTED_JSON_NUMBER")

    def test_failed_registration_receipt(testcase):
        testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, b'{"outcome_state":"BLOCKED"}'), "REGISTERED_RECEIPT_REQUIRED")

    def test_decoder_drift(testcase):
        with mock.patch.object(materialization_module.pillow_library, "__version__", "99.0.0"):
            testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, testcase.receipt_bytes), "DECODER_VERSION_MISMATCH")

    def test_materialized_pixel_mutation(testcase):
        with mock.patch.object(materialization_module, "decode_stored_raster", return_value=bytes(24)):
            testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, testcase.receipt_bytes), "PIXEL_DIGEST_MISMATCH")

    def test_verifier_refusal(testcase):
        with mock.patch.object(coordinate_module, "verify_raster", side_effect=coordinate_module.SpatialFailure("TEST_REFUSAL")):
            testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, testcase.receipt_bytes), "RASTER_VERIFIER_REFUSED")

    def test_verifier_wrong_dimensions(testcase):
        with mock.patch.object(coordinate_module, "verify_raster", return_value=(2, 3)):
            testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, testcase.receipt_bytes), "VERIFIER_DIMENSIONS_MISMATCH")

    def test_unsupported_source(testcase):
        source_bytes = create_image("GIF")
        request_bytes, receipt_record = registration_inputs(source_bytes)
        testcase.assertNotEqual(receipt_record["outcome_state"], "REGISTERED")
        testcase.assert_refusal(testcase.invoke(source_bytes, request_bytes, testcase.receipt_bytes), "FRESH_REGISTRATION_REFUSED")

    def test_multiframe_source(testcase):
        with raster_image.new("RGB", (2, 2), "red") as first_image, raster_image.new("RGB", (2, 2), "blue") as second_image, stream_library.BytesIO() as output_stream:
            first_image.save(output_stream, format="PNG", save_all=True, append_images=[second_image])
            source_bytes = output_stream.getvalue()
        request_bytes, receipt_record = registration_inputs(source_bytes)
        testcase.assertNotEqual(receipt_record["outcome_state"], "REGISTERED")
        testcase.assert_refusal(testcase.invoke(source_bytes, request_bytes, testcase.receipt_bytes), "FRESH_REGISTRATION_REFUSED")

    def test_length_limit(testcase):
        with mock.patch.object(materialization_module, "MAXIMUM_RECEIPT_BYTES", 10):
            testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, testcase.receipt_bytes), "INPUT_LENGTH_LIMIT")

    def test_mutable_inputs_refused(testcase):
        testcase.assert_refusal(testcase.invoke(bytearray(testcase.source_bytes), testcase.request_bytes, testcase.receipt_bytes), "IMMUTABLE_INPUTS_REQUIRED")

    def test_invalid_digest(testcase):
        testcase.assert_refusal(testcase.invoke(testcase.source_bytes, testcase.request_bytes, testcase.receipt_bytes, expected_source_digest="UNKNOWN"), "EXPECTED_DIGEST_INVALID")


if __name__ == "__main__":
    unittest.main()
