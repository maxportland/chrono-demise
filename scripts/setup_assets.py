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
mesh=asset('SK_SaddleRex')
mel=unreal.MaterialEditingLibrary
mat=at.create_asset('M_SaddleRex',base.rstrip('/'),unreal.Material,unreal.MaterialFactoryNew())
assert mat
props=unreal.MaterialProperty
sam=unreal.MaterialSamplerType
links=[]
for i,(suffix,p,typ) in enumerate([('BaseColor',props.MP_BASE_COLOR,sam.SAMPLERTYPE_COLOR),('Metallic',props.MP_METALLIC,sam.SAMPLERTYPE_MASKS),('Roughness',props.MP_ROUGHNESS,sam.SAMPLERTYPE_MASKS),('Normal',props.MP_NORMAL,sam.SAMPLERTYPE_NORMAL)]):
 tex=asset('T_SaddleRex_'+suffix)
 if i in (1,2):put(tex,compression_settings=unreal.TextureCompressionSettings.TC_MASKS,srgb=False)
 if i==3:put(tex,flip_green_channel=True)
 a.save_loaded_asset(tex)
 node=mel.create_material_expression(mat,unreal.MaterialExpressionTextureSample,-430,-430+i*285)
 put(node,texture=tex,sampler_type=typ)
 links.append(mel.connect_material_property(node,'R' if i in (1,2) else 'RGB',p))
mel.recompile_material(mat)
a.save_loaded_asset(mat)
slots=list(prop(mesh,'materials'))
put(slots[0],material_interface=mat)
put(mesh,materials=slots)
a.save_loaded_asset(mesh)
fac=put(unreal.AnimBlueprintFactory(),target_skeleton=prop(mesh,'skeleton'),preview_skeletal_mesh=mesh)
ab=at.create_asset('ABP_SaddleRex',base.rstrip('/'),unreal.AnimBlueprint,fac)
a.save_loaded_asset(ab)
[links,prop(mesh,'materials'),ab]
