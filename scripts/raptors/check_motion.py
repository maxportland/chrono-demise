"""Blender regression checks for the editable action library. Run from the workspace root.
Blender -b Source/Raptor/Raptor_Motion.blend -P scripts/raptors/check_motion.py
"""
from pathlib import Path
import bpy, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from motion import frames

scene = bpy.context.scene
arm = bpy.data.objects['Armature']
mesh = bpy.data.objects['Velociraptor']
bones = arm.pose.bones
assert len(bones) == 24
assert scene.render.fps == 30
graph = bpy.context.evaluated_depsgraph_get()
assert scene.unit_settings.scale_length < .011
for clip,n in frames.items():
    action = bpy.data.actions['Raptor • '+clip]
    assert tuple(action.frame_range)==(0,n)
    arm.animation_data.action = action
    arm.animation_data.action_slot = action.slots[0]
    heights, jaws, feet, angles = [], [], [], []
    for i in range(n+1):
        scene.frame_set(i)
        geo = mesh.evaluated_get(graph).data
        xyz = np.empty(3*len(geo.vertices), dtype=np.float32)
        geo.vertices.foreach_get('co', xyz)
        assert np.isfinite(xyz).all()
        heights.append(xyz[2::3].min())
        if i==0:
            initial=xyz
        assert bones['root'].head.length<.001
        jaws.append(bones['jaw'].matrix_basis.to_quaternion().angle)
        feet.append([bones['foot_'+tag].head.z for tag in ('L','R')])
        angles.append([b.matrix_basis.to_quaternion() for b in bones])
    assert min(heights)>-.12, (clip,min(heights))
    if clip in ('Idle','Walk','Run'):
        assert np.max(np.abs(xyz-initial))<.003, clip
    if clip in ('Walk','Run'):
        assert np.max(feet,axis=0).min()>20
        for i in range(n+1):
            assert np.max(np.abs(np.array(feet[i])-feet[(i+n//2)%n][::-1]))<5.5
        if clip=='Walk':
            assert max(heights)<.1
        else:
            assert max(heights)>1.
    if clip=='Bite':
        assert jaws[10]>.50 and jaws[12]<.10
        assert feet[8][0]>21 and feet[12][0]<10.
    if clip.startswith('Hit'):
        planted,stepping = (1,0) if clip=='HitL' else (0,1)
        assert feet[4][stepping]>17 and feet[4][planted]<11
    if clip=='Fall':
        assert max(heights[-5:])<1 and bones['head'].head.z<20
        assert all(abs(a.dot(b))>.9999 for a,b in zip(angles[-1],angles[-2]))
    print('Checked',clip,n+1,'frames. Minimum ground clearance (cm)',round(float(min(heights)),3))
print('Checked',sum(n+1 for n in frames.values()),'poses')
