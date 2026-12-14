"""Run with scripts/meadow/editor_context.py to import the two water data textures."""
tc = unreal.TextureCompressionSettings
formats = {'T_BasinDepth':tc.TC_GRAYSCALE,'T_WindSlopes':tc.TC_VECTOR_DISPLACEMENTMAP}
tasks = []
for key in formats:
    tasks.append(put(unreal.AssetImportTask(), filename=folder+key+'.png',
                     destination_path=base.rstrip('/'), destination_name=key,
                     replace_existing=True, automated=True, save=True))
at.import_asset_tasks(tasks)
result = []
for key, mode in formats.items():
    texture = asset(key)
    assert texture
    texture.modify()
    put(texture, srgb=False, compression_settings=mode)
    if key == 'T_BasinDepth':
        put(texture, address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP)
    a.save_loaded_asset(texture,False)
    result.append([key, texture.blueprint_get_size_x(), str(prop(texture,'compression_settings'))])
