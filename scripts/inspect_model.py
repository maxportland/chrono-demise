import bpy,os,glob,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=glob.glob(os.environ['SRC']+'/*.fbx')[0])
o=bpy.context.scene.objects[0]
print(o.matrix_world)
vs=np.array([o.matrix_world@v.co for v in o.data.vertices])
print(vs.min(0),vs.max(0),len(o.data.polygons))
np.savez("build/mesh.npz",v=vs,f=np.array([list(f.vertices) for f in o.data.loop_triangles]))
for n in o.active_material.node_tree.nodes:print(n.name,n.image.filepath if hasattr(n,"image") else "")
