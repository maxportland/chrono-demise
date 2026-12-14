"""Run in Unreal Editor with meadow/editor_context.py before compiling the rider and water."""
mp=asset('MPC_Steps')
vectors=list(prop(mp,'vector_parameters'))
existing={str(prop(v,'parameter_name')) for v in vectors}
for i in range(5):
    name='Tremor'+str(i)
    if name not in existing:
        vectors.append(put(unreal.CollectionVectorParameter(),parameter_name=name,
                           default_value=unreal.LinearColor(0,0,-60,0)))
if len(vectors)!=len(existing):
    mp.modify()
    put(mp,vector_parameters=vectors)
    assert a.save_loaded_asset(mp,False)
rider=a.load_asset('/Game/Pulse/BP_PulseRider')
lib=unreal.BlueprintEditorLibrary
if 'TremorSlot' not in list(map(str,lib.list_member_variable_names(rider))):
    assert lib.add_member_variable(rider,'TremorSlot',lib.pin_type_from_text('Integer'))
    lib.compile_blueprint(rider)
    assert a.save_loaded_asset(rider,False)
result=[str(prop(v,'parameter_name')) for v in prop(mp,'vector_parameters')]
