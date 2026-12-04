"""Restricted ICC conversion of registered RGB-code rasters; no assumed source profiles."""
import hashlib
import io as stream_library
from PIL import Image as raster_image
from PIL import ImageCms as color_management
from coordinate_registry import verify_raster, validate_digest, SpatialFailure
from raster_measurements import MAXIMUM_PROFILE_BYTES


def checked_profile(profile_payload, expected_digest):
    validate_digest(expected_digest)
    if type(profile_payload) is not bytes or not 1 <= len(profile_payload) <= MAXIMUM_PROFILE_BYTES:
        raise SpatialFailure('PROFILE_PAYLOAD_INVALID_OR_LIMIT')
    if hashlib.sha256(profile_payload).hexdigest() != expected_digest:
        raise SpatialFailure('PROFILE_IDENTITY_MISMATCH')
    profile_object = color_management.getOpenProfile(stream_library.BytesIO(profile_payload))
    if profile_object.profile.xcolor_space.strip() != 'RGB':
        raise SpatialFailure('PROFILE_COLORSPACE_UNSUPPORTED')
    return profile_object


def convert_registered_color(pixel_payload, raster_descriptor, expected_object_digest, source_profile_payload, source_profile_digest, target_profile_payload, target_profile_digest):
    image_dimensions = verify_raster(pixel_payload, raster_descriptor, expected_object_digest)
    if source_profile_payload == 'UNKNOWN' and source_profile_digest == 'UNKNOWN':
        return {'outcome_state':'BLOCKED','failure_reason':'SOURCE_COLOR_PROFILE_UNAVAILABLE'}, 'BLOCKED'
    source_profile = checked_profile(source_profile_payload, source_profile_digest)
    target_profile = checked_profile(target_profile_payload, target_profile_digest)
    with raster_image.frombytes('RGBA',image_dimensions,pixel_payload) as source_raster:
        source_alpha = source_raster.getchannel('A')
        converted_raster = color_management.profileToProfile(source_raster.convert('RGB'),source_profile,target_profile,renderingIntent=color_management.Intent.RELATIVE_COLORIMETRIC,outputMode='RGB',flags=0)
        converted_raster.putalpha(source_alpha)
        converted_payload = converted_raster.tobytes()
    return {'outcome_state':'DERIVED','source_raster_object_digest':expected_object_digest,'source_profile_digest':source_profile_digest,'target_profile_digest':target_profile_digest,'rendering_intent':'RELATIVE_COLORIMETRIC','conversion_flags':0,'littlecms_version':color_management.core.littlecms_version,'pixel_payload_digest':hashlib.sha256(converted_payload).hexdigest(),'image_dimensions':list(image_dimensions),'channel_layout':'RGBA8','qualification_state':'NOT_EVALUATED'},converted_payload
