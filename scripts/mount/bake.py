"""Run from project root against the local Cascadeur MCP session after author.py."""
import json,sys,time,urllib.request
from pathlib import Path
def send(code,clip):
    command=dict(code=code,timeout=100,args={'clip':clip})
    req=urllib.request.Request('http://127.0.0.1:8765/run',data=json.dumps(command).encode(),headers={'Content-Type':'application/json'})
    payload=json.load(urllib.request.urlopen(req,timeout=110))
    if not payload.get('ok'):raise ValueError(str(payload)[:1500])
    return payload['result']
rig=str(Path('Source/Rider/SK_MountedRex.fbx').resolve())
for k in sys.argv[1:] or ['Idle','Walk','Run','Air','DropL','DropR','BoardL','BoardR']:
    send(f"""from pycsc.general import fbx
fbx.import_fbx({rig!r},fbx.FbxFilterType.SCENE,new_scene=True)
result=app.current_scene().name()""",k)
    time.sleep(.2)
    print(send(Path('scripts/mount/cascade.py').read_text(),k),flush=True)
