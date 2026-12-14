import unreal
a=unreal.EditorAssetLibrary
at=unreal.AssetToolsHelpers.get_asset_tools()
base='/Game/Pulse/'
def asset(name):return a.load_asset(base+name)
def prop(o,k):return o.get_editor_property(k)
def put(o,**props):
 for k,v in props.items():o.set_editor_property(k,v)
 return o
def cdo(path):return unreal.get_default_object(a.load_blueprint_class(path))
lib=unreal.BlueprintEditorLibrary
V=unreal.Vector
R=unreal.Rotator
bpath=base+"BP_PulseRider"
apath=base+"ABP_PulseRider"
hpath=base+"BP_PulseHUD"
s=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sl=unreal.SubobjectDataBlueprintFunctionLibrary
def handles(b):return {str(sl.get_variable_name(sl.get_data(i))):i for i in s.k2_gather_subobject_data_for_blueprint(b)}
def comp(b,h):return sl.get_object_for_blueprint(sl.get_data(h),b)
b=asset("BP_PulseRider")
n="PulseLight"
hs=handles(b)
if n not in hs:
    h,reason=s.add_new_subobject(put(unreal.AddNewSubobjectParams(),
        parent_handle=hs["CapsuleComponent"],new_class=unreal.PointLightComponent,
        blueprint_context=b,conform_transform_to_parent=True))
    if not s.rename_subobject(h,n):
        s.rename_subobject_member_variable(b,h,n)
    lib.compile_blueprint(b)
    hs=handles(b)
c=comp(b,hs[n])
c.modify()
put(c,visible=False,cast_shadows=False,intensity_units=unreal.LightUnits.CANDELAS,
    intensity=0.0,attenuation_radius=113.0,source_radius=4.0,
    light_color=unreal.Color(b=255,g=179,r=55,a=255),indirect_lighting_intensity=0.0,
    volumetric_scattering_intensity=0.0)
lib.compile_blueprint(b)
result=[a.save_loaded_asset(b,False),str(comp(b,handles(b)[n]))]
