// Narrow bright core, soft falloff and taper at both ends.
float2 p = Coords.xy*2.0-1.0;
float u = saturate(Phase);
float envelope = saturate(1.0-p.y*p.y);
float w = p.x*(1.0+2.3*p.y*p.y);
float core = exp2(-58.0*w*w) * envelope;
float halo = exp2(-5.7*w*w) * envelope * saturate(3.0-3.0*abs(p.x));
float3 hue = Tint.rgb;
float3 hot = lerp(hue,float3(1.0,1.0,1.0),0.075);
float fade = (1.0-u) * saturate((1.0-u)*2.4);
return (halo*hue*8.2 + core*hot*55.0)*fade;
