import os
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
folder=os.path.expanduser('~/projects/chrono-demise/Source/Menu/')
result=[]
for n in ['T_PauseRows','T_PauseType','T_PauseShade']:
 task=put(unreal.AssetImportTask(),filename=folder+n+'.png',destination_path='/Game/Pause',destination_name=n,automated=True,replace_existing=True,save=True)
 at.import_asset_tasks([task])
 tex=a.load_asset('/Game/Pause/'+n)
 put(tex,lod_group=unreal.TextureGroup.TEXTUREGROUP_UI,compression_settings=unreal.TextureCompressionSettings.TC_EDITOR_ICON,srgb=True,never_stream=True,filter=unreal.TextureFilter.TF_TRILINEAR,address_x=unreal.TextureAddress.TA_CLAMP,address_y=unreal.TextureAddress.TA_CLAMP)
 result.append((tex.get_name(),a.save_loaded_asset(tex,False)))
