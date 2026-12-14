"""Run as an async Unreal Editor Python script in a fresh Prehistoric Period Forest Clearing PIE session."""
import asyncio
import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gs = unreal.GameplayStatics
assert world and 'RainMeadow' in world.get_name()
rider = gs.get_player_character(world, 0)
def field(obj, name):
    return obj.get_editor_property(name)

def here(actor):
    return actor.get_actor_location()

def move(x, y):
    rider.set_actor_location(unreal.Vector(x, y, 210), False, True)

def health():
    return field(rider, 'RiderHealth')

async def wait_for(test, limit):
    start = gs.get_real_time_seconds(world)
    while not test():
        assert gs.get_real_time_seconds(world)-start < limit, 'Timed out waiting for gameplay'
        await asyncio.sleep(0)

actors = gs.get_all_actors_of_class(world, unreal.Actor)
packs = sorted([k for k in actors if k.get_name().startswith('BP_RaptorPack_C_')],
               key=lambda actor: -here(actor).x)
groups = [[field(k, role) for role in ('Point','LeftWing','RightWing')] for k in packs]
members = [r for group in groups for r in group]
assert len(packs)==2 and len(set(members))==6
assert all(r.get_name().startswith('BP_Velociraptor_C_') for r in members)
assert health()==100 and here(rider).length()<220
initial = [here(r) for r in members]
await asyncio.sleep(0.8)
assert all((here(r)-start).length()>25 for r,start in zip(members,initial))
assert all(not field(r,'Aggro') for r in members)

# Escape after the lunge starts, before contact.
move(1430,0)
await wait_for(lambda: any(field(r,'Biting') for r in groups[0]), 6)
assert all(field(r,'Aggro') for r in groups[0])
assert all(not field(r,'Aggro') for r in groups[1])
move(0,0)
await asyncio.sleep(1.1)
assert health()==100 and all(not field(r,'Aggro') for r in members)

# The second trio must engage independently. Confirm attacks reach the player.
move(-245,1560)
await wait_for(lambda: health()<100, 7)
assert all(field(r,'Aggro') for r in groups[1])
assert all(not field(r,'Aggro') for r in groups[0])
after_hit=health()
assert after_hit==92
for r in groups[1]:
    for expected in (30,15,0):
        gs.apply_damage(r,15,rider.get_controller(),rider,None)
        assert field(r,'Vitality')==expected
    assert field(r,'Down') and not r.get_actor_enable_collision()
await asyncio.sleep(1.2)
assert all(field(r.mesh.get_anim_instance(),'FallFrame')==1 for r in groups[1])
assert health()==after_hit
move(0,0)
await asyncio.sleep(0.25)
assert all(not field(pack,'Hunting') for pack in packs)
{'packs':len(packs), 'members':len(members), 'dodged':True, 'first_bite':100-after_hit,
 'defeated':sum(field(r,'Down') for r in members)}

