"""Apply systems.json from Unreal's Python MCP tool with await configure_all().

Run materials.py first. Creates the two systems if absent, or retunes their
existing emitters. Both effects use one-shot templates and world-space motion.
"""
import asyncio
import json
from pathlib import Path
import unreal

ROOT = Path.home() / 'projects/chrono-demise'
BASE = '/Game/Pulse/FX'
TOOLS = 'NiagaraToolsets.NiagaraToolset_System.'
TEMPLATES = '/Niagara/DefaultAssets/Templates/'
assets = unreal.EditorAssetLibrary


def ref(path, name):
    return {'refPath': f'{path}/{name}.{name}'}


async def invoke(tool, **args):
    for attempt in range(5):
        try:
            result = await call_tool(TOOLS + tool, **args)
            if not str(result).startswith("Not run:"):
                return result
            raise RuntimeError(str(result))
        except Exception as exc:
            if 'slow task' not in str(exc) or attempt == 4:
                raise
            await asyncio.sleep(.55)


async def configure(name, preset):
    system = ref(BASE, name)
    emitters = {k: v for k, v in preset.items() if isinstance(v, dict)}
    if not assets.does_asset_exist(BASE+'/'+name):
        await invoke("CreateNiagaraSystem", assetName=name, assetPath=BASE,
                     templateSystem=ref(TEMPLATES+'Systems', 'DirectionalBurst'))
        for old in ["LocationBasedRibbon", "DirectionalBurst"]:
            await invoke("RemoveEmitter", emitterRef=dict(system=system, emitterName=old))
        for label, data in emitters.items():
            template = 'DirectionalBurst' if 'count' in data else 'SimpleSpriteBurst'
            await invoke("AddEmitter", system=system, emitterName=label,
                         templateEmitter=ref(TEMPLATES+'Emitters', template))

    async def inputs(label, module, values):
        if module == 'SystemState':
            script = 'SystemUpdateScript'
        elif module in ('SpawnBurst_Instantaneous', 'EmitterState'):
            script = 'EmitterUpdateScript'
        elif module in ('InitializeParticle','AddVelocity'):
            script = 'ParticleSpawnScript'
        else:
            script = 'ParticleUpdateScript'
        for key, value in values.items():
            address = dict(system=system, scriptName=script, moduleName=module,
                           inputNameStack=key.split('/'))
            if label:
                address['emitterName'] = label
            if isinstance(value, list):
                size = len(value)
                kind = '/Script/CoreUObject.' + {2:'Vector2f', 3:'Vector3f', 4:'LinearColor'}[size]
                fields = dict(zip('rgba' if size == 4 else 'xyz', value))
            else:
                kind = '/Script/Niagara.Niagara' + ('Int32' if key == 'Spawn Count' else 'Float')
                fields = dict(value=value)
            await invoke('SetStackInputData', stackInputRef=address,
                         inputData=dict(struct=dict(refPath=kind), value=fields))

    await inputs(None, 'SystemState', {'Loop Duration': preset['duration']})
    await invoke('SetSystemData', system=system, systemData=dict(
        propertyValues=json.dumps({'PoolPrimeSize':preset['pool']})))
    for label, v in emitters.items():
        streaks = 'count' in v
        duration = v['life'][1] if streaks else v['life']
        await inputs(label, 'EmitterState', {'Loop Duration':min(preset['duration'],duration+.03)})
        if streaks:
            await inputs(label, 'SpawnBurst_Instantaneous', {'Spawn Count':v['count']})
            await inputs(label, 'InitializeParticle', {
                'Lifetime Min':v['life'][0], 'Lifetime Max':v['life'][1],
                'Sprite Size Min':v['size'][0], 'Sprite Size Max':v['size'][1],
                'Color':v['color']})
            await inputs(label, 'AddVelocity', {
                'Velocity Speed/Minimum':v['speed'][0], 'Velocity Speed/Maximum':v['speed'][1],
                'Inner Cone Angle':v['angle'][0], 'Cone Angle':v['angle'][1],
                'Distribution Along Cone Axis':.15})
            await inputs(label, 'GravityForce', {'Gravity':[0,0,v['gravity']]})
            await inputs(label, 'Drag', {'Drag/Minimum':v['drag'][0], 'Drag/Maximum':v['drag'][1]})
            await inputs(label, 'ScaleSpriteSizeBySpeed', {
                'Min Scale Factor':[.73,v['length'][0]], 'Max Scale Factor':[1.,v['length'][1]],
                'Velocity Threshold':950})
        else:
            await inputs(label, 'InitializeParticle', {
                'Lifetime':v['life'], 'Uniform Sprite Size':v['size'], 'Color':v['color']})
        renderer = dict(Material=ref(BASE,'M_PulseShard' if streaks else 'M_PulseNova'),
                        Alignment='VelocityAligned' if streaks else 'Unaligned',
                        FacingMode='FaceCameraPlane')
        await invoke('SetRendererData', rendererRef=dict(system=system, emitterName=label,
                     rendererIndex=0), rendererData=dict(propertyValues=json.dumps(renderer)))
    assert assets.save_loaded_asset(assets.load_asset(BASE+'/'+name), False)


async def configure_all():
    presets = json.loads((ROOT/'Source/Pulse/VFX/systems.json').read_text())
    for name,preset in presets.items():
        await configure(name,preset)
