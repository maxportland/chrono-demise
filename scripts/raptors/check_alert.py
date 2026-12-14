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
# Isolate the alarm from proximity by keeping the player beyond both patrols.
def awake(group):
    return [field(r,'Aggro') for r in group]

async def escape():
    move(-1940,-1800)
    await wait_for(lambda: all(not field(k,'Hunting') for k in packs),2)
    assert all(field(k,'ChaseLimit')==0 for k in packs)
    move(0,0)
    await asyncio.sleep(.15)
    assert not any(field(k,'Hunting') for k in packs)

def shoot(r,amount=15):
    gs.apply_damage(r,amount,rider.get_controller(),rider,None)

assert all(rider.get_horizontal_distance_to(k)>field(k,'Leash') for k in packs)
# No change in response to damage from non-player actors.
gs.apply_damage(groups[1][0],1,None,groups[0][0],None)
await asyncio.sleep(.1)
assert not any(field(k,'Hunting') for k in packs)
checked=[]
for idx,group in enumerate(groups):
    for r in group:
        before=field(r,'Vitality')
        shoot(r)
        await wait_for(lambda: all(awake(group)),1.0)
        assert field(r,'Vitality') == before-15
        assert not any(awake(groups[1-idx]))
        assert field(packs[idx],'ChaseLimit')>0
        assert not field(r,'AlertPending')
        checked.append(r.get_name())
        await escape()

# If the first hit is lethal, both survivors still attack.
lead,left,right=groups[0]
shoot(lead,30)
await wait_for(lambda: all(awake([left,right])),1)
assert field(lead,'Down') and not field(lead,'Aggro')
assert not any(awake(groups[1]))
await escape()
# A defeated raptor cannot raise a fresh alarm.
shoot(lead)
await asyncio.sleep(.2)
assert not any(awake(groups[0]))
shoot(right)
shoot(left,45)
shoot(right)
await asyncio.sleep(.2)
assert all(field(r,'Down') for r in groups[0])
assert not field(packs[0],'Hunting') and not any(awake(groups[0]))
assert health()==100
{'targets':len(checked),'escape':True,'lethal_hit':True,'unrelated_damage':True,'no_survivors':True}
