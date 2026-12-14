"""Run through Cascadeur MCP on a new SK_Raptor import for each clip."""
from pycsc.general import fbx
from pathlib import Path
import json

root = Path(ARGS['base'])
take = ARGS['clip']
test = take.startswith('test_')
clip = take.removeprefix('test_')
dst = root/('build/raptor' if test else 'Animations/Raptor')
src = root/('build/raptor' if test else 'Source/Raptor')
rig = json.loads((src/'joints.json').read_text())
motion = {}
exec((root/'scripts/raptors/motion.py').read_text(),motion)
N = motion['frames'][clip]
objs = {str(o.name):o for o in ps.get_scene_objects() if str(o.name) in rig}
assert view.name().startswith('untitled') and set(objs)==set(rig)
C = np.array([[1.,0,0],[0,0,1],[0,-1,0]])
R = {k:o.Transform.global_rotation.get(0).to_rotation_matrix().astype(float) for k,o in objs.items()}
loc = objs['pelvis'].Transform.local_position.get(0).copy()
for k,o in objs.items():
    assert np.linalg.norm(o.Transform.global_position.get(0)-C@rig[k][1]) < .02,k
poses = [motion['pose'](rig,clip,i/N) for i in range(N+1)]
layers = set(scene.layers_viewer().layer_id_by_obj_id(o.handle) for o in objs.values())
def key(p):
    ed = p.me.handle
    le = ed.layers_editor()
    for layer in layers:
        le.set_section(csc.layers.layer.Section(),N,layer)
    ed.fit_animation_size_by_layers()
    for i,(shift,rotation,targets) in enumerate(poses):
        for layer in layers:
            le.set_fixed_interpolation_or_key_if_need(layer,i,True)
        for k,o in objs.items():
            par = rig[k][0]
            if not par: continue
            m = R[par].T@C@rotation[par].T@rotation[k]@C.T@R[k]
            o.Transform.local_rotation.set(csc.math.Rotation.from_rotation_matrix(m.astype(np.float32)),frames=i)
        pos = loc+R['root'].T@C@shift
        objs['pelvis'].Transform.local_position.set(pos.astype(np.float32),frames=i)
        p.su.run_update(None,i)
ps.edit('Velociraptor | '+clip,key)
bounds = view.animation_boundary()
bounds.last_frame = bounds.last_visible_frame = N
scene.set_current_frame(0)
err = max([0.]+[float(np.linalg.norm(objs[k].Transform.global_position.get(i)-C@v)) for i,(_,__,targets) in enumerate(poses) for k,v in targets.items()])
assert err<.03,err
view.save(str(dst/('Raptor_'+clip+'.casc')))
fbx.export_fbx(str(dst/('A_Raptor_'+clip+'.fbx')),fbx.FbxFilterType.ANIMATION)
result = [clip,ps.get_animation_size(),len(objs),err,view.get_path_name()]
