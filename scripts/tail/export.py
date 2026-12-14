"""Update the skinned Rex bind meshes in Blender. Run in background mode."""
import bpy
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from shade import smooth_rex_tail


def signature(obj):
    mesh = obj.data
    mesh.calc_loop_triangles()
    return (
        len(mesh.loop_triangles), len(mesh.vertices), len(mesh.polygons),
        tuple(mesh.loops[i].vertex_index for i in range(len(mesh.loops))),
        tuple(tuple(v.co) for v in mesh.vertices),
        tuple(tuple((g.group, g.weight) for g in v.groups) for v in mesh.vertices),
        tuple(tuple(c.uv) for c in mesh.uv_layers.active.data),
        tuple(p.material_index for p in mesh.polygons),
    )


def update(name, folder):
    source = folder / (name + '.blend')
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False)
    obj = bpy.data.objects[name]
    prev = signature(obj)
    changes = smooth_rex_tail(obj.data)
    assert signature(obj) == prev
    assert smooth_rex_tail(obj.data) == 0
    print('Checked', name, 'triangles, vertices, faces', prev[:3], 'softened edges', changes)
    stage = root / 'build' / 'tail' / 'stage'
    stage.mkdir(parents=True, exist_ok=True)
    target = folder if '--apply' in sys.argv else stage
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = bpy.data.objects['Armature']
    bpy.ops.export_scene.fbx(filepath=str(target / ('SK_' + name + '.fbx')),
        object_types={'MESH','ARMATURE'}, bake_anim=False, add_leaf_bones=False,
        axis_forward='-Z', axis_up='Y', path_mode='RELATIVE', mesh_smooth_type='FACE')
    bpy.ops.object.select_all(action='DESELECT')
    if '--apply' in sys.argv:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(source), relative_remap=True)


update('SaddleRex', root / 'Source')
update('MountedRex', root / 'Source' / 'Rider')

