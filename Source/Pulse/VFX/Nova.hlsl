// Additive camera-facing bloom, white-hot center and an expanding blue rim.
float2 p = Coords.xy * 2.0 - 1.0;
float u = saturate(Phase);
float r2 = dot(p,p);
float r = sqrt(r2);
float3 hue = Tint.rgb;
float life = (1.0-u)*(1.0-u);
float2 q = p * (1.0 + 1.9 * u);
float2 d = float2(0.80*q.x+0.60*q.y, -0.60*q.x+0.80*q.y);
float star = exp2(-abs(q.y)*99.0-abs(q.x)*4.4) +
             0.60*exp2(-abs(q.x)*155.0-abs(q.y)*12.0) +
             0.70*exp2(-abs(d.y)*104.0-abs(d.x)*9.0) +
             0.55*exp2(-abs(d.x)*125.0-abs(d.y)*12.0);
float2 a = p*float2(0.95,1.06);
float angle = atan2(a.y,a.x+0.00001);
float wave = (length(a) - (0.085+0.50*(1.0-life))) / (0.006+u*0.014);
float sectors = smoothstep(0.08,0.64,0.14+0.56*cos(angle*3.0+0.7)+0.37*sin(angle*7.0+u*2.4));
float ring = exp2(-wave*wave) * sectors;
float3 shade = lerp(hue,float3(0.075,0.11,1.0),saturate(2.2*r));
float3 glow = shade * (5.2*exp2(-r2*34.0)+46.0*exp2(-dot(q,q)*142.0));
float3 lines = hue*(star*68.0 + ring*9.0);
float3 core = float3(145.0,173.0,205.0)*exp2(-dot(q,q)*460.0);
return (glow+core+lines)*life*saturate(6.0-6.0*r);
