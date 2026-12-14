import unreal
a=unreal.EditorAssetLibrary
at=unreal.AssetToolsHelpers.get_asset_tools()
base='/Game/SaddleRex/'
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
b=asset('BP_SaddleRex')
d=cdo(base+'BP_SaddleRex')
objs=parts(b)
arm=next(x for x in objs.values() if isinstance(x,unreal.SpringArmComponent))
cam=next(x for x in objs.values() if isinstance(x,unreal.CameraComponent))
V=unreal.Vector;R=unreal.Rotator
mesh=d.mesh
for o in (b,d,arm,cam,mesh,d.capsule_component,d.character_movement):o.modify()
d.capsule_component.set_capsule_size(78.0,137.0,False)
put(mesh,anim_class=None)
mesh.set_skeletal_mesh_asset(asset('SK_SaddleRex'))
put(mesh,anim_class=a.load_blueprint_class(base+'ABP_SaddleRex'),relative_location=V(0,0,-138.5),relative_rotation=R(yaw=-90))
put(d.character_movement,max_walk_speed=155.0,min_analog_walk_speed=26.0,max_acceleration=800.0,braking_deceleration_walking=820.0,rotation_rate=R(yaw=220),orient_rotation_to_movement=True,ground_friction=6.)
put(arm,target_arm_length=690.,relative_location=V(0,0,40),socket_offset=V(0,0,145),enable_camera_lag=True,camera_lag_speed=12.,camera_lag_max_distance=42.)
put(cam,relative_rotation=R(pitch=-11),field_of_view=83.)
unreal.BlueprintEditorLibrary.compile_blueprint(b)
saved=[(n,a.save_loaded_asset(asset(n),False)) for n in ['M_SaddleRex','SK_SaddleRex_Skeleton','SK_SaddleRex','ABP_SaddleRex','BP_SaddleRex']]
d=cdo(base+'BP_SaddleRex')
[saved,d.mesh.skeletal_mesh_asset,d.mesh.anim_class,prop(d.capsule_component,'capsule_half_height'),prop(d.character_movement,'max_walk_speed')]
