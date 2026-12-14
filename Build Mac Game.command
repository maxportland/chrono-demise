#!/bin/zsh
# Double-click after saving your game in Unreal Editor.
set -euo pipefail
root="${0:A:h}"
ue="/Users/Shared/Epic Games/UE_5.9/Engine"
project="$HOME/Documents/Unreal Projects/ChronoDemise"
if [[ ! -f "$project/ChronoDemise.uproject" ]]; then
  project="$root/ChronoDemise"
fi
descriptor="$project/ChronoDemise.uproject"
work="$root/build/mac"
app="/Applications/Chrono Demise.app"
id="local.maxdavis.ChronoDemise"
[[ -x "$ue/Build/BatchFiles/RunUAT.sh" ]] || { echo "Unreal Engine 5.9 is missing from $ue."; exit 1; }
[[ -f "$descriptor" ]] || { echo "Could not find the Chrono Demise project at $descriptor."; exit 1; }
[[ -f "$project/Content/Meadow/Lvl_RainMeadow.umap" ]] || { echo "The Prehistoric Period Forest Clearing level is missing from $project/Content/Meadow."; exit 1; }
check_destination() {
  if [[ -e "$app" || -L "$app" ]]; then
    if [[ -L "$app" || "$(plutil -extract CFBundleIdentifier raw "$app/Contents/Info.plist" 2>/dev/null || true)" != "$id" ]]; then
      echo "Another app already uses $app. It has been left in place."
      return 1
    fi
    if pgrep -f "^$app/Contents/MacOS/" >/dev/null; then
      echo "Quit Chrono Demise with Command-Q, then run the build again."
      return 1
    fi
  fi
}
check_destination
mkdir -p "$work"
run="$(mktemp -d "$work/build.XXXXXXXX")"
echo "Building Chrono Demise from the saved project. Log is in $run/build.log"
src="$run/ChronoDemise"
mkdir -p "$src"
cp "$descriptor" "$src/"
for folder in Config Content Build Plugins
do
  if [[ -d "$project/$folder" ]]; then
    ditto "$project/$folder" "$src/$folder"
  fi
done
cat >> "$src/Config/DefaultEngine.ini" <<'INI'

[/Script/MacTargetPlatform.XcodeProjectSettings]
bMacSignToRunLocally=True
CodeSigningPrefix=local.maxdavis
BundleIdentifier=local.maxdavis.ChronoDemise

[ConsoleVariables]
; Avoid the UE 5.9 Mac FSceneCullingBuilder::ProcessPreSceneUpdate worker crash during pause.
r.SceneCulling.Async.Update=0
INI
cat >> "$src/Config/DefaultGameUserSettings.ini" <<'INI'

[/Script/Engine.GameUserSettings]
bUseDesktopResolutionForFullscreen=True
FullscreenMode=1
LastConfirmedFullscreenMode=1
PreferredFullscreenMode=1
Version=5
INI

# Use the same icon in the Dock, Finder and Launch Services.
catalog="Build/Mac/Resources/Assets.xcassets"
mkdir -p "$src/$catalog/AppIcon.appiconset"
cp "$ue/$catalog/Contents.json" "$src/$catalog/"
cp "$ue/$catalog/AppIcon.appiconset/Contents.json" "$src/$catalog/AppIcon.appiconset/"
xcrun swift "$root/scripts/mac/DockIcon.swift" "$src/$catalog/AppIcon.appiconset"

"$ue/Build/BatchFiles/RunUAT.sh" -nocompile -nocompileuat BuildCookRun \
  -project="$src/ChronoDemise.uproject" -installed -nop4 -unattended -utf8output \
  -platform=Mac -clientconfig=Shipping -nocompileeditor -skipbuildeditor \
  -build -cook -map=/Game/Meadow/Lvl_RainMeadow -stage -pak -iostore \
  -compressed -package -archive -archivedirectory="$run/Archive" -nodebuginfo \
  2>&1 | tee "$run/build.log"

# Keep the generated executable path intact and display the title with its space.
built="$run/Archive/ChronoDemise-Mac-Shipping.app"
plist="$built/Contents/Info.plist"
[[ -s "$built/Contents/UE/ChronoDemise/Content/Paks/ChronoDemise-Mac.ucas" ]]
[[ -s "$built/Contents/UE/ChronoDemise/Content/Splash/Splash.bmp" ]]
[[ "$(plutil -extract CFBundleIdentifier raw "$plist")" == "$id" ]]
plutil -replace CFBundleName -string 'Chrono Demise' "$plist"
plutil -replace CFBundleDisplayName -string 'Chrono Demise' "$plist"
codesign --force --sign - --preserve-metadata=identifier,entitlements,flags --timestamp=none "$built"
codesign --verify --deep --strict --verbose=1 "$built"
check_destination
previous="$run/Previous"
if [[ -d "$app" ]]; then
  mkdir -p "$previous"
  mv "$app" "$previous/Chrono Demise.app.backup"
  echo "Previous app backed up in $previous."
fi
if ! mv "$built" "$app"; then
  [[ ! -d "$previous/Chrono Demise.app.backup" ]] || mv "$previous/Chrono Demise.app.backup" "$app"
  exit 1
fi
# This is only the temporary project snapshot created in this unique build directory.
if [[ "$src" == "$work"/build.????????/ChronoDemise && -f "$src/ChronoDemise.uproject" && ! -L "$src" ]]; then
  /usr/bin/trash "$src" || echo "The temporary project remains at $src."
fi
echo "Installed $app"
echo "Double-click Chrono Demise in Applications to play."

