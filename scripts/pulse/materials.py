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
mel=unreal.MaterialEditingLibrary
mat=asset('M_SlickPulse') if a.does_asset_exist(base+'M_SlickPulse') else at.create_asset('M_SlickPulse',base.rstrip('/'),unreal.Material,unreal.MaterialFactoryNew())
assert mat
mel.delete_all_material_expressions(mat)
props=unreal.MaterialProperty
sam=unreal.MaterialSamplerType
links=[]
for i,(suffix,p,typ) in enumerate([('BaseColor',props.MP_BASE_COLOR,sam.SAMPLERTYPE_COLOR),('Metallic',props.MP_METALLIC,sam.SAMPLERTYPE_MASKS),('Roughness',props.MP_ROUGHNESS,sam.SAMPLERTYPE_MASKS),('Normal',props.MP_NORMAL,sam.SAMPLERTYPE_NORMAL)]):
 tex=asset('T_Pulse_'+suffix)
 if i in (1,2):put(tex,compression_settings=unreal.TextureCompressionSettings.TC_MASKS,srgb=False)
 if i==3:put(tex,flip_green_channel=True)
 a.save_loaded_asset(tex)
 node=mel.create_material_expression(mat,unreal.MaterialExpressionTextureSample,-430,-430+i*285)
 put(node,texture=tex,sampler_type=typ)
 links.append(mel.connect_material_property(node,'R' if i in (1,2) else 'RGB',p))
mel.recompile_material(mat)
a.save_loaded_asset(mat)
model=asset('SM_SlickPulse')
model.set_material(0,mat)
a.save_loaded_asset(model,False)
for n,lit in [('M_Ion',(.16,8.0,15.5)),('M_Flare',(6.,17.,22.))]:
 m=asset(n) if a.does_asset_exist(base+n) else at.create_asset(n,base.rstrip('/'),unreal.Material,unreal.MaterialFactoryNew())
 mel.delete_all_material_expressions(m)
 put(m,shading_model=unreal.MaterialShadingModel.MSM_UNLIT)
 v=mel.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-410,-85)
 put(v,constant=unreal.LinearColor(*lit,1.))
 links.append(mel.connect_material_property(v,'',props.MP_EMISSIVE_COLOR))
 mel.recompile_material(m)
 a.save_loaded_asset(m,False)
result=links
