"""Reimport the baked clips on the existing skeleton in Unreal Editor."""
from pathlib import Path
import unreal

assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
dest = '/Game/Raptors'
root = Path.home() / 'projects/chrono-demise'
skeleton = assets.load_asset(dest+'/SK_Raptor_Skeleton')
clips = dict(Idle=90, Walk=30, Run=18, Bite=27, HitL=12, HitR=12, Fall=30)
editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert not editor.get_game_world()
world = editor.get_editor_world()
sys = unreal.SystemLibrary
key = 'Interchange.FeatureFlags.Import.FBX'

def set_props(obj, **props):
    for k, v in props.items():
        obj.set_editor_property(k, v)
    return obj

def reimport(clip):
    name = 'A_Raptor_'+clip
    kind = unreal.FBXImportType.FBXIT_ANIMATION
    opts = set_props(unreal.FbxImportUI(), automated_import_should_detect_type=False,
                     original_import_type=kind, mesh_type_to_import=kind,
                     import_as_skeletal=True, import_mesh=False, import_animations=True,
                     import_materials=False, import_textures=False, create_physics_asset=False,
                     skeleton=skeleton)
    set_props(opts.anim_sequence_import_data, convert_scene=True, convert_scene_unit=True,
              force_front_x_axis=False)
    task = set_props(unreal.AssetImportTask(), filename=str(root/'Animations/Raptor'/(name+'.fbx')),
                     destination_path=dest, destination_name=name, automated=True,
                     replace_existing=True, replace_existing_settings=True, save=False,
                     options=opts, factory=unreal.FbxFactory())
    tools.import_asset_tasks([task])
    assert task.imported_object_paths, name
    anim = assets.load_asset(dest+'/'+name)
    assert anim.get_editor_property('skeleton') == skeleton
    assert abs(anim.get_play_length()*30-clips[clip]) < .01, name
    return anim

previous = sys.get_console_variable_bool_value(key)
try:
    if previous:
        sys.execute_console_command(world,key+' 0')
    animations = {clip:reimport(clip) for clip in clips}
finally:
    if previous:
        sys.execute_console_command(world,key+' 1')
for anim in animations.values():
    assert assets.save_loaded_asset(anim, False)
assets.save_loaded_asset(skeleton)
{clip:anim.get_play_length() for clip,anim in animations.items()}
