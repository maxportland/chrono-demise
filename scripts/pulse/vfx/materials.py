import unreal
from pathlib import Path

src = Path.home() / 'projects/chrono-demise/Source/Pulse/VFX'
a = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
base = '/Game/Pulse/FX'
def configure(obj, **params):
    for key,value in params.items():
        obj.set_editor_property(key, value)
    return obj

def make_material(name, source):
    path = base + '/' + name
    mat = a.load_asset(path) if a.does_asset_exist(path) else at.create_asset(
        name, base, unreal.Material, unreal.MaterialFactoryNew())
    mat.modify()
    mel.delete_all_material_expressions(mat)
    configure(mat, blend_mode=unreal.BlendMode.BLEND_ADDITIVE,
              shading_model=unreal.MaterialShadingModel.MSM_UNLIT, two_sided=True)
    mel.set_base_material_usage(mat, unreal.MaterialUsage.MATUSAGE_NIAGARA_SPRITES)
    args = [('Coords', unreal.MaterialExpressionTextureCoordinate),
            ('Tint', unreal.MaterialExpressionParticleColor),
            ('Phase', unreal.MaterialExpressionParticleRelativeTime)]
    node = mel.create_material_expression(mat, unreal.MaterialExpressionCustom,-485,-200)
    configure(node, description=name, code=(src/source).read_text(),
              output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3,
              inputs=[configure(unreal.CustomInput(),input_name=key) for key,_ in args])
    for j,(key,kind) in enumerate(args):
        feed = mel.create_material_expression(mat, kind,-910,-370+j*210)
        assert mel.connect_material_expressions(feed, '', node, key), key
    assert mel.connect_material_property(node, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    return a.save_loaded_asset(mat, False)

result = [make_material('M_PulseNova','Nova.hlsl'), make_material('M_PulseShard','Shard.hlsl')]
