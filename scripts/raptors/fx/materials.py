import unreal
from pathlib import Path

src = Path.home() / 'projects/chrono-demise/Source/Raptor/FX'
a = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
mel = unreal.MaterialEditingLibrary
base = '/Game/Raptors/FX'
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


assert make_material('M_Fracture','Fracture.hlsl')
mat=a.load_asset('/Game/Raptors/M_Raptor')
mat.modify()
# Keep the three texture branches intact. Subsequent runs reuse these nodes.
def expression(kind,x,y):
    return mel.create_material_expression(mat,kind,x,y)
if 'StrikeGlow' not in map(str,mel.get_scalar_parameter_names(mat)):
    amount=configure(expression(unreal.MaterialExpressionScalarParameter,-960,640),parameter_name='StrikeGlow',default_value=0.0)
    rim=configure(expression(unreal.MaterialExpressionFresnel,-960,850),exponent=2.7,base_reflect_fraction=0.01)
    uv=expression(unreal.MaterialExpressionTextureCoordinate,-960,1110)
    node=expression(unreal.MaterialExpressionCustom,-480,690)
    configure(node,description='Pulse on scales',code=(src/'Scales.hlsl').read_text(),output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3,
              inputs=[configure(unreal.CustomInput(),input_name=k) for k in ['Strength','Edge','UV']])
    for key,feed in zip(['Strength','Edge','UV'],[amount,rim,uv]):
        assert mel.connect_material_expressions(feed,'',node,key)
    assert mel.connect_material_property(node,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
else:
    node=mel.get_material_property_input_node(mat,unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    assert isinstance(node,unreal.MaterialExpressionCustom)
    node.modify()
    configure(node,code=(src/'Scales.hlsl').read_text())
mel.recompile_material(mat)
[a.save_loaded_asset(mat,False),list(map(str,mel.get_scalar_parameter_names(mat)))]
