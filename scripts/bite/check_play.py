"""Run via async Unreal Python in a fresh RainMeadow PIE. End PIE after the test."""
import asyncio
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
assert world and 'UEDPIE_' in world.get_path_name() and 'RainMeadow' in world.get_name()
gs = u.GameplayStatics
p = gs.get_player_character(world, 0)
V = u.Vector
local = next(o for o in u.ObjectIterator(u.LocalPlayer) if o.get_path_name().startswith('/Engine/Transient.'))
inputs = u.get_local_player_subsystem(local, u.EnhancedInputLocalPlayerSubsystem)
attack = u.load_asset('/Game/Pulse/IA_FirePulse')
draw = u.load_asset('/Game/Pulse/IA_TogglePulse')
mount = u.load_asset('/Game/Mount/IA_Mount')

def press(action=attack):
    inputs.inject_input_vector_for_action(action, V(1,0,0), [], [])

def prop(name, actor=p):
    return actor.get_editor_property(name)

def left():
    return prop('RexBiteRemaining')

def anim():
    return prop('RexBiteTime',p.mesh.get_anim_instance())

def now():
    return gs.get_time_seconds(world)

async def wait(predicate, timeout=2.0):
    start = gs.get_real_time_seconds(world)
    while not predicate():
        assert gs.get_real_time_seconds(world)-start < timeout, (left(),anim(),prop('OnFoot'))
        await asyncio.sleep(0)

async def advance(seconds):
    start = now()
    await wait(lambda: now()-start>=seconds, seconds+2)

def place(actor,x,y=0):
    pos = p.get_actor_location()+p.get_actor_forward_vector()*x+p.get_actor_right_vector()*y
    actor.set_actor_location(pos-V(0,0,65), False, True)

assert not prop('OnFoot') and not prop('PulseDrawn') and prop('PulseIndex') == 0
actors = gs.get_all_actors_of_class(world,u.Actor)
raptors = [o for o in actors if o.get_name().startswith('BP_Velociraptor_C_')]
assert len(raptors)==6
# Fix the targets in place. Damage still runs through the actual raptor Blueprints.
for o in actors:
    if o in raptors or o.get_name().startswith('BP_RaptorPack_C_'):
        o.set_actor_tick_enabled(False)
for o in raptors:
    o.character_movement.disable_movement()
near,far,side,behind,distant,other = raptors
place(near,156)
place(far,255)
place(side,0,140)
place(behind,-155)
place(distant,410)
def hp(o):
    return prop('Vitality',o)
rest_z = p.mesh.get_socket_location('jaw').z
press()
await wait(lambda: left()>0)
await wait(lambda: anim()>.17)
assert .1<anim()<.31 and hp(near)==45
press()   # A second press during windup must not restart the clock.
await wait(lambda: hp(near)<45)
contact = anim()
assert .325<=contact<.41 and hp(near)==15, (contact,hp(near))
await advance(.04)
drop = rest_z-p.mesh.get_socket_location('jaw').z
assert drop>75, drop
assert prop('AlertPending',near) and not prop('Biting',near)
await wait(lambda: left()==0)
assert hp(near)==15 and anim()==0 and all(hp(o)==45 for o in raptors[1:])
assert not prop('PulseHeld') and not prop('PulseQueued') and prop('PulseIndex')==0
# Hold across recovery. A new bite requires a new Started event.
start = now()
while now()-start<1.08:
    press()
    await asyncio.sleep(0)
assert prop('Down',near) and hp(far)==45 and left()==0
await advance(.09)
# Move out of range between input and contact.
press()
await advance(.14)
place(far,450,150)
await advance(.8)
assert left()==0 and all(hp(o)==45 for o in raptors[1:])
# Use a temporary blocker in the PIE copy of the scene only.
pool = next(a for a in gs.get_all_actors_of_class(world,u.StaticMeshActor)
            if a.static_mesh_component.static_mesh.get_name()=='SM_Pools')
block = pool.static_mesh_component
block.set_mobility(u.ComponentMobility.MOVABLE)
block.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'))
block.set_collision_profile_name('BlockAll')
pool.set_actor_scale3d(V(.15,2.,3.))
place(pool,122)
place(far,232)
press()
await advance(.85)
assert hp(far)==45
pool.set_actor_enable_collision(False)
press()
await advance(.48)
assert hp(far)==15 and all(hp(o)==45 for o in raptors[2:])
await advance(.42)
# Drawing still queues a shot. Stowing cannot turn a held trigger into a bite.
press(draw)
await advance(.08)
press()
await advance(.56)
assert prop('PulseDrawn') and prop('PulseIndex')==1 and left()==0
press(draw)
await advance(.08)
press()
await advance(.53)
assert not prop('PulseDrawn') and left()==0 and prop('PulseIndex')==1
for i,o in enumerate(raptors):
    place(o,1100,160*i)
press()
await wait(lambda: left()>0)
press(mount)
await wait(lambda: prop('Transferring'))
await advance(.07)
assert left()==0
press()
await advance(.15)
assert left()==0
await wait(lambda: not prop('Transferring'),5)
assert prop('OnFoot')
press()
await advance(.2)
assert left()==0 and prop('PulseIndex')==1
press(mount)
await wait(lambda: prop('Transferring'))
press()
await advance(.23)
assert left()==0
await wait(lambda: not prop('Transferring'),6)
assert not prop('OnFoot')
press()
await advance(.18)
assert left()>0 and anim()>0
{'contact_seconds': contact, 'jaw_drop_cm':drop, 'damage':30, 'held_once':True,
 'side_rear_range_cover':True, 'fire_while_drawing':True, 'foot_and_transfer':True, 'remount':True}
