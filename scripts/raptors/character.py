import unreal
a=unreal.EditorAssetLibrary
at=unreal.AssetToolsHelpers.get_asset_tools()
base='/Game/Raptors/'
def asset(name):return a.load_asset(base+name)
def prop(o,k):return o.get_editor_property(k)
def put(o,**props):
 for k,v in props.items():o.set_editor_property(k,v)
 return o
def cdo(path):return unreal.get_default_object(a.load_blueprint_class(path))

lib=unreal.BlueprintEditorLibrary
for name in ['ABP_Raptor','BP_RaptorPack','BP_Velociraptor']:
 a.save_loaded_asset(asset(name),False)
d=cdo(base+'BP_Velociraptor')
bp=asset('BP_Velociraptor')
mesh=d.mesh
cap=d.capsule_component
move=d.character_movement
for x in [bp,d,mesh,cap,move]: x.modify()
cap.set_capsule_size(39.,72.,False)
cap.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY,unreal.CollisionResponseType.ECR_BLOCK)
cap.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA,unreal.CollisionResponseType.ECR_IGNORE)
mesh.set_skeletal_mesh_asset(asset('SK_Raptor'))
put(mesh,anim_class=a.load_blueprint_class(base+'ABP_Raptor'),relative_rotation=unreal.Rotator(yaw=-90),relative_location=unreal.Vector(0,0,-74))
mesh.set_collision_profile_name('NoCollision')
put(d,use_controller_rotation_yaw=False,can_be_damaged=True)
put(move,run_physics_with_no_controller=True,max_walk_speed=180.,max_acceleration=1720.,braking_deceleration_walking=2000.,orient_rotation_to_movement=False)
lib.compile_blueprint(bp)
a.save_loaded_asset(bp,False)
d=cdo(base+'BP_Velociraptor')
[d.mesh.skeletal_mesh_asset,d.mesh.anim_class,d.capsule_component.get_unscaled_capsule_size(),d.mesh.get_editor_property('relative_rotation'),d.character_movement.get_editor_property('run_physics_with_no_controller'),d.capsule_component.get_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY)]
