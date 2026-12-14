"""Prepare bite damage and the liquid splash in Unreal's asynchronous Python tool."""
import json
import sys
from pathlib import Path
import unreal

ROOT = Path.home() / 'projects/chrono-demise'
sys.path.insert(0, str(ROOT/'scripts/raptors/fx'))
from bursts import configure
sys.path.pop(0)

assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
bp = unreal.BlueprintEditorLibrary
mel = unreal.MaterialEditingLibrary
base = '/Game/Raptors/FX'
source = ROOT/'Source/Bite'
assert not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()


def setup(obj, **params):
    for key, value in params.items():
        obj.set_editor_property(key, value)
    return obj


def blood_material():
    name = 'M_BiteBlood'
    path = base+'/'+name
    mat = assets.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(
        name, base, unreal.Material, unreal.MaterialFactoryNew())
    mat.modify()
    mel.delete_all_material_expressions(mat)
    setup(mat, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True,
          shading_model=unreal.MaterialShadingModel.MSM_UNLIT)
    mel.set_base_material_usage(mat, unreal.MaterialUsage.MATUSAGE_NIAGARA_SPRITES)

    def node(kind, x, y, **options):
        return setup(mel.create_material_expression(mat, kind, x, y), **options)

    inputs = [('Coords', unreal.MaterialExpressionTextureCoordinate),
              ('Tint', unreal.MaterialExpressionParticleColor),
              ('Phase', unreal.MaterialExpressionParticleRelativeTime)]
    shape = node(unreal.MaterialExpressionCustom, -850, -190, description='Liquid drops',
                 code=(source/'Blood.hlsl').read_text(),
                 output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT4,
                 inputs=[setup(unreal.CustomInput(),input_name=k) for k,_ in inputs])
    for i,(key,kind) in enumerate(inputs):
        assert mel.connect_material_expressions(node(kind,-1190,-260+i*190),'',shape,key)
    rgb = node(unreal.MaterialExpressionComponentMask,-530,-230,r=True,g=True,b=True,a=False)
    alpha = node(unreal.MaterialExpressionComponentMask,-530,20,r=False,g=False,b=False,a=True)
    fade = node(unreal.MaterialExpressionDepthFade,-300,20,fade_distance_default=3.5)
    for mask in (rgb, alpha):
        assert mel.connect_material_expressions(shape,'',mask,'')
    assert mel.connect_material_expressions(alpha,'',fade,'Opacity')
    assert mel.connect_material_property(rgb,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    assert mel.connect_material_property(fade,'',unreal.MaterialProperty.MP_OPACITY)
    errors = mel.recompile_material(mat)
    assert not errors, errors
    assert assets.save_loaded_asset(mat,False)
    return mat


def bite_damage():
    path = '/Game/MountedRex/DT_RexBite'
    if not assets.does_asset_exist(path):
        factory = setup(unreal.BlueprintFactory(),parent_class=unreal.DamageType)
        dt = tools.create_asset('DT_RexBite','/Game/MountedRex',unreal.Blueprint,factory)
        assert bp.compile_blueprint(dt) and assets.save_loaded_asset(dt,False)
    raptor = assets.load_asset('/Game/Raptors/BP_Velociraptor')
    if 'BiteImpact' not in map(str,bp.list_member_variable_names(raptor)):
        assert bp.add_member_variable(raptor,'BiteImpact',bp.pin_type_from_text('Boolean'))
        assert bp.compile_blueprint(raptor)
    return assets.load_blueprint_class(path)


material = blood_material()
await configure(call_tool,'NS_BiteBlood',json.loads((source/'blood.json').read_text()))
[material, assets.load_asset(base+'/NS_BiteBlood'), bite_damage()]
