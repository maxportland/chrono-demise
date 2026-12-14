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
s=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sl=unreal.SubobjectDataBlueprintFunctionLibrary
def handles(b):return {str(sl.get_variable_name(sl.get_data(i))):i for i in s.k2_gather_subobject_data_for_blueprint(b)}
def comp(b,h):return sl.get_object_for_blueprint(sl.get_data(h),b)
b=asset('BP_PulseRider')
n='FieldAmbience'
hs=handles(b)
if n not in hs:
 h,reason=s.add_new_subobject(put(unreal.AddNewSubobjectParams(),parent_handle=hs["CapsuleComponent"],new_class=unreal.AudioComponent,blueprint_context=b,conform_transform_to_parent=True))
 if not s.rename_subobject(h,n):s.rename_subobject_member_variable(b,h,n)
 lib.compile_blueprint(b)
 hs=handles(b)
c=comp(b,hs[n])
c.modify()
put(c,sound=a.load_asset('/Game/RainAudio/S_MeadowAir'),auto_activate=False,allow_spatialization=False,is_ui_sound=False)
var={'Integer':'StepPick SplashPick GruntPick ImpactPick','Boolean':'RaisedL RaisedR JumpSoundActive','Float (double-precision)':'FootfallsAfter'}
current=list(map(str,lib.list_member_variable_names(b)))
for kind,ns in var.items():
 for k in ns.split():
  if k not in current:assert lib.add_member_variable(b,k,lib.pin_type_from_text(kind)),k
lib.compile_blueprint(b)
a.save_loaded_asset(b,False)
result=[str(prop(comp(b,handles(b)[n]),"sound")),len(lib.list_member_variable_names(b))]
