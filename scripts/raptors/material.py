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
mesh=asset('SK_Raptor')
mel=unreal.MaterialEditingLibrary
if not a.does_asset_exist(base+'M_Raptor'):
 mat=at.create_asset('M_Raptor',base.rstrip('/'),unreal.Material,unreal.MaterialFactoryNew())
 props=unreal.MaterialProperty
 sam=unreal.MaterialSamplerType
 for i,(name,channel,property_name,kind) in enumerate([
   ('BaseColor','RGB',props.MP_BASE_COLOR,sam.SAMPLERTYPE_COLOR),
   ('ORM','G',props.MP_ROUGHNESS,sam.SAMPLERTYPE_MASKS),
   ('Normal','RGB',props.MP_NORMAL,sam.SAMPLERTYPE_NORMAL)]):
  tex=asset('T_Raptor_'+name)
  if name=='ORM':put(tex,compression_settings=unreal.TextureCompressionSettings.TC_MASKS,srgb=False)
  if name=='Normal':put(tex,compression_settings=unreal.TextureCompressionSettings.TC_NORMALMAP,flip_green_channel=True,srgb=False)
  a.save_loaded_asset(tex)
  node=mel.create_material_expression(mat,unreal.MaterialExpressionTextureSample,-425,-340+i*285)
  put(node,texture=tex,sampler_type=kind)
  assert mel.connect_material_property(node,channel,property_name)
 mel.recompile_material(mat)
 a.save_loaded_asset(mat,False)
slots=list(prop(mesh,'materials'))
put(slots[0],material_interface=asset('M_Raptor'))
put(mesh,materials=slots)
a.save_loaded_asset(mesh,False)
if not a.does_asset_exist(base+'ABP_Raptor'):
 fac=put(unreal.AnimBlueprintFactory(),target_skeleton=prop(mesh,'skeleton'),preview_skeletal_mesh=mesh)
 anim=at.create_asset('ABP_Raptor',base.rstrip('/'),unreal.AnimBlueprint,fac)
 for key in ['BiteFrame','SnapWeight','FallFrame','FallWeight']:
  assert lib.add_member_variable(anim,key,lib.pin_type_from_text('Float (single-precision)'))
 lib.compile_blueprint(anim)
 a.save_loaded_asset(anim,False)
[[n,asset('A_Raptor_'+n).get_editor_property('sequence_length')] for n in ['Walk','Run','Fall','Bite','Idle']]
