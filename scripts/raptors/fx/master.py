"""Build short, spatializable 48 kHz game sounds from the archived ElevenLabs takes."""
from pathlib import Path
import os
import shutil
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly

root = Path(__file__).resolve().parents[3]
folder = root/'Source/Raptor/Audio'
work = root/'build/raptorfx'
work.mkdir(exist_ok=True,parents=True)
rate = 48000
ffmpeg = os.environ.get('FFM') or shutil.which('ffmpeg')
if not ffmpeg:
    import imageio_ffmpeg
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
for f in (folder/'Originals').glob('*.mp3'):
    subprocess.run([ffmpeg,'-nostdin','-loglevel','error','-y','-i',str(f),'-ar',str(rate),
                    '-ac','1',str(work/(f.stem+'.wav'))],check=True)

def layer(name,trim,speed,level,delay=0,cut=72,length=None):
    data=wavfile.read(work/(name+'.wav'))[1].astype(float)/32768
    x=resample_poly(data[round(trim*rate):],100,speed)
    x=sosfilt(butter(2,cut,fs=rate,btype='highpass',output='sos'),x)
    if length:
        x=x[:round(rate*length)]
    rms=np.sqrt(np.convolve(x*x,np.ones(1200)/1200,'valid').max())
    x*=10**(level/20)/max(.001,rms)
    x[:50]*=np.linspace(0,1,50)
    n=min(round(.075*rate),len(x)//3)
    x[-n:]*=np.cos(np.linspace(0,np.pi/2,n))**2
    return np.pad(x,(round(delay*rate),0))

def mix(name,*parts):
    x=np.zeros(max(map(len,parts)))
    for part in parts:
        x[:len(part)]+=part
    x=.84*np.tanh(x/.84)
    assert np.isfinite(x).all()
    print(name,round(len(x)/rate,3),'s',round(20*np.log10(max(abs(x))),1),'dBFS')
    wavfile.write(folder/('S_Raptor'+name+'.wav'),rate,np.round(x*32767).astype('<i2'))

# Short patrol exchanges, followed by a single, more piercing pack alarm.
for n,src,trim,speed in [(1,'Chatter1',.16,90),(2,'Chatter2',.09,107)]:
    mix('Call'+str(n),layer(src,trim,speed,-14,cut=190,length=.96))
for n,src,trim in [(1,'Alarm2',.052),(2,'Alarm3',.10)]:
    mix('Alert'+str(n),layer(src,trim,94,-14,cut=185),
        layer('Bite2',.04,78,-21,cut=90,length=.65))
for n,src in enumerate(['Bite1','Bite3','Bite4'],1):
    # Starts at 0.12 s of the bite. Teeth close at 0.4 s.
    mix('Bite'+str(n),layer(src,.032,97+n*3,-13,cut=110,length=.68),
        layer('Impact3',.018,170,-16,.26,390,.14),
        layer('Step1',.047,127,-15,.25,1450,.11))
for n,trim in enumerate([.035,.074,.045],1):
    mix('Step'+str(n),layer('Step'+str(n),trim,97+n*4,-14,cut=95,length=.33))
for n,src,arc in [(1,'Hurt1','Impact1'),(2,'Hurt4','Impact2'),(3,'Hurt2','Impact3')]:
    # Fast transient, body impact and vocal lift occupy separate frequencies.
    mix('Hit'+str(n),layer(arc,.006,97+n*5,-11,cut=48,length=.48),
        layer(src,0,114+n*3,-12,.056,150,.5),
        layer('Alarm2',.115,131+n*2,-21,.077,650,.24))
for n,src in enumerate(['Fall2','Fall3'],1):
    mix('Fall'+str(n),layer('Impact4',.005,81,-10,cut=39),
        layer('Impact2',.007,127,-15,.012,460,.48),
        layer(src,.035,103,-13,.04,135,1.42),
        layer('Step4',.054,60,-12,.44,75,.54),
        layer('Impact3',.005,65,-16,.43,50,.48))

