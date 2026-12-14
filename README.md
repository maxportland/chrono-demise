# Chrono Demise

![Chrono Demise](Source/Brand/ChronoDemise.png)

Chrono Demise is a third-person action game where Slick faces packs of velociraptors on foot or riding a T. rex.

## Open a fresh clone

Install Git LFS and Unreal Engine 5.9. To download the project and its binary assets, run

```sh
git lfs install
git clone https://github.com/maxportland/chrono-demise.git ~/projects/chrono-demise
cd ~/projects/chrono-demise
git lfs pull
```

Open [ChronoDemise.uproject](ChronoDemise/ChronoDemise.uproject) in Unreal Editor and press **Play**. The imported assets are ready to use. The [Mac build script](Build%20Mac%20Game.command) also requires Xcode.

## Play on this Mac

Open **Applications → Chrono Demise** or search for **Chrono Demise** in Spotlight. The game opens full screen in Prehistoric Period Forest Clearing and runs independently of Unreal Editor. Press **Command-Q** to quit. [View the standalone game](Preview/ChronoDemise_Mac.png).

The [starting camera](Preview/StartingCamera.jpg) sits behind and slightly above the rider on launch and after Restart Level. To prevent the camera from swinging as the game captures the pointer, the rider ignores mouse look for the first 0.28 seconds and filters unusually large mouse movements until 1.25 seconds. Gamepad look is available immediately.

## Mount and dismount

[Watch the dismount and remount](Preview/Mount.mp4) or [inspect the leg swing](Preview/Stirrup.png). The side view shows the transitions at gameplay speed. The footage comes from Unreal Editor with scripted controls and camera movement. The sound is from a second run of the same sequence, raised 15 dB for the preview.

Press **E** or the controller's left face button (**X** on Xbox, **Square** on PlayStation) while grounded. Slick stows the pistol and dismounts on the left. If that side is blocked, Slick tries the right. If neither side has room, ride to a clearer spot. The T-rex waits where you left it.

The T-rex bends its legs to lower the saddle by 80 cm. Slick grasps the horn, places the near boot in the stirrup, stands up on that leg and swings the free leg over the back of the saddle. The T-rex rises after Slick settles into the seat. Dismounting reverses the sequence, with one boot staying in the stirrup until the other reaches the ground.

Walk up beside either stirrup until **Mount T-rex** appears. Press the same button to get back on. You can still walk, sprint, jump, draw the pistol and take damage on foot. The camera moves to the side if you are looking directly over the tail, then returns to your viewing angle. Your health carries over. Raptors pursue Slick while the T-rex waits.

[Compare Slick’s original and updated walk and run](Preview/SlickStride.mp4). Both takes use the same scripted inputs and tracking camera in Unreal Editor. The audio comes from the updated take, boosted by 12 dB for the video.

| Action | Keyboard and mouse | Controller |
| --- | --- | --- |
| Dismount or mount | E | X / Square |
| Walk | WASD | Left stick |
| Sprint | Hold Left Shift | Hold L3 |
| Jump | Space | A / Cross |
| Draw or stow | Q | Y / Triangle |
| Bite while mounted with the pistol stowed | Left mouse button | RT / R2 |
| Fire with the pistol drawn | Left mouse button | RT / R2 |

## Mounted bite

[Watch the T-rex bite while standing, sprinting and fighting a pack](Preview/MountedBite.mp4) or [see the splash at contact](Preview/BiteImpact.jpg). The preview uses scripted inputs and a side view in Unreal Editor. The game audio is raised 10 dB for the video.

Face a nearby raptor and tap **left mouse** or **RT / R2** once the pistol is fully stowed. The T-rex snaps at the first raptor in front of it. Each bite deals **30 damage**, so two bites defeat a full-health raptor. The jaws close about a third of a second into the attack. A raptor can dodge before then, and solid cover blocks the bite. Release and press again after the 0.8-second attack to bite again.

You can keep moving during a bite. Use the orbit camera for a side view of the jaws. On foot or while getting on or off the T-rex, the attack button cannot start a bite. With the pistol drawn, holding the button still fires repeatedly.

### Edit the bite

The [Blender action](Source/Bite/MountedBite.blend) adds a lower jaw to the mounted skeleton. The [Cascadeur scene](Animations/Bite/Mounted_Bite_v2.casc) and [animation FBX](Animations/Bite/A_Mounted_Bite.fbx) span frames 0–24 at 30 fps. The [animation graph](scripts/pulse/ABP_PulseRider.dsl) layers the movement over the current stride using frame 0 as the additive reference. The [rider graph](scripts/pulse/BP_PulseRider.dsl) uses the existing `IA_FirePulse` Started event. `TickRexBite` checks for contact once as the animation crosses frame 10.

The [ElevenLabs session](https://elevenlabs.io/app/flows/MtrfGGXIWPqUNGjHEyEB) produced [four takes](Source/Bite/Originals). [master.py](scripts/bite/master.py) combines takes 2 and 4 into the [48 kHz game sound](Source/Bite/S_RexBite.wav) using NumPy, SciPy and imageio-ffmpeg. **Pause → Settings → Sound effects** adjusts the volume.

The rider sends `DT_RexBite` when the jaws connect. The [raptor](scripts/raptors/BP_Velociraptor.dsl) plays `NS_BiteBlood` at the contact point and keeps the scale glow off during recoil. The splash breaks into droplets that fall and fade. Misses leave no blood. To tune the effect, edit the [particle settings](Source/Bite/blood.json) and [drop shader](Source/Bite/Blood.hlsl), then run [blood.py](scripts/bite/blood.py) in Unreal’s asynchronous Python tool. For a fresh setup, run it before applying the rider and raptor graphs. [check_blood.py](scripts/bite/check_blood.py) tests misses, surviving and lethal hits, a pistol shot followed by a bite, and effect cleanup in a fresh play session. The previous graphs and assets are in `Backup/BeforeBiteBlood`.

To regenerate the animation, run [author.py](scripts/bite/author.py) in Blender with `Source/Rider/MountedRex.blend` open, then run [bake.py](scripts/bite/bake.py) with the local Cascadeur script server active. The Blender script writes a separate [mounted mesh with the jaw](Source/Bite/SK_MountedRex.fbx). Run [import_assets.py](scripts/bite/import_assets.py) in Unreal Editor with its file path set as `__file__`. For a fresh setup, apply the two linked graph exports and compile and save both Blueprints. Run [check_play.py](scripts/bite/check_play.py) in a fresh Play in Editor session using asynchronous Unreal Python. Stop play afterward to discard the test targets and barrier. Prior assets and graphs are in `Backup/BeforeBite`.

## Pause and settings

Press **Esc**, **P**, or the controller’s **Menu / Options** button. Gameplay freezes until you resume. In the editor, use **P** if Esc ends Play in Editor.

| Action | Keyboard and mouse | Gamepad |
| --- | --- | --- |
| Move between options | Hover, ↑ / ↓ or W / S | D-pad up / down |
| Choose an option | Click or Enter | A / Cross |
| Adjust a setting | Click the arrows, ← / → or A / D | D-pad left / right |
| Go back or resume | Esc, P or Backspace | B / Circle or Menu / Options |

The [pause menu](Preview/PauseMenu.png) offers Resume, Restart Level, Settings and Quit Game. Restart and Quit open a confirmation with Cancel selected. [Settings](Preview/PauseSettings.png) saves the volume of the rider, environment and raptor sounds, look sensitivity and vertical look inversion immediately. The editor and installed app each keep their own settings.

The menu uses `BP_PulseRider` for input and `BP_PulseHUD` for drawing and mouse hit testing. The Enhanced Input actions, UI textures and `SG_RexOptions` save class are in `/Game/Pause`. The [menu source](scripts/menu) includes the control and HUD graphs and artwork generator. Before the update, the rider, HUD and input mappings were backed up in `Backup/BeforePause`.

## Sounds of Prehistoric Period Forest Clearing

[Listen to a ride through Prehistoric Period Forest Clearing](Preview/RainMeadowAudio.mp3). This stereo recording comes from Unreal's game mix with a 12 dB gain increase and short fades for the preview. Use **Pause → Settings → Sound effects** to adjust the volume of the meadow, the T. rex and the rider together.

The T. rex makes a low thud on grass and kicks up water in puddles. Each foot triggers its own sound as it touches down. Sprinting increases the weight of each step. Jumping triggers a grunt and a single heavy impact on landing. Each action alternates between three takes with small pitch changes. The background is a 52-second stereo loop.

The [ElevenLabs collection](https://elevenlabs.io/app/flows/lc0eITr7wFdZyWCLvofD) contains 20 takes. The [original recordings](Source/Sound/Originals), [generation details](Source/Sound/sources.json), and [finished WAVs](Source/Sound) are local. The game plays the 13 imported sounds from `/Game/RainAudio` offline.

[master.py](scripts/sound/master.py) rebuilds the WAVs using Python, NumPy, SciPy and FFmpeg. [import_sounds.py](scripts/sound/import_sounds.py) and [rider.py](scripts/sound/rider.py) run in Unreal Editor. [events.dsl](scripts/sound/events.dsl) contains the audio events. The [full rider graph](scripts/pulse/BP_PulseRider.dsl) includes the calls from Begin Play, Tick and the settings menu. If you change the water level, update the ground height checks in `StepAt` and `OnLanded`. The puddles currently share a water surface at Z = 0 cm.

## Update the installed app

1. In Unreal Editor, choose **File → Save All**. You can leave the editor open.
2. Quit Chrono Demise if it is running.
3. Double-click [Build Mac Game.command](Build%20Mac%20Game.command) in this folder. Wait for the **Installed** message, then open **Applications → Chrono Demise**.

The script packages the saved Prehistoric Period Forest Clearing level with Unreal Engine 5.9 and Xcode. It builds a Shipping app from a temporary copy and signs it for local use on this Mac. It keeps each build log in `build/mac/build.*/build.log`. When replacing an earlier app it moves that app into the same build folder as `Previous/Chrono Demise.app.backup`. To restore a backup, quit the game, move the current app aside, remove the `.backup` suffix from the previous copy and move it to Applications. The [Dock icon](scripts/mac/DockIcon.swift) is generated as part of the build.

For a manual build, follow [Epic’s packaging guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/packaging-your-project). Choose Mac and Shipping. The script also handles the app name, local signing, icon and installation.

The Mac build sets `r.SceneCulling.Async.Update=0` in its temporary engine configuration. This keeps visibility updates off the background task that crashed in a paused Unreal 5.9 playtest. The editor’s rendering settings stay unchanged.

## Game artwork

The [wordmark](Source/Brand/Wordmark.png), [app icon](Source/Brand/Dock.png) and [launch screen](Source/Brand/Launch.png) share artwork from [DockIcon.swift](scripts/mac/DockIcon.swift). The menu uses the wordmark on all four screens.

To regenerate these files from the workspace root, run `xcrun swift scripts/mac/DockIcon.swift Source/Brand --brand` followed by `xcrun swift scripts/menu/MenuArt.swift Source/Menu`. Reimport `T_PauseType` in Unreal after changing the wordmark. The game splash is a 24-bit BMP copy of `Source/Brand/Launch.png` in the Unreal project's `Content/Splash/Splash.bmp`.

## Play in Unreal Editor

Open `ChronoDemise/ChronoDemise.uproject` in Unreal Engine 5.9. The starting level is **Prehistoric Period Forest Clearing** (`/Game/Meadow/Lvl_RainMeadow`). Press **Play** and click the viewport.

Use **WASD** to move and the **mouse** to orbit the camera. Hold **Left Shift** while moving to sprint, or hold the **left stick button (L3)** on a gamepad. Release it to walk. Press **Space** to jump at any speed. Release the movement keys to settle into the idle animation.

### Project files

On the original development Mac, the live project is `~/Documents/Unreal Projects/ChronoDemise/ChronoDemise.uproject`. The Mac build script uses that project when present and otherwise builds the copy in this repository. Git tracks the repository copy only. Local backups and packaged builds stay outside version control.

When syncing changes from the live project, keep the repository’s `AndroidFileServer` editor exclusion and leave any local `SecurityToken` out of `DefaultEngine.ini`. This prevents Unreal Editor from writing a device access token into a tracked file.

The Unreal project and Mac build use `ChronoDemise` internally. The game window, menus and installed app display **Chrono Demise**. The production workspace is `~/projects/chrono-demise`. Keep [Source](Source), [Animations](Animations) and [scripts](scripts) together there so Unreal can find the files when you reimport assets.

## Velociraptor packs

[Watch one shot draw the whole pack](Preview/PackAlert.mp4). In this Unreal Editor playtest, Slick hits one flanking raptor from the starting position and all three rush in to bite. The clip uses scripted inputs and adds 9 dB to the game audio.

[Watch a pack attack with sound](Preview/RaptorStrike.mp4) or [see a hit up close](Preview/RaptorStrike.png). The clip uses Unreal Editor gameplay with scripted player inputs and alternate cameras for the patrol and bites. The preview raises the stereo mix by 9 dB. The [earlier silent encounter](Preview/Raptors.mp4) shows all three raptors attacking together.

Prehistoric Period Forest Clearing contains two packs of three wild velociraptors. To play in the editor, press **Play** and ride straight ahead toward the first pack. The second patrol is to the right of the starting path. Use [Build Mac Game.command](Build%20Mac%20Game.command) to update an earlier installed version.

- Approaching within 9.4 m of any active raptor alerts its pack. One closes from the front while the others move to opposite sides. If you only approached, sprint more than 17.7 m from the center of the patrol to break pursuit.
- On foot or mounted, hitting a raptor or firing within 1 m of one alerts its whole pack, even from beyond the normal patrol boundary. If the shot takes one down, the survivors still attack. The other pack stays on patrol unless you alert it separately.
- After a shot alerts the pack, get outside the 17.7 m patrol boundary and increase your distance from the nearest living raptor by more than 9.4 m from the closest point of the chase. Another hit or close miss resets that distance.
- Each bite checks range, facing and obstructions again 0.4 seconds into the lunge. A hit costs 8 of your 100 health points. The health bar appears on the first hit. Further hits within 0.65 seconds are ignored. At zero health the level fades out and restarts.
- Each raptor has 45 health points. A pistol hit deals 15, interrupts a bite and briefly pushes the raptor back. The third hit produces a larger burst and a heavier landing. The fallen raptor stops blocking movement and disappears after six seconds. Restarting the level restores both packs.

In the Outliner, open **Gameplay → Raptors**. `Pack East` and `Pack North` each reference three separate characters. Each controller's `WakeRadius` and `Leash` are in centimeters. The [controller](scripts/raptors/BP_RaptorPack.dsl), [raptor](scripts/raptors/BP_Velociraptor.dsl) and [animation](scripts/raptors/ABP_Raptor.dsl) Blueprints are saved in `/Game/Raptors`. The raptors use Character Movement and direct steering on the open meadow. A large obstacle can interrupt pursuit. [check_play.py](scripts/raptors/check_play.py) tests the two groups, a dodge, health and defeat in a fresh Play in Editor session using the asynchronous Unreal Python tool.

Run [check_alert.py](scripts/raptors/check_alert.py) and [check_pulse.py](scripts/raptors/check_pulse.py) in separate fresh Play in Editor sessions. The first checks hits on all six raptors, pack isolation, escape and lethal damage. The second uses game inputs to test stray shots, an obstructed shot and a close miss on foot. The previous rider, raptor and pack Blueprints are in `Backup/BeforePackAlert`.

### Raptor animation

[Compare the original and refined motion](Preview/RaptorMotion.mp4) at normal and half speed. This silent comparison uses the same Blender rig, camera and playback speed for each pair. [Watch the pack in Prehistoric Period Forest Clearing](Preview/RaptorMotion_Unreal.mp4) for a closer look at the imported clips. The Unreal Editor playtest uses tracking cameras, scripted hits and slow motion. The video adds 9 dB to the game audio.

| Clip | What to look for |
| --- | --- |
| [Walk](Animations/Raptor/Raptor_Walk.casc) | The hips shift over the supporting foot. The toes stay planted through push-off. |
| [Run](Animations/Raptor/Raptor_Run.casc) | The legs compress and extend into a brief airborne phase. The neck keeps the gaze level. |
| [Bite](Animations/Raptor/Raptor_Bite.casc) | A crouch loads the hind legs. The left foot steps in and the forearms reach at slightly different times. The jaws close on frame 12. |
| [Left hit](Animations/Raptor/Raptor_HitL.casc) and [right hit](Animations/Raptor/Raptor_HitR.casc) | The chest moves first, then the head and tail follow. One leg steps out to catch the weight. |
| [Fall](Animations/Raptor/Raptor_Fall.casc) | The trailing foot gives way and the body rolls onto its side. The head, tail and upper limbs settle separately. |
| [Idle](Animations/Raptor/Raptor_Idle.casc) | The raptor pauses between glances while the ribs and tail move with the breath. |

Open the [Blender action library](Source/Raptor/Raptor_Motion.blend) and select an action on the armature in the Action Editor. The original [bind rig](Source/Raptor/Raptor.blend) has 24 bones and 18,688 triangles. The [Meshy source](Source/Raptor/Meshy.glb) contains the 2K maps.

The [motion curves](scripts/raptors/motion.py) drive both the [Blender actions](scripts/raptors/actions.py) and [Cascadeur export](scripts/raptors/cascade.py). Each [30 fps Cascadeur take and animation FBX](Animations/Raptor) keeps its original duration. The walk covers 110 cm per cycle and the run covers 204 cm. Unreal supplies the forward movement. Keep bite contact at 0.4 seconds so the jaws close when damage is checked.

[check_motion.py](scripts/raptors/check_motion.py) evaluates the skinned Blender mesh, loop seams, jaw timing, foot heights and final rest pose on a level surface. [update_motion.py](scripts/raptors/update_motion.py) reimports the clips into Unreal on the existing skeleton. The previous motion curves, Cascadeur files, FBXs and Unreal assets are in `Backup/BeforeRaptorMotion`.

### Raptor audio and impact effects

The [ElevenLabs session](https://elevenlabs.io/app/flows/paOQkeCy3euegaakmtLY) produced [28 takes](Source/Raptor/Audio/Originals). The [15 game sounds](Source/Raptor/Audio) include patrol chirps, a pack alarm, claw steps, bites, hit reactions and falls. One surviving raptor calls when a group starts chasing. The bite sound starts 0.12 seconds into the lunge so the jaws snap at contact. The thump follows the body to the ground.

The game spatializes each sound at its source. Steps fade out by 14.8 m, voices by 25.9 m and impacts by 35.5 m. The sound effects setting controls all three groups. To rebuild the mono 48 kHz WAVs from the saved takes, run [master.py](scripts/raptors/fx/master.py). The [Unreal import script](scripts/raptors/fx/import_assets.py) sets the attenuation assets in `/Game/Raptors/Audio`.

Hits alternate between the [left](Animations/Raptor/Raptor_HitL.casc) and [right](Animations/Raptor/Raptor_HitR.casc) Cascadeur reactions. Each lasts 0.4 seconds. On pistol hits, `NS_RaptorStrike` adds a [broken ring](Source/Raptor/FX/Fracture.hlsl) and sparks at the point of contact. [StrikeGlow](Source/Raptor/FX/Scales.hlsl) lights the scales for 0.165 seconds. The previous raptor Blueprints, skeleton and material are in `Backup/BeforeRaptorFX`.

## Shooting on foot and in the saddle

[Watch the updated firing effects in the Mac game](Preview/PulseVFX.mp4) or [inspect a single frame](Preview/PulseVFX.jpg). The clip shows the first shot and a burst at regular game speed. Preview audio is raised 9.5 dB with short fades at the ends.

`NS_PulseBlaze` creates a blue-white flash, expanding arcs, cyan streaks and smaller amber sparks. A short blue light catches the rider and saddle. `NS_PulseScatter` only plays at a hit and sends sparks out along the surface normal. Both Niagara systems live in `/Game/Pulse/FX`. Unreal prepares two flash components and three impact components at level load and reuses them during bursts.

The [effect settings and shaders](Source/Pulse/VFX) and [Unreal setup scripts](scripts/pulse/vfx) are saved with the project. Run `materials.py` first, then load `niagara.py` in Unreal's MCP Python tool and run `await configure_all()` to apply the settings. The [rider graph](scripts/pulse/BP_PulseRider.dsl) calls `SpawnPulseVFX` once per shot. The old graph and Blueprint are backed up in `Backup/BeforePulseVFX`.

[Listen to the updated pistol in Prehistoric Period Forest Clearing](Preview/PulsePistol.mp3). This recording from Unreal includes two single shots, then a burst while riding. The preview adds 9.5 dB and short fades. [The earlier video](Preview/MountedPulse.mp4) shows the original animation and effects.

Each shot combines a low impact and an electrical snap. The rider selects among three stereo takes without repeating the last one and varies pitch slightly. The game loads these short clips as 48 kHz PCM with the character. **Pause → Settings → Sound effects** controls their volume.

The [eight ElevenLabs takes](Source/Pulse/Audio/Originals) and [generation details](Source/Pulse/Audio/sources.json) are saved locally. Run [master_pulse.py](scripts/pulse/master_pulse.py) with NumPy, SciPy and FFmpeg to rebuild the three WAVs. Run [import_sounds.py](scripts/pulse/import_sounds.py) in Unreal Editor to refresh the sounds and their loading settings. The original cue and rider Blueprint are in `Backup/BeforePulseAudio`.

| Action | Keyboard and mouse | Gamepad |
| --- | --- | --- |
| Draw or stow | Q | Y / Triangle |
| Aim while drawn | Move the mouse | Right stick |
| Fire once or hold for repeated shots | Left mouse button | RT / R2 |

The pistol starts on Slick's right thigh. Drawing it brings the camera over the right shoulder and turns Slick or the mounted T. rex to follow the view. The reticle marks the aim point. A tap during the draw queues one shot. Stowing it ends fire, restores the orbit camera and returns the right hand to the saddle. You can walk, sprint and jump throughout.

The default pawn is `/Game/Pulse/BP_PulseRider`. Its [animation Blueprint](scripts/pulse/ABP_PulseRider.dsl) layers the right arm over both sets of movement clips. The [character Blueprint](scripts/pulse/BP_PulseRider.dsl) sends 15 points of Unreal damage per hit and checks for scenery between the rider and the aim point. [BP_PulseHUD](scripts/pulse/BP_PulseHUD.dsl) draws the reticle. The two actions `IA_TogglePulse` and `IA_FirePulse` live in `/Game/Pulse` and are mapped in `/Game/Input/IMC_Default`.

The [Blender file](Source/Pulse/SlickPulse.blend), textures and audio cues are in `Source/Pulse`. The source scripts and graph exports are in `scripts/pulse`. The game runs from the saved Unreal assets. To revert to the previous mounted controls, set the default pawn to `BP_MountedRex` and the HUD class to `HUD` in `BP_ThirdPersonGameMode`, then compile and save. Backups are in `Backup/BeforePulse`.

## Slick and the mounted T. rex

[Watch the mounted playtest](Preview/MountedRex.mp4). The original mounted pawn is `/Game/MountedRex/BP_MountedRex`. It uses the existing movement and sprint inputs, with a higher camera to keep the rider in frame.

- [Slick.blend](Source/Rider/Slick.blend) has the standalone robot with a root and 19 articulated rider bones. [MountedRex.blend](Source/Rider/MountedRex.blend) has the seated bind pose, fitted stirrups, grips, and shared skeleton. The robot, saddle and dinosaur animate together. The active player switches to a separate body mesh for walking on foot.
- Open the mounted clips in Cascadeur to edit [idle](Animations/Rider/Mounted_Idle.casc), [walk](Animations/Rider/Mounted_Walk.casc), [run](Animations/Rider/Mounted_Run.casc), [jump](Animations/Rider/Mounted_Jump.casc), [stationary landing](Animations/Rider/Mounted_Land.casc), [walking landing](Animations/Rider/Mounted_LandStride.casc) or [running landing](Animations/Rider/Mounted_LandRun.casc). Each scene uses the 30 fps dinosaur motion and keys the rider relative to the saddle. The wrists hold the grips and the boots stay in the stirrups while the elbows, knees and spine absorb movement.
- The animation-only FBXs are beside those scenes. Reimport the matching `A_Mounted_*` sequence in `/Game/MountedRex` after editing. The [animation graph](scripts/rider/ABP_MountedRex.dsl) keeps the existing stride timing and jump logic. [Rider motion](scripts/rider/pose.py) defines the joint centers, limb targets and posture curves.
- To play without Slick again, stop Play and set Default Pawn Class in `/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode` to `BP_SaddleRex`. Compile and save. The previous game mode is backed up under `Backup/BeforeRider`.

### Editing the mount animations

[SlickTraversal.blend](Source/Mount/SlickTraversal.blend) holds the eight actions on the shared skeleton. The [Cascadeur scenes and animation-only FBX files](Animations/Mount) use 30 fps. Open the latest versions below to edit the clips used in the game.

| Movement | Cascadeur scene |
| --- | --- |
| On foot | [Idle](Animations/Mount/Slick_Idle.casc), [walk](Animations/Mount/Slick_Walk_v2.casc), [run](Animations/Mount/Slick_Run_v3.casc), [jump](Animations/Mount/Slick_Air_v2.casc) |
| Dismount | [Left](Animations/Mount/Slick_DropL_v4.casc), [right](Animations/Mount/Slick_DropR_v4.casc) |
| Mount | [Left](Animations/Mount/Slick_BoardL_v4.casc), [right](Animations/Mount/Slick_BoardR_v4.casc) |

[stride.py](scripts/mount/stride.py) rolls each boot from heel to toe and turns the shoulders against the hips. The walk covers 151 cm in 32 frames and the run covers 256 cm in 22 frames at the authored rate. The animation Blueprint scales playback to the character’s speed, up to 164 cm/s walking and 380 cm/s sprinting. Run [check_stride.py](scripts/mount/check_stride.py) in Blender with `Source/Mount/SlickTraversal.blend` open to check foot contact on level ground, knee bend, arm swing, loop seams and footstep timing. Previous files are in `Backup/BeforeSlickStride`.

[seat.py](scripts/mount/seat.py) solves the hand, knee and foot positions for both sides. Mounts run 111 frames (3.7 seconds) and dismounts run 105 frames (3.5 seconds) at 30 fps, plus the first key at frame 0. If you change the durations, update the animation times, camera movement and contact sounds in `TickTransfer` on [BP_PulseRider](scripts/pulse/BP_PulseRider.dsl).

The [Blender script](scripts/mount/author.py) starts with `Source/Rider/MountedRex.blend`, separates the two meshes and keys each action using [motion.py](scripts/mount/motion.py). [bake.py](scripts/mount/bake.py) sends the resulting poses to Cascadeur and saves numbered scene revisions. [import_assets.py](scripts/mount/import_assets.py) imports the animation FBXs into `/Game/Mount`. To update just the four saddle transitions, run Blender with `-- --motion-only` after the script path. Check the resulting frames with [check_contacts.py](scripts/mount/check_contacts.py), then run `bake.py BoardL BoardR DropL DropR` and [update_transitions.py](scripts/mount/update_transitions.py) in the respective Cascadeur and Unreal workflows. The active clips are already imported. The previous transitions are backed up under `Backup/BeforeStirrups`.

[BP_PulseRider](scripts/pulse/BP_PulseRider.dsl) checks the landing area, moves the player capsule, controls the camera and creates one [waiting T-rex](scripts/mount/BP_WaitingRex.dsl). [ABP_PulseRider](scripts/pulse/ABP_PulseRider.dsl) selects the correct side and offsets Slick's height to match the ground. The parked dinosaur has a body capsule. Its head and tail can overlap nearby scenery. [check_play.py](scripts/mount/check_play.py) tests the new controls in a fresh session on this map using Unreal's asynchronous Python tool. The earlier player, animation, HUD, skeleton and input assets are in `Backup/BeforeMount`.

## Prehistoric Period Forest Clearing

[Watch a ride through the updated water](Preview/MeadowWater.mp4) or [compare the original and updated puddles](Preview/WaterComparison.html). The preview uses the Mac game with an 11 dB audio boost and short fades. The field has 20 shallow puddles, wildflowers and a ring of conifers. [Earlier meadow footage](Preview/RainMeadow.mp4) shows the original surface.

[Watch the T-rex walk beside a puddle](Preview/InwardRipples.mp4) or [compare the old and new ripples at half speed](Preview/RippleComparison.mp4). These clips use Unreal Editor. The walk uses real footstep events with scripted movement, alternate camera angles and a 12 dB preview gain. The silent comparison triggers one walking-strength ground pulse in each view.

A heavy step on land starts a faint ripple along the shoreline. The wave follows the shape of the bank, travels inward and fades as it reaches the center. Sprinting and landing send stronger waves. A foot entering the water still makes an outward splash at the contact point. The wind continues to move the surface when you stop.

`BP_PulseRider` calls `GroundPulse` on grounded steps and landings even with the sound muted. Five slots in `MPC_Steps` store impact positions, times and strengths. `M_Rainwater` uses the 256 × 256 center lookup for the delay, distance falloff and crossing time of each pool. Ground pulses fade out by 12.5 m. The [shoreline map](Source/Meadow/T_BasinInflow.png) stores progress from bank to center in red and the inward direction in green and blue. The material fades out the effect near convergence. `BP_PuddleRipples` controls the separate wet foot contacts.

The 20 water shapes form 17 continuous pools. [check_inflow.py](scripts/meadow/water/check_inflow.py) checks that each pool has a single destination and that successive wavefronts move closer to it. The original outward-wave material and source are in `Backup/BeforeInwardRipples`.

The ground mesh controls movement across the banks. The water material combines a baked depth map with the shoreline's loam texture to simulate the submerged bed. Two scrolling layers of wind ripples bend the reflections. The surface stays opaque and reuses the valley capture. Newly placed submerged objects will remain hidden below the surface.

For the earlier outward-wave material with simulated sprint impacts, the median frame time at the starting view changed from 35.63 to 35.26 ms. At the bank it changed from 36.98 to 37.05 ms. Each comparison alternated the previous and updated water materials at 2859 × 1782 in Unreal Editor on this Mac, with 144 measured frames per material per view. Small differences include normal frame-to-frame variation.

For the earlier water upgrade, the old and new materials alternated in the same Unreal Editor play session at 2859 × 1782. Each view used four runs per material, discarding 13 warmup frames and measuring 40 frames per run. Median frame time changed by −0.02 ms at the start, +0.07 ms with the rider standing in the water and +0.45 ms in a close-up of the bank. These are fixed-camera tests on this Mac.

If you reshape the basins, regenerate `SM_Meadow.npz` and `SM_Pools.npz` with the terrain export. Run [bake.py](scripts/meadow/water/bake.py) and [centers.py](scripts/meadow/water/centers.py) with NumPy, SciPy and Pillow. In Unreal, run [import_data.py](scripts/meadow/water/import_data.py) and [import_centers.py](scripts/meadow/water/import_centers.py) with the [meadow editor context](scripts/meadow/editor_context.py) before rebuilding `pools()` in [materials.py](scripts/meadow/materials.py). The maps cover 64 m centered on the level origin at Z = 0 cm. [impacts.py](scripts/meadow/water/impacts.py) defines the parameter slots and the rider's `TremorSlot` counter. The previous assets and graph are in `Backup/BeforeGroundRipples`.

- Find the level and its assets under `/Game/Meadow`. Use Unreal's Foliage mode to edit the grass, trees, flowers, reeds and stones.
- To return to the arena, open `/Game/ThirdPerson/Lvl_ThirdPerson`. To make it permanent, choose that level for both the Editor Startup Map and Game Default Map in Project Settings → Maps & Modes. The previous settings are in `Backup/BeforeMeadow/DefaultEngine.ini`.
- [Source meshes and planting data](Source/Meadow) and [production scripts](scripts/meadow) are kept here for editing. The Unreal Python passes share the definitions in `editor_context.py` and target this project's existing assets. The game runs from the saved project without those scripts.

The field uses [CC0 textures from Poly Haven](https://polyhaven.com/license) including [leafy grass](https://polyhaven.com/a/leafy_grass), [mud and stones](https://polyhaven.com/a/brown_mud_rocks_01), [mossy rock](https://polyhaven.com/a/rock_pitted_mossy), [grass blades](https://polyhaven.com/a/grass_medium_01) and [fir bark and branches](https://polyhaven.com/a/fir_tree_01).

## Original arena

[Watch the play test](Preview/SaddleRex_Unreal.mp4) to see the walk and turns recorded in the Unreal viewport.

## Sprint

[Watch the sprint test](Preview/SaddleRex_Sprint.mp4) to see a walk, a sprint, a running jump and a return to walking.

- `/Game/Input/Actions/IA_Sprint` is a Boolean Enhanced Input action in `/Game/Input/IMC_Default`. `BP_SaddleRex` raises Max Walk Speed from 155 to 420 cm/s on Started and restores it on Completed or Canceled.
- The [run cycle](Animations/Rex_Run.casc) covers 280 cm over 20 frames at 30 fps. Frame 20 repeats frame 0. The animation Blueprint blends the walk and run between 165 and 360 cm/s. Both players use the `RexFeet` sync group. The play rates use horizontal speed and the blended stride length.
- The [sprint landing](Animations/Rex_LandRun.casc) absorbs the impact before the next full stride. The airborne clip and jump physics are unchanged.
- The previous animation and character Blueprints, graph text and default input mapping are in `Backup/BeforeSprint`.

## Edit the character

- [Compare the tail shading](Preview/TailComparison.html) or [view the overhead stills](Preview/TailShading.jpg) with the original on top. Both versions of the mounted character have 61,744 triangles.
- The [Blender shading script](scripts/tail/shade.py) smooths the tail and hips while preserving sharp edges on the gear. Both rig builders call it. To refresh existing rigs, run [export.py](scripts/tail/export.py) in Blender background mode with `-- --apply` to update both base rigs. Reimport the standalone SaddleRex mesh with **Import Normals**. For the mounted mesh, follow [Edit the bite](#edit-the-bite) to retain the jaw.
- [Walk](Animations/Rex_Walk.casc) and [idle](Animations/Rex_Idle.casc) are Cascadeur scenes with keyed joint transforms. The 30 fps loops span frames 0–32 and 0–96 respectively. The final pose repeats the first one.
- [Blender rig](Source/SaddleRex.blend) contains the skinned model. The mesh is about 5.5 m long. All four textures and the bind-pose FBX are in `Source`. The combined animated FBX files are in `Source/Animated`.
- Unreal uses the animation-only exports in `Animations`. To update a clip, export its joint animation over the matching FBX, then reimport that animation in `/Game/SaddleRex`.
- `BP_SaddleRex` inherits the template's input layout through a copy of its character Blueprint. `ABP_SaddleRex` blends the idle, walk and run by horizontal speed. The walk covers 147.4 cm per cycle at a reference speed of 138.1875 cm/s. The character's top walking speed is 155 cm/s. The capsule handles movement collision. The nose and tail can overlap scenery in tight spaces.
- [Watch the jump test](Preview/SaddleRex_Jump.mp4). The [airborne clip](Animations/Rex_Jump.casc) runs from takeoff through the tuck to full leg extension. Unreal controls the height. The animation graph samples the clip using vertical speed, with 500 cm/s at launch and 0 at the apex. After contact, ground speed blends the [standing landing](Animations/Rex_Land.casc), [walking landing](Animations/Rex_LandStride.casc) and [sprint landing](Animations/Rex_LandRun.casc). A new jump can interrupt recovery.
- The pre-jump animation Blueprint and graph are in `Backup/ABP_SaddleRex_before_jump.uasset` and `Backup/before_jump.dsl`. The current graph is in `scripts/ABP_SaddleRex.dsl`.

## Restore the mannequin

Stop Play. Open `/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode`, select Class Defaults, set Default Pawn Class to `BP_ThirdPersonCharacter`, compile, and save. The original character and map are unchanged. A copy of the original game mode is in `Backup`.

The scripts are local production files for this project. The Unreal setup steps have already run.
