import math, unreal
a=unreal.EditorAssetLibrary
editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
assert not editor.get_game_world() and editor.get_editor_world().get_name()=='Lvl_RainMeadow'
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
existing={o.get_actor_label():o for o in actors.get_all_level_actors()}
def place(kind,label,x,y,z,yaw):
    cls=a.load_blueprint_class('/Game/Raptors/'+kind)
    position=unreal.Vector(x,y,z)
    rotation=unreal.Rotator(yaw=yaw)
    obj=existing.get(label)
    if obj is None:
        obj=actors.spawn_actor_from_class(cls,position,rotation)
        obj.set_actor_label(label)
        obj.set_folder_path('Gameplay/Raptors')
    else:
        assert obj.get_class()==cls
        obj.set_actor_location_and_rotation(position,rotation,False,True)
    return obj
report=[]
for title,x,y,angle,heights in [('East',2070,0,math.pi,[108,106,85]),('North',-400,2340,-1.05,[109,112,124])]:
    pack=place('BP_RaptorPack','Pack '+title,x,y,95,0)
    pack.modify()
    for key,value in [('Phase',angle),('Leash',1770.),('WakeRadius',940.)]:
        pack.set_editor_property(key,value)
    for (slot,r,t),z in zip([('Point',410,0),('LeftWing',566,-198),('RightWing',254,-198)],heights):
        c,s=math.cos(angle),math.sin(angle)
        member=place('BP_Velociraptor','Raptor '+title+' '+slot,x+c*r-s*t,y+s*r+c*t,z,math.degrees(angle)+90)
        pack.set_editor_property(slot,member)
        report.append([member.get_actor_label(),member.get_actor_location(),pack.get_editor_property(slot)==member])
    report.append([pack.get_actor_label(),pack.get_actor_location()])
actors.set_selected_level_actors([])
report
