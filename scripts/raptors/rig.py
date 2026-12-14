"""Run in Blender background mode from workspace. The --test flag uses untextured geometry."""
from pathlib import Path
import bpy, json, sys
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from anatomy import build

test = '--test' in sys.argv
dst = Path('build/raptor' if test else 'Source/Raptor').resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(merge_vertices=True,filepath=str(dst/('preview.glb' if test else 'Meshy.glb')))
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = .01
sc.render.fps = 30
obj, = [o for o in sc.objects if o.type=='MESH']
obj.name = obj.data.name = 'Velociraptor'
data = obj.data
v,bones,w = build(np.array([obj.matrix_world@p.co for p in data.vertices]),
                  np.array([tri.vertices[:] for tri in data.loop_triangles]))
obj.parent = None
obj.matrix_world = Matrix.Identity(4)
bpy.context.view_layer.objects.active = obj
if data.has_custom_normals:
    bpy.ops.mesh.customdata_custom_splitnormals_clear()
for p,point in zip(data.vertices,v):
    p.co = point
for f in data.polygons:
    f.use_smooth = True
for e in data.edges:
    e.use_edge_sharp = False
data.update()
if not test:
    mat = obj.active_material
    mat.name = 'M_Raptor'
    for node in mat.node_tree.nodes:
        if node.type!='TEX_IMAGE': continue
        im = node.image
        print('map',im.name,im.size[:],[(l.to_node.type,l.to_socket.name) for l in node.outputs[0].links])
        suffix = 'Normal' if any(l.to_node.type=='NORMAL_MAP' for l in node.outputs[0].links) else 'ORM' if im.colorspace_settings.name=='Non-Color' else 'BaseColor'
        path = dst/('T_Raptor_'+suffix+'.png')
        im.file_format = 'PNG'
        im.save(filepath=str(path))
        im.name = path.stem
        if not im.packed_file: im.pack()
skeleton = bpy.data.armatures.new('Raptor')
rig = bpy.data.objects.new('Armature',skeleton)
sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name,(parent,head,tip) in bones.items():
    b = skeleton.edit_bones.new(name)
    b.head,b.tail = head,tip
    if parent: b.parent = skeleton.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
for j,k in enumerate(bones):
    g = obj.vertex_groups.new(name=k)
    for i in np.flatnonzero(w[:,j]):
        g.add([int(i)],float(w[i,j]),'REPLACE')
obj.parent = rig
obj.modifiers.new('Skin','ARMATURE').object = rig
(dst/'joints.json').write_text(json.dumps(bones,indent=1))
bpy.ops.object.select_all(action='DESELECT')
obj.select_set(True)
rig.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(dst/'SK_Raptor.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,axis_forward='-Z',axis_up='Y',path_mode='RELATIVE',mesh_smooth_type='FACE')
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        a = area.spaces.active
        a.region_3d.view_distance = 310
        a.region_3d.view_location = Vector((0,28,72))
        a.region_3d.view_rotation = Vector((-1,.56,-.13)).to_track_quat('-Z','Y')
        a.shading.color_type = 'TEXTURE'
        a.clip_end = 5000
print('rig',len(data.vertices),len(data.loop_triangles),len(bones),v.min(0),v.max(0))
bpy.ops.wm.save_as_mainfile(filepath=str(dst/'Raptor.blend'))
