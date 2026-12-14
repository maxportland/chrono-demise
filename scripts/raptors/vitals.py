import unreal
a=unreal.EditorAssetLibrary
lib=unreal.BlueprintEditorLibrary
rider=a.load_asset('/Game/Pulse/BP_PulseRider')
names=set(map(str,lib.list_member_variable_names(rider)))
for field in ('RiderHealth','LastBite'):
    if field not in names:
        assert lib.add_member_variable(rider,field,lib.pin_type_from_text('Float (double-precision)'))
lib.compile_blueprint(rider)
list(map(str,lib.list_member_variable_names(rider)))[:10]
