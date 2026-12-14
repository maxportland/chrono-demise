(event `PlayStep`
  (params (Loudness :type "Float (double-precision)"))
  (if (> (`self.SoundStep`) 0)
    (set `self.StepPick` (+ (`self.StepPick`) (`KismetMathLibrary.RandomIntegerInRange` 1 2)))
    (if (> (`self.StepPick`) 3)
      (set `self.StepPick` (- (`self.StepPick`) 3)))
    (bind Level (* Loudness (* 0.25 (`self.SoundStep`))))
    (bind Pitch (`KismetMathLibrary.RandomFloatInRange` 0.94 1.04))
    (if (== (`self.StepPick`) 1)
      (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Step1.S_Step1" Level Pitch 0.0 _ self false)
      (elif (== (`self.StepPick`) 2)
        (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Step2.S_Step2" Level Pitch 0.0 _ self false)
        (else
          (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Step3.S_Step3" Level Pitch 0.0 _ self false))))))

(event `PlaySplash`
  (params (Loudness :type "Float (double-precision)"))
  (if (> (`self.SoundStep`) 0)
    (set `self.SplashPick` (+ (`self.SplashPick`) (`KismetMathLibrary.RandomIntegerInRange` 1 2)))
    (if (> (`self.SplashPick`) 3)
      (set `self.SplashPick` (- (`self.SplashPick`) 3)))
    (bind Level (* Loudness (* 0.25 (`self.SoundStep`))))
    (bind Pitch (`KismetMathLibrary.RandomFloatInRange` 0.955 1.06))
    (if (== (`self.SplashPick`) 1)
      (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Splash1.S_Splash1" Level Pitch 0.0 _ self false)
      (elif (== (`self.SplashPick`) 2)
        (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Splash2.S_Splash2" Level Pitch 0.0 _ self false)
        (else
          (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Splash3.S_Splash3" Level Pitch 0.0 _ self false))))))

(event `PlayGrunt`
  (params (Loudness :type "Float (double-precision)"))
  (if (> (`self.SoundStep`) 0)
    (set `self.GruntPick` (+ (`self.GruntPick`) (`KismetMathLibrary.RandomIntegerInRange` 1 2)))
    (if (> (`self.GruntPick`) 3)
      (set `self.GruntPick` (- (`self.GruntPick`) 3)))
    (bind Level (* Loudness (* 0.25 (`self.SoundStep`))))
    (bind Pitch (`KismetMathLibrary.RandomFloatInRange` 0.97 1.03))
    (if (== (`self.GruntPick`) 1)
      (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Grunt1.S_Grunt1" Level Pitch 0.0 _ self false)
      (elif (== (`self.GruntPick`) 2)
        (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Grunt2.S_Grunt2" Level Pitch 0.0 _ self false)
        (else
          (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Grunt3.S_Grunt3" Level Pitch 0.0 _ self false))))))

(event `PlayImpact`
  (params (Loudness :type "Float (double-precision)"))
  (if (> (`self.SoundStep`) 0)
    (set `self.ImpactPick` (+ (`self.ImpactPick`) (`KismetMathLibrary.RandomIntegerInRange` 1 2)))
    (if (> (`self.ImpactPick`) 3)
      (set `self.ImpactPick` (- (`self.ImpactPick`) 3)))
    (bind Level (* Loudness (* 0.25 (`self.SoundStep`))))
    (bind Pitch (`KismetMathLibrary.RandomFloatInRange` 0.955 1.03))
    (if (== (`self.ImpactPick`) 1)
      (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Impact1.S_Impact1" Level Pitch 0.0 _ self false)
      (elif (== (`self.ImpactPick`) 2)
        (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Impact2.S_Impact2" Level Pitch 0.0 _ self false)
        (else
          (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Impact3.S_Impact3" Level Pitch 0.0 _ self false))))))

(event `SetFieldVolume`
  (`AudioComponent.SetVolumeMultiplier` (`self.FieldAmbience`) (* 0.14 (* 0.25 (`self.SoundStep`)))))

(event `GroundPulse`
  (params (Position :type "Vector Structure") (Weight :type "Float (double-precision)"))
  (bind Slot (`KismetStringLibrary.Conv_StringToName` (`KismetStringLibrary.Concat_StrStr` "Tremor" (`KismetStringLibrary.Conv_IntToString` (`self.TremorSlot`)))))
  (`KismetMaterialLibrary.SetVectorParameterValue` "/Game/Meadow/MPC_Steps.MPC_Steps" Slot
    (`KismetMathLibrary.MakeColor` (.x Position) (.y Position) (`GameplayStatics.GetTimeSeconds`) Weight))
  (set `self.TremorSlot` (+ (`self.TremorSlot`) 1))
  (if (>= (`self.TremorSlot`) 5)
    (set `self.TremorSlot` 0)))

(event `StepAt`
  (params (Point :type "Vector Structure") (Speed :type "Float (double-precision)"))
  (bind Above (+ Point (`KismetMathLibrary.MakeVector` 0.0 0.0 50.0)))
  (bind Below (- Point (`KismetMathLibrary.MakeVector` 0.0 0.0 100.0)))
  (bind (Terrain Found) (`KismetSystemLibrary.LineTraceSingle` Above Below "TraceTypeQuery1" true _ "None" true))
  (bind (Block Inside Fraction Range Loc FloorAt) (`GameplayStatics.BreakHitResult` Terrain))
  (bind Wet (and Found (< (.z FloorAt) -0.15)))
  (bind Stride (`KismetMathLibrary.FClamp` (* (- Speed 155.0) 0.0037736) 0.0 1.0))
  (`self.GroundPulse` Point (`KismetMathLibrary.Lerp` 1.0 1.27 Stride))
  (`self.PlayStep` (* (`KismetMathLibrary.Lerp` 0.42 0.66 Stride) (`KismetMathLibrary.SelectFloat` 0.60 1.0 Wet)))
  (if Wet
    (`self.PlaySplash` (`KismetMathLibrary.Lerp` 0.67 0.83 Stride))))

(event `TrackSteps`
  (bind Speed (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)))
  (if (and (and (> Speed 20.0) (not (`NavMovementComponent.IsFalling` (`self.CharacterMovement`)))) (>= (`GameplayStatics.GetTimeSeconds`) (`self.FootfallsAfter`)))
    (bind Base (`SceneComponent.K2_GetComponentLocation` (`self.Mesh`)))
    (bind PointL (`SceneComponent.GetSocketLocation` (`self.Mesh`) "foot_L"))
    (bind HeightL (- (.z PointL) (.z Base)))
    (if (> HeightL 23.0)
      (set `self.RaisedL` true)
      (elif (and (`self.RaisedL`) (<= HeightL 18.2))
        (set `self.RaisedL` false)
        (`self.StepAt` PointL Speed)))
    (bind PointR (`SceneComponent.GetSocketLocation` (`self.Mesh`) "foot_R"))
    (bind HeightR (- (.z PointR) (.z Base)))
    (if (> HeightR 23.0)
      (set `self.RaisedR` true)
      (elif (and (`self.RaisedR`) (<= HeightR 18.2))
        (set `self.RaisedR` false)
        (`self.StepAt` PointR Speed)))
    (else
      (set `self.RaisedL` false)
      (set `self.RaisedR` false))))

(event `self.OnJumped`
  (set `self.JumpSoundActive` true)
  (set `self.RaisedL` false)
  (set `self.RaisedR` false)
  (`self.PlayGrunt` 0.53))

(event `self.OnLanded`
  (params (Hit :type "HitResult Structure (by ref)"))
  (if (`self.JumpSoundActive`)
    (set `self.JumpSoundActive` false)
    (set `self.FootfallsAfter` (+ (`GameplayStatics.GetTimeSeconds`) 0.14))
    (set `self.RaisedL` false)
    (set `self.RaisedR` false)
    (`self.PlayImpact` 0.72)
    (bind (Block Inside Fraction Range Loc FloorAt) (`GameplayStatics.BreakHitResult` Hit))
    (`self.GroundPulse` FloorAt 1.55)
    (if (< (.z FloorAt) -0.15)
      (`self.PlaySplash` 0.81))))
