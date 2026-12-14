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
path='/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode'
bp=a.load_asset(path)
gm=cdo(path)
old=prop(gm,"default_pawn_class")
assert old==a.load_blueprint_class('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter')
bp.modify();gm.modify()
put(gm,default_pawn_class=a.load_blueprint_class(base+'BP_SaddleRex'))
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
[old,prop(cdo(path),'default_pawn_class'),a.save_loaded_asset(bp,False),unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
