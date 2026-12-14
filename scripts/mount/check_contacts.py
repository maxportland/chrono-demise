"""Check the evaluated Blender joint tracks written by author.py before FBX export."""
from pathlib import Path
import json, sys
import numpy as np

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts/rider"))
from pose import body

rest, basis = body()
for side, tag in [(1, 'L'), (-1, 'R')]:
    wrist = 'pilot_wrist_' + tag
    boot = 'pilot_boot_' + tag
    palm = np.array([-3.15*side, -3., -12.8])
    for action in ['Board', 'Drop']:
        take = action + tag
        frames = json.loads((root/'build/mount'/(take+'.json')).read_text())
        if action == 'Drop':
            frames.reverse()
        chest = np.array(frames[0]['chest'][0])
        horn = np.array([1.55+4.15*side, -74., 273.8])
        grip, tread, feet, clearance = [], [], [], []
        for i, frame in enumerate(frames):
            u = i/(len(frames)-1)
            shift = np.array(frame['chest'][0]) - chest
            for foot in ('foot_L', 'foot_R'):
                feet.append(np.linalg.norm(np.subtract(frame[foot][0], frames[0][foot][0])))
            if .224 <= u <= .778:
                origin, turn = frame[wrist]
                centre = origin + np.array(turn) @ basis[wrist] @ palm
                grip.append(np.linalg.norm(centre - (horn+shift)))
            if u >= .392:
                tread.append(np.linalg.norm(frame[boot][0] - (rest[boot]+shift)))
            if .62 <= u <= .66:
                other = 'pilot_boot_R' if tag=='L' else 'pilot_boot_L'
                clearance.append(frame[other][0][2] - (255. + shift[2]))
        assert max(grip+tread+feet) < .01, take
        assert min(clearance) > 35, take
        print(take, 'frames',len(frames),'max errors in cm for palm, boot and rex feet',
              *(round(max(err),5) for err in (grip,tread,feet)))
