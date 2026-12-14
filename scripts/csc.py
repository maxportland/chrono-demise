import json,urllib.request,sys
code=sys.stdin.read() if len(sys.argv)<2 else open(sys.argv[1]).read()
r=urllib.request.Request("http://127.0.0.1:8765/run",data=json.dumps(dict(code=code,timeout=100,args={"clip":sys.argv[2] if len(sys.argv)>2 else "Walk"})).encode(),headers={"Content-Type":"application/json"})
print(urllib.request.urlopen(r,timeout=110).read().decode()[:4500])
