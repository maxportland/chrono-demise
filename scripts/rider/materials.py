import unreal
a=unreal.EditorAssetLibrary
at=unreal.AssetToolsHelpers.get_asset_tools()
base='/Game/MountedRex/'
def asset(name):return a.load_asset(base+name)
def prop(o,k):return o.get_editor_property(k)
def put(o,**props):
 for k,v in props.items():o.set_editor_property(k,v)
 return o
def cdo(path):return unreal.get_default_object(a.load_blueprint_class(path))
mesh=asset('SK_MountedRex')
mel=unreal.MaterialEditingLibrary
mat=at.create_asset('M_Slick',base.rstrip('/'),unreal.Material,unreal.MaterialFactoryNew())
assert mat
props=unreal.MaterialProperty
sam=unreal.MaterialSamplerType
links=[]
for i,(suffix,p,typ) in enumerate([('BaseColor',props.MP_BASE_COLOR,sam.SAMPLERTYPE_COLOR),('Metallic',props.MP_METALLIC,sam.SAMPLERTYPE_MASKS),('Roughness',props.MP_ROUGHNESS,sam.SAMPLERTYPE_MASKS),('Normal',props.MP_NORMAL,sam.SAMPLERTYPE_NORMAL)]):
 tex=asset('T_Slick_'+suffix)
 if i in (1,2):put(tex,compression_settings=unreal.TextureCompressionSettings.TC_MASKS,srgb=False)
 if i==3:put(tex,flip_green_channel=True)
 a.save_loaded_asset(tex)
 node=mel.create_material_expression(mat,unreal.MaterialExpressionTextureSample,-430,-430+i*285)
 put(node,texture=tex,sampler_type=typ)
 links.append(mel.connect_material_property(node,'R' if i in (1,2) else 'RGB',p))
mel.recompile_material(mat)
a.save_loaded_asset(mat)
grip=at.create_asset('M_Grip',base.rstrip('/'),unreal.Material,unreal.MaterialFactoryNew())
for i,(channel,val) in enumerate([('BASE_COLOR',(.103,.071,.032)),('ROUGHNESS',.39),('METALLIC',.65)]):
 n=mel.create_material_expression(grip,unreal.MaterialExpressionConstant3Vector if not i else unreal.MaterialExpressionConstant,-360,-280+i*200)
 if not i:put(n,constant=unreal.LinearColor(*val,1.))
 else:put(n,r=val)
 links.append(mel.connect_material_property(n,'',getattr(props,'MP_'+channel)))
mel.recompile_material(grip)
a.save_loaded_asset(grip,False)
slots=list(prop(mesh,'materials'))
for i,mi in enumerate([a.load_asset('/Game/SaddleRex/M_SaddleRex'),mat,grip]):put(slots[i],material_interface=mi)
put(mesh,materials=slots)
a.save_loaded_asset(mesh,False)
fac=put(unreal.AnimBlueprintFactory(),target_skeleton=prop(mesh,'skeleton'),preview_skeletal_mesh=mesh)
ab=at.create_asset('ABP_MountedRex',base.rstrip('/'),unreal.AnimBlueprint,fac)
a.save_loaded_asset(ab)
result=[links,str(ab),[(str(prop(s,'material_slot_name')),str(prop(s,'material_interface'))) for s in prop(mesh,'materials')]]
