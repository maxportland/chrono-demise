"""Import only the three pulse sounds into this project's Unreal Editor."""
from pathlib import Path
import unreal

source = Path.home() / 'projects/chrono-demise/Source/Pulse'
base = "/Game/Pulse/"
names = ("S_Pulse", "S_Pulse2", "S_Pulse3")
assets = unreal.EditorAssetLibrary
lib = unreal.BlueprintEditorLibrary
tasks = []
for name in names:
    task = unreal.AssetImportTask()
    for key, value in dict(filename=str(source/(name+".wav")), destination_name=name,
                          destination_path=base, automated=True, replace_existing=True,
                          save=True).items():
        task.set_editor_property(key, value)
    tasks.append(task)

unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
result = []
for name in names:
    wave = assets.load_asset(base+name)
    assert wave and abs(wave.get_editor_property("duration") - .72) < .001, name
    wave.modify()
    wave.set_editor_property("looping", False)
    # 405 KiB for all three clips. Keep the first play as responsive as repeats.
    wave.set_sound_asset_compression_type(unreal.SoundAssetCompressionType.PCM)
    wave.set_editor_property("loading_behavior", unreal.SoundWaveLoadingBehavior.FORCE_INLINE)
    assets.save_loaded_asset(wave, False)
    result.append([name, wave.get_editor_property("num_channels"), wave.get_editor_property("duration")])

rider = assets.load_asset(base+"BP_PulseRider")
if "PulsePick" not in map(str,lib.list_member_variable_names(rider)):
    assert lib.add_member_variable(rider,"PulsePick",lib.pin_type_from_text("Integer"))
    lib.compile_blueprint(rider)
    assets.save_loaded_asset(rider, False)
