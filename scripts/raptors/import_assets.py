import os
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
folder=os.path.expanduser('~/projects/chrono-demise/')
def imp(name,path,opt=None):
 t=put(unreal.AssetImportTask(),filename=folder+path,destination_path=base.rstrip('/'),destination_name=name,automated=True,replace_existing=False,save=True)
 if opt:
  put(t,options=opt,factory=unreal.FbxFactory())
 at.import_asset_tasks([t])
 return list(t.imported_object_paths)
def fbx(name,sk=None):
 K=unreal.FBXImportType
 typ=K.FBXIT_ANIMATION if sk else K.FBXIT_SKELETAL_MESH
 opt=put(unreal.FbxImportUI(),automated_import_should_detect_type=False,original_import_type=typ,mesh_type_to_import=typ,import_as_skeletal=True,import_mesh=not sk,import_animations=bool(sk),import_materials=False,import_textures=False,create_physics_asset=False)
 data=opt.anim_sequence_import_data if sk else opt.skeletal_mesh_import_data
 put(data,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False)
 if sk:put(opt,skeleton=sk)
 else:put(data,normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 sys=unreal.SystemLibrary;key='Interchange.FeatureFlags.Import.FBX'
 w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
 was=sys.get_console_variable_bool_value(key)
 try:
  if was:sys.execute_console_command(w,key+' 0')
  return imp(name,('Animations/Raptor/' if sk else 'Source/Raptor/')+name+'.fbx',opt)
 finally:
  if was:sys.execute_console_command(w,key+' 1')

out=[]
if not a.does_asset_exist(base+'SK_Raptor'):
 out.append(fbx('SK_Raptor'))
mesh=asset('SK_Raptor')
sk=prop(mesh,'skeleton')
for clip in ('Idle','Walk','Run','Bite','Fall'):
 name='A_Raptor_'+clip
 if not a.does_asset_exist(base+name):
  out.append(fbx(name,sk))
  await asyncio.sleep(0)
for suffix in ('BaseColor','ORM','Normal'):
 name='T_Raptor_'+suffix
 if not a.does_asset_exist(base+name):
  out.append(imp(name,'Source/Raptor/'+name+'.png'))
  await asyncio.sleep(0)
[out,mesh.get_bounds()]
