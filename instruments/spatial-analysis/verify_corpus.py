"""Read-only compatibility examination against prior registration and fingerprint."""
import argparse
import collections
import hashlib
import io as stream_library
import json as json_library
import pathlib
import sys as system_library
import zipfile
from PIL import Image as raster_image
from coordinate_registry import register_landmarks, regular_grid, landmark_angle
from raster_measurements import measure_regions, measure_points, color_profile_probe
from color_representation import convert_registered_color


def verify_package(package_path):
    with zipfile.ZipFile(package_path) as package_archive:
        manifest_path = 'visual-source-registration-prototype/MANIFEST.sha256'
        manifest_records = package_archive.read(manifest_path).decode('ascii').splitlines()
        for manifest_record in manifest_records:
            expected_digest, relative_path = manifest_record.split(maxsplit=1)
            member_payload = package_archive.read('visual-source-registration-prototype/' + relative_path.strip())
            if hashlib.sha256(member_payload).hexdigest() != expected_digest:
                raise ValueError('Registration manifest mismatch')
    return len(manifest_records)


def examine_corpus(archive_path, fingerprint_path, registration_package):
    verified_entries = verify_package(registration_package)
    system_library.path.insert(0, str(registration_package) + '/visual-source-registration-prototype')
    from source_registration import execute_registration, PROFILE_NAME
    target_profile_payload = pathlib.Path(__file__).with_name("research-srgb-profile.icc").read_bytes()
    target_profile_digest = hashlib.sha256(target_profile_payload).hexdigest()
    fingerprint_payload = fingerprint_path.read_bytes()
    fingerprint_record = json_library.loads(fingerprint_payload)
    archive_digest = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    if archive_digest != fingerprint_record['source_archive']['sha256_of_examined_copy']:
        raise ValueError('Archive identity mismatch')
    counters = collections.Counter()
    discrepancies = []
    image_results = []
    with zipfile.ZipFile(archive_path) as source_archive:
        member_index = {pathlib.PurePosixPath(member_name).name: member_name for member_name in source_archive.namelist() if not member_name.endswith('/')}
        if len(member_index) != len([member_name for member_name in source_archive.namelist() if not member_name.endswith('/')]) or len(member_index) != len(fingerprint_record['images']):
            raise ValueError('Ambiguous or incomplete member index')
        for image_record in fingerprint_record['images']:
            source_payload = source_archive.read(member_index[image_record['filename']])
            request_bytes = json_library.dumps({'profile_name':PROFILE_NAME,'expected_source_digest':image_record['source_sha256']}).encode('utf-8')
            registration_record, preserved_request, preserved_payload = execute_registration(source_payload,request_bytes)
            if registration_record['outcome_state'] != 'REGISTERED' or preserved_payload != source_payload or preserved_request != request_bytes:
                raise ValueError('Registration failed')
            raster_record = registration_record['raster_record']
            raster_descriptor = raster_record['raster_descriptor']
            expected_digest = raster_record['raster_object_digest']
            if raster_record['pixel_payload_digest'] != image_record['decoded_sha256']:
                raise ValueError('Legacy pixel digest mismatch')
            with raster_image.open(stream_library.BytesIO(source_payload)) as source_image:
                image_dimensions = source_image.size
                pixel_payload = source_image.convert('RGBA').tobytes()
                if list(image_dimensions) != image_record['size']:
                    raise ValueError('Legacy dimensions mismatch')
                landmark_records = [{'landmark_identifier':'legacy_landmark_'+landmark_record['id'],'point_coordinates':landmark_record['xy'],'region_coordinates':landmark_record['region']} for landmark_record in image_record['landmarks']]
                registered_landmarks = register_landmarks(landmark_records,image_dimensions)
                point_measurements = measure_points(pixel_payload,raster_descriptor,expected_digest,[landmark_record['xy'] for landmark_record in image_record['landmarks']])
                counters['registered_landmarks'] += len(registered_landmarks)
                for point_record, landmark_record in zip(point_measurements,image_record['landmarks'],strict=True):
                    if point_record['channel_values'] != landmark_record['sample_rgba']:
                        raise ValueError('Legacy landmark sample mismatch')
                    counters['matching_landmark_samples'] += 1
                region_records = [cell_record['bbox'] for cell_record in image_record['cells']]
                region_result = measure_regions(pixel_payload,raster_descriptor,expected_digest,region_records)
                for region_record,cell_record in zip(region_result['regions'],image_record['cells'],strict=True):
                    if region_record['pixel_count'] != cell_record['pixels']:
                        raise ValueError('Legacy region area mismatch')
                    counters['matching_region_areas'] += 1
                grid_matches = [list(region_coordinates) for region_coordinates in regular_grid(image_dimensions,3,3)] == region_records
                counters['grid_matches'] += int(grid_matches)
                for division_count in (5,8):
                    multiscale_regions = regular_grid(image_dimensions,division_count,division_count)
                    multiscale_result = measure_regions(pixel_payload,raster_descriptor,expected_digest,multiscale_regions)
                    if sum(region_record['pixel_count'] for region_record in multiscale_result['regions']) != image_dimensions[0]*image_dimensions[1]:
                        raise ValueError('Multiscale area mismatch')
                    counters['additional_grid_regions'] += len(multiscale_regions)
                angle_value = landmark_angle(*(landmark_record['xy'] for landmark_record in image_record['landmarks']),image_dimensions)
                angle_difference = abs(angle_value-image_record['geometry']['angle_ABC_deg'])
                counters['angles_match_at_recorded_precision'] += int(angle_difference <= 0.000500001)
                if not grid_matches or angle_difference > 0.000500001:
                    discrepancies.append({'image_number':image_record['number'],'grid_matches':grid_matches,'angle_difference_degrees':angle_difference})
                profile_record = registration_record['color_profile_record']
                if profile_record['presence_state'] == 'PRESENT':
                    profile_result = color_profile_probe(source_image.info['icc_profile'],profile_record['profile_digest'])
                    counters['profiles_parsed'] += int(profile_result['outcome_state']=='PROFILE_PARSED')
                    if source_image.mode != 'RGB':
                        raise ValueError('Unsupported corpus color source mode')
                    conversion_record, converted_payload = convert_registered_color(pixel_payload,raster_descriptor,expected_digest,source_image.info['icc_profile'],profile_record['profile_digest'],target_profile_payload,target_profile_digest)
                    if conversion_record['outcome_state'] != 'DERIVED' or converted_payload[3::4] != pixel_payload[3::4]:
                        raise ValueError('Color conversion or alpha check failed')
                    counters['profile_conversions'] += 1
                    counters['profile_conversions_changed_pixels'] += int(converted_payload != pixel_payload)
                    profile_result['conversion_record'] = conversion_record
                else:
                    profile_result = color_profile_probe('UNKNOWN','UNKNOWN')
                    counters['profile_branch_blocked'] += 1
                image_results.append({'image_number':image_record['number'],'filename':image_record['filename'],'source_digest':image_record['source_sha256'],'raster_object_digest':expected_digest,'point_measurements':point_measurements,'region_measurements':region_result['regions'],'angle_degrees':angle_value,'legacy_angle_difference_degrees':angle_difference,'grid_matches':grid_matches,'profile_result':profile_result})
                counters['registered_images'] += 1
    return {'archive_digest':archive_digest,'fingerprint_digest':hashlib.sha256(fingerprint_payload).hexdigest(),'registration_manifest_entries_verified':verified_entries,'target_profile_digest':target_profile_digest,'counts':dict(counters),'discrepancies':discrepancies,'image_results':image_results,'acceptance_state':'NOT_EVALUATED'}


def execute_command():
    argument_parser = argparse.ArgumentParser(description=__doc__)
    argument_parser.add_argument('archive_path',type=pathlib.Path)
    argument_parser.add_argument('fingerprint_path',type=pathlib.Path)
    argument_parser.add_argument('registration_package',type=pathlib.Path)
    argument_parser.add_argument('output_path',type=pathlib.Path)
    arguments = argument_parser.parse_args()
    result_record = examine_corpus(arguments.archive_path,arguments.fingerprint_path,arguments.registration_package)
    with arguments.output_path.open('x',encoding='utf-8') as output_stream:
        json_library.dump(result_record,output_stream,indent=2,allow_nan=False)
    print(json_library.dumps({'counts':result_record['counts'],'discrepancies':result_record['discrepancies']},indent=2))

if __name__ == '__main__': execute_command()
