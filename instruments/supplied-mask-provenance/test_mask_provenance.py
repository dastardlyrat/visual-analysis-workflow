"""Synthetic stored-frame mask provenance and geometry composition tests."""
import hashlib
import json as json_library
import unittest
import mask_provenance as adapter_module


def serialize(record_value):
    return json_library.dumps(record_value, sort_keys=True, separators=(",", ":")).encode("ascii")


class MaskProvenanceTests(unittest.TestCase):
    def setUp(testcase):
        testcase.pixels = bytes(range(36))
        testcase.descriptor = serialize({"image_width": 3, "image_height": 3, "channel_layout": "RGBA8", "sample_encoding": "UNSIGNED_INTEGER", "storage_order": "ROW_MAJOR_INTERLEAVED", "decoding_policy": "stored_order_pillow_rgba8_no_icc_transform", "decoder_version": "12.3.0"})
        testcase.raster_digest = hashlib.sha256(b"visual_raster_object_v1\x00" + len(testcase.descriptor).to_bytes(8, "big") + testcase.descriptor + testcase.pixels).hexdigest()
        testcase.scope_digest = hashlib.sha256(b"synthetic study generation").hexdigest()
        testcase.first_mask = bytes([1, 1, 0, 0, 1, 0, 0, 0, 1])
        testcase.second_mask = bytes([0, 1, 0, 0, 1, 0, 0, 1, 0])
        testcase.first_annotation = testcase.annotation(testcase.first_mask, "first_annotation")
        testcase.second_annotation = testcase.annotation(testcase.second_mask, "second_annotation")

    def annotation(testcase, mask_payload, annotation_identifier, **changes):
        geometry_digest = hashlib.sha256(b"visual_binary_mask_v1\x00" + (3).to_bytes(8, "big") * 2 + mask_payload).hexdigest()
        frame_digest = hashlib.sha256(b"visual_supplied_mask_frame_v1\x00" + bytes.fromhex(testcase.scope_digest) + bytes.fromhex(testcase.raster_digest) + b"STORED_PIXEL_TOP_LEFT_RIGHT_DOWN").hexdigest()
        record_value = {"annotation_identifier": annotation_identifier, "producer_identifier": "fixture_analyst", "method_identifier": "fixture_manual_mask", "method_revision": "fixture_revision_01", "semantic_candidate": "candidate subject", "scope_digest": testcase.scope_digest, "raster_object_digest": testcase.raster_digest, "frame_digest": frame_digest, "mask_object_digest": geometry_digest}
        record_value.update(changes)
        return serialize(record_value)

    def measure(testcase, mask_payload="DEFAULT", annotation_bytes="DEFAULT", expected_digest="DEFAULT", connectivity_value=4, raster_digest="DEFAULT", scope_digest="DEFAULT", pixel_payload="DEFAULT", descriptor_bytes="DEFAULT"):
        mask_payload = testcase.first_mask if mask_payload == "DEFAULT" else mask_payload
        annotation_bytes = testcase.first_annotation if annotation_bytes == "DEFAULT" else annotation_bytes
        expected_digest = adapter_module.digest_bytes(annotation_bytes) if expected_digest == "DEFAULT" else expected_digest
        raster_digest = testcase.raster_digest if raster_digest == "DEFAULT" else raster_digest
        scope_digest = testcase.scope_digest if scope_digest == "DEFAULT" else scope_digest
        pixel_payload = testcase.pixels if pixel_payload == "DEFAULT" else pixel_payload
        descriptor_bytes = testcase.descriptor if descriptor_bytes == "DEFAULT" else descriptor_bytes
        record_value, survivors = adapter_module.execute_mask_measurement(pixel_payload, descriptor_bytes, raster_digest, scope_digest, mask_payload, annotation_bytes, expected_digest, connectivity_value)
        for original, survivor in zip((pixel_payload, descriptor_bytes, mask_payload, annotation_bytes), survivors, strict=True):
            testcase.assertIs(original, survivor)
        testcase.assertEqual(record_value["acceptance_state"], "NOT_EVALUATED")
        testcase.assertEqual(record_value["recognition_state"], "NOT_EVALUATED")
        return record_value

    def compare(testcase, first_mask, first_annotation, second_mask, second_annotation):
        record_value, survivors = adapter_module.execute_mask_comparison(testcase.pixels, testcase.descriptor, testcase.raster_digest, testcase.scope_digest, first_mask, first_annotation, adapter_module.digest_bytes(first_annotation), second_mask, second_annotation, adapter_module.digest_bytes(second_annotation))
        for original, survivor in zip((testcase.pixels, testcase.descriptor, first_mask, first_annotation, second_mask, second_annotation), survivors, strict=True):
            testcase.assertIs(original, survivor)
        testcase.assertEqual(record_value["acceptance_state"], "NOT_EVALUATED")
        return record_value

    def test_measurement_four_connectivity(testcase):
        record_value = testcase.measure()
        testcase.assertEqual(record_value["outcome_state"], "MEASURED")
        testcase.assertEqual(record_value["geometry_record"]["foreground_pixel_count"], 4)
        testcase.assertEqual(record_value["geometry_record"]["component_sizes"], [3, 1])
        testcase.assertEqual(record_value["geometry_record"]["boundary_pixel_count"], 4)
        testcase.assertEqual(record_value["binding_record"]["semantic_state"], "CANDIDATE_UNVERIFIED")

    def test_eight_connectivity(testcase):
        testcase.assertEqual(testcase.measure(connectivity_value=8)["geometry_record"]["component_sizes"], [4])

    def test_overlap(testcase):
        record_value = testcase.compare(testcase.first_mask, testcase.first_annotation, testcase.second_mask, testcase.second_annotation)
        testcase.assertEqual(record_value["geometry_record"]["intersection_count"], 2)
        testcase.assertEqual(record_value["geometry_record"]["union_count"], 5)
        testcase.assertEqual(record_value["geometry_record"]["intersection_over_union"], 0.4)

    def test_empty_union(testcase):
        empty_mask = bytes(9)
        record_value = testcase.compare(empty_mask, testcase.annotation(empty_mask, "empty_first"), empty_mask, testcase.annotation(empty_mask, "empty_second"))
        testcase.assertEqual(record_value["outcome_state"], "NOT_APPLICABLE")
        testcase.assertNotIn("intersection_over_union", record_value["geometry_record"])

    def test_wrong_annotation_digest(testcase):
        testcase.assertEqual(testcase.measure(expected_digest="0" * 64)["failure_reason"], "ANNOTATION_DIGEST_MISMATCH")

    def test_mask_substitution(testcase):
        testcase.assertEqual(testcase.measure(mask_payload=testcase.second_mask)["failure_reason"], "MASK_PAYLOAD_IDENTITY_MISMATCH")

    def test_invalid_binary_mask(testcase):
        invalid_mask = bytes([2] * 9)
        testcase.assertEqual(testcase.measure(mask_payload=invalid_mask, annotation_bytes=testcase.annotation(invalid_mask, "invalid_mask"))["failure_reason"], "BINARY_MASK_INVALID")

    def test_scope_substitution(testcase):
        testcase.assertEqual(testcase.measure(scope_digest="0" * 64)["failure_reason"], "ANNOTATION_FRAME_MISMATCH")

    def test_frame_substitution(testcase):
        forged_record = testcase.annotation(testcase.first_mask, "first_annotation", frame_digest="0" * 64)
        testcase.assertEqual(testcase.measure(annotation_bytes=forged_record)["failure_reason"], "ANNOTATION_FRAME_MISMATCH")

    def test_raster_tampering(testcase):
        testcase.assertEqual(testcase.measure(pixel_payload=bytes(36))["failure_reason"], "RASTER_OBJECT_IDENTITY_MISMATCH")

    def test_duplicate_property(testcase):
        duplicate_record = testcase.first_annotation[:-1] + b',"method_identifier":"other_method"}'
        testcase.assertEqual(testcase.measure(annotation_bytes=duplicate_record)["failure_reason"], "DUPLICATE_PROPERTY")

    def test_native_null_label(testcase):
        altered_record = testcase.first_annotation.replace(b'"candidate subject"', b'null')
        testcase.assertEqual(testcase.measure(annotation_bytes=altered_record)["failure_reason"], "ANNOTATION_TEXT_INVALID")

    def test_annotation_identity_conflict(testcase):
        conflict_record = testcase.annotation(testcase.second_mask, "first_annotation")
        testcase.assertEqual(testcase.compare(testcase.first_mask, testcase.first_annotation, testcase.second_mask, conflict_record)["failure_reason"], "ANNOTATION_IDENTIFIER_CONFLICT")

    def test_invalid_connectivity(testcase):
        testcase.assertEqual(testcase.measure(connectivity_value=True)["failure_reason"], "CONNECTIVITY_INVALID")

    def test_bound_identity_distinguishes_annotation(testcase):
        first_record = testcase.measure()
        second_record = testcase.measure(annotation_bytes=testcase.annotation(testcase.first_mask, "second_annotation"))
        testcase.assertNotEqual(first_record["binding_record"]["bound_mask_digest"], second_record["binding_record"]["bound_mask_digest"])


if __name__ == "__main__":
    unittest.main()
