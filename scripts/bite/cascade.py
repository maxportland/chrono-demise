"""Run inside Cascadeur via bake.py. Retarget the Blender action to FBX joint axes."""
from pathlib import Path
from pycsc.general import fbx
import json

base = Path(ARGS['base'])
data = json.loads((base/'build/bite/motion.json').read_text())
parent, frames = data['parents'], data['frames']
n = len(frames)-1
joint = {str(o.name):o for o in ps.get_scene_objects() if str(o.name) in parent}
assert view.name().startswith('untitled') and set(joint)==set(parent) and 'jaw' in joint
C = np.array([[1.,0,0], [0,0,1], [0,-1,0]])
bind = {k:o.Transform.global_rotation.get(0).to_rotation_matrix().astype(float)
        for k,o in joint.items()}
layers = {scene.layers_viewer().layer_id_by_obj_id(o.handle) for o in joint.values()}

def bake(p):
    editor = p.me.handle
    le = editor.layers_editor()
    for layer in layers:
        le.set_section(csc.layers.layer.Section(),n,layer)
    editor.fit_animation_size_by_layers()
    for i,frame in enumerate(frames):
        for layer in layers:
            le.set_fixed_interpolation_or_key_if_need(layer,i,True)
        turns = {k:C@np.array(row[1])@C.T@bind[k] for k,row in frame.items()}
        for k,par in parent.items():
            if par:
                local = turns[par].T@turns[k]
                q = csc.math.Rotation.from_rotation_matrix(local.astype(np.float32))
                joint[k].Transform.local_rotation.set(q,frames=i)
        p.su.run_update(None,i)

ps.edit('Mounted T-rex | open, strike, clamp, recover',bake)
bounds = view.animation_boundary()
bounds.last_frame = bounds.last_visible_frame = n
scene.set_current_frame(10)
position_error = max(float(np.linalg.norm(o.Transform.global_position.get(i)-C@frame[k][0]))
                     for i,frame in enumerate(frames) for k,o in joint.items())
rotation_error = max(float(np.linalg.norm(o.Transform.global_rotation.get(i).to_rotation_matrix()
                     - C@np.array(frame[k][1])@C.T@bind[k]))
                     for i,frame in enumerate(frames) for k,o in joint.items())
assert position_error < .03 and rotation_error < .001, (position_error,rotation_error)
dst = base/'Animations/Bite'
scene_file = dst/'Mounted_Bite.casc'
version = 1
while scene_file.exists():
    version += 1
    scene_file = dst/f'Mounted_Bite_v{version}.casc'
view.save(str(scene_file))
fbx.export_fbx(str(dst/'A_Mounted_Bite.fbx'), fbx.FbxFilterType.ANIMATION)
result = [str(scene_file),ps.get_animation_size(),len(joint),position_error,rotation_error]
