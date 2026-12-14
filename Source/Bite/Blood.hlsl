// Velocity-aligned, with the rounded leading edge at V=0.
// A bead pinches off the trailing end as the spray loses speed.
float age = saturate(Phase);
float2 p = (Coords.xy - .5) * 2.0;
float breakUp = smoothstep(.09, .56, age);
float shrink = 1.0 - .43 * smoothstep(.48, 1.0, age);
p /= shrink;
float trailing = saturate(.5 + .55*p.y);
float width = lerp(.83, .49, trailing) + breakUp*.06;
float2 q = float2(p.x/width, (p.y+.20)/lerp(.76,.63,breakUp));
float bulb = length(q) - 1.0;
float stem = length(float2((p.x+.05)*3.85, (p.y-.24)*1.74)) - (1.0-breakUp);
float2 tip = float2(p.x+.07, p.y-.67-.14*breakUp);
float bead = length(tip) - lerp(.18,.115,breakUp);
float d = min(min(bulb*width, stem*.26),bead);
float feather = clamp(fwidth(d)*.6,.019,.15);
float opacity = (1.0 - smoothstep(-feather,feather,d)) * (1.0-smoothstep(.66,1.0,age));
float highlight = exp2(-42.0*dot(q+float2(.36,.42),q+float2(.36,.42)));
float body = .58 + .45*saturate(1.0-dot(q,q)) + .17*saturate(q.y);
return float4(Tint.rgb * body + float3(.25,.048,.041)*highlight, opacity);
