"""Separate source-registration / materialization / spatial composition checks."""
import unittest
import raster_measurements as measurement_module
import coordinate_registry as coordinate_module
import raster_materialization as materialization_module
from test_materialization import create_image, registration_inputs, serialize


class CompositionTests(unittest.TestCase):
    def setUp(testcase):
        source_bytes = create_image()
        request_bytes, registration_record = registration_inputs(source_bytes)
        receipt_bytes = serialize(registration_record)
        testcase.materialized_record, survivors, testcase.payload = materialization_module.execute_materialization(source_bytes, request_bytes, receipt_bytes, materialization_module.digest_bytes(source_bytes), materialization_module.digest_bytes(receipt_bytes))
        testcase.assertEqual(testcase.materialized_record["outcome_state"], "MATERIALIZED")
        testcase.assertIs(survivors[0], source_bytes)
        testcase.assertIs(survivors[1], request_bytes)
        testcase.assertIs(survivors[2], receipt_bytes)

    def test_full_region_channel_totals(testcase):
        record = testcase.materialized_record
        measurement = measurement_module.measure_regions(testcase.payload, record["raster_descriptor"], record["raster_object_digest"], [(0, 0, 3, 2)])
        testcase.assertEqual(measurement["outcome_state"], "MEASURED")
        testcase.assertEqual(measurement["regions"][0]["channel_sums"], [510, 570, 630, 956])
        testcase.assertEqual(measurement["regions"][0]["pixel_count"], 6)
        testcase.assertEqual(measurement["qualification_state"], "NOT_EVALUATED")

    def test_transparent_point_preserves_stored_channels(testcase):
        record = testcase.materialized_record
        samples = measurement_module.measure_points(testcase.payload, record["raster_descriptor"], record["raster_object_digest"], [(0, 0), (2, 1)])
        testcase.assertEqual(samples[0]["channel_values"], [10, 20, 30, 0])
        testcase.assertEqual(samples[1]["channel_values"], [160, 170, 180, 255])

    def test_grid_controller_survivor(testcase):
        record = testcase.materialized_record
        request_bytes = serialize({"column_count": 3, "row_count": 2})
        measurement, preserved_request, preserved_pixels = measurement_module.execute_measurement(testcase.payload, record["raster_descriptor"], record["raster_object_digest"], request_bytes)
        testcase.assertEqual(measurement["outcome_state"], "MEASURED")
        testcase.assertEqual(len(measurement["regions"]), 6)
        testcase.assertEqual(sum(region["pixel_count"] for region in measurement["regions"]), 6)
        testcase.assertIs(preserved_request, request_bytes)
        testcase.assertIs(preserved_pixels, testcase.payload)
        testcase.assertEqual(measurement["acceptance_state"], "NOT_EVALUATED")

    def test_digest_domain_substitution_refused(testcase):
        record = testcase.materialized_record
        with testcase.assertRaises(coordinate_module.SpatialFailure):
            measurement_module.measure_points(testcase.payload, record["raster_descriptor"], record["pixel_payload_digest"], [(0, 0)])

    def test_tampered_pixels_refused(testcase):
        record = testcase.materialized_record
        corrupted_payload = bytes([testcase.payload[0] ^ 1]) + testcase.payload[1:]
        with testcase.assertRaises(coordinate_module.SpatialFailure):
            measurement_module.measure_regions(corrupted_payload, record["raster_descriptor"], record["raster_object_digest"], [(0, 0, 3, 2)])


if __name__ == "__main__":
    unittest.main()
