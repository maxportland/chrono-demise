"""Run in a fresh RainMeadow PIE with async Unreal Python. End play after the test."""
import asyncio
import unreal as u

world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
assert world and 'UEDPIE_' in world.get_path_name() and 'RainMeadow' in world.get_name()
gs = u.GameplayStatics
rider = gs.get_player_character(world,0)
pc = rider.get_controller()
local = next(o for o in u.ObjectIterator(u.LocalPlayer) if o.get_path_name().startswith('/Engine/Transient.'))
inputs = u.get_local_player_subsystem(local,u.EnhancedInputLocalPlayerSubsystem)
attack = u.load_asset('/Game/Pulse/IA_FirePulse')
draw = u.load_asset('/Game/Pulse/IA_TogglePulse')
blood = 'NS_BiteBlood'
strike = 'NS_RaptorStrike'
pack = next(o for o in gs.get_all_actors_of_class(world,u.Actor) if o.get_name().startswith('BP_RaptorPack_C_'))
pack.set_actor_tick_enabled(False)
first, second = [pack.get_editor_property(key) for key in ('Point','LeftWing')]
for enemy in (first,second):
    enemy.character_movement.disable_movement()

def place(enemy,distance):
    enemy.set_actor_location(rider.get_actor_location()+u.Vector(distance,0,-65),False,True)

def press(action=attack):
    inputs.inject_input_vector_for_action(action,u.Vector(1,0,0),[],[])

def active():
    return [c.get_asset().get_name() for c in u.ObjectIterator(u.NiagaraComponent)
            if c.get_path_name().startswith(world.get_path_name()) and c.is_active() and c.get_asset()
            and c.get_asset().get_name() in (blood,strike)]

def hp(enemy):
    return enemy.get_editor_property('Vitality')

def glow(enemy):
    return enemy.mesh.get_material(0).get_scalar_parameter_value('StrikeGlow')

async def wait(condition, limit=2.):
    start = gs.get_real_time_seconds(world)
    while not condition():
        assert gs.get_real_time_seconds(world)-start<limit, (hp(first),hp(second),active())
        await asyncio.sleep(0)

# A miss has no impact effect, even during the clamp.
press()
await wait(lambda: rider.get_editor_property('RexBiteRemaining')>0)
while rider.get_editor_property('RexBiteRemaining')>0:
    assert not active()
    await asyncio.sleep(0)

# Test normal and lethal bites, including the recoil tick and pooled system cleanup.
for before in (45,15):
    place(first,200)
    press()
    await wait(lambda: hp(first)<before)
    assert hp(first)==before-30 and first.get_editor_property('BiteImpact')
    assert active()==[blood] and glow(first)==0
    await asyncio.sleep(.085)
    assert glow(first)==0 and active()==[blood]
    await wait(lambda: not active() and rider.get_editor_property('RexBiteRemaining')==0)
assert first.get_editor_property('Down') and rider.get_editor_property('PulseIndex')==0

# Aim an actual shot, then land a bite on the same raptor.
place(second,585)
camera = rider.get_component_by_class(u.CameraComponent)
press(draw)
start = gs.get_time_seconds(world)
while gs.get_time_seconds(world)-start<.95:
    look = u.MathLibrary.find_look_at_rotation(camera.get_world_location(),second.get_actor_location())
    pc.set_control_rotation(u.Rotator(pitch=look.pitch+12.75,yaw=look.yaw))
    await asyncio.sleep(0)
press()
await wait(lambda: hp(second)<45)
assert hp(second)==30 and rider.get_editor_property('PulseIndex')==1
assert active()==[strike] and glow(second)>0 and not second.get_editor_property('BiteImpact')
press(draw)
await wait(lambda: not active() and rider.get_editor_property('DrawPhase')==0)
second.set_actor_location(rider.get_actor_location()+rider.get_actor_forward_vector()*185-u.Vector(0,0,65), False, True)
press()
await wait(lambda: second.get_editor_property('Down'))
assert active()==[blood] and glow(second)==0 and second.get_editor_property('BiteImpact')
await wait(lambda: not active())
{'miss_clear':True, 'first_and_lethal_bite':blood, 'shot':strike, 'bite_after_shot':blood, 'cleanup':True}
