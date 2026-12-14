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
im=a.load_asset('/Game/Input/IMC_Default')
def mappings():
 return [(str(prop(prop(k,'key'),'key_name')),prop(k,'action')) for k in im.default_key_mappings.mappings]
before=mappings()
keys=['LeftShift','Gamepad_LeftThumbstick']
assert not any(k in keys for k,_ in before)
action=at.create_asset('IA_Sprint','/Game/Input/Actions',unreal.InputAction,unreal.InputAction_Factory())
assert action
put(action,value_type=unreal.InputActionValueType.BOOLEAN)
im.modify()
for k in keys:
 im.map_key(action,put(unreal.Key(),key_name=k))
after=mappings()
assert before==after[:-2] and after[-2:]==[(k,action) for k in keys]
[a.save_loaded_asset(action,False),a.save_loaded_asset(im,False),after]
