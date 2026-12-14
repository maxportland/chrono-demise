"""Build the 48 kHz game waves locally from the original ElevenLabs takes."""
from pathlib import Path
import os,subprocess,shutil
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
root=Path(__file__).resolve().parents[2]
out=root/'Source'/'Sound'
work=root/'build'/'sound'
work.mkdir(exist_ok=True,parents=True)
ff=os.environ.get('FFM') or shutil.which('ffmpeg')
sr=48000
def read(key,cut):
    tmp=work/(key+'.wav')
    subprocess.run([ff,'-nostdin','-loglevel','error','-y','-i',str(out/'Originals'/(key+'.mp3')),'-ar',str(sr),'-acodec','pcm_s16le',str(tmp)],check=True)
    rate,x=wavfile.read(tmp)
    assert rate==sr
    return sosfilt(butter(2,cut,'highpass',fs=sr,output='sos'),x.astype(float)/32768,axis=0)
def rms(x): return np.mean(x*x)**.5
def amp(db):return 10**(db/20)
def db(x):return 20*np.log10(x)
def save(key,x):
    assert np.isfinite(x).all()
    wavfile.write(out/('S_'+key+'.wav'),sr,np.round(x.clip(-.99,.99)*32767).astype('<i2'))
    print(f'{key:12s} {len(x)/sr:5.2f} s   peak {db(np.max(abs(x))):5.1f}   rms {db(rms(x)):5.1f}')
def one(key,name,shift,limit,tail,level):
    s=read(key,31 if 'Splash' not in name else 64)
    x=s.mean(axis=1)
    # Skip encoder lead-in and align the audible attack with contact.
    w=sr//500
    blocks=x[:len(x)//w*w].reshape(-1,w)
    env=np.sqrt((blocks**2).mean(axis=1))
    i=max(0,(int(np.argmax(env>env.max()*.085))-3)*w)
    x=resample_poly(x[i:],100,shift)[:round(sr*limit)]
    x[:96]*=np.linspace(0,1,96)**2
    end=int(tail*sr)
    x[-end:]*=np.cos(np.linspace(0,np.pi/2,end))**2
    # Match perceived impact using the loudest 90 ms. Leave headroom for overlaps.
    period=sr*90//1000
    energy=np.cumsum(x*x)
    loud=np.sqrt(np.max(energy[period:]-energy[:-period])/period)
    x*=amp(level)/loud
    t=np.arange(len(x))/sr
    if name.startswith("Splash"):
        # Let water flow past the first slap. The strike already has a separate footfall under it.
        x*=amp(np.interp(t,[0,.050,.15,.24,.62,1.1],[-2.5,-2.,7.0,12.0,12.0,8.0]))
        x=sosfilt(butter(2,9300,'lowpass',fs=sr,output='sos'),x)
    if name.startswith("Step"):
        # Bring the turf rustle up against the low thud on small speakers.
        x*=amp(np.interp(t,[0,.18,.32,.64],[0.,0.,4.0,3.0]))
        x+=.52*sosfilt(butter(2,640,'highpass',fs=sr,output='sos'),x)
    x=.82*np.tanh(x/.82)
    save(name,x)
for i,take in enumerate([1,2,4]):
    index=str(i+1)
    one('Stride'+str(take),'Step'+index, [94,94,96][i],.64,.106,-12.2)
    one('Wade'+index,'Splash'+index, [87,89,85][i],1.08,.168,-15.)
    one('Land'+str(take),'Impact'+index,[97,96,97][i],1.15,.19,-10.5)
    one('Leap'+str([3,4,1][i]),'Grunt'+index,[96,95,100][i],1.115,.165,-14.5)
# Join the four field recordings with equal-power overlaps, including the loop point.
n=sr*2
stride=sr*15-n
bed=np.zeros((stride*4,2))
for i,take in enumerate([4,3,1,2]):
    x=read('Meadow'+str(take),78)
    x*=amp(-21.)/rms(x)
    theta=np.linspace(0,np.pi/2,n)[:,None]
    x[:n]*=np.sin(theta)
    x[-n:]*=np.cos(theta)
    bed[(np.arange(len(x))+stride*i)%len(bed)]+=x
bed=np.tanh(bed*.95)
# Start at a quiet crossing, away from the edit.
c=np.argmin(np.max(abs(bed[sr:2*sr]),axis=1))+sr
save("MeadowAir",np.roll(bed,-c,axis=0))

