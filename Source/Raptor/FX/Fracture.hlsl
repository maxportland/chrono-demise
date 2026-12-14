// One expanding broken electric ring and a thinner amber pressure front.
float t = saturate(Phase);
float2 p = (Coords.xy - 0.5)*2.0;
float r = length(p);
float a = atan2(p.y, p.x + 0.00001);
float e = 1.0-(1.0-t)*(1.0-t);
float front = 0.10+0.80*e;
float jitter = sin(11*a+4*t)*.011 + sin(31*a-8*t)*.005 + sin(a*59+9*t)*.004;
float d = r-front-jitter;
float mask = smoothstep(-.42,.44,cos(4*a+t*2)+sin(9*a-4*t)*.6);
float arc = exp2(-abs(d)*145.0) + .18*exp2(-abs(d)*23.0);
float echo = exp2(-abs(r-front*.72+jitter*.5)*186.0);
float rays = pow(saturate(cos(23*a+sin(12*a))),18.0)*exp2(-abs(d+.13)*9.5);
float3 cold = float3(.08,.84,1.0)*(arc*mask*19.0 + rays*6.5);
float3 hot = float3(1.0,.32,.035)*echo*(1.05-mask)*14.0;
float3 core = float3(.56,.86,1.0)*exp2(-r*r*25.0-11*t)*30.0;
return (.12*core+.23*cold+.36*hot)*pow(saturate(1.0-t),1.55)*saturate(10.0-10.0*r);
