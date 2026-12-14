import glob, os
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
folder=os.path.expanduser('~/projects/chrono-demise/Source/Pulse/')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def imp(name,path,opt=None):
 t=put(unreal.AssetImportTask(),filename=folder+path,destination_path=base.rstrip('/'),destination_name=name,automated=True,replace_existing=False,save=True)
 if opt:
  put(t,options=opt,factory=unreal.FbxFactory())
 at.import_asset_tasks([t])
 return list(t.imported_object_paths)
def load_mesh(name):
 typ=unreal.FBXImportType.FBXIT_STATIC_MESH
 opts=put(unreal.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=typ,mesh_type_to_import=typ,import_as_skeletal=False,import_mesh=True,import_animations=False,import_materials=False,import_textures=False)
 put(opts.static_mesh_import_data,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False,combine_meshes=True,generate_lightmap_u_vs=False,auto_generate_collision=False,build_nanite=False,vertex_color_import_option=unreal.VertexColorImportOption.REPLACE,normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 return imp(name,name+'.fbx',opts)
def load_all():
 sys=unreal.SystemLibrary
 key='Interchange.FeatureFlags.Import.FBX'
 was=sys.get_console_variable_bool_value(key)
 out=[]
 try:
  if was:sys.execute_console_command(w,key+' 0')
  for path in sorted(glob.glob(folder+'SM_*.fbx')):
   n=os.path.basename(path)[:-4]
   if "_LOD" in n:continue
   if not a.does_asset_exist(base+n):out.append(load_mesh(n))
 finally:
  if was:sys.execute_console_command(w,key+' 1')
 for path in sorted(glob.glob(folder+'T_*.png')):
  n=os.path.basename(path)[:-4]
  if 'Turf' in n:continue
  if not a.does_asset_exist(base+n):out.append(imp(n,n+'.png'))
  t=asset(n)
  if n.endswith(('_Mask','_Normal')):
   mode=unreal.TextureCompressionSettings.TC_NORMALMAP if n.endswith('_Normal') else unreal.TextureCompressionSettings.TC_MASKS
   if prop(t,'srgb') or prop(t,'compression_settings')!=mode:
    put(t,srgb=False,compression_settings=mode)
    a.save_loaded_asset(t,False)
 return out
result=load_all()

for n in ['S_Pulse','S_Pulse2','S_Pulse3','S_Stow','S_Draw']:
 if not a.does_asset_exist(base+n):result.append(imp(n,n+'.wav'))
result+=[str(asset(n).get_bounds()) for n in ['SM_Beam','SM_Wave','SM_SlickPulse']]
