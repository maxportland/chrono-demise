result=[]
sys=unreal.SystemLibrary
key='Interchange.FeatureFlags.Import.FBX'
was=sys.get_console_variable_bool_value(key)
try:
 if was:sys.execute_console_command(w,key+' 0')
 for n,screen in [('Tuft',.109),('Fir',.385),('Spruce',.34)]:
  mesh=asset('SM_'+n)
  if sm.get_lod_count(mesh)==1:
   assert sm.import_lod(mesh,1,folder+'SM_'+n+'_LOD1.fbx')==1
  sm.set_lod_material_slot(mesh,0,1,0)
  if len(prop(mesh,"static_materials"))>1:mesh.set_material(1,mesh.get_material(0))
  ok=sm.set_lod_screen_sizes(mesh,[1.,screen])
  a.save_loaded_asset(mesh,False)
  result.append([n,ok,str(sm.get_lod_screen_sizes(mesh)),mesh.get_num_sections(1),str(mesh.get_material(0))])
finally:
 if was:sys.execute_console_command(w,key+' 1')
