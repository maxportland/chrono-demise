import json
assert w.get_name()=='Lvl_RainMeadow'
F=unreal.InstancedFoliageActor
data=json.load(open(folder+'Field.json'))
def grow(n):
 solid=n in ('Fir','Spruce','Crag')
 mesh=asset('SM_'+n)
 if n in ('Fir','Spruce'):
  body=prop(mesh,'body_setup')
  geo=prop(body,'agg_geom')
  cap=put(unreal.KSphylElem(),center=V(0,0,310),radius=22.,length=792.)
  put(geo,sphyl_elems=[cap])
  put(body,agg_geom=geo)
  a.save_loaded_asset(mesh,False)
 elif n=='Crag':
  if not sm.get_convex_collision_count(mesh):sm.add_simple_collisions(mesh,unreal.ScriptCollisionShapeType.NDOP26)
  a.save_loaded_asset(mesh,False)
 ft=asset('FT_'+n) if a.does_asset_exist(base+'FT_'+n) else at.create_asset('FT_'+n,base.rstrip('/'),unreal.FoliageType_InstancedStaticMesh,unreal.FoliageType_InstancedStaticMeshFactory())
 if ft.mesh: F.remove_all_instances(w,ft)
 dist={'Tuft':3700,'Sward':7200,'Pebble':3050,'Lupine':3600,'Daisy':3250,'Rush':4700}.get(n,0)
 put(ft,mesh=mesh,cast_shadow=solid or n=='Rush',affect_distance_field_lighting=solid,cull_distance=unreal.Int32Interval(min=int(.83*dist),max=dist))
 if solid:
  bi=prop(ft,'body_instance')
  put(bi,collision_profile_name='BlockAll',collision_enabled=unreal.CollisionEnabled.QUERY_AND_PHYSICS)
  put(ft,body_instance=bi)
 a.save_loaded_asset(ft,False)
 trs=[unreal.Transform(location=[x*100,y*100,z*100],rotation=R(yaw=yaw),scale=[sx,sy,sz]) for x,y,z,yaw,sx,sy,sz in data[n]]
 F.add_instances_and_wait(w,ft,trs)
 return [n,len(trs)]
result=[grow(n) for n in data]
result.append(les.save_current_level())
