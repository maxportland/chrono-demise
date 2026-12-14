"""Run in a fresh Prehistoric Period Forest Clearing PIE session with the asynchronous Unreal Python tool."""
import asyncio
import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
gs = unreal.GameplayStatics
assert world and 'RainMeadow' in world.get_name()
rider = gs.get_player_character(world, 0)
raptor = min((actor for actor in gs.get_all_actors_of_class(world, unreal.Actor)
              if actor.get_name().startswith('BP_Velociraptor_C_')),
             key=lambda actor: actor.get_distance_to(rider))
anim = raptor.mesh.get_anim_instance()
state = raptor.get_editor_property
pose = anim.get_editor_property
assert state("Vitality") == 45
sides, voices = [], []
for health in (30, 15, 0):
    gs.apply_damage(raptor, 15, rider.get_controller(), rider, None)
    assert state("Vitality") == health and not state("Biting")
    await asyncio.sleep(0.1)
    assert 0 < state("RecoilLeft") < 0.4 and pose("KickAlpha") > 0
    if health:
        sides.append(pose("KickSide"))
        voices.append(state("HitTake"))
    await asyncio.sleep(0.43)
    assert state("RecoilLeft") == 0 and pose("KickAlpha") == 0

assert set(sides) == {0, 1}
assert len(set(voices)) == 2 and set(voices) <= {1, 2, 3}
assert state("Down") and not raptor.get_actor_enable_collision()
gs.apply_damage(raptor, 15, rider.get_controller(), rider, None)
assert state("Vitality") == 0 and state("RecoilLeft") == 0
await asyncio.sleep(0.66)
assert pose("FallFrame") == 1
{"flinch_sides": sides, "hit_sounds": voices, "fall_complete": True}
