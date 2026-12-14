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
b=a.load_asset(bpath)
def place(n,parent,mesh,material=None):
 hs=handles(b)
 if n not in hs:
  h,reason=s.add_new_subobject(put(unreal.AddNewSubobjectParams(),parent_handle=hs[parent],new_class=unreal.StaticMeshComponent,blueprint_context=b,conform_transform_to_parent=True))
  if not s.rename_subobject(h,n):s.rename_subobject_member_variable(b,h,n)
  lib.compile_blueprint(b)
  hs=handles(b)
 assert n in hs,hs.keys()
 c=comp(b,hs[n])
 c.modify()
 c.set_static_mesh(asset(mesh) if not mesh.startswith('/') else a.load_asset(mesh))
 c.set_collision_profile_name('NoCollision')
 put(c,cast_shadow=(n in ['PulseCaster','PulseDock']),generate_overlap_events=False,visible=False,relative_location=V(0,0,0),relative_rotation=R(),relative_scale3d=V(1.,1.,1.),can_ever_affect_navigation=False)
 if material:c.set_material(0,asset(material))
 return str(c.static_mesh.get_name())
result=[place('PulseCaster','Mesh','SM_SlickPulse'),place('PulseDock','Mesh','SM_SlickPulse')]
for n,m,mat in [('PulseTrail','SM_Beam','M_Ion'),('PulseCore','SM_Beam','M_Flare'),('PulseWave','SM_Wave','M_Ion'),('PulseFlash','/Engine/BasicShapes/Sphere','M_Flare'),('PulseBurst','/Engine/BasicShapes/Sphere','M_Ion')]:
 result.append(place(n,'CapsuleComponent',m,mat))
lib.compile_blueprint(b)
a.save_loaded_asset(b,False)
result.append(list(handles(b).keys()))
