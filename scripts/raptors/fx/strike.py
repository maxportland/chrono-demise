"""Run in Unreal Editor with the asynchronous Python tool, after materials.py."""
import json
import sys
from pathlib import Path
import unreal

ROOT = Path.home() / 'projects/chrono-demise'
sys.path.insert(0, str(ROOT/'scripts/raptors/fx'))
from bursts import configure
sys.path.pop(0)

await configure(call_tool, "NS_RaptorStrike", json.loads((ROOT/'Source/Raptor/FX/strike.json').read_text()))
unreal.load_asset('/Game/Raptors/FX/NS_RaptorStrike')
