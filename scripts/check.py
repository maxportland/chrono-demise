import bpy,sys,os,glob,numpy as np
def inspect(path):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=os.path.abspath(path),anim_offset=0)
 sc=bpy.context.scene
 print(path,sc.render.fps,[(o.name,o.type,list(o.scale),list(o.dimensions)) for o in sc.objects][:5])
 print([(a.name,list(a.frame_range)) for a in bpy.data.actions])
 r=next((o for o in sc.objects if o.type=='ARMATURE'),None)
 if r is not None:
  print(list(r.data.bones.keys()))
  for i in [0,8,16,24,32]:
   sc.frame_set(i)
   print(i, np.round([r.matrix_world@r.pose.bones[b].head for b in ('root','pelvis','foot_L','foot_R')],3).tolist())
 if path.startswith('build/') and r and 'SaddleRex' in sc.objects:
  o=sc.objects['SaddleRex']
  arr=[]
  for i in range(33):
   sc.frame_set(i);ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get());arr.append(np.array([ob.matrix_world@v.co for v in ob.data.vertices])*100)
  np.savez("build/walk_mesh.npz",v=np.array(arr),f=np.array([list(f.vertices) for f in o.data.loop_triangles]))
for path in sys.argv[sys.argv.index('--')+1:]:inspect(path)
