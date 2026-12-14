"""Blender background script. Start with the original Source/Rider/MountedRex.blend."""
import json
import sys
from pathlib import Path
from math import radians
import bpy
import numpy as np
from mathutils import Matrix, Vector

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root/'scripts/mount'), str(root/'scripts/rider')]
from motion import spline

out = root/'Source/Bite'
work = root/'build/bite'
for folder in (out, work):
    folder.mkdir(exist_ok=True, parents=True)
scene = bpy.context.scene
rig = bpy.data.objects['Armature']
mesh = bpy.data.objects['MountedRex']
rig.animation_data_clear()
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
mesh.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
bones = rig.data.edit_bones
assert 'jaw' not in bones
jaw = bones.new('jaw')
jaw.parent = bones['head']
jaw.head = (1.55, -200, 246)
jaw.tail = (1.55, -261, 224)
bpy.ops.object.mode_set(mode='OBJECT')

# Feather the hinge through the cheeks using mesh edges. Keep disconnected
# lower teeth with the mandible and leave the eye, cranium and upper teeth rigid.
verts = mesh.data.vertices
x, f, z = np.array([tuple(v.co) for v in verts]).T
f = -f
head = mesh.vertex_groups['head']
weights = np.array([next((g.weight for g in v.groups if g.group == head.index), 0.) for v in verts])
def smooth(t):
    t = np.clip(t, 0., 1.)
    return t*t*(3.-2.*t)
seam = 249. - .17*(f-206.)
influence = smooth((f-186.)/33.) * smooth((seam+6.-z)/12.)
edges = np.array([tuple(e.vertices) for e in mesh.data.edges])
i, j = np.concatenate([edges, edges[:, ::-1]]).T
degree = np.bincount(i, minlength=len(verts)).clip(1)
for _ in range(5):
    avg = np.bincount(i, weights=influence[j], minlength=len(verts))/degree
    influence = np.where((f<229.) & (f>175.), .4*influence+.6*avg, influence)
influence[f>=229.] = (z[f>=229.]<seam[f>=229.]).astype(float)
lower = mesh.vertex_groups.new(name='jaw')
for idx in np.flatnonzero((weights>0.) & (influence>.005)).tolist():
    amount = 1. if influence[idx]>.995 else influence[idx]
    lower.add([idx], float(amount*weights[idx]), 'REPLACE')
    if amount == 1.:
        head.remove([idx])
    else:
        head.add([idx], float((1.-amount)*weights[idx]), 'REPLACE')
    assert abs(sum(g.weight for g in verts[idx].groups)-1.) < .001
print('Mandible vertices', np.count_nonzero((weights>0.) & (influence>.005)))
bpy.ops.export_scene.fbx(filepath=str(out/'SK_MountedRex.fbx'), use_selection=True,
    object_types={'MESH','ARMATURE'}, bake_anim=False, add_leaf_bones=False,
    axis_forward='-Z', axis_up='Y', path_mode='RELATIVE', mesh_smooth_type='FACE')

# Absolute pitch in Blender space, except for the jaw, which hinges relative
# to the skull. Anticipate high, lead with the neck, then snap and pull back.
# frame, chest, neck, skull, gape delta, yaw, bank, arm sweep
poses = [
    (0,   0,   0,   0,   0,    0,   0,   0),
    (2,  -2, -10,  -5,   5,   -3,  -1,   3),
    (4,  -1, -12, -13,  16,   -6,  -4,   6),
    (6,   3,  15,  -2,  22,   -5,  -3,   3),
    (8,   7,  56,  34,  17,   -2,  -1,  -5),
    (9,   8,  68,  56,   3,    0,   0,  -9),
    (10,  9,  76,  73, -19,    1,   1, -11),
    (11,  9,  78,  77, -19,    2,   2, -12),
    (13,  8,  72,  69, -18,    4,   4, -10),
    (16,  4,  44,  34, -13,    7,   6,  -2),
    (19,  0,  10,   4,  -5,    4,   2,   4),
    (21, -1,  -3,  -3,   2,    1,  -1,   2),
    (24,  0,   0,   0,   0,    0,   0,   0)]
def rot(angle, axis='X'):
    return Matrix.Rotation(radians(angle), 3, axis)

def pose(frame):
    chest, neck, skull, gape, yaw, bank, sweep = spline(frame, *poses)
    twist = rot(yaw, 'Z')
    head = twist @ rot(bank, 'Y') @ rot(skull)
    body = rot(chest)
    turns = {'chest':body, 'neck':rot(.54*yaw, 'Z') @ rot(neck),
             'head':head, 'jaw':head @ rot(gape),
             'pilot_neck':rot(chest*.62), 'pilot_helm':rot(chest*.45+skull*.14)}
    for side, lag in (('_L', 0.), ('_R', .6)):
        arm = spline(max(0,frame-lag*min(1.,(24-frame)/3.)), *poses)[-1]
        turns['arm'+side] = body @ rot(arm)
        turns['claw'+side] = body @ rot(arm*1.4)
    for k in range(1,6):
        follow = spline(frame-.55*(k-1), *poses)[0] if frame>.55*(k-1) else 0.
        turns['tail%02d'%k] = rot(follow*(.24+.08*k)*min(1.,(24-frame)/4.))
    return turns

scene.render.fps = 30
scene.frame_start, scene.frame_end = 0, 24
for label, t in [('Open',6), ('Clamp',10), ('Release',16)]:
    scene.timeline_markers.new(label, frame=t)
action = bpy.data.actions.new('A_Mounted_Bite')
rig.animation_data_create().action = action
rest = {b.name:b.matrix_local.copy() for b in rig.data.bones}
parents = {b.name:b.parent.name if b.parent else '' for b in rig.data.bones}
frames = []
for frame in range(25):
    turns = pose(frame)
    for b in rig.pose.bones:
        # Convert world rotation deltas to bone-local channels. Unkeyed bones
        # inherit their parent so the boots and hands stay on their supports.
        par = turns.get(parents[b.name], Matrix.Identity(3))
        delta = turns.setdefault(b.name, par)
        basis = rest[b.name].to_3x3()
        b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = (basis.transposed() @ par.transposed() @ delta @ basis).to_quaternion()
        b.keyframe_insert('rotation_quaternion', frame=frame, group=b.name)
    scene.frame_set(frame)
    row = {}
    for b in rig.pose.bones:
        delta = (b.matrix @ rest[b.name].inverted()).to_3x3()
        row[b.name] = [list(b.matrix.translation), [list(v) for v in delta]]
        if frame in (0,24) or b.name.startswith(('foot','thigh','hock','shin','pelvis','root')):
            assert (b.matrix.translation-rest[b.name].translation).length<.002
            assert delta.to_quaternion().angle<.001, (frame, b.name, delta)
    frames.append(row)
    if frame in (0,6,9,10,11,16,24):
        def point(k, f, z):
            return rig.pose.bones[k].matrix @ rest[k].inverted() @ Vector((1.55,-f,z))
        top, bottom = point('head',260,251), point('jaw',260,226)
        print(frame,'gap',round((top-bottom).length,2),'teeth',top,bottom)
        if frame == 10:
            assert (top-bottom).length < 8 and 52<top.z<95 and 175<-top.y<215
        if frame == 6:
            assert (top-bottom).length > 42
(work/'motion.json').write_text(json.dumps(dict(parents=parents,frames=frames)))
scene.frame_set(6)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'MountedBite.blend'), relative_remap=True)
