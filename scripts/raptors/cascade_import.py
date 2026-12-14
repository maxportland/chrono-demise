"""Unreal Editor animation pipeline. Ask the local Cascadeur session for an FBX take.
Use from an async editor script. Only send the project animation scripts to localhost.
"""
import asyncio
import json
from pathlib import Path

root = Path.home() / 'projects/chrono-demise'

async def cascade_take(code, clip='Idle'):
    data = json.dumps(dict(code=code, args={'clip': clip, 'base': str(root)}, timeout=60)).encode()
    reader, writer = await asyncio.wait_for(asyncio.open_connection('127.0.0.1', 8765), 4)
    try:
        writer.write(b'POST /run HTTP/1.0\r\nHost: 127.0.0.1:8765\r\nContent-Type: application/json\r\n'
                     + b'Content-Length: %d\r\nConnection: close\r\n\r\n' % len(data) + data)
        await writer.drain()
        headers = await asyncio.wait_for(reader.readuntil(b'\r\n\r\n'), 70)
        payload = await asyncio.wait_for(reader.read(), 10)
        if b' 200 ' not in headers.splitlines()[0]:
            raise RuntimeError(headers.splitlines()[0], payload[:400])
        report = json.loads(payload)
        if not report.get('ok'):
            raise RuntimeError(report.get('error') or report.get('errors') or report)
        return report['result']
    finally:
        writer.close()
        await writer.wait_closed()

async def export_take(clip):
    src = 'build/raptor' if clip.startswith('test_') else 'Source/Raptor'
    path = str(root/src/'SK_Raptor.fbx')
    await cascade_take(f"""from pycsc.general import fbx
fbx.import_fbx({path!r},fbx.FbxFilterType.SCENE,new_scene=True)
result = app.current_scene().name()""")
    return await cascade_take((root/'scripts/raptors/cascade.py').read_text(),clip)
