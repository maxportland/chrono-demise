"""Create the pack and individual character classes in the open Unreal Editor."""
import unreal
lib = unreal.BlueprintEditorLibrary
assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
base = '/Game/Mount/'
def setup(name,parent,variables,editable=()):
    if assets.does_asset_exist(base+name):
        bp = assets.load_asset(base+name)
    else:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property('parent_class',parent)
        bp = tools.create_asset(name,base.rstrip('/'),unreal.Blueprint,factory)
    current = set(map(str,lib.list_member_variable_names(bp)))
    for kind,names in variables.items():
        for field in names.split():
            if field not in current:
                assert lib.add_member_variable(bp,field,lib.pin_type_from_text(kind)), field
                if field in editable:
                    lib.set_blueprint_variable_instance_editable(bp,field,True)
    lib.compile_blueprint(bp)
    assets.save_loaded_asset(bp,False)
    return bp

def fields(path,props):
    bp=assets.load_asset(path)
    have=set(map(str,lib.list_member_variable_names(bp)))
    for t,names in props.items():
        for n in names.split():
            if n not in have:assert lib.add_member_variable(bp,n,lib.pin_type_from_text(t)),n
    lib.compile_blueprint(bp)
    assets.save_loaded_asset(bp,False)
fields('/Game/Pulse/ABP_PulseRider',{'Float (single-precision)':'FootBlend VaultBlend BoardBlend RightBlend VaultSeconds SkyBlend GroundShift MatchPace'})
fields('/Game/Pulse/BP_PulseRider',{
    'Boolean':'OnFoot Transferring Boarding Starboard Approaching WantsSprint CanBoard',
    'Float (double-precision)':'TransferTime TransferStart ApproachTime MountViewYaw GroundDelta CameraBlend FootNotice',
    'Actor Object Reference':'ParkedRex',
    'Rotator Structure':'SaddleRot ApproachRot',
    'Vector Structure':'SaddlePos FootPos ApproachPos'
})
bp=setup('BP_WaitingRex',unreal.Character,{})
d=unreal.get_default_object(assets.load_blueprint_class(base+'BP_WaitingRex'))
for obj in (bp,d,d.mesh,d.character_movement,d.capsule_component):obj.modify()
d.capsule_component.set_capsule_size(81.,137.,False)
d.capsule_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA,unreal.CollisionResponseType.ECR_BLOCK)
d.capsule_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY,unreal.CollisionResponseType.ECR_BLOCK)
d.mesh.set_skeletal_mesh_asset(assets.load_asset(base+'SK_WaitingRex'))
d.mesh.set_editor_property('relative_rotation',unreal.Rotator(yaw=-90))
d.mesh.set_editor_property('relative_location',unreal.Vector(0,0,-138.5))
d.mesh.set_collision_profile_name('NoCollision')
d.set_editor_property('can_be_damaged',False)
lib.compile_blueprint(bp)
assets.save_loaded_asset(bp,False)
def get(o,k):return o.get_editor_property(k)
ia=assets.load_asset(base+'IA_Mount') if assets.does_asset_exist(base+'IA_Mount') else tools.create_asset('IA_Mount',base.rstrip('/'),unreal.InputAction,unreal.InputAction_Factory())
ia.set_editor_property('value_type',unreal.InputActionValueType.BOOLEAN)
assets.save_loaded_asset(ia,False)
im=assets.load_asset('/Game/Input/IMC_Default')
keys={str(get(get(i,'key'),'key_name')):get(i,'action') for i in im.default_key_mappings.mappings}
for k in ['E','Gamepad_FaceButton_Left']:
    if k in keys: assert keys[k]==ia
    else:
        im.modify()
        key=unreal.Key()
        key.set_editor_property('key_name',k)
        im.map_key(ia,key)
assets.save_loaded_asset(im,False)
[str(bp),str(ia),len(im.default_key_mappings.mappings)]
