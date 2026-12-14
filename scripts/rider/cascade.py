"""Run in Cascadeur on a clean SK_MountedRex import, once per take at 30 fps."""
from pycsc.general import fbx
import os,json
root_path=os.path.expanduser('~/projects/chrono-demise')
clip=ARGS['clip']
assert view.name().startswith('untitled') and any(str(o.name)=='pilot_helm' for o in ps.get_scene_objects())
def evaluate(filename,env):
 code=open(root_path+'/scripts/'+filename).read()
 exec(compile(code,filename,'exec'),env)
 return env
rider=evaluate('rider/pose.py',{'__name__':'kinematics'})
pose_r=rider['body']
P0,rest=pose_r()
links=rider['bones']
joints={str(o.name):o for o in ps.get_scene_objects() if str(o.name) in links or str(o.name)=='chest'}
assert len(joints)==20
C=np.array([[1.,0.,0.],[0.,0.,1.],[0.,-1.,0.]])
orient={k:o.Transform.global_rotation.get(0).to_rotation_matrix().astype(float) for k,o in joints.items()}
offset=joints['pilot'].Transform.local_position.get(0).copy()
saddle=joints['chest'].Transform.global_position.get(0).copy()
source='cascade_motion' if clip in ['Walk','Idle'] else 'cascade_sprint' if clip in ['Run','LandRun'] else 'cascade_jump'
rex=evaluate(source+'.py',dict(scene=scene,view=view,ps=ps,csc=csc,np=np,ARGS=ARGS,__name__='trex'))
N=rex['N']
poses_r=[pose_r(clip,i/N) for i in range(N+1)]
layers_r=set(scene.layers_viewer().layer_id_by_obj_id(o.handle) for o in joints.values())
def apply_rider(p):
 ed=p.me.handle;le=ed.layers_editor()
 for l in layers_r:le.set_section(csc.layers.layer.Section(),N,l)
 ed.fit_animation_size_by_layers()
 for i,(position,rot) in enumerate(poses_r):
  for l in layers_r:le.set_fixed_interpolation_or_key_if_need(l,i,True)
  delta={'chest':np.eye(3)}
  for name,(par,_,__) in links.items():
   delta[name]=rot[name]@rest[name].T
   local=orient[par].T@C@delta[par].T@delta[name]@C.T@orient[name]
   joints[name].Transform.local_rotation.set(csc.math.Rotation.from_rotation_matrix(local.astype(np.float32)),frames=i)
  joints['pilot'].Transform.local_position.set((offset+orient['chest'].T@C@(position['pilot']-P0['pilot'])).astype(np.float32),frames=i)
  p.su.run_update(None,i)
ps.edit('Slick | '+clip+' | seat, suspension and planted grips',apply_rider)
scene.set_current_frame(0)
errors={}
for i,(position,rot) in enumerate(poses_r):
 R=joints['chest'].Transform.global_rotation.get(i).to_rotation_matrix()@orient['chest'].T
 O=joints['chest'].Transform.global_position.get(i)
 for name,target in position.items():
  err=np.linalg.norm(joints[name].Transform.global_position.get(i)-(O+R@(C@target-saddle)))
  errors[name]=max(errors.get(name,0.),float(err))
assert max(errors.values())<.02,errors
take=root_path+'/Animations/Rider/'
view.save(take+'Mounted_'+clip+'.casc')
fbx.export_fbx(take+'A_Mounted_'+clip+'.fbx',fbx.FbxFilterType.ANIMATION)
result=[clip,N,ps.get_animation_size(),max(errors.values()),max(e for k,e in errors.items() if 'boot' in k or 'wrist' in k),view.get_path_name()]
