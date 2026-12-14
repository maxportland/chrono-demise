"""Run in background Blender with Source/Rider/MountedRex.blend open."""
import bpy,bmesh,sys,json,numpy as np
from mathutils import Matrix,Vector
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'scripts/mount'),str(root/'scripts/rider')]
from motion import clips,motion,body,I,bones,base
out=root/'Source/Mount'
scene=bpy.context.scene
rig=bpy.data.objects['Armature']
mesh=bpy.data.objects['MountedRex']
scene.render.fps=30
print([(s.name) for s in mesh.material_slots])
if '--motion-only' not in sys.argv:
    for name,walker in [('SK_FieldSlick',True),('SK_WaitingRex',False)]:
        part=mesh.copy();part.data=mesh.data.copy();part.name=name
        scene.collection.objects.link(part)
        bm=bmesh.new();bm.from_mesh(part.data)
        idx=next(j for j,s in enumerate(part.material_slots) if s.name=='M_Slick')
        drop=[f for f in bm.faces if (f.material_index==idx)!=walker]
        bmesh.ops.delete(bm,geom=drop,context='FACES')
        bm.to_mesh(part.data);bm.free()
        bpy.ops.object.select_all(action='DESELECT')
        for obj in (part,rig):obj.select_set(True)
        bpy.context.view_layer.objects.active=part
        bpy.ops.object.material_slot_remove_unused()
        bpy.context.view_layer.objects.active=rig
        bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH','ARMATURE'},
            bake_anim=False,add_leaf_bones=False,axis_forward='-Z',axis_up='Y',path_mode='RELATIVE',mesh_smooth_type='FACE')
        print(name,len(part.data.vertices),[m.name for m in part.data.materials])
        bpy.data.objects.remove(part,do_unlink=True)

p0,d0=body()
rest={k:b.matrix_local.copy() for k,b in rig.data.bones.items()}
inv={k:R.inverted() for k,R in rest.items()}
assert set(rest)==set(bones)|set(base)
rig.animation_data_clear()
rig.animation_data_create()
for name,N in clips.items():
    frame_data=[]
    act=bpy.data.actions.new('Slick_'+name)
    act.use_fake_user=True
    rig.animation_data.action=act
    worst=0
    prev={}
    for i in range(N+1):
        P,D=motion(name,i/N)
        goal={}
        for k,M in rest.items():
            delta=D[k]@d0.get(k,I).T
            goal[k]=Matrix.Translation(P[k])@Matrix(delta.tolist()).to_4x4()@M.to_3x3().to_4x4()
        for b in rig.pose.bones:
            k=b.name
            b.matrix_basis=inv[k]@(rest[b.parent.name]@goal[b.parent.name].inverted() if b.parent else Matrix.Identity(4))@goal[k]
            b.rotation_mode='QUATERNION'
            q=b.rotation_quaternion
            if k in prev and prev[k].dot(q)<0:q.negate()
            prev[k]=q.copy()
            if k in ('pilot','pelvis'):b.keyframe_insert('location',frame=i,group=k)
            b.keyframe_insert('rotation_quaternion',frame=i,group=k)
            if k not in ('pilot','pelvis'):worst=max(worst,b.location.length)
        scene.frame_set(i)
        row={}
        for b in rig.pose.bones:
            actual=b.matrix.copy();k=b.name
            row[k]=[list(actual.translation),[list(v) for v in (actual@inv[k]).to_3x3()]]
            assert (Vector(P[k])-actual.translation).length<.025,(name,i,k,P[k],actual.translation)
        frame_data.append(row)
    if name in ('Walk','Run'):
        # Match the runtime's between-frame playback and keep support feet planted.
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for key in curve.keyframe_points:
                            key.interpolation='LINEAR'
    print('TAKE',name,N,round(worst,5),flush=True)
    (root/'build/mount'/(name+'.json')).write_text(json.dumps(frame_data))
    rig.animation_data.action=None
rig.animation_data.action=bpy.data.actions['Slick_DropL']
scene.frame_start=0;scene.frame_end=clips['DropL'];scene.frame_set(43)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'SlickTraversal.blend'),relative_remap=True)
