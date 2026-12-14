(event `self.ReceiveBeginPlay`
  (bind (StartRoll StartPitch StartHeading) (`KismetMathLibrary.BreakRotator` (`self.K2_GetActorRotation`)))
  (`Controller.SetControlRotation` (`GameplayStatics.GetPlayerController` 0) (`KismetMathLibrary.MakeRotator` 0.0 -3.00 StartHeading))
  (`self.RestoreOptions`)
  (`self.SetFieldVolume`)
  (`AudioComponent.Play` (`self.FieldAmbience`) 0.0)
  (`SceneComponent.K2_AttachToComponent` (`self.PulseCaster`) (`self.Mesh`) "pilot_wrist_R" "SnapToTarget" "SnapToTarget" "SnapToTarget" false)
  (`SceneComponent.K2_SetRelativeTransform` (`self.PulseCaster`) (`KismetMathLibrary.MakeTransform` (`KismetMathLibrary.MakeVector` 3.83494 -13.2342 2.55231) (`KismetMathLibrary.MakeRotator` 141.973754 -18.813333 -72.389748) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) false true)
  (`SceneComponent.SetVisibility` (`self.PulseCaster`) false false)
  (`SceneComponent.K2_AttachToComponent` (`self.PulseDock`) (`self.Mesh`) "pilot_thigh_R" "SnapToTarget" "SnapToTarget" "SnapToTarget" false)
  (`SceneComponent.K2_SetRelativeTransform` (`self.PulseDock`) (`KismetMathLibrary.MakeTransform` (`KismetMathLibrary.MakeVector` 3.86211 -19.17727 18.00269) (`KismetMathLibrary.MakeRotator` -105.544263 4.295412 -59.383261) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) false true)
  (`SceneComponent.SetVisibility` (`self.PulseDock`) true false))

(event `EnhancedInput|/Game/Input/Actions/IA_MouseLook`
  (params (ActionValue :type "Vector2D Structure") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_MouseLook.IA_MouseLook"))
  (:`Triggered`
    (bind Age (`self.GetGameTimeSinceCreation`))
    (if (and (>= Age 0.28) (or (>= Age 1.25) (and (< (`KismetMathLibrary.Abs` ActionValue_X) 45.0) (< (`KismetMathLibrary.Abs` ActionValue_Y) 45.0))))
      (`self.Aim` ActionValue_X ActionValue_Y))))

(event `EnhancedInput|/Game/Pulse/IA_TogglePulse`
  (:`Started`
    (set `self.PulseDrawn` (not (`self.PulseDrawn`)))
    (set `self.PulseHeld` false)
    (set `self.PulseQueued` false)
    (set `CharacterMovementComponent.RotationRate` (`self.CharacterMovement`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`KismetMathLibrary.SelectFloat` 560.0 220.0 (`self.PulseDrawn`))))
    (set `CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) (not (`self.PulseDrawn`)))
    (set `CharacterMovementComponent.bUseControllerDesiredRotation` (`self.CharacterMovement`) (`self.PulseDrawn`))
    (if (`self.PulseDrawn`)
      (`GameplayStatics.PlaySound2D` "/Game/Pulse/S_Draw.S_Draw" (* 0.34 (* 0.25 (`self.SoundStep`))))
      (else (`GameplayStatics.PlaySound2D` "/Game/Pulse/S_Stow.S_Stow" (* 0.32 (* 0.25 (`self.SoundStep`))))))))

(event `EnhancedInput|/Game/Pulse/IA_FirePulse`
  (:`Started`
    (if (and (`self.PulseDrawn`) (>= (`GameplayStatics.GetTimeSeconds`) (`self.ResumeLockUntil`)))
      (set `self.PulseHeld` true)
      (set `self.PulseQueued` true)))
  (:`Completed` (set `self.PulseHeld` false))
  (:`Canceled` (set `self.PulseHeld` false) (set `self.PulseQueued` false)))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (`self.TrackSteps`)
  (if (or (`self.PulseDrawn`) (> (`self.DrawPhase`) 0.0) (> (`self.ShotRemaining`) 0.0))
    (set `self.ShotRemaining` (`KismetMathLibrary.FMax` 0.0 (- (`self.ShotRemaining`) DeltaSeconds)))
    (set `self.DrawPhase` (`KismetMathLibrary.FInterpTo_Constant` (`self.DrawPhase`) (`KismetMathLibrary.SelectFloat` 1.0 0.0 (`self.PulseDrawn`)) DeltaSeconds 2.05))
    (set `self.SideBlend` (`KismetMathLibrary.FClamp` (* (`self.DrawPhase`) 2.5) 0.0 1.0))
    (set `self.RaiseBlend` (`KismetMathLibrary.FClamp` (/ (- (`self.DrawPhase`) 0.4) 0.6) 0.0 1.0))
    (bind Phase (`self.DrawPhase`))
    (bind Focus (* (* Phase Phase) (- 3.0 (* 2.0 Phase))))
    (set `SpringArmComponent.TargetArmLength` (`self.CameraBoom`) (`KismetMathLibrary.Lerp` 747.0 298.0 Focus))
    (set `SpringArmComponent.SocketOffset` (`self.CameraBoom`) (`KismetMathLibrary.MakeVector` 0.0 (* Focus 119.0) (+ 193.0 (* Focus 24.0))))
    (`CameraComponent.SetFieldOfView` (`self.FollowCamera`) (`KismetMathLibrary.Lerp` 83.0 67.0 Focus))
    (`SceneComponent.SetVisibility` (`self.PulseCaster`) (>= Phase 0.4) false)
    (`SceneComponent.SetVisibility` (`self.PulseDock`) (< Phase 0.4) false)
    (if (and (`self.PulseDrawn`) (>= (`self.DrawPhase`) 0.999) (<= (`self.ShotRemaining`) 0.0) (or (`self.PulseQueued`) (`self.PulseHeld`)))
      (`self.EmitPulse`))
    (bind (RiderAnim HasRider) (cast `/Game/Pulse/ABP_PulseRider` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) :!pure true))
    (if HasRider
      (set `/Game/Pulse/ABP_PulseRider.ReachWeight` RiderAnim (`self.SideBlend`))
      (set `/Game/Pulse/ABP_PulseRider.AimWeight` RiderAnim (`self.RaiseBlend`))
      (bind (CamR CamP CamY) (`KismetMathLibrary.BreakRotator` (`self.GetControlRotation`)))
      (bind Tilt (`KismetMathLibrary.NormalizeAxis` CamP))
      (bind PulseKick (`KismetMathLibrary.FClamp` (* (- (`self.ShotRemaining`) 0.082) 8.475) 0.0 1.0))
      (set `/Game/Pulse/ABP_PulseRider.PulsePitch` RiderAnim (`KismetMathLibrary.FClamp` (- (- 12.75 Tilt) (* PulseKick 10.0)) -58.0 52.0)))
    (`self.PulseEffects`)))

(event `EmitPulse`
  (set `self.PulseQueued` false)
  (set `self.ShotRemaining` 0.2)
  (bind ViewPos (`SceneComponent.K2_GetComponentLocation` (`self.FollowCamera`)))
  (bind ViewDir (`SceneComponent.GetForwardVector` (`self.FollowCamera`)))
  (bind FarPoint (+ ViewPos (* ViewDir 12500.0)))
  (bind (Contact Found) (`KismetSystemLibrary.LineTraceSingle` ViewPos FarPoint "TraceTypeQuery1" true _ "None" true))
  (bind (Blocking StartInside Fraction Distance HitPos Point Normal Surface PhysMat Recipient) (`GameplayStatics.BreakHitResult` Contact))
  (bind CasterT (`SceneComponent.K2_GetComponentToWorld` (`self.PulseCaster`)))
  (set `self.RayStart` (`KismetMathLibrary.TransformLocation` CasterT (`KismetMathLibrary.MakeVector` 32.3 0.0 12.5)))
  (set `self.RayEnd` (`KismetMathLibrary.SelectVector` Point FarPoint Found))
  (bind (Travel Stopped) (`KismetSystemLibrary.LineTraceSingle` (`self.RayStart`) (`self.RayEnd`) "TraceTypeQuery1" true _ "None" true))
  (bind (Wall BeginInside Portion Length StopPos StopPoint Face StopNormal OtherMat Blocker) (`GameplayStatics.BreakHitResult` Travel))
  (set `self.RayEnd` (`KismetMathLibrary.SelectVector` StopPoint (`self.RayEnd`) Stopped))
  (set `self.PulseHit` (or Found Stopped))
  (set `self.BurstAxis` (`KismetMathLibrary.SelectVector` StopNormal Surface Stopped))
  (set `self.BurstPos` (+ (`self.RayEnd`) (* (`self.BurstAxis`) 3.0)))
  (`self.SpawnPulseVFX`)
  (`self.PlayPulseSound` 0.59)
  (if Stopped
    (`GameplayStatics.ApplyDamage` Blocker 15.0 (`self.GetController`) self)
    (elif Found
      (`GameplayStatics.ApplyDamage` Recipient 15.0 (`self.GetController`) self))))

(event `PulseEffects`
  (bind Life (`self.ShotRemaining`))
  (bind Fade (`KismetMathLibrary.FClamp` (* (- Life 0.072) 7.8125) 0.005 1.0))
  (bind BeamRadius (+ 0.16 (* Fade 1.43)))
  (bind BeamSize (`KismetMathLibrary.Vector_Distance` (`self.RayStart`) (`self.RayEnd`)))
  (bind BeamRot (`KismetMathLibrary.FindLookAtRotation` (`self.RayStart`) (`self.RayEnd`)))
  (bind WaveRot (`KismetMathLibrary.MakeRotFromX` (`self.BurstAxis`)))
  (bind ImpactRadius (+ 7.0 (* 131.0 (- 0.2 Life))))
  (bind SparkSize (* 0.78 Life))
  (bind FlashSize (* 0.119 Fade))
  (bind Active (> Life 0.077))
  (bind ShowHit (and (`self.PulseHit`) (> Life 0.007)))
  (bind LightFade (`KismetMathLibrary.FClamp` (* (- (`self.ShotRemaining`) 0.103) 10.31) 0.0 1.0))
  (`SceneComponent.SetVisibility` (`self.PulseLight`) (> LightFade 0.0) false)
  (`LightComponent.SetIntensity` (`self.PulseLight`) (* 3.6 (* LightFade LightFade)))
  (`SceneComponent.SetVisibility` (`self.PulseTrail`) Active false)
  (if Active
    (`SceneComponent.K2_SetWorldTransform` (`self.PulseTrail`)
      (`KismetMathLibrary.MakeTransform` (`self.RayStart`) BeamRot (`KismetMathLibrary.MakeVector` BeamSize BeamRadius BeamRadius)) false true))
  (`SceneComponent.SetVisibility` (`self.PulseCore`) Active false)
  (if Active
    (`SceneComponent.K2_SetWorldTransform` (`self.PulseCore`)
      (`KismetMathLibrary.MakeTransform` (`self.RayStart`) BeamRot (`KismetMathLibrary.MakeVector` BeamSize Fade Fade)) false true))
  (`SceneComponent.SetVisibility` (`self.PulseFlash`) Active false)
  (if Active
    (`SceneComponent.K2_SetWorldTransform` (`self.PulseFlash`)
      (`KismetMathLibrary.MakeTransform` (`self.RayStart`) BeamRot (`KismetMathLibrary.MakeVector` FlashSize FlashSize FlashSize)) false true))
  (`SceneComponent.SetVisibility` (`self.PulseWave`) ShowHit false)
  (if ShowHit
    (`SceneComponent.K2_SetWorldTransform` (`self.PulseWave`)
      (`KismetMathLibrary.MakeTransform` (`self.BurstPos`) WaveRot (`KismetMathLibrary.MakeVector` ImpactRadius ImpactRadius ImpactRadius)) false true))
  (`SceneComponent.SetVisibility` (`self.PulseBurst`) ShowHit false)
  (if ShowHit
    (`SceneComponent.K2_SetWorldTransform` (`self.PulseBurst`)
      (`KismetMathLibrary.MakeTransform` (`self.BurstPos`) WaveRot (`KismetMathLibrary.MakeVector` SparkSize SparkSize SparkSize)) false true)))

(event `PlayPulseSound`
  (params (Loudness :type "Float (double-precision)"))
  (if (> (`self.SoundStep`) 0)
    (set `self.PulsePick` (+ (`self.PulsePick`) (`KismetMathLibrary.RandomIntegerInRange` 1 (`KismetMathLibrary.SelectInt` 3 2 (== (`self.PulsePick`) 0)))))
    (if (> (`self.PulsePick`) 3)
      (set `self.PulsePick` (- (`self.PulsePick`) 3)))
    (bind Level (* Loudness (* 0.25 (`self.SoundStep`))))
    (bind Pitch (`KismetMathLibrary.RandomFloatInRange` 0.972 1.028))
    (if (== (`self.PulsePick`) 1)
      (`GameplayStatics.PlaySound2D` "/Game/Pulse/S_Pulse.S_Pulse" Level Pitch 0.0 _ self false)
      (elif (== (`self.PulsePick`) 2)
        (`GameplayStatics.PlaySound2D` "/Game/Pulse/S_Pulse2.S_Pulse2" Level Pitch 0.0 _ self false)
        (else
          (`GameplayStatics.PlaySound2D` "/Game/Pulse/S_Pulse3.S_Pulse3" Level Pitch 0.0 _ self false))))))

(event `SpawnPulseVFX`
  (bind Axis (`KismetMathLibrary.FindLookAtRotation` (`self.RayStart`) (`self.RayEnd`)))
  (bind Normal (`KismetMathLibrary.MakeRotFromX` (`self.BurstAxis`)))
  (`SceneComponent.K2_SetWorldLocation` (`self.PulseLight`) (`self.RayStart`) false true)
  (`NiagaraFunctionLibrary.SpawnSystemAtLocation` "/Game/Pulse/FX/NS_PulseBlaze.NS_PulseBlaze" (`self.RayStart`) Axis (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0) true true "AutoRelease" true)
  (if (`self.PulseHit`)
    (`NiagaraFunctionLibrary.SpawnSystemAtLocation` "/Game/Pulse/FX/NS_PulseScatter.NS_PulseScatter" (`self.BurstPos`) Normal (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0) true true "AutoRelease" true)))
