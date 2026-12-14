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
im=a.load_asset('/Game/Input/IMC_Default')
keys={str(prop(prop(i,'key'),'key_name')):prop(i,'action') for i in im.default_key_mappings.mappings}
for n,ks in [('IA_TogglePulse',['Q','Gamepad_FaceButton_Top']),('IA_FirePulse',['LeftMouseButton','Gamepad_RightTrigger'])]:
 for k in ks:
  if k in keys:
   assert keys[k]==asset(n)
   continue
  im.modify()
  im.map_key(asset(n),put(unreal.Key(),key_name=k))
a.save_loaded_asset(im,False)
bp=a.load_asset(bpath)
d=cdo(bpath)
bp.modify();d.modify();d.mesh.modify()
put(d.mesh,anim_class=a.load_blueprint_class(apath))
put(d.character_movement,rotation_rate=R(yaw=220))
lib.compile_blueprint(bp)
a.save_loaded_asset(bp,False)
gmPath='/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode'
gmbp=a.load_asset(gmPath);gm=cdo(gmPath)
assert gm.default_pawn_class in (a.load_blueprint_class('/Game/MountedRex/BP_MountedRex'),a.load_blueprint_class(bpath))
gmbp.modify();gm.modify()
put(gm,default_pawn_class=a.load_blueprint_class(bpath),hud_class=a.load_blueprint_class(hpath))
lib.compile_blueprint(gmbp)
a.save_loaded_asset(gmbp,False)
result=[str(cdo(bpath).mesh.anim_class),str(cdo(gmPath).default_pawn_class),str(cdo(gmPath).hud_class),len(im.default_key_mappings.mappings)]
