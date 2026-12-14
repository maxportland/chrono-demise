"""Run this file in the Unreal Python editor after exporting the bind meshes from Blender."""
from pathlib import Path
import unreal
a = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
sys = unreal.SystemLibrary
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
key = "Interchange.FeatureFlags.Import.FBX"

def put(obj, **kw):
    for k,v in kw.items():
        obj.set_editor_property(k,v)
    return obj

def get(obj, k):
    return obj.get_editor_property(k)

def import_rex(name):
    origin = '/Game/' + name
    path = origin + '/SK_' + name
    before = a.load_asset(path)
    folder = Path(__file__).resolve().parents[2] / 'Source'
    if name == 'MountedRex':
        folder = folder / 'Rider'
    skeleton = get(before, "skeleton")
    mats = {str(get(s, 'material_slot_name')):get(s,'material_interface') for s in get(before, 'materials')}
    kind = unreal.FBXImportType.FBXIT_SKELETAL_MESH
    opt = put(unreal.FbxImportUI(), automated_import_should_detect_type=False,
        original_import_type=kind, mesh_type_to_import=kind, import_as_skeletal=True,
        import_mesh=True, import_animations=False, import_materials=False,
        import_textures=False, create_physics_asset=False, skeleton=skeleton)
    put(opt.skeletal_mesh_import_data, convert_scene=True, convert_scene_unit=True,
        force_front_x_axis=False, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,
        update_skeleton_reference_pose=False)
    job = put(unreal.AssetImportTask(), filename=str(folder / ('SK_'+name+'.fbx')),
        destination_path=origin, destination_name='SK_'+name, automated=True,
        replace_existing=True, replace_existing_settings=True, save=False,
        options=opt, factory=unreal.FbxFactory())
    prev = sys.get_console_variable_bool_value(key)
    try:
        if prev:
            sys.execute_console_command(world,key+' 0')
        at.import_asset_tasks([job])
    finally:
        if prev:
            sys.execute_console_command(world,key+' 1')
    assert job.imported_object_paths, 'Import failed'
    mesh = a.load_asset(path)
    assert get(mesh, 'skeleton') == skeleton
    slots = list(get(mesh, 'materials'))
    assert [str(get(s,'material_slot_name')) for s in slots] == list(mats)
    for s in slots:
        put(s, material_interface=mats[str(get(s,'material_slot_name'))])
    put(mesh, materials=slots)
    assert a.save_loaded_asset(mesh,False)
    return mesh


if __name__ == '__main__':
    for name in ('SaddleRex', 'MountedRex'):
        unreal.log('Updated ' + import_rex(name).get_path_name())
