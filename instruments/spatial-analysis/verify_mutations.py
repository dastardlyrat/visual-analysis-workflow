"""Check whether selected test assertions detect deliberate local defects."""
import json as json_library
import pathlib
import shutil
import subprocess
import sys as system_library
import tempfile

MUTATION_RECORDS = (
    ('coordinate_registry.py','0 <= horizontal_position < image_width','0 <= horizontal_position <= image_width','test_spatial_instruments.SpatialTests.test_point_bounds','POINT_MAXIMUM_INCLUSIVE'),
    ('coordinate_registry.py','max(horizontal_positions) + 1','max(horizontal_positions)','test_spatial_instruments.SpatialTests.test_orientation_boxes','BOX_EXCLUSIVE_MAXIMUM_OMITTED'),
    ('coordinate_registry.py','if object_hasher.hexdigest() != expected_object_digest:','if False:','test_spatial_instruments.SpatialTests.test_geometry_identity','RASTER_IDENTITY_IGNORED'),
    ('coordinate_registry.py',' or landmark_identifier in known_identifiers',' and landmark_identifier in known_identifiers','test_spatial_instruments.SpatialTests.test_landmarks','DUPLICATE_LANDMARK_ALLOWED'),
    ('raster_measurements.py','if total_region_pixels > MAXIMUM_TOTAL_REGION_PIXELS:','if False:','test_spatial_instruments.SpatialTests.test_region_budget','REGION_BUDGET_IGNORED'),
    ('raster_measurements.py','if member_name in parsed_record:','if False:','test_spatial_instruments.SpatialTests.test_controller_failure','DUPLICATE_JSON_ALLOWED'),
    ('color_representation.py','if hashlib.sha256(profile_payload).hexdigest() != expected_digest:','if False:','test_color_mask.ColorMaskTests.test_wrong_profile_digest','COLOR_PROFILE_IDENTITY_IGNORED'),
    ('mask_geometry.py','if connectivity_value == 8:','if False:','test_color_mask.ColorMaskTests.test_mask_connectivity','DIAGONAL_CONNECTIVITY_IGNORED'),
    ('mask_geometry.py','if mask_hasher.hexdigest() != expected_mask_digest:','if False:','test_color_mask.ColorMaskTests.test_mask_digest','MASK_IDENTITY_IGNORED'),
)


def execute_mutations():
    source_directory = pathlib.Path(__file__).resolve().parent
    mutation_results = []
    for module_name, original_text, modified_text, test_name, mutation_name in MUTATION_RECORDS:
        with tempfile.TemporaryDirectory() as temporary_name:
            temporary_directory=pathlib.Path(temporary_name)
            for module_path in source_directory.glob('*.py'):
                shutil.copyfile(module_path,temporary_directory/module_path.name)
            mutation_path=temporary_directory/module_name
            module_text=mutation_path.read_text(encoding='utf-8')
            if module_text.count(original_text)!=1:
                raise ValueError('Mutation target must occur exactly once: '+mutation_name)
            mutation_path.write_text(module_text.replace(original_text,modified_text),encoding='utf-8')
            process_result=subprocess.run([system_library.executable,'-m','unittest',test_name],cwd=temporary_directory,capture_output=True,text=True,timeout=30)
            detected=process_result.returncode!=0 and 'FAIL:' in process_result.stderr and 'AssertionError' in process_result.stderr and 'ERROR:' not in process_result.stderr
            mutation_results.append({'mutation_name':mutation_name,'test_name':test_name,'detected':detected,'return_code':process_result.returncode,'test_output':process_result.stderr})
    return mutation_results

if __name__=='__main__':
    print(json_library.dumps(execute_mutations(),indent=2,allow_nan=False))
