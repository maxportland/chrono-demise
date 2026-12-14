"""Check saved Blender rigs and all weighted bones and texture paths in a fresh session."""
import bpy,os
for name in ['Slick','MountedRex']:
 bpy.ops.wm.open_mainfile(filepath=os.environ['RS']+'/'+name+'.blend')
 rig=bpy.data.objects['Armature']
 obj=bpy.data.objects[name]
 assert obj.find_armature()==rig
 unweighted=[v.index for v in obj.data.vertices if not v.groups or abs(sum(g.weight for g in v.groups)-1)>1e-4]
 assert not unweighted,unweighted[:10]
 bad=[g.name for g in obj.vertex_groups if g.name not in rig.data.bones]
 assert not bad,bad
 paths=[bpy.path.abspath(n.image.filepath) for s in obj.material_slots for n in s.material.node_tree.nodes if n.type=='TEX_IMAGE']
 missing=[f for f in paths if not os.path.isfile(f)]
 print(name,len(rig.data.bones),len(obj.data.vertices),'textures',len(paths),'missing',missing)
 assert not missing
