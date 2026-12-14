import bpy,os,glob,numpy as np,json,shutil,sys
from mathutils import Vector,Matrix
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tail.shade import smooth_rex_tail
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=glob.glob(os.environ['SRC']+'/*.fbx')[0])
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01;sc.render.fps=30
o=sc.objects[0];o.name='SaddleRex';o.data.name='SaddleRex'
v=np.load('build/points.npz')['v']
o.matrix_world=Matrix.Identity(4)
scale=.55
for vert,pt in zip(o.data.vertices,v):vert.co=Vector(pt)*scale
o.data.update()
bpy.context.view_layer.objects.active=o
if o.data.has_custom_normals:
 bpy.ops.mesh.customdata_custom_splitnormals_clear()
for f in o.data.polygons:f.use_smooth=True
mat=o.active_material;mat.name='M_SaddleRex'
# The imported sharp edge flags survive setting smooth faces.
smooth_rex_tail(o.data)
for node in mat.node_tree.nodes:
 if node.type!='TEX_IMAGE':continue
 suf=node.image.name.split('texture_0')[-1].split('.')[0]
 path=glob.glob(os.environ['SRC']+'/*texture'+suf+'.png')[0]
 dest=os.path.abspath('Source/T_SaddleRex_'+(suf.strip('_').title() or 'BaseColor')+'.png')
 shutil.copyfile(path,dest)
 node.image=bpy.data.images.load(dest)
 if suf:node.image.colorspace_settings.name='Non-Color'
print([(n.name,n.image.filepath) for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'])
bones=json.load(open('Source/joints.json'));w=np.load('build/weights.npy')
data=bpy.data.armatures.new('RexSkeleton');rig=bpy.data.objects.new('Armature',data);sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True);rig.show_in_front=True
bpy.ops.object.mode_set(mode='EDIT')
for j,(key,(par,p,q)) in enumerate(bones.items()):
 b=data.edit_bones.new(key);b.head=Vector(p)*scale;b.tail=Vector(q)*scale
 if par:b.parent=data.edit_bones[par]
 vg=o.vertex_groups.new(name=key)
 for idx in np.nonzero(w[:,j])[0]:vg.add([int(idx)],float(w[idx,j]),'REPLACE')
bpy.ops.object.mode_set(mode='OBJECT')
o.parent=rig;mod=o.modifiers.new('Skin','ARMATURE');mod.object=rig
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=os.path.abspath('Source/SK_SaddleRex.fbx'),object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,axis_forward='-Z',axis_up='Y',path_mode='RELATIVE',mesh_smooth_type='FACE')
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.region_3d.view_distance=460;a.spaces.active.region_3d.view_location=Vector((0,0,136))
  a.spaces.active.clip_end=10000
rig.show_in_front=False
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Source/SaddleRex.blend'))
