"""Build a standalone Slick rig and a paired, saddle-space rig. No changes to the original files."""
import bpy,numpy as np,os,glob,shutil,sys,math
from mathutils import Matrix,Vector
sys.path.insert(0,os.path.dirname(__file__))
from pose import bones,body
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tail.shade import smooth_rex_tail
dest=os.environ['RS']; raw=os.environ['ROB']
fit=np.load(os.environ['RT']+'/fit.npz')
P,D=body()
def mesh(name,v):
 o=bpy.data.objects[name]
 assert len(o.data.vertices)==len(v)
 o.matrix_world=Matrix.Identity(4)
 o.data.vertices.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
 o.data.update()
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.view_layer.objects.active=o;o.select_set(True)
 if o.data.has_custom_normals:bpy.ops.mesh.customdata_custom_splitnormals_clear()
 for f in o.data.polygons:f.use_smooth=True
 return o
def skin(o,rig):
 o.parent=rig;mod=o.modifiers.new('Skin','ARMATURE');mod.object=rig
def grips(rig):
 collection=[]
 mat=bpy.data.materials.new('M_Grip')
 mat.use_nodes=True
 p=mat.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(.089,.056,.031,1);p.inputs['Metallic'].default_value=.64;p.inputs['Roughness'].default_value=.39
 def rod(a,b,r):
  v=Vector(b)-Vector(a)
  bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=v.length,location=(Vector(b)+Vector(a))*.5,rotation=v.to_track_quat('Z','Y').to_euler())
  t=bpy.context.object
  t.data.materials.append(mat)
  for p in t.data.polygons:p.use_smooth=len(p.vertices)==4
  mod=t.modifiers.new('Rounded edge','BEVEL');mod.width=.16;mod.segments=2
  bpy.ops.object.modifier_apply(modifier=mod.name)
  collection.append(t)
 for s,tag in [(1,'_L'),(-1,'_R')]:
  axis=D['pilot_wrist'+tag][:,1];center=P['pilot_wrist'+tag]+D['pilot_wrist'+tag]@np.array([-3.15*s,-3.,-12.8])
  lo=center-axis*7.7;hi=center+axis*7.7
  rod(lo,hi,2.12)
  for pt in [lo,hi]:rod(pt-axis*.74,pt+axis*.74,2.63)
  rod(hi,(1.55+s*6.,-73.,263.),1.72)
  rod(lo,(1.55+s*1.5,-82.,278.),1.77)
 bpy.ops.object.select_all(action='DESELECT')
 for t in collection:t.select_set(True)
 bpy.context.view_layer.objects.active=collection[0]
 bpy.ops.object.join()
 t=bpy.context.object;t.name='Saddle_Grips'
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 t.vertex_groups.new(name='chest').add(list(range(len(t.data.vertices))),1,'REPLACE')
 skin(t,rig)
 return t
for paired in [False,True]:
 if paired:bpy.ops.wm.open_mainfile(filepath=os.path.abspath('Source/SaddleRex.blend'))
 else:bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01;sc.render.fps=30
 if paired:
  rex=mesh('SaddleRex',fit['rex'])
  smooth_rex_tail(rex.data)
  fixed=np.flatnonzero(fit['fixed']).tolist()
  for vg in rex.vertex_groups:vg.remove(fixed)
  rex.vertex_groups['chest'].add(fixed,1,'REPLACE')
  rig=bpy.data.objects['Armature']
 else:
  rig=bpy.data.objects.new('Armature',bpy.data.armatures.new('SlickSkeleton'));sc.collection.objects.link(rig)
 bpy.ops.import_scene.fbx(filepath=glob.glob(raw+'/*.fbx')[0])
 o=mesh('model',fit['bot' if paired else 'v']);o.name='Slick';o.data.name='Slick'
 mat=o.active_material;mat.name='M_Slick'
 for nd in mat.node_tree.nodes:
  if nd.type!='TEX_IMAGE':continue
  suf=nd.image.name.split('texture_0')[-1].split('.')[0]
  path=glob.glob(raw+'/*texture'+suf+'.png')[0]
  target=dest+'/T_Slick_'+(suf.strip('_').title() or 'BaseColor')+'.png'
  if not paired:shutil.copyfile(path,target)
  nd.image=bpy.data.images.load(target)
  if suf:nd.image.colorspace_settings.name='Non-Color'
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.view_layer.objects.active=rig;rig.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 eb=rig.data.edit_bones
 if not paired:
  r=eb.new('root');r.head=(0,0,0);r.tail=(0,-30,0)
 for i,(name,(par,a,b)) in enumerate(bones.items()):
  bone=eb.new(name)
  bone.head=Vector(P[name] if paired else a)
  bone.tail=Vector(P[name]+D[name]@(b-a) if paired else b)
  bone.parent=eb[par if paired or par!='chest' else 'root']
  vg=o.vertex_groups.new(name=name)
  for idx in np.flatnonzero(fit['weights'][:,i]):vg.add([int(idx)],float(fit['weights'][idx,i]),'REPLACE')
 bpy.ops.object.mode_set(mode='OBJECT')
 skin(o,rig)
 if paired:
  handles=grips(rig)
  bpy.ops.object.select_all(action='DESELECT')
  for obj in [rex,o,handles]:obj.select_set(True)
  bpy.context.view_layer.objects.active=rex
  bpy.ops.object.join()
  rex.name='MountedRex';rex.data.name='MountedRex'
  print('slots',[(s.name) for s in rex.material_slots])
 for b in bpy.context.screen.areas:
  if b.type=='VIEW_3D':
   a=b.spaces.active;a.clip_end=10000;a.region_3d.view_distance=610 if paired else 325
   a.region_3d.view_location=Vector((0,-18,177) if paired else (0,0,114))
   a.shading.color_type='TEXTURE'
 name='MountedRex' if paired else 'Slick'
 bpy.ops.object.select_all(action='SELECT')
 bpy.context.view_layer.objects.active=rig
 bpy.ops.export_scene.fbx(filepath=dest+'/SK_'+name+'.fbx',object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,axis_forward='-Z',axis_up='Y',path_mode='RELATIVE',mesh_smooth_type='FACE')
 bpy.ops.object.select_all(action='DESELECT')
 bpy.ops.wm.save_as_mainfile(filepath=dest+'/'+name+'.blend',relative_remap=True)

