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
def fields(bp,props):
 names=set(map(str,lib.list_member_variable_names(bp)))
 for kind,variables in props.items():
  for name in variables.split():
   if name not in names:
    assert lib.add_member_variable(bp,name,lib.pin_type_from_text(kind))
 lib.compile_blueprint(bp)
 a.save_loaded_asset(bp,False)
fields(asset('ABP_Raptor'),{'Float (single-precision)':'KickTime KickAlpha KickSide'})
fields(asset('BP_Velociraptor'),{
 'Float (double-precision)':'RecoilLeft NextCall NextBiteVoice RestFeetUntil',
 'Vector Structure':'ImpulseDir',
 'Boolean':'FlinchRight PawL PawR',
 'Integer':'HitTake BiteTake StepTake CallTake'
})
'Updated'
