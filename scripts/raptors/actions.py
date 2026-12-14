"""Bake a reviewable action library in Blender from the same poses used by Cascadeur.
Run from the workspace root with Blender -b Source/Raptor/Raptor.blend -P scripts/raptors/actions.py.
"""
from pathlib import Path
import sys, json, bpy, numpy as np
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parents[2]
base = root/'Source/Raptor'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import pose, frames

sc = bpy.context.scene
arm = bpy.data.objects['Armature']
rig = json.loads((base/'joints.json').read_text())
bones = arm.pose.bones
basis = {b.name:b.bone.matrix_local.to_3x3() for b in bones}
sc.render.fps = 30
sc.frame_start = 0
assert set(rig)==set(basis)
arm.animation_data_create()

def bake(clip, sample, label):
    action = bpy.data.actions.new(label)
    action.use_fake_user = True
    arm.animation_data.action = action
    last = {}
    for i in range(frames[clip]+1):
        offset,rot,targets = sample(rig,clip,i/frames[clip])
        for k,(parent,_,_) in rig.items():
            if not parent:
                continue
            bone = bones[k]
            bone.rotation_mode = 'QUATERNION'
            q = (basis[k].transposed() @ Matrix(rot[parent].T@rot[k]) @ basis[k]).to_quaternion()
            if k in last and q.dot(last[k])<0:
                q.negate()
            last[k] = q.copy()
            bone.rotation_quaternion = q
            bone.keyframe_insert('rotation_quaternion',frame=i,group=k)
        hip = bones['pelvis']
        hip.location = basis['pelvis'].transposed() @ Vector(offset)
        hip.keyframe_insert('location',frame=i,group='pelvis')
        bpy.context.view_layer.update()
        for k,goal in targets.items():
            assert (bones[k].head-Vector(goal)).length<.003,(label,k,i)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:
                        key.interpolation='LINEAR'
    print('BAKED',label,action.frame_range[:])
    return action

if __name__=='__main__':
    actions = {k:bake(k,pose,'Raptor • '+k) for k in frames}
    arm.animation_data.action=actions['Walk']
    sc.frame_end = frames['Walk']-1
    sc.frame_set(0)
    arm.select_set(True)
    bpy.context.view_layer.objects.active=arm
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'Raptor_Motion.blend'))
