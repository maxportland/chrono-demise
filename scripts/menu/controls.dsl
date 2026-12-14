(event `RestoreOptions`
  (set `self.SoundStep` 4)
  (set `self.LookStep` 2)
  (set `self.ReverseY` false)
  (set `self.MouseRow` -1)
  (bind HasPrefs (`GameplayStatics.DoesSaveGameExist` "RexSettings_01" 0))
  (if HasPrefs
    (bind Existing (`GameplayStatics.LoadGameFromSlot` "RexSettings_01" 0))
    (bind (Prefs ValidPrefs) (cast `/Game/Pause/SG_RexOptions` Existing :!pure true))
    (if ValidPrefs
      (set `self.SoundStep` (`KismetMathLibrary.Clamp` (`/Game/Pause/SG_RexOptions.SoundStep` Prefs) 0 4))
      (set `self.LookStep` (`KismetMathLibrary.Clamp` (`/Game/Pause/SG_RexOptions.LookStep` Prefs) 0 4))
      (set `self.ReverseY` (`/Game/Pause/SG_RexOptions.ReverseY` Prefs)))))

(event `StoreOptions`
  (`self.SetFieldVolume`)
  (bind Obj (`GameplayStatics.CreateSaveGameObject` "/Game/Pause/SG_RexOptions.SG_RexOptions_C"))
  (bind (Prefs ValidPrefs) (cast `/Game/Pause/SG_RexOptions` Obj :!pure true))
  (if ValidPrefs
    (set `/Game/Pause/SG_RexOptions.SoundStep` Prefs (`self.SoundStep`))
    (set `/Game/Pause/SG_RexOptions.LookStep` Prefs (`self.LookStep`))
    (set `/Game/Pause/SG_RexOptions.ReverseY` Prefs (`self.ReverseY`))
    (`GameplayStatics.SaveGameToSlot` Prefs "RexSettings_01" 0)))

(event `PauseRiding`
  (bind PC (`GameplayStatics.GetPlayerController` 0))
  (set `self.PulseHeld` false)
  (set `self.PulseQueued` false)
  (set `self.MouseRow` -1)
  (set `self.MenuIndex` 0)
  (set `self.MenuPage` 1)
  (`GameplayStatics.SetGamePaused` true)
  (set `PlayerController.bShowMouseCursor` PC true)
  (`WidgetBlueprintLibrary.SetInputMode_GameAndUIEx` PC _ "DoNotLock" false false))

(event `ResumeRiding`
  (bind PC (`GameplayStatics.GetPlayerController` 0))
  (set `self.ResumeLockUntil` (+ (`GameplayStatics.GetTimeSeconds`) 0.12))
  (set `self.MenuPage` 0)
  (set `self.MouseRow` -1)
  (set `PlayerController.bShowMouseCursor` PC false)
  (`WidgetBlueprintLibrary.SetInputMode_GameOnly` PC false)
  (`GameplayStatics.SetGamePaused` false))

(event `MenuReturn`
  (if (== (`self.MenuPage`) 1)
    (`self.ResumeRiding`)
    (elif (> (`self.MenuPage`) 1)
      (set `self.MenuIndex` (`KismetMathLibrary.SelectInt` 2 (`KismetMathLibrary.SelectInt` 1 3 (== (`self.MenuPage`) 3)) (== (`self.MenuPage`) 2)))
      (set `self.MenuPage` 1)
      (set `self.MouseRow` -1))))

(event `MenuNavigate`
  (params (Direction :type Integer))
  (bind Last (`KismetMathLibrary.SelectInt` 1 3 (> (`self.MenuPage`) 2)))
  (bind Next (+ (`self.MenuIndex`) Direction))
  (if (> (`self.MenuPage`) 0)
    (set `self.MenuIndex` (`KismetMathLibrary.SelectInt` 0 (`KismetMathLibrary.SelectInt` Last Next (< Next 0)) (> Next Last)))))

(event `MenuAdjust`
  (params (Direction :type Integer) (Cycle :type Boolean))
  (if (== (`self.MenuPage`) 2)
    (bind IsSound (== (`self.MenuIndex`) 0))
    (bind Current (`KismetMathLibrary.SelectInt` (`self.SoundStep`) (`self.LookStep`) IsSound))
    (bind Updated (+ Current Direction))
    (bind Value (`KismetMathLibrary.SelectInt` 0 (`KismetMathLibrary.Clamp` Updated 0 4) (and Cycle (> Updated 4))))
    (if IsSound
      (set `self.SoundStep` Value)
      (elif (== (`self.MenuIndex`) 1)
        (set `self.LookStep` Value)
      (elif (== (`self.MenuIndex`) 2)
        (set `self.ReverseY` (not (`self.ReverseY`))))))
    (`self.StoreOptions`)))

(event `MenuChoose`
  (params (Pointer :type Boolean))
  (if (== (`self.MenuPage`) 1)
    (if (== (`self.MenuIndex`) 0)
      (`self.ResumeRiding`)
      (else
        (set `self.MenuPage` (`KismetMathLibrary.SelectInt` 2 (`KismetMathLibrary.SelectInt` 3 4 (== (`self.MenuIndex`) 1)) (== (`self.MenuIndex`) 2)))
        (set `self.MenuIndex` 0)
        (set `self.MouseRow` -1)))
    (elif (== (`self.MenuPage`) 2)
      (if (== (`self.MenuIndex`) 3)
        (`self.MenuReturn`)
        (else (`self.MenuAdjust` (`KismetMathLibrary.SelectInt` -1 1 (and Pointer (`self.MouseMinus`))) (not Pointer))))
    (elif (> (`self.MenuPage`) 2)
      (if (== (`self.MenuIndex`) 0)
        (`self.MenuReturn`)
        (elif (== (`self.MenuPage`) 3)
          (`self.ResumeRiding`)
          (bind Level (`GameplayStatics.GetCurrentLevelName` true))
          (`GameplayStatics.OpenLevel` (`KismetStringLibrary.Conv_StringToName` Level) true "")
        (else
          (`KismetSystemLibrary.QuitGame` (`GameplayStatics.GetPlayerController` 0) "Quit" false))))))))

(event `EnhancedInput|/Game/Pause/IA_Pause`
  (:`Started` (if (== (`self.MenuPage`) 0) (`self.PauseRiding`) (else (`self.MenuReturn`)))))

(event `EnhancedInput|/Game/Pause/IA_MenuUp`
  (:`Started` (`self.MenuNavigate` -1)))

(event `EnhancedInput|/Game/Pause/IA_MenuDown`
  (:`Started` (`self.MenuNavigate` 1)))

(event `EnhancedInput|/Game/Pause/IA_MenuLeft`
  (:`Started` (`self.MenuAdjust` -1 false)))

(event `EnhancedInput|/Game/Pause/IA_MenuRight`
  (:`Started` (`self.MenuAdjust` 1 false)))

(event `EnhancedInput|/Game/Pause/IA_MenuBack`
  (:`Started` (`self.MenuReturn`)))

(event `EnhancedInput|/Game/Pause/IA_MenuSelect`
  (:`Started` (`self.MenuChoose` false)))

(event `EnhancedInput|/Game/Pause/IA_MenuClick`
  (:`Started` (if (and (> (`self.MenuPage`) 0) (>= (`self.MouseRow`) 0))
      (set `self.MenuIndex` (`self.MouseRow`))
      (`self.MenuChoose` true))))

(event `EnhancedInput|/Game/Input/Actions/IA_Jump`
  (:`Started`
    (if (>= (`GameplayStatics.GetTimeSeconds`) (`self.ResumeLockUntil`)) (`self.Jump` :!label startjump)))
  (:`Completed`
    (`self.StopJumping` :!label stopjump)))

(event `self.Touch Jump Start` (goto startjump))
(event `self.Touch Jump End` (goto stopjump))

(fn `Aim`
  (params (`X Axis` :type "Float (single-precision)") (`Y Axis` :type "Float (double-precision)"))
  (bind Gain (+ 0.5 (* 0.25 (`self.LookStep`))))
  (`self.AddControllerYawInput` (* `X Axis` Gain))
  (`self.AddControllerPitchInput` (* (* `Y Axis` Gain) (`KismetMathLibrary.SelectFloat` -1.0 1.0 (`self.ReverseY`)))))
