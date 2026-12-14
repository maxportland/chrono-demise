"""Run with Python after author.py, with the local Cascadeur script server active."""
import json
from pathlib import Path
import urllib.request

root = Path(__file__).resolve().parents[2]
(root/'Animations/Bite').mkdir(exist_ok=True)

def run(code):
    body = json.dumps(dict(code=code,args={'base':str(root)},timeout=90)).encode()
    req = urllib.request.Request('http://127.0.0.1:8765/run',data=body,
                                 headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req, timeout=100) as response:
        reply = json.load(response)
    if not reply.get('ok'):
        raise RuntimeError(str(reply)[:2200])
    return reply['result']

rig = str(root/'Source/Bite/SK_MountedRex.fbx')
print(run(f"""from pycsc.general import fbx
fbx.import_fbx({rig!r},fbx.FbxFilterType.SCENE,new_scene=True)
result=app.current_scene().name()"""))
print(run((root/'scripts/bite/cascade.py').read_text()))
