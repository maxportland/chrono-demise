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
from pathlib import Path
fx='/Game/RainAudio'
if not a.does_directory_exist(fx):a.make_directory(fx)
src=Path.home() / 'projects/chrono-demise/Source/Sound'
tasks=[put(unreal.AssetImportTask(),filename=str(f),destination_path=fx,destination_name=f.stem,automated=True,replace_existing=True,save=True) for f in sorted(src.glob('S_*.wav'))]
at.import_asset_tasks(tasks)
result=[]
for t in tasks:
 k=prop(t,'destination_name')
 sw=a.load_asset(fx+'/'+k)
 assert sw,k
 sw.modify()
 put(sw,looping=k=='S_MeadowAir',compression_quality=90)
 a.save_loaded_asset(sw,False)
 result.append([k,prop(sw,'looping'),round(prop(sw,'duration'),3)])
