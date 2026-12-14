"""Create fields before applying the three matching EventGraph exports in Unreal."""
import unreal
assets=unreal.EditorAssetLibrary
lib=unreal.BlueprintEditorLibrary
def prepare(name,fields):
    bp=assets.load_asset('/Game/'+name)
    current=set(map(str,lib.list_member_variable_names(bp)))
    for field,kind in fields.items():
        if field not in current:
            assert lib.add_member_variable(bp,field,lib.pin_type_from_text(kind)),field
    lib.compile_blueprint(bp)
    return bp.get_name()
[prepare('Pulse/BP_PulseRider',{'PulseIndex':'Integer'}),
 prepare('Raptors/BP_Velociraptor',{'AlertPending':'Boolean'}),
 prepare('Raptors/BP_RaptorPack',{'LastPulseIndex':'Integer','ChaseLimit':'Float (double-precision)'})]
