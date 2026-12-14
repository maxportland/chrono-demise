import unreal
a=unreal.EditorAssetLibrary
at=unreal.AssetToolsHelpers.get_asset_tools()
base='/Game/Pulse/'
def asset(name):return a.load_asset(base+name)
def prop(o,k):return o.get_editor_property(k)
def put(o,**props):
 for k,v in props.items():o.set_editor_property(k,v)
 return o
def cdo(path):return unreal.get_default_object(a.load_blueprint_class(path))
lib=unreal.BlueprintEditorLibrary
V=unreal.Vector
R=unreal.Rotator
bpath=base+"BP_PulseRider"
apath=base+"ABP_PulseRider"
hpath=base+"BP_PulseHUD"
path_ui='/Game/Pause/'
def define(n,kind,factory):
 return a.load_asset(path_ui+n) if a.does_asset_exist(path_ui+n) else at.create_asset(n,path_ui.rstrip('/'),kind,factory)
if not a.does_directory_exist(path_ui):a.make_directory(path_ui)
prefs=define("SG_RexOptions",unreal.Blueprint,put(unreal.BlueprintFactory(),parent_class=unreal.SaveGame))
def add(bp,types):
 current=list(map(str,lib.list_member_variable_names(bp)))
 for kind,names in types.items():
  for k in names.split():
   if k not in current:
    assert lib.add_member_variable(bp,k,lib.pin_type_from_text(kind)),k
 lib.compile_blueprint(bp)
 a.save_loaded_asset(bp,False)
opts={'Integer':'SoundStep LookStep','Boolean':'ReverseY'}
add(prefs,opts)
add(a.load_asset(bpath),{'Float (double-precision)':'ResumeLockUntil','Integer':'SoundStep LookStep MenuPage MenuIndex MouseRow','Boolean':'ReverseY MouseMinus'})
add(a.load_asset(hpath),{'Float (double-precision)':'LastPointerX LastPointerY','Boolean':'PointerReady'})
im=a.load_asset('/Game/Input/IMC_Default')
keys={(str(prop(prop(i,'key'),'key_name')),prop(i,'action').get_name()) for i in im.default_key_mappings.mappings}
mappings={
 'Pause':['Escape','P','Gamepad_Special_Right'],
 'MenuUp':['Up','W','Gamepad_DPad_Up'],
 'MenuDown':['Down','S','Gamepad_DPad_Down'],
 'MenuLeft':['Left','A','Gamepad_DPad_Left'],
 'MenuRight':['Right','D','Gamepad_DPad_Right'],
 'MenuSelect':['Enter','Gamepad_FaceButton_Bottom'],
 'MenuBack':['BackSpace','Gamepad_FaceButton_Right'],
 'MenuClick':['LeftMouseButton']}
for name,ls in mappings.items():
 n='IA_'+name
 ia=define(n,unreal.InputAction,unreal.InputAction_Factory())
 ia.modify()
 put(ia,value_type=unreal.InputActionValueType.BOOLEAN,trigger_when_paused=True,consume_input=False)
 a.save_loaded_asset(ia,False)
 for k in ls:
  if (k,n) not in keys:
   im.modify()
   im.map_key(ia,put(unreal.Key(),key_name=k))
a.save_loaded_asset(im,False)
result=[len(im.default_key_mappings.mappings),str(prefs.generated_class()),str(prop(ia,'trigger_when_paused'))]
