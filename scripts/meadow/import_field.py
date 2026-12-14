import glob,os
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
 for path in sorted(glob.glob(folder+'T_*.jpg')):
  n=os.path.basename(path)[:-4]
  if 'Turf' in n:continue
  if not a.does_asset_exist(base+n):out.append(imp(n,n+'.jpg'))
  t=asset(n)
  if n.endswith(('_Mask','_Normal')):
   mode=unreal.TextureCompressionSettings.TC_NORMALMAP if n.endswith('_Normal') else unreal.TextureCompressionSettings.TC_MASKS
   if prop(t,'srgb') or prop(t,'compression_settings')!=mode:
    put(t,srgb=False,compression_settings=mode)
    a.save_loaded_asset(t,False)
 return out
result=load_all()
m=asset('SM_Meadow')
sm.set_collision_complexity(m,unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
a.save_loaded_asset(m,False)
