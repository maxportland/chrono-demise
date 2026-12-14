// Keep the texture visible through the flash, strongest on grazing edges.
float pulse = saturate(Strength);
float rim = saturate(Edge);
float stripe = smoothstep(.47,.98,sin(UV.y*57.0+pulse*12.0+sin(UV.x*35.0)));
float3 base = lerp(float3(1,.095,.01),float3(.09,.67,1),smoothstep(.17,.68,pulse));
return pulse * base * (.032 + 1.14*rim + stripe*.18*pulse);
