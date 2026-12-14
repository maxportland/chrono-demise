"""Unreal Python context for the individual Meadow editor passes in this folder."""
import os
import unreal
a=unreal.EditorAssetLibrary
at=unreal.AssetToolsHelpers.get_asset_tools()
base='/Game/Meadow/'
def asset(name):return a.load_asset(base+name)
def prop(o,k):return o.get_editor_property(k)
def put(o,**props):
 for k,v in props.items():o.set_editor_property(k,v)
 return o
def cdo(path):return unreal.get_default_object(a.load_blueprint_class(path))
u=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
g=u.get_game_world()
w=None if g else u.get_editor_world()
p=unreal.GameplayStatics.get_player_character(g,0) if g else None
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sm=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
V=unreal.Vector
R=unreal.Rotator
folder=os.path.expanduser('~/projects/chrono-demise/Source/Meadow/')

assert w and w.get_path_name()=='/Game/Meadow/Lvl_RainMeadow.Lvl_RainMeadow', 'Open Prehistoric Period Forest Clearing (Lvl_RainMeadow) in the editor and stop Play before running an editor pass.'
