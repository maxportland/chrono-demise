"""Run in the Unreal Editor before applying the two Pulse graph exports."""
import unreal as u
from pathlib import Path

root = Path(__file__).resolve().parents[2]
assets = u.EditorAssetLibrary
lib = u.BlueprintEditorLibrary
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
world = editor.get_editor_world()
assert not editor.get_game_world()
mounted = '/Game/MountedRex/'
mesh = assets.load_asset(mounted+'SK_MountedRex')
skel = mesh.skeleton
slots = {str(s.get_editor_property('material_slot_name')):s.get_editor_property('material_interface')
         for s in mesh.materials}
assert skel and slots and all(slots.values())

def put(obj, **kwargs):
    for key, value in kwargs.items():
        obj.set_editor_property(key, value)
    return obj

def submit(path, destination, options=None):
    task = put(u.AssetImportTask(),filename=str(path),destination_path=destination,
               destination_name=path.stem,automated=True,replace_existing=True,
               replace_existing_settings=True,save=False)
    if options:
        put(task,options=options,factory=u.FbxFactory())
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    assert task.imported_object_paths, path
    return assets.load_asset(destination+path.stem)

def fbx(path, animation):
    kind = u.FBXImportType.FBXIT_ANIMATION if animation else u.FBXImportType.FBXIT_SKELETAL_MESH
    opt = put(u.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=kind,
              mesh_type_to_import=kind,import_as_skeletal=True,import_mesh=not animation,
              import_animations=animation,import_textures=False,import_materials=False,
              create_physics_asset=False,skeleton=skel)
    data = opt.anim_sequence_import_data if animation else opt.skeletal_mesh_import_data
    put(data,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False)
    if not animation:
        put(data,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
            update_skeleton_reference_pose=False)
    return submit(path,mounted,opt)

def prepare(name, field):
    bp = assets.load_asset('/Game/Pulse/'+name)
    if field not in map(str,lib.list_member_variable_names(bp)):
        assert lib.add_member_variable(bp,field,lib.pin_type_from_text('Float (double-precision)'))
    assert lib.compile_blueprint(bp), name
    return bp

flag = 'Interchange.FeatureFlags.Import.FBX'
previous = u.SystemLibrary.get_console_variable_bool_value(flag)
try:
    if previous:
        u.SystemLibrary.execute_console_command(world,flag+' 0')
    mesh = fbx(root/'Source/Bite/SK_MountedRex.fbx',False)
    assert mesh.skeleton == skel and str(mesh.get_bone_parent('jaw')) == 'head'
    materials = list(mesh.materials)
    assert [str(s.get_editor_property('material_slot_name')) for s in materials] == list(slots)
    for slot, material in zip(materials, slots.values()):
        put(slot,material_interface=material)
    put(mesh,materials=materials)
    clip = fbx(root/'Animations/Bite/A_Mounted_Bite.fbx',True)
finally:
    if previous:
        u.SystemLibrary.execute_console_command(world,flag+' 1')
assert clip.get_editor_property('skeleton')==skel
assert abs(clip.get_editor_property('sequence_length')-.8)<.001
# Subtract this clip's neutral first frame, including the imported FBX axis conversion.
put(clip,additive_anim_type=u.AdditiveAnimationType.AAT_LOCAL_SPACE_BASE,
    ref_pose_type=u.AdditiveBasePoseType.ABPT_LOCAL_ANIM_FRAME,ref_frame_index=0)
wave = submit(root/'Source/Bite/S_RexBite.wav','/Game/RainAudio/')
assert abs(wave.get_editor_property('duration')-.8)<.001
put(wave,looping=False,loading_behavior=u.SoundWaveLoadingBehavior.FORCE_INLINE)
wave.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM)
for obj in (skel,mesh,clip,wave):
    assert assets.save_loaded_asset(obj,False)
anim_bp = prepare('ABP_PulseRider','RexBiteTime')
rider_bp = prepare('BP_PulseRider','RexBiteRemaining')
[mesh,mesh.get_bone_children('head'),clip,clip.get_editor_property('sequence_length'),
 clip.get_editor_property('additive_anim_type'),wave,wave.get_editor_property('duration'),anim_bp,rider_bp]
