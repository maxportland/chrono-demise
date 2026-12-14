"""Create the pack and individual character classes in the open Unreal Editor."""
import unreal
lib = unreal.BlueprintEditorLibrary
assets = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
base = '/Game/Raptors/'
def setup(name,parent,variables,editable=()):
    if assets.does_asset_exist(base+name):
        bp = assets.load_asset(base+name)
    else:
        factory = unreal.BlueprintFactory()
        factory.set_editor_property('parent_class',parent)
        bp = tools.create_asset(name,base.rstrip('/'),unreal.Blueprint,factory)
    current = set(map(str,lib.list_member_variable_names(bp)))
    for kind,names in variables.items():
        for field in names.split():
            if field not in current:
                assert lib.add_member_variable(bp,field,lib.pin_type_from_text(kind)), field
                if field in editable:
                    lib.set_blueprint_variable_instance_editable(bp,field,True)
    lib.compile_blueprint(bp)
    assets.save_loaded_asset(bp,False)
    return bp
number = 'Float (double-precision)'
pack = setup('BP_RaptorPack',unreal.Actor,{
    'Actor Object Reference':'Point LeftWing RightWing',
    'Boolean':'Hunting',
    number:'Phase Clock WakeRadius Leash',
    'Vector Structure':'Center Tangent'
},'Point LeftWing RightWing Phase WakeRadius Leash'.split())
raptor = setup('BP_Velociraptor',unreal.Character,{
    'Vector Structure':'Goal Travel',
    'Boolean':'Aggro Biting HasHit Down',
    number:'Flank Vitality BiteTime NextStrike DownTime'
})
[pack,raptor]
