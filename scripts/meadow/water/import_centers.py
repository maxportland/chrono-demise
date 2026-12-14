"""Run after meadow/editor_context.py. Only the discrete center codes use point sampling."""
def import_basin_texture(key, filtering):
    job = put(unreal.AssetImportTask(), filename=folder + key + '.png',
              destination_path=base.rstrip('/'), destination_name=key,
              replace_existing=True, automated=True, save=False)
    at.import_asset_tasks([job])
    lookup = asset(key)
    assert lookup and job.imported_object_paths
    lookup.modify()
    put(lookup, srgb=False,
        compression_settings=unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP,
        mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS,
        filter=filtering, never_stream=True,
        address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP)
    assert a.save_loaded_asset(lookup, False)
    return [key, lookup.blueprint_get_size_x(), str(prop(lookup,'filter')), prop(lookup,'srgb')]


result = [import_basin_texture('T_BasinCenters', unreal.TextureFilter.TF_NEAREST),
          import_basin_texture('T_BasinInflow', unreal.TextureFilter.TF_BILINEAR)]
