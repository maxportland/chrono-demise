"""Rebuild the original draw and stow cues. See master_pulse.py for shot audio."""
import os,wave,numpy as np
sr=48000
rng=np.random.default_rng(728)
def blip(t,fr,to,tau):
 return np.sin(2*np.pi*(to*t+(fr-to)*tau*(1.-np.exp(-t/tau))))
def write(name,s):
 s=s*np.minimum(1,np.arange(len(s))*.08)*np.minimum(1,np.arange(len(s))[::-1]*.002)
 with wave.open(os.environ['FX']+'/S_'+name+'.wav','wb') as w:
  w.setparams((1,2,sr,0,'NONE','NONE'))
  w.writeframes((s/np.max(abs(s))*26800).astype('<i2').tobytes())
t=np.arange(int(sr*.42))/sr
# Keep the draw and stow noise identical to the original render.
rng.normal(size=len(t))
for name,fr,to in [('Draw',380,1280),('Stow',1250,285)]:
 s=blip(t,fr,to,.109)*np.exp(-9*t)*np.sin(28*t)*.22
 for off in [.014,.158]:
  u=np.maximum(0,t-off)
  s+=blip(u,2030,514,.012)*np.exp(-u*87)*.42+rng.normal(size=len(t))*(u>0)*np.exp(-u*92)*.13
 write(name,s)
