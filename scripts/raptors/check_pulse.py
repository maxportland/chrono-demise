"""Exercise a near miss on foot using Enhanced Input in fresh Prehistoric Period Forest Clearing PIE."""
import asyncio
import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gs = unreal.GameplayStatics
assert world and 'RainMeadow' in world.get_name()
player = gs.get_player_character(world, 0)
controller = player.get_controller()
camera = player.get_component_by_class(unreal.CameraComponent)
local = next(x for x in unreal.ObjectIterator(unreal.LocalPlayer)
             if x.get_path_name().startswith('/Engine/Transient.'))
inputs = unreal.get_local_player_subsystem(local, unreal.EnhancedInputLocalPlayerSubsystem)
toggle = unreal.load_asset('/Game/Pulse/IA_TogglePulse')
fire = unreal.load_asset('/Game/Pulse/IA_FirePulse')
dismount = unreal.load_asset('/Game/Mount/IA_Mount')

def press(action):
    inputs.inject_input_vector_for_action(action, unreal.Vector(1, 0, 0), [], [])

def field(actor, name):
    return actor.get_editor_property(name)

actors = gs.get_all_actors_of_class(world, unreal.Actor)
east, north = sorted((k for k in actors if k.get_name().startswith('BP_RaptorPack_C_')),
                     key=lambda k: -k.get_actor_location().x)
group = [field(north, role) for role in ('Point', 'LeftWing', 'RightWing')]
leader = group[0]

async def shoot_above_leader():
    start = gs.get_time_seconds(world)
    while gs.get_time_seconds(world) - start < 1.18:
        target = leader.get_actor_location() + unreal.Vector(0, 0, 83) + leader.get_velocity() * .03
        look = unreal.MathLibrary.find_look_at_rotation(camera.get_world_location(), target)
        # Match the pitch offset of the over-the-shoulder game camera.
        controller.set_control_rotation(unreal.Rotator(pitch=look.pitch + 12.75, yaw=look.yaw))
        await asyncio.sleep(0)
    press(fire)
    await asyncio.sleep(.15)
    return unreal.MathLibrary.get_point_distance_to_segment(
        leader.get_actor_location(), field(player, 'RayStart'), field(player, 'RayEnd'))

assert player.get_actor_location().length() < 220
press(dismount)
await asyncio.sleep(3.9)
assert field(player, 'OnFoot')
press(toggle)
controller.set_control_rotation(unreal.Rotator(pitch=15, yaw=-61))
await asyncio.sleep(.83)
# A stray shot and a shot blocked by the T-rex must leave both packs on patrol.
press(fire)
await asyncio.sleep(.22)
assert field(player, 'PulseIndex') == 1
assert not any(field(k, 'Hunting') for k in (east, north))
obstructed = await shoot_above_leader()
assert field(player, 'PulseIndex') == 2 and obstructed > 100
assert not any(field(k, 'Hunting') for k in (east, north))

# Step clear of the parked T-rex and fire over the leader from beyond the leash.
player.set_actor_location(unreal.Vector(405, -300, 171), False, True)
assert player.get_horizontal_distance_to(north) > field(north, 'Leash')
miss = await shoot_above_leader()
assert field(player, 'PulseIndex') == 3 and miss <= 100
assert all(field(r, 'Vitality') == 45 and field(r, 'Aggro') for r in group)
assert field(north, 'Hunting') and not field(east, 'Hunting')
biting = set()
start = gs.get_time_seconds(world)
while len(biting) < 3 or field(player, 'RiderHealth') == 100:
    assert gs.get_time_seconds(world) - start < 14, 'Expected all three raptors to attack'
    assert not field(east, 'Hunting')
    biting.update(r.get_name() for r in group if field(r, 'Biting'))
    await asyncio.sleep(0)
{'near_miss_cm': round(miss), 'attackers': len(biting), 'health': field(player, 'RiderHealth')}
