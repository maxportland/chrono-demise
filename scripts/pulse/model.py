import bpy,glob,os,numpy as np
from mathutils import Matrix,Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=glob.glob(os.environ['PROP']+'/*.fbx')[0])
obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
print([(o.name,len(o.data.vertices),list(o.dimensions)) for o in obs][:14])
o=obs[0];v=np.array([o.matrix_world@u.co for u in o.data.vertices])
print(v.min(0),v.max(0),o.matrix_world)
np.savez(os.environ['TMPX']+'/prop.npz',v=v,f=np.array([list(f.vertices) for f in o.data.loop_triangles]))
import shutil,math
dest=os.environ['FX']
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01
o.name='SM_SlickPulse';o.data.name=o.name
o.matrix_world=Matrix.Identity(4)
v=(v-[-.283,0.,-.045])*41.
o.data.vertices.foreach_set('co',np.ascontiguousarray(v,'f').ravel());o.data.update()
mat=o.active_material;mat.name='M_SlickPulse'
for nd in mat.node_tree.nodes:
 if nd.type!='TEX_IMAGE':continue
 suf=nd.image.name.split('texture_0')[-1].split('.')[0]
 path=glob.glob(os.environ['PROP']+'/*texture'+suf+'.png')[0]
 target=dest+'/T_Pulse_'+(suf.strip('_').title() or 'BaseColor')+'.png'
 shutil.copyfile(path,target)
 nd.image=bpy.data.images.load(target)
 if suf:nd.image.colorspace_settings.name='Non-Color'
def export(obj):
 bpy.ops.object.select_all(action='DESELECT')
 obj.select_set(True);bpy.context.view_layer.objects.active=obj
 bpy.ops.export_scene.fbx(filepath=dest+'/'+obj.name+'.fbx',object_types={'MESH'},use_selection=True,bake_anim=False,axis_forward='-Z',axis_up='Y',path_mode='RELATIVE',mesh_smooth_type='FACE')
export(o)
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_distance=66
  area.spaces.active.region_3d.view_location=Vector((9,0,3))
  area.spaces.active.shading.color_type='TEXTURE'
bpy.ops.wm.save_as_mainfile(filepath=dest+'/SlickPulse.blend')
bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=1.,depth=1.,location=(.5,0,0),rotation=(0,math.pi/2,0))
beam=bpy.context.object;beam.name='SM_Beam'
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
export(beam)
bpy.ops.mesh.primitive_torus_add(major_radius=1.,minor_radius=.043,major_segments=36,minor_segments=8,rotation=(0,math.pi/2,0))
ring=bpy.context.object;ring.name='SM_Wave'
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
export(ring)
