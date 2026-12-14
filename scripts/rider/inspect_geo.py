import bpy,os,glob,numpy as np
def dump(o,name):
 vs=np.array([o.matrix_world@v.co for v in o.data.vertices])
 print(o.name,o.matrix_world,vs.min(0),vs.max(0),len(o.data.polygons),len(vs),len(o.vertex_groups))
 np.savez("build/rider/"+name+".npz",v=vs,f=np.array([list(f.vertices) for f in o.data.loop_triangles]))
 for n in o.active_material.node_tree.nodes:print(n.name,n.image.filepath if hasattr(n,"image") and n.image else "")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=glob.glob(os.environ['ROB']+'/*.fbx')[0])
print([(o.name,o.type) for o in bpy.context.scene.objects][:12])
dump(max([o for o in bpy.context.scene.objects if o.type=='MESH'],key=lambda x:len(x.data.vertices)),'bot')
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('Source/SaddleRex.blend'))
dump(bpy.data.objects['SaddleRex'],'rex')
