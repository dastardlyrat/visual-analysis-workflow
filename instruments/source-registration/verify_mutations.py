"""Bounded mutation checks of the newly authored prototype, not acquired code."""
import pathlib
import tempfile
import subprocess
import shutil
import sys as system_library
import json as json_library

MUTATION_CASES = (
    ("omit_geometry_binding", 'object_hasher.update(descriptor_bytes)', 'object_hasher.update(b"constant")', 'test_geometry_binding', 'object_hasher.update(len(descriptor_bytes).to_bytes(8, "big"))', 'object_hasher.update(b"constant_length")'),
    ("permit_duplicate_properties", 'if member_name in object_record:', 'if False:', 'test_duplicate_property', "", ""),
    ("permit_native_null", 'if record_value is None:', 'if False:', 'test_native_null', "", ""),
    ("ignore_expected_digest", 'if source_digest != expected_digest:', 'if False:', 'test_digest_mismatch', "", ""),
    ("ignore_encoded_limit", 'if len(source_bytes) > MAXIMUM_SOURCE_BYTES:', 'if False:', 'test_encoded_limit', "", ""),
    ("ignore_orientation", 'if type(orientation_value) is int and 1 <= orientation_value <= 8:', 'if False:', 'test_orientation', "", ""),
    ("lose_transparent_channels", 'opened_image.convert("RGBA").tobytes()', 'opened_image.convert("RGB").convert("RGBA").tobytes()', 'test_transparent_channels', "", ""),
)

def run_mutations():
    source_directory = pathlib.Path(__file__).resolve().parent
    original_source = (source_directory / "source_registration.py").read_text()
    result_records = []
    for mutation_name, original_fragment, replacement_fragment, test_name, second_fragment, second_replacement in MUTATION_CASES:
        if original_source.count(original_fragment) != 1:
            raise RuntimeError("Mutation target is not unique")
        mutated_source = original_source.replace(original_fragment, replacement_fragment)
        if second_fragment:
            if mutated_source.count(second_fragment) != 1:
                raise RuntimeError("Second mutation target is not unique")
            mutated_source = mutated_source.replace(second_fragment, second_replacement)
        with tempfile.TemporaryDirectory() as temporary_directory:
            fixture_directory = pathlib.Path(temporary_directory)
            (fixture_directory / "source_registration.py").write_text(mutated_source)
            shutil.copyfile(source_directory / "test_source_registration.py", fixture_directory / "test_source_registration.py")
            process_result = subprocess.run([system_library.executable, "-m", "unittest", "-q", f"test_source_registration.RegistrationTests.{test_name}"], cwd=fixture_directory, capture_output=True, text=True, timeout=10)
            detected_mutation = process_result.returncode != 0 and "FAILED (failures=1)" in process_result.stderr
            result_records.append({"mutation_name": mutation_name, "detecting_test": test_name, "detected": detected_mutation, "return_code": process_result.returncode})
    print(json_library.dumps(result_records, indent=2, allow_nan=False))
    if not all(record_value["detected"] for record_value in result_records):
        raise SystemExit(1)

if __name__ == "__main__":
    run_mutations()
