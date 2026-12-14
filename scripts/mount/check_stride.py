"""Check actual sole height and follow a planted boot against ground motion.
Run in Blender with Source/Mount/SlickTraversal.blend open in background mode.
"""
import bpy
import numpy as np
from math import degrees

scene = bpy.context.scene
rig = bpy.data.objects['Armature']
mesh = bpy.data.objects['MountedRex']
bones = rig.pose.bones
graph = bpy.context.evaluated_depsgraph_get()
boots = ('pilot_boot_L','pilot_boot_R')
groups = [mesh.vertex_groups[k].index for k in boots]
soles = [[v.index for v in mesh.data.vertices
          if any(g.group==idx and g.weight>.65 for g in v.groups)] for idx in groups]


def evaluate(clip, frames, stride, support):
    action = bpy.data.actions['Slick_'+clip]
    rig.animation_data.action = action
    rig.animation_data.action_slot = action.slots[0]
    assert tuple(action.frame_range)==(0.,float(frames))
    heights, contacts, knees, clearance = [], [], [], []
    for i in range(4*frames+1):
        scene.frame_set(i//4,subframe=(i%4)/4)
        v = mesh.evaluated_get(graph).data.vertices
        coords = np.empty(3*len(v), np.float32)
        v.foreach_get('co',coords)
        xyz = coords.reshape(-1,3)
        assert np.isfinite(xyz).all()
        clearance.append([xyz[s,2].min() for s in soles])
        heights.append([bones[k].head.z for k in boots])
        if i==0:
            start = xyz.copy()
        if i<=frames*4*support:
            # Footsteps in the engine translate the capsule at the cycle rate.
            contacts.append(xyz[soles[0]] - [0,stride*i/(frames*4),0])
        for tag in ('_L','_R'):
            a,b,c = (bones['pilot_'+k+tag].head for k in ('thigh','calf','boot'))
            knees.append(degrees((b-a).angle(c-b)))
        if i in (0,2*frames):
            lead,trail = ('_L','_R') if not i else ('_R','_L')
            for key in ('arm','wrist'):
                assert bones['pilot_'+key+lead].head.y > bones['pilot_'+key+trail].head.y
    seam = np.max(abs(xyz-start))
    assert seam<.003
    # Check the same piece of tread while it bears weight on consecutive samples.
    drift = []
    for x,y in zip(contacts,contacts[1:]):
        k = np.argmin(x[:,2]+y[:,2])
        drift.append(np.linalg.norm(y[k,:2]-x[k,:2]))
    z = np.array(clearance)
    # Only one raise/strike event per foot at the character's sound thresholds.
    for h in np.array(heights).T:
        # Start at the low part of the stance to include frame-zero contact.
        h = np.roll(h[:-1], -np.argmin(h[:-1]))
        raised = False
        strikes = 0
        for height in np.r_[h,h]:
            if height>26.:
                raised = True
            if raised and height<=21.3:
                strikes+=1
                raised = False
        assert strikes == 2
    print('STRIDE',clip,'sole bounds',float(z.min()),float(z.max()),
          'both feet above floor',float(z.min(axis=1).max()),
          'knee range',min(knees),max(knees),'max contact shift',max(drift),'seam',seam)
    assert -1.0 < z.min() and max(drift)<1.
    assert min(knees)>5. and max(knees)<140.
    if clip=='Walk':
        assert z.min(axis=1).max()<1. and 3<z.max()<10
    else:
        assert z.min(axis=1).max()>2 and z.max()>30


evaluate('Walk',32,151,.616)
evaluate('Run',22,256,.365)
