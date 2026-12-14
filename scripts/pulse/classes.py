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
def create(n,kind,factory):
 return asset(n) if a.does_asset_exist(base+n) else at.create_asset(n,base.rstrip('/'),kind,factory)
b=a.load_asset(bpath) if a.does_asset_exist(bpath) else a.duplicate_asset('/Game/MountedRex/BP_MountedRex',bpath)
anim=create('ABP_PulseRider',unreal.AnimBlueprint,put(unreal.AnimBlueprintFactory(),target_skeleton=a.load_asset('/Game/MountedRex/SK_MountedRex_Skeleton'),preview_skeletal_mesh=a.load_asset('/Game/MountedRex/SK_MountedRex')))
hud=create('BP_PulseHUD',unreal.Blueprint,put(unreal.BlueprintFactory(),parent_class=unreal.HUD))
def mkvars(bp,types):
 current=list(map(str,lib.list_member_variable_names(bp)))
 for kind,names in types.items():
  for k in names.split():
   if k not in current:
    assert lib.add_member_variable(bp,k,lib.pin_type_from_text(kind)),k
 lib.compile_blueprint(bp)
 a.save_loaded_asset(bp,False)
mkvars(anim,{'Float (single-precision)':'ReachWeight AimWeight PulsePitch'})
mkvars(b,{'Boolean':'PulseDrawn PulseHeld PulseQueued PulseHit','Float (double-precision)':'DrawPhase SideBlend RaiseBlend ShotRemaining','Vector Structure':'RayStart RayEnd BurstPos BurstAxis'})
mkvars(hud,{'Float (double-precision)':'CenterX CenterY Spread'})
for n in ['IA_TogglePulse','IA_FirePulse']:
 ia=create(n,unreal.InputAction,unreal.InputAction_Factory())
 put(ia,value_type=unreal.InputActionValueType.BOOLEAN)
 a.save_loaded_asset(ia,False)
result=[str(x) for x in [b,anim,hud]]+[list(map(str,lib.list_member_variable_names(b)))]
