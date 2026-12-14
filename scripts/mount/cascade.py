"""Retarget Blender world-space goals into Cascadeur joints, bake keys, check every joint and export FBX."""
from pycsc.general import fbx
from pathlib import Path
import json
base=Path.home() / 'projects/chrono-demise'
clip=ARGS['clip']
frames=json.loads((base/'build/mount'/(clip+'.json')).read_text())
N=len(frames)-1
assert view.name().startswith('untitled')
parent={k:v[0] for k,v in json.loads((base/'Source/joints.json').read_text()).items()}
ctx={'__name__':'kinematics'}
exec((base/'scripts/rider/pose.py').read_text(),ctx)
parent.update({k:v[0] for k,v in ctx['bones'].items()})
joint={str(o.name):o for o in ps.get_scene_objects() if str(o.name) in parent}
assert set(joint)==set(parent)
C=np.array([[1.,0.,0.],[0.,0.,1.],[0.,-1.,0.]])
orient={k:o.Transform.global_rotation.get(0).to_rotation_matrix().astype(float) for k,o in joint.items()}
layers=set(scene.layers_viewer().layer_id_by_obj_id(o.handle) for o in joint.values())
def bake(p):
    ed=p.me.handle
    le=ed.layers_editor()
    for layer in layers:le.set_section(csc.layers.layer.Section(),N,layer)
    ed.fit_animation_size_by_layers()
    for i,frame in enumerate(frames):
        for layer in layers:le.set_fixed_interpolation_or_key_if_need(layer,i,True)
        dirs={k:C@np.array(data[1])@C.T@orient[k] for k,data in frame.items()}
        for k,par in parent.items():
            if not par:continue
            local=dirs[par].T@dirs[k]
            joint[k].Transform.local_rotation.set(csc.math.Rotation.from_rotation_matrix(local.astype(np.float32)),frames=i)
        for k in ('pelvis','pilot'):
            par=parent[k]
            offset=dirs[par].T@C@(np.array(frame[k][0])-frame[par][0])
            joint[k].Transform.local_position.set(offset.astype(np.float32),frames=i)
        p.su.run_update(None,i)
ps.edit('Slick | '+clip+' | weight transfer and foot contacts',bake)
bounds=view.animation_boundary()
bounds.last_frame=N;bounds.last_visible_frame=N
scene.set_current_frame(0)
error=max((float(np.linalg.norm(obj.Transform.global_position.get(i)-C@frame[k][0])),k,i)
          for i,frame in enumerate(frames) for k,obj in joint.items())
assert error[0]<.03,error
path=base/'Animations/Mount'
scene_file=path/('Slick_'+clip+'.casc')
version=1
while scene_file.exists():
    version+=1
    scene_file=path/f'Slick_{clip}_v{version}.casc'
view.save(str(scene_file))
fbx.export_fbx(str(path/('A_Slick_'+clip+'.fbx')),fbx.FbxFilterType.ANIMATION)
result=[clip,ps.get_animation_size(),error]
