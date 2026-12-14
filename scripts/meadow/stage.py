assert w.get_name()=='Lvl_RainMeadow'
def spawn(kind,label,group,pos=(0.,0.,0.),pitch=0.,yaw=0.):
 obj=next((x for x in actors.get_all_level_actors() if x.get_actor_label()==label),None)
 if not obj:
  obj=actors.spawn_actor_from_class(kind,V(*pos),R(pitch=pitch,yaw=yaw))
  obj.set_actor_label(label)
  obj.set_folder_path(group)
 return obj
def static(name,label,group,solid=False):
 obj=spawn(unreal.StaticMeshActor,label,group)
 c=obj.static_mesh_component
 c.set_static_mesh(asset(name) if not name.startswith('/') else a.load_asset(name))
 c.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
 if not solid: c.set_cast_shadow(False)
 return obj
land=static('SM_Meadow','Meadow and shoreline','Terrain',True)
water=static('SM_Pools','Rain puddles','Terrain')
sky=static('/Engine/EngineSky/SM_SkySphere','Sky dome','Atmosphere')
sky.set_actor_scale3d(V(400,400,400))
sky.static_mesh_component.set_material(0,a.load_asset('/Engine/EngineSky/M_SimpleSkyDome'))
sun=spawn(unreal.DirectionalLight,'Afternoon sun','Atmosphere',(0,0,1100),-32.5,-113)
lc=sun.root_component
lc.set_mobility(unreal.ComponentMobility.MOVABLE)
put(lc,atmosphere_sun_light=True,intensity=5.8,light_color=unreal.Color(255,242,218,255),light_source_angle=1.6)
atm=spawn(unreal.SkyAtmosphere,'Clear air','Atmosphere',(0,0,840))
clouds=spawn(unreal.VolumetricCloud,'Drifting clouds','Atmosphere',(0,0,980))
put(clouds.root_component,material=a.load_asset('/Engine/EngineSky/VolumetricClouds/m_SimpleVolumetricCloud_Inst'))
amb=spawn(unreal.SkyLight,'Skylight','Atmosphere',(0,0,750)).root_component
amb.set_mobility(unreal.ComponentMobility.MOVABLE)
put(amb,real_time_capture=False,intensity=1.86)
fog=spawn(unreal.ExponentialHeightFog,'Valley haze','Atmosphere',(0,0,0)).root_component
put(fog,fog_density=.034,fog_height_falloff=.14,start_distance=810.)
start=spawn(unreal.PlayerStart,'Meadow start','Gameplay',(0.,0.,190.))
put(w.get_world_settings(),default_game_mode=a.load_blueprint_class('/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode'))
put(land.root_component,can_ever_affect_navigation=False)
pp=spawn(unreal.PostProcessVolume,'Meadow exposure','Atmosphere',(-100,0,660))
settings=prop(pp,'settings')
put(settings,override_auto_exposure_bias=True,auto_exposure_bias=-.32,override_bloom_intensity=True,bloom_intensity=.18,override_motion_blur_amount=True,motion_blur_amount=.12,override_vignette_intensity=True,vignette_intensity=.34)
put(pp,unbound=True,settings=settings)
spawn(a.load_blueprint_class(base+'BP_PuddleRipples'),'Footstep ripples','Gameplay',(0,0,35))
actors.set_selected_level_actors([])
u.set_level_viewport_camera_info(V(-812,-205,458),R(pitch=-16,yaw=12))
result=[les.save_current_level(),[i.get_actor_label() for i in actors.get_all_level_actors()]]
