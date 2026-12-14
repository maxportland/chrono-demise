"""Run in fresh Prehistoric Period Forest Clearing PIE through the asynchronous Unreal Python tool."""
import unreal, asyncio
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gs=unreal.GameplayStatics
p=gs.get_player_character(w,0)
a=unreal.EditorAssetLibrary
def query(n):return sorted((x for x in gs.get_all_actors_of_class(w,unreal.Actor) if x.get_name().startswith(n+'_C_')),key=lambda x:x.get_name())
packs=query('BP_RaptorPack')
rs=query('BP_Velociraptor')
V=unreal.Vector
def get(o,k):return o.get_editor_property(k)
def pos(o):return [round(x) for x in o.get_actor_location().to_tuple()]

pc=p.get_controller()
cam=p.get_component_by_class(unreal.CameraComponent)
lp=next(x for x in unreal.ObjectIterator(unreal.LocalPlayer) if x.get_path_name().startswith('/Engine/Transient.'))
inputs=unreal.get_local_player_subsystem(lp,unreal.EnhancedInputLocalPlayerSubsystem)
draw=unreal.load_asset('/Game/Pulse/IA_TogglePulse')
fire=unreal.load_asset('/Game/Pulse/IA_FirePulse')
def action(x):
 inputs.inject_input_vector_for_action(x,V(1,0,0),[],[])
mount=unreal.load_asset('/Game/Mount/IA_Mount')
sprint=unreal.load_asset('/Game/Input/Actions/IA_Sprint')
jump=unreal.load_asset('/Game/Input/Actions/IA_Jump')
async def travel(vec,seconds,run=False):
 t=gs.get_time_seconds(w)
 while gs.get_time_seconds(w)-t<seconds:
  if run:action(sprint)
  p.add_movement_input(vec,1,True)
  await asyncio.sleep(0)

def on_foot():return get(p,'OnFoot')
def busy():return get(p,'Transferring')
def parked():return query('BP_WaitingRex')
async def wait(test,limit=6.25):
    start=gs.get_real_time_seconds(w)
    while not test():
        assert gs.get_real_time_seconds(w)-start<limit,'state timeout'
        await asyncio.sleep(0)
async def remount():
    action(mount)
    await wait(busy)
    await wait(lambda:not busy())
    assert not on_foot() and not parked()
    assert get(get(p,"CameraBoom"),"use_pawn_control_rotation")
    assert p.mesh.get_skinned_asset().get_name()=='SK_MountedRex'
    assert abs(p.capsule_component.get_scaled_capsule_radius()-78)<.01
    assert p.character_movement.max_walk_speed==155
assert not on_foot() and not parked()
gs.apply_damage(p,8,None,None,None)
hp=get(p,'RiderHealth')
assert hp==92
origin=p.get_actor_location()
action(mount)
await wait(busy)
await asyncio.sleep(.38)
action(mount)
action(jump)
assert not p.character_movement.is_falling()
await wait(lambda:not busy())
assert len(parked())==1 and on_foot()
assert p.mesh.get_skinned_asset().get_name()=='SK_FieldSlick'
assert get(p,'CanBoard') and get(p,'RiderHealth')==hp
assert p.character_movement.max_walk_speed==164
await travel(V(1,0,0),1.23)
assert p.get_velocity().length()>140
await travel(V(1,0,0),.57,True)
assert p.get_velocity().length()>313
action(jump)
await wait(p.character_movement.is_falling)
action(mount)
await wait(lambda:not p.character_movement.is_falling())
assert not busy() and on_foot()
action(mount)
await asyncio.sleep(.15)
assert not busy() and not get(p,'CanBoard') and on_foot()
assert (parked()[0].get_actor_location()-origin).length()<1
action(draw)
await asyncio.sleep(.65)
action(fire)
await asyncio.sleep(.07)
assert get(p,'ShotRemaining')>0
action(draw)
await asyncio.sleep(.65)
# Move to the opposite side and verify that the other animation is used.
p.set_actor_location(origin+V(32,212,7),False,True)
await wait(lambda: get(p,'CanBoard') and not p.character_movement.is_falling())
await remount()
assert get(p,'Starboard') and (p.get_actor_location()-origin).length()<4
assert get(p,'RiderHealth')==hp
# Reuse two test enemies as blockers, isolated to this PIE world.
for r,y in zip(rs[:2],(-146,146)):
    r.set_actor_tick_enabled(False)
    r.character_movement.disable_movement()
    r.set_actor_location(origin+V(32,y,-64),False,True)
await asyncio.sleep(.12)
action(mount)
await asyncio.sleep(.18)
assert not busy() and not on_foot() and not parked()
rs[1].set_actor_location(origin+V(865,1634,0),False,True)
action(mount)
await wait(busy)
assert get(p,'Starboard')
await wait(lambda:not busy())
assert on_foot() and len(parked())==1
await remount()
assert get(p,'RiderHealth')==hp
{'on_foot_walk_sprint_jump':True,'range_and_airborne_checks':True,'pistol':True,
 'blocked_both_sides':True,'alternate_side':True,'remounts':2,'health_preserved':hp}
