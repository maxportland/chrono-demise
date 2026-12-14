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


from pathlib import Path
lib=unreal.BlueprintEditorLibrary
sk=asset('SK_Raptor_Skeleton')
for name in ['A_Raptor_HitL','A_Raptor_HitR']:
 if not a.does_asset_exist(base+name):
  assert fbx(name,sk)
 a.save_loaded_asset(asset(name),False)
a.save_loaded_asset(sk)
def attenuation(name,radius,outer):
 path=base+'Audio/'
 setting=(asset('Audio/'+name) if a.does_asset_exist(path+name) else
          at.create_asset(name,path.rstrip('/'),unreal.SoundAttenuation,unreal.SoundAttenuationFactory()))
 spec=prop(setting,'attenuation')
 put(spec,attenuate=True,spatialize=True,attenuation_shape=unreal.AttenuationShape.SPHERE,
     attenuation_shape_extents=unreal.Vector(radius,0,0),falloff_distance=outer-radius,
     distance_algorithm=unreal.AttenuationDistanceModel.LINEAR)
 put(setting,attenuation=spec)
 a.save_loaded_asset(setting,False)
 return setting
steps=attenuation('ATT_Claws',430.,1480.)
voice=attenuation('ATT_Pack',765.,2590.)
impact=attenuation('ATT_Strike',875.,3550.)
tasks=[]
for path in sorted((Path(folder)/'Source/Raptor/Audio').glob('S_Raptor*.wav')):
 tasks.append(put(unreal.AssetImportTask(),filename=str(path),destination_name=path.stem,
     destination_path=base+'Audio',automated=True,replace_existing=True,save=True))
at.import_asset_tasks(tasks)
log=[]
for job in tasks:
 name=prop(job,'destination_name')
 snd=asset('Audio/'+name)
 assert snd and prop(snd,'num_channels')==1
 snd.modify()
 group=steps if 'Step' in name else impact if 'Hit' in name or 'Fall' in name else voice
 put(snd,looping=False,attenuation_settings=group,loading_behavior=unreal.SoundWaveLoadingBehavior.FORCE_INLINE)
 snd.set_sound_asset_compression_type(unreal.SoundAssetCompressionType.PCM)
 a.save_loaded_asset(snd,False)
 log.append([name,round(prop(snd,'duration'),2)])
[log,prop(asset('A_Raptor_HitL'),'sequence_length'),prop(asset('A_Raptor_HitR'),'sequence_length')]
