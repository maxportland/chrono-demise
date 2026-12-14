mel=unreal.MaterialEditingLibrary
class Surface:
 def __init__(self,name,twosided=False,cutout=0,up=False):
  self.n='M_'+name
  if a.does_asset_exist(base+self.n):
   self.m=asset(self.n)
   mel.delete_all_material_expressions(self.m)
  else:self.m=at.create_asset(self.n,base.rstrip('/'),unreal.Material,unreal.MaterialFactoryNew())
  put(self.m,two_sided=twosided,tangent_space_normal=not up,blend_mode=unreal.BlendMode.BLEND_MASKED if cutout else unreal.BlendMode.BLEND_OPAQUE,opacity_mask_clip_value=cutout or .333)
  self.row=[-540,-480]
  self.cache={}
 def node(self,kind,column=0,**kw):
  n=mel.create_material_expression(self.m,getattr(unreal,'MaterialExpression'+kind),[-1250,-555][column],self.row[column])
  self.row[column]+=300 if kind in ['TextureSample','Custom'] else 176
  return put(n,**kw)
 def src(self,key):
  if key not in self.cache:
   if key.startswith('T_'):
    st=unreal.MaterialSamplerType
    mode=st.SAMPLERTYPE_NORMAL if key.endswith('_Normal') else st.SAMPLERTYPE_MASKS if key.endswith('_Mask') else st.SAMPLERTYPE_COLOR
    self.cache[key]=self.node('TextureSample',texture=asset(key),sampler_type=mode)
   else:self.cache[key]=self.node(key)
  return self.cache[key]
 def connect(self,channel,expr):
  if isinstance(expr,str):expr=self.src(expr)
  if type(expr)==float:expr=self.node('Constant',1,r=expr)
  if not mel.connect_material_property(expr,'',getattr(unreal.MaterialProperty,'MP_'+channel)):raise RuntimeError(channel)
  return expr
 def calc(self,channel,description,source,**args):
  out=unreal.CustomMaterialOutputType
  scalar=channel in ['OPACITY_MASK','ROUGHNESS','SPECULAR','METALLIC']
  e=self.node('Custom',1,description=description,code=source,output_type=out.CMOT_FLOAT1 if scalar else out.CMOT_FLOAT3,inputs=[put(unreal.CustomInput(),input_name=k) for k in args])
  for k,v in args.items():
   if isinstance(v,str):v=self.src(v)
   if not mel.connect_material_expressions(v,'',e,k):raise RuntimeError('wire '+k)
  return self.connect(channel,e)
 def finish(self,*names):
  mel.recompile_material(self.m)
  a.save_loaded_asset(self.m,False)
  for name in names:
   mesh=asset('SM_'+name)
   if mesh.get_material(0)!=self.m:
    mesh.set_material(0,self.m)
    a.save_loaded_asset(mesh,False)
  return self.n

def terrain():
 m=Surface('Meadow')
 m.calc('BASE_COLOR','Meadow, wet bank and distant stone',"""
float3 sod=Lawn * lerp(float3(.14,.46,.18),float3(.51,1.04,.33),Tint.g);
float3 soil=Earth * lerp(float3(.76,.67,.55),float3(.36,.34,.33),saturate(1.-P.z*.1));
float3 stone=Rock * float3(.30,.34,.41);
float frost=smoothstep(7900.,11800.,P.z+(Rock.r-.35)*2300.);
return lerp(lerp(sod,soil,Tint.r),lerp(stone, float3(.66,.73,.8),frost),Tint.b);""",Tint='VertexColor',Lawn='T_Leaf',Earth='T_Loam',Rock='T_Rock',P='WorldPosition')
 m.calc('NORMAL','Blend surface relief','return normalize(lerp(lerp(A,B,Tint.r),C,Tint.b)*float3(.76,.76,1.));',Tint='VertexColor',A='T_Leaf_Normal',B='T_Loam_Normal',C='T_Rock_Normal')
 m.calc('ROUGHNESS','Wet soil','return .88-.59*Tint.r;',Tint='VertexColor')
 return m.finish('Meadow')
def pools():
 # Prehistoric Period Forest Clearing uses one opaque surface for the complete field. No scene color copy.
 m=Surface('Rainwater',up=True)
 out=unreal.CustomMaterialOutputType
 sampler=unreal.MaterialSamplerType
 def custom(title,code,kind=out.CMOT_FLOAT2,**args):
  n=m.node("Custom",1,description=title,code=code,output_type=kind,
           inputs=[put(unreal.CustomInput(),input_name=k) for k in args])
  for k,v in args.items():
   if isinstance(v,str):v=m.src(v)
   assert mel.connect_material_expressions(v,'',n,k),k
  return n
 def texture(name,coords,mode):
  n=m.node('TextureSample',texture=asset(name),sampler_type=mode)
  assert mel.connect_material_expressions(coords,'',n,'UVs')
  return n
 def impact(key):
  return m.node("CollectionParameter",collection=asset('MPC_Steps'),parameter_name=key)
 atlas=custom('64 m basin atlas','return P.xy / 6400.0 + 0.5;',P='WorldPosition')
 bed=texture('T_BasinDepth',atlas,sampler.SAMPLERTYPE_LINEAR_GRAYSCALE)
 depth=custom('Shoreline to 15.8 cm','return saturate((Bed.r - 0.10) * 1.26582);',out.CMOT_FLOAT1,Bed=bed)
 uv1=custom('Broad ripples','return P.xy / 423.0 - t*float2(.046,.022);',P='WorldPosition',t='Time')
 uv2=custom('Cross breeze','return float2(P.y,-P.x)/237.0 - t*float2(.028,-.037);',P='WorldPosition',t='Time')
 broad=texture('T_WindSlopes',uv1,sampler.SAMPLERTYPE_LINEAR_COLOR)
 fine=texture('T_WindSlopes',uv2,sampler.SAMPLERTYPE_LINEAR_COLOR)
 centers=texture('T_BasinCenters',atlas,sampler.SAMPLERTYPE_LINEAR_COLOR)
 inflow=texture('T_BasinInflow',atlas,sampler.SAMPLERTYPE_LINEAR_COLOR)
 waves=[impact('Tremor'+str(i)) for i in range(5)]
 feet=[impact('LeftImpact'),impact('RightImpact')]
 pulse=custom('Footsteps from shore to center',"""
// Every pixel in a pool shares one impact delay, strength and crossing time.
float3 packedBasin = round(Basin.rgb * 255.);
float low = fmod(packedBasin.b, 16.);
float2 texel = 4. * packedBasin.rg + float2(fmod(low, 4.), floor(low * .25));
float2 center = (texel + .5) * 6.25 - 3200.;
float size01 = saturate(floor(packedBasin.b / 16.) / 12.);
float crossing = lerp(.42, 1.20, size01);
float cycles = lerp(1.40, 4.75, size01);
// The contour starts at the real bank (0) and contracts toward open water (1).
float progress = Inflow.r;
float2 inward = Inflow.gb * 2. - 1.;
float2 packet = 0.;
float4 impacts[5] = {Hit0, Hit1, Hit2, Hit3, Hit4};
[unroll] for (int k=0; k<5; ++k) {
 float age = t - impacts[k].b;
 [branch] if (age > 0. && age < 1.68) {
  float reach = length(impacts[k].xy - center);
  float elapsed = age - reach * .00010;
  float front = (progress - elapsed / crossing) * cycles;
  [branch] if (reach < 1250. && elapsed > 0. && front < .46 && front > -1.9) {
   float strength = impacts[k].a * (1. - smoothstep(210., 1250., reach));
   float decay = smoothstep(0., .052, elapsed) * (1. - smoothstep(crossing, crossing + .30, elapsed));
   // Lead with one low crest. Let the trailing corrugations disperse.
   float band = front + .24;
   float phase = 6.2831853 * front;
   float envelope = exp2(-3.15 * band * band) * (1. - smoothstep(.06, .46, front));
   packet += strength * decay * envelope * float2(cos(phase), sin(phase));
  }
 }
}
float bank = smoothstep(0., .14, Depth01);
float settle = (1. - .32 * progress) * (1. - smoothstep(.82, 1., progress));
return bank * settle * float3(.064 * packet.x * inward, packet.y);
""",out.CMOT_FLOAT3,t='Time',Depth01=depth,Inflow=inflow,
      Basin=centers,**{'Hit'+str(i):v for i,v in enumerate(waves)})
 normal=m.calc('NORMAL','Combine wind, ground pulses and wet foot contacts',"""
float2 p=P.xy;
float2 d=(Wave.xy-.5)*.093 + float2(.5-CrossWave.y,CrossWave.x-.5)*.048;
d *= (.60+.82*Wave.b) * (.43+.57*saturate(Depth01*2.2));
d += Pulse.xy;
float3 feet[2]={FootL.rgb,FootR.rgb};
[unroll] for (int n=0;n<2;n++){
 float age=t-feet[n].b;
 [branch] if(age>0.0 && age<.90){
  float2 v=p-feet[n].rg;
  float dist=max(.1,length(v));
  float edge=dist-123.*age-8.;
  float band=edge+6.;
  float falloff=saturate(1.-age*1.11111)*smoothstep(0.,.054,age);
  float slope=cos(.382*edge)*exp2(-.0024*band*band);
  d+=.151*(v/dist)*slope*falloff*(.36+.64*saturate(Depth01*7.));
 }
}
return normalize(float3(d,1.));""",P='WorldPosition',t='Time',Wave=broad,CrossWave=fine,Depth01=depth,
      Pulse=pulse,FootL=feet[0],FootR=feet[1])
 groundUV=custom('Bend the bed under the surface',"""
float2 slope=Ripple.xy;
float2 shift=Eye.xy*rsqrt(.78+Eye.z*Eye.z);
return P.xy/390.0 + Depth01*(slope*.22-shift*.039);
""",P="WorldPosition",Eye="CameraVectorWS",Ripple=normal,Depth01=depth)
 loam=texture('T_Loam',groundUV,sampler.SAMPLERTYPE_COLOR)
 m.calc('BASE_COLOR','Submerged loam and silt',"""
float3 stone=Earth*float3(.36,.34,.33);
float3 suspended=float3(.0065,.019,.018);
float3 transmitted=min(stone,.065)*float3(.14,.235,.24)+suspended;
float3 base=lerp(stone*.84,transmitted,saturate(Depth01*1.34));
float focus = clamp(Pulse.z, -1., 1.) * saturate(Eye.z * 1.42);
return base * (1. + .165 * focus);
""",Depth01=depth,Earth=loam,Pulse=pulse,Eye='CameraVectorWS')
 m.calc('ROUGHNESS','Wet margin','return .086+.138*saturate(1.-Depth01*5.)+.045*Wave.b;',Depth01=depth,Wave=broad)
 m.connect('METALLIC',.0)
 m.connect('SPECULAR',.25)
 lookup=custom('Wind-distorted reflection','return reflect(-Eye,Ripple);',out.CMOT_FLOAT3,Eye="CameraVectorWS",Ripple=normal)
 sky=texture('T_ValleySky',lookup,sampler.SAMPLERTYPE_LINEAR_COLOR)
 m.calc('EMISSIVE_COLOR','Angle-dependent valley reflection',"""
float grazing=1.0-saturate(dot(Eye,Ripple));
float g2=grazing*grazing;
float reflectivity=.036+.236*g2+.48*g2*g2*grazing;
float bank=.66+.34*saturate(Depth01*5.);
return min(Sky,1.95)*float3(.91,.97,1.0)*reflectivity*bank;
""",Eye="CameraVectorWS",Sky=sky,Ripple=normal,Depth01=depth)
 # Arrange inputs, UVs, samples and lighting separately for editing.
 for column,nodes in enumerate([[m.src('WorldPosition'),m.src('CameraVectorWS'),m.src('Time')],
                                [atlas,uv1,uv2],[bed,broad,fine,centers,inflow],[depth]+waves,[pulse]+feet,[normal],[groundUV,lookup],[loam,sky]]):
  for j,node in enumerate(nodes):
   put(node,material_expression_editor_x=-3740+column*403,material_expression_editor_y=-530+j*368)
 return m.finish('Pools')

def stone():
 m=Surface('Stone')
 m.calc('BASE_COLOR','Granite with lichen','return Rock*float3(.44,.49,.54);',Rock='T_Rock')
 m.connect('NORMAL','T_Rock_Normal')
 m.connect('ROUGHNESS',.77)
 return m.finish('Crag','Pebble')
def flowers():
 m=Surface('Wildflowers',True)
 m.connect('BASE_COLOR','VertexColor')
 m.connect('ROUGHNESS',.79)
 m.calc('EMISSIVE_COLOR','Petal transmission','return Col*.105;',Col='VertexColor')
 return m.finish('Daisy','Lupine','Rush')
def grass():
 m=Surface('MeadowGrass',True,.26,True)
 c=m.calc('BASE_COLOR','Blade and tuft colour',"""
float var=.5+.25*sin(P.x*.006+P.y*.003)+.25*cos(P.y*.014-P.x*.002);
float3 green=lerp(float3(.021,.084,.016),float3(.18,.333,.048),saturate(.53*Tint.r+.75*var-.17));
float3 c=lerp(green*(.42+2.95*Lawn.g),green,Tint.b);
float patch=.5+.26*sin(P.x*.013+P.y*.007)+.24*sin(P.y*.029-P.x*.008);
return c*(.093+Tint.g*1.04)*lerp(float3(.71,.78,.88),float3(1.18,1.08,.98),patch);""",P='WorldPosition',Tint='VertexColor',Lawn='T_Sedge')
 m.calc('OPACITY_MASK','Fine blades','return max(Tint.b,Matte.r);',Tint='VertexColor',Matte='T_Sedge_Mask')
 m.connect('NORMAL',m.node('Constant3Vector',1,constant=unreal.LinearColor(0,0,1,1)))
 m.connect('ROUGHNESS',.885)
 m.connect('SPECULAR',.19)
 m.calc('EMISSIVE_COLOR','Leaf transmission','return Leaf*.093;',Leaf=c)
 m.calc('WORLD_POSITION_OFFSET','Soft breeze',"""
float sway=sin(dot(P.xy,float2(.011,.007))-t*1.8)+.45*sin(dot(P.xy,float2(.022,-.014))-t*2.7);
return float3(1.48,.8,0.)*sway*Tint.g*Tint.g;""",Tint='VertexColor',P='WorldPosition',t='Time')
 return m.finish('Tuft','Sward')
def forest():
 m=Surface('Evergreen',True,.17)
 c=m.calc('BASE_COLOR','Needles and bark','return lerp(Needles * float3(.48,.86,.7)*(.35+.86*Tint.g),Bark*.63,Tint.b);',Tint='VertexColor',Needles='T_Fir',Bark='T_Bark')
 m.calc('OPACITY_MASK','Branches','return max(Tint.b,Matte.r);',Tint='VertexColor',Matte='T_Fir_Mask')
 m.connect('ROUGHNESS',.89)
 m.calc('EMISSIVE_COLOR','Needle transmission','return Leaf*.075;',Leaf=c)
 return m.finish('Fir','Spruce')
result=[terrain(),pools(),stone(),flowers(),grass(),forest()]
