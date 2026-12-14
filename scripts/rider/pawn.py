import unreal
a=unreal.EditorAssetLibrary
at=unreal.AssetToolsHelpers.get_asset_tools()
base='/Game/MountedRex/'
def asset(name):return a.load_asset(base+name)
def prop(o,k):return o.get_editor_property(k)
def put(o,**props):
 for k,v in props.items():o.set_editor_property(k,v)
 return o
def cdo(path):return unreal.get_default_object(a.load_blueprint_class(path))
ss=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sl=unreal.SubobjectDataBlueprintFunctionLibrary
def parts(bp):
 r={}
 for h in ss.k2_gather_subobject_data_for_blueprint(bp):
  info=sl.get_data(h)
  r[str(sl.get_display_name(info))]=sl.get_object_for_blueprint(info,bp)
 return r
ab=asset('ABP_MountedRex')
lib=unreal.BlueprintEditorLibrary
lib.compile_blueprint(ab)
a.save_loaded_asset(ab,False)
path=base+'BP_MountedRex'
b=asset('BP_MountedRex') if a.does_asset_exist(path) else a.duplicate_asset('/Game/SaddleRex/BP_SaddleRex',path)
d=cdo(path)
objs=parts(b)
arm=next(x for x in objs.values() if isinstance(x,unreal.SpringArmComponent))
cam=next(x for x in objs.values() if isinstance(x,unreal.CameraComponent))
V=unreal.Vector;R=unreal.Rotator
mesh=d.mesh
for o in [b,d,mesh,arm,cam]:o.modify()
put(mesh,anim_class=None)
mesh.set_skeletal_mesh_asset(asset('SK_MountedRex'))
put(mesh,anim_class=a.load_blueprint_class(base+'ABP_MountedRex'))
put(arm,target_arm_length=747.,socket_offset=V(0,0,193.))
put(cam,relative_rotation=R(pitch=-12.75))
lib.compile_blueprint(b)
a.save_loaded_asset(b,False)
d=cdo(path)
result=[str(d.mesh.skeletal_mesh_asset),str(d.mesh.anim_class),str(prop(d.character_movement,'max_walk_speed')),str(prop(d.mesh,'override_materials'))[:320]]
