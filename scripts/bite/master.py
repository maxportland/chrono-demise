"""Build the mounted bite sound from ElevenLabs takes 2 and 4."""
from pathlib import Path
import subprocess
import imageio_ffmpeg
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

folder = Path(__file__).resolve().parents[2]/'Source/Bite'
rate = 48000
contact = 10/30
time = np.arange(int(.8*rate))/rate

def layer(take, attack, pitch, low_cut):
    original = folder/'Originals'/f'RexBite{take}.mp3'
    data = subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error',
        '-i', str(original), '-ar', str(rate), '-ac', '1', '-f', 'f32le', '-'])
    samples = np.frombuffer(data, dtype='<f4')
    filtered = sosfilt(butter(2, low_cut, 'highpass', fs=rate, output='sos'),samples)
    # Resample around the measured transient so both impacts land on frame 10.
    points = (attack + (time-contact)*pitch)*rate
    audio = np.interp(points, np.arange(len(samples)), filtered, left=0, right=0)
    return audio / np.max(abs(audio))

sound = layer(4, .345, .94, 34) + .57*layer(2, .405, .96, 95)
sound *= np.interp(time,[0,.022,.225,.315,.37,.53,.8],[0,.62,.7,1.,1.,.84,.74])
sound *= np.cos(np.pi/2*np.clip((time-.56)/.24,0,1))**2
sound = .88*np.tanh(1.37*sound)
assert np.isfinite(sound).all()
peak = np.argmax(np.mean(sound.reshape(-1,480)**2,axis=1))*.01
print('Peak 10ms window',peak,'RMS dB',20*np.log10(np.std(sound)),'peak dB',20*np.log10(max(abs(sound))))
assert abs(peak-contact)<.035
wavfile.write(folder/'S_RexBite.wav', rate, np.round(sound*32767).astype('<i2'))
