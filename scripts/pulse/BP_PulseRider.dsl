(event `EmitPulse`
  (bind _returnvalue (`SceneComponent.K2_GetComponentLocation` (`self.FollowCamera`)))
  (bind _returnvalue_2 (+ _returnvalue (* (`SceneComponent.GetForwardVector` (`self.FollowCamera`)) 12500.0)))
  (set `self.PulseQueued` false)
  (set `self.ShotRemaining` 0.2)
  (bind (_outhit _returnvalue_3) (`KismetSystemLibrary.LineTraceSingle` _returnvalue _returnvalue_2 "TraceTypeQuery1" true))
  (set `self.RayStart` (`KismetMathLibrary.TransformLocation` (`SceneComponent.K2_GetComponentToWorld` (`self.PulseCaster`)) (`KismetMathLibrary.MakeVector` 32.3 0.0 12.5)))
  (bind (_bblockinghit _binitialoverlap _time _distance _location _impactpoint _normal _impactnormal _physmat _hitactor) (`GameplayStatics.BreakHitResult` _outhit))
  (set `self.RayEnd` (`KismetMathLibrary.SelectVector` _impactpoint _returnvalue_2 _returnvalue_3))
  (bind (_outhit_2 _returnvalue_4) (`KismetSystemLibrary.LineTraceSingle` (`self.RayStart`) (`self.RayEnd`) "TraceTypeQuery1" true))
  (bind (_bblockinghit_2 _binitialoverlap_2 _time_2 _distance_2 _location_2 _impactpoint_2 _normal_2 _impactnormal_2 _physmat_2 _hitactor_2) (`GameplayStatics.BreakHitResult` _outhit_2))
  (set `self.RayEnd` (`KismetMathLibrary.SelectVector` _impactpoint_2 (`self.RayEnd`) _returnvalue_4))
  (set `self.PulseHit` (or _returnvalue_3 _returnvalue_4))
  (set `self.BurstAxis` (`KismetMathLibrary.SelectVector` _impactnormal_2 _impactnormal _returnvalue_4))
  (set `self.BurstPos` (+ (`self.RayEnd`) (* (`self.BurstAxis`) 3.0)))
  (set `self.PulseIndex` (+ (`self.PulseIndex`) 1))
  (`self.SpawnPulseVFX`)
  (`self.PlayPulseSound` 0.59)
  (if _returnvalue_4
    (`GameplayStatics.ApplyDamage` _hitactor_2 15.0 (`self.GetController`) self)
    (elif _returnvalue_3
      (`GameplayStatics.ApplyDamage` _hitactor 15.0 (`self.GetController`) self))))

(event `StartRexBite`
  (if (and (not (`self.OnFoot`)) (not (`self.Transferring`)) (== (`self.MenuPage`) 0) (> (`self.RiderHealth`) 0.0) (<= (`self.DrawPhase`) 0.0) (<= (`self.RexBiteRemaining`) 0.0))
    (set `self.RexBiteRemaining` 0.8)
    (if (> (`self.SoundStep`) 0)
      (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_RexBite.S_RexBite" (* 0.55 (* 0.25 (`self.SoundStep`))) (`KismetMathLibrary.RandomFloatInRange` 0.98 1.02) 0.0 null self false))))

(event `RexBiteContact`
  (bind _returnvalue (`self.K2_GetActorLocation`))
  (bind _returnvalue_2 (`self.GetActorForwardVector`))
  (bind _returnvalue_3 (+ (+ _returnvalue (* _returnvalue_2 202.0)) (`KismetMathLibrary.MakeVector` 0.0 0.0 -56.0)))
  (bind (_outhit _returnvalue_4) (`KismetSystemLibrary.SphereTraceSingle` (+ _returnvalue (`KismetMathLibrary.MakeVector` 0.0 0.0 -25.0)) _returnvalue_3 47.0))
  (bind (_asbp_velociraptor _bsuccess) (cast `/Game/Raptors/BP_Velociraptor` (`.HitActor` (`GameplayStatics.BreakHitResult` _outhit)) :!pure true))
  (if _returnvalue_4
    (if _bsuccess
      (if (and (not (`/Game/Raptors/BP_Velociraptor.Down` _asbp_velociraptor)) (> (`KismetMathLibrary.Dot_VectorVector` _returnvalue_2 (`KismetMathLibrary.Vector_Normal2D` (- (`self.K2_GetActorLocation` _asbp_velociraptor) _returnvalue))) 0.72))
        (set `self.BurstPos` (`KismetMathLibrary.VLerp` (`self.K2_GetActorLocation` _asbp_velociraptor) _returnvalue_3 0.8))
        (`GameplayStatics.ApplyDamage` _asbp_velociraptor 30.0 (`self.GetController`) self "/Game/MountedRex/DT_RexBite.DT_RexBite_C")))))

(event `TickRexBite`
  (params (Dt :type "Float (single-precision)"))
  (bind (_asabp_pulse_rider _bsuccess) (cast `/Game/Pulse/ABP_PulseRider` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) :!pure true))
  (bind _rexbiteremaining (`self.RexBiteRemaining`))
  (if (or (`self.OnFoot`) (`self.Transferring`) (<= (`self.RiderHealth`) 0.0))
    (set `self.RexBiteRemaining` 0.0)
    (elif (and (> _rexbiteremaining 0.466666667) (<= (- _rexbiteremaining Dt) 0.466666667))
      (`self.RexBiteContact`)
      (set `self.RexBiteRemaining` (`KismetMathLibrary.FMax` 0.0 (- _rexbiteremaining Dt)) :!label _label)
      (else
        (goto _label))))
  (if _bsuccess
    (set `/Game/Pulse/ABP_PulseRider.RexBiteTime` _asabp_pulse_rider (`KismetMathLibrary.SelectFloat` (- 0.8 (`self.RexBiteRemaining`)) 0.0 (> (`self.RexBiteRemaining`) 0.0)))))

(event `DriveSpeed`
  (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.SelectFloat` 380.0 420.0 (`self.OnFoot`)) (`KismetMathLibrary.SelectFloat` 164.0 155.0 (`self.OnFoot`)) (`self.WantsSprint`))))

(event `SetBody`
  (params (Walking :type Boolean))
  (set `self.OnFoot` Walking)
  (if Walking
    (`SkinnedMeshComponent.SetSkinnedAssetAndUpdate` (`self.Mesh`) "/Game/Mount/SK_FieldSlick.SK_FieldSlick" false)
    (`CapsuleComponent.SetCapsuleSize` (`self.CapsuleComponent`) 38.0 114.0 true)
    (`SceneComponent.K2_SetRelativeLocation` (`self.Mesh`) (`KismetMathLibrary.MakeVector` 0.0 0.0 -115.5) false true)
    (`self.K2_SetActorLocationAndRotation` (`self.FootPos`) (`self.SaddleRot`) false true)
    (bind _returnvalue (`|SpawnActorFromClass` "/Game/Mount/BP_WaitingRex.BP_WaitingRex_C" (`KismetMathLibrary.MakeTransform` (`self.SaddlePos`) (`self.SaddleRot`) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) "AlwaysSpawn" "MultiplyWithRoot" null null))
    (set `self.ParkedRex` _returnvalue)
    (elif (`KismetSystemLibrary.IsValid` (`self.ParkedRex`))
      (`self.K2_DestroyActor` (`self.ParkedRex`))
      (`self.K2_SetActorLocationAndRotation` (`self.SaddlePos`) (`self.SaddleRot`) false true :!label _label_2)
      (`CapsuleComponent.SetCapsuleSize` (`self.CapsuleComponent`) 78.0 137.0 true)
      (`SceneComponent.K2_SetRelativeLocation` (`self.Mesh`) (`KismetMathLibrary.MakeVector` 0.0 0.0 -138.5) false true)
      (`SkinnedMeshComponent.SetSkinnedAssetAndUpdate` (`self.Mesh`) "/Game/MountedRex/SK_MountedRex.SK_MountedRex" false)
      (else
        (goto _label_2))))
  (`self.DriveSpeed`))

(event `StartTransfer`
  (bind _yaw (.yaw (`KismetMathLibrary.NormalizedDeltaRotator` (`self.GetControlRotation`) (`self.SaddleRot`))))
  (set `self.Transferring` true)
  (set `self.MountViewYaw` (* (`KismetMathLibrary.FClamp` (/ (- 82.0 (`KismetMathLibrary.Abs` _yaw)) 43.0)) (`KismetMathLibrary.FClamp` (- (* 61.0 (`KismetMathLibrary.SelectFloat` -1.0 1.0 (`self.Starboard`))) _yaw) -64.0 64.0)))
  (set `self.FootNotice` 0.0)
  (set `self.Boarding` (`self.OnFoot`))
  (set `self.Approaching` (`self.OnFoot`))
  (set `self.ApproachPos` (`self.K2_GetActorLocation`))
  (set `self.ApproachRot` (`self.K2_GetActorRotation`))
  (set `self.ApproachTime` (`KismetMathLibrary.FClamp` (/ (`KismetMathLibrary.Vector_Distance` (`self.ApproachPos`) (`self.FootPos`)) 400.0) 0.18 0.56))
  (set `self.TransferTime` 0.0)
  (set `self.TransferStart` (`KismetMathLibrary.SelectFloat` 0.42 0.0 (`self.PulseDrawn`)))
  (set `self.CanBoard` false)
  (set `self.PulseDrawn` false)
  (set `self.PulseHeld` false)
  (set `self.PulseQueued` false)
  (set `CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) true)
  (set `CharacterMovementComponent.bUseControllerDesiredRotation` (`self.CharacterMovement`) false)
  (set `CharacterMovementComponent.RotationRate` (`self.CharacterMovement`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 560.0))
  (`self.StopJumping`)
  (`MovementComponent.StopMovementImmediately` (`self.CharacterMovement`))
  (`CharacterMovementComponent.DisableMovement` (`self.CharacterMovement`)))

(event `TestSide`
  (params (RightSide :type Boolean))
  (bind _returnvalue (+ (`self.SaddlePos`) (+ (* (`KismetMathLibrary.GetRightVector` (`self.SaddleRot`)) (`KismetMathLibrary.SelectFloat` 146.0 -146.0 RightSide)) (* (`KismetMathLibrary.GetForwardVector` (`self.SaddleRot`)) 32.0))))
  (set `self.Starboard` RightSide)
  (bind (_outhit _returnvalue_2) (`KismetSystemLibrary.LineTraceSingle` _returnvalue (- _returnvalue (`KismetMathLibrary.MakeVector` 0.0 0.0 252.0)) "TraceTypeQuery1" true))
  (bind (_bblockinghit _binitialoverlap _time _distance _location _impactpoint) (`GameplayStatics.BreakHitResult` _outhit))
  (set `self.GroundDelta` (+ 139.0 (- (.z _impactpoint) (.z (`self.SaddlePos`)))))
  (set `self.FootPos` (+ _impactpoint (`KismetMathLibrary.MakeVector` 0.0 0.0 116.0)))
  (if (and _returnvalue_2 (and (> (.z (`.ImpactNormal` (`GameplayStatics.BreakHitResult` _outhit))) 0.75) (< (`KismetMathLibrary.Abs` (`self.GroundDelta`)) 46.0)))
    (bind (_outhit_2 _returnvalue_3) (`KismetSystemLibrary.CapsuleTraceSingle` (`self.FootPos`) (+ (`self.FootPos`) (`KismetMathLibrary.MakeVector` 0.0 0.0 40.0)) 40.0 111.0))
    (if (not _returnvalue_3)
      (`self.StartTransfer`))))

(event `MountCommand`
  (if (and (and (not (`self.Transferring`)) (== (`self.MenuPage`) 0)) (and (> (`self.RiderHealth`) 0.0) (not (`NavMovementComponent.IsFalling` (`self.CharacterMovement`)))))
    (if (`self.OnFoot`)
      (if (and (`self.CanBoard`) (`KismetSystemLibrary.IsValid` (`self.ParkedRex`)))
        (`self.TestSide` (> (`KismetMathLibrary.Dot_VectorVector` (- (`self.K2_GetActorLocation`) (`self.SaddlePos`)) (`KismetMathLibrary.GetRightVector` (`self.SaddleRot`))) 0.0)))
      (else
        (set `self.SaddlePos` (`self.K2_GetActorLocation`))
        (set `self.SaddleRot` (`self.K2_GetActorRotation`))
        (`self.TestSide` false)
        (if (not (`self.Transferring`))
          (`self.TestSide` true))))
    (if (not (`self.Transferring`))
      (set `self.FootNotice` (+ (`GameplayStatics.GetTimeSeconds`) 2.0)))))

(event `EnhancedInput|/Game/Mount/IA_Mount`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Mount/IA_Mount.IA_Mount"))
  (:`Started`
    (`self.MountCommand`)))

(event `TickTransfer`
  (params (Dt :type "Float (double-precision)"))
  (bind _returnvalue (`KismetMathLibrary.FClamp` (/ (`self.TransferTime`) (`self.ApproachTime`))))
  (bind _returnvalue_2 (- (`self.K2_GetActorLocation`) (`self.SaddlePos`)))
  (bind _returnvalue_3 (`KismetMathLibrary.Abs` (`KismetMathLibrary.Dot_VectorVector` _returnvalue_2 (`KismetMathLibrary.GetRightVector` (`self.SaddleRot`)))))
  (bind _returnvalue_4 (`KismetMathLibrary.FMax` 0.0 (- (`self.TransferTime`) (`self.TransferStart`))))
  (bind _returnvalue_5 (`KismetMathLibrary.FClamp` (/ _returnvalue_4 (`KismetMathLibrary.SelectFloat` 3.7 3.5 (`self.Boarding`)))))
  (bind _returnvalue_6 (`KismetMathLibrary.SelectFloat` (- 1.0 _returnvalue_5) _returnvalue_5 (`self.Boarding`)))
  (bind _returnvalue_7 (`KismetMathLibrary.FClamp` (/ (- _returnvalue_6 0.08) 0.9)))
  (bind _returnvalue_8 (`KismetMathLibrary.FClamp` (/ (- _returnvalue_6 0.5) 0.13)))
  (bind _returnvalue_9 (`KismetMathLibrary.FClamp` (* (`KismetMathLibrary.FMin` _returnvalue_5 (- 1.0 _returnvalue_5)) 3.08)))
  (bind _returnvalue_10 (`self.GetControlRotation`))
  (bind _returnvalue_11 (and (`self.Transferring`) (not (`self.Approaching`))))
  (bind (_asabp_pulse_rider _bsuccess) (cast `/Game/Pulse/ABP_PulseRider` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) :!pure true))
  (bind _returnvalue_12 (+ (`self.TransferStart`) (`KismetMathLibrary.SelectFloat` 2.98 2.09 (`self.Boarding`))))
  (bind _returnvalue_13 (- (`self.FootPos`) (`KismetMathLibrary.MakeVector` 0.0 0.0 116.0)))
  (bind _returnvalue_14 (* (* _returnvalue _returnvalue) (- 3.0 (* 2.0 _returnvalue))))
  (bind _returnvalue_15 (* (* _returnvalue_7 _returnvalue_7) (- 3.0 (* 2.0 _returnvalue_7))))
  (if (`self.Transferring`)
    (if (and (not (`self.Approaching`)) (and (< (`self.TransferTime`) _returnvalue_12) (>= (+ (`self.TransferTime`) Dt) _returnvalue_12)))
      (`self.PlayImpact` (`KismetMathLibrary.SelectFloat` 0.14 0.23 (`self.Boarding`)))
      (if (not (`self.Boarding`))
        (`self.GroundPulse` _returnvalue_13 0.75)
        (if (< (.z _returnvalue_13) -0.15)
          (`self.PlaySplash` 0.43))))
    (set `self.TransferTime` (+ (`self.TransferTime`) Dt))
    (if (`self.Approaching`)
      (`self.K2_SetActorLocationAndRotation` (`KismetMathLibrary.VLerp` (`self.ApproachPos`) (`self.FootPos`) _returnvalue_14) (`KismetMathLibrary.RLerp` (`self.ApproachRot`) (`self.SaddleRot`) _returnvalue_14 true) false true)
      (if (>= (`self.TransferTime`) (`KismetMathLibrary.FMax` (`self.TransferStart`) (`self.ApproachTime`)))
        (set `self.Approaching` false)
        (set `self.TransferStart` 0.0)
        (set `self.TransferTime` 0.0)
        (`self.SetBody` false))
      (elif (>= (- (`self.TransferTime`) (`self.TransferStart`)) (`KismetMathLibrary.SelectFloat` 3.7 3.5 (`self.Boarding`)))
        (if (not (`self.Boarding`))
          (`self.SetBody` true))
        (set `self.Transferring` false)
        (set `self.FootfallsAfter` (+ (`GameplayStatics.GetTimeSeconds`) 0.12))
        (`CharacterMovementComponent.SetMovementMode` (`self.CharacterMovement`) "MOVE_Walking" 0))))
  (if (and (`self.OnFoot`) (not (`self.Transferring`)))
    (set `self.CanBoard` (and (< (`KismetMathLibrary.Abs` (.z _returnvalue_2)) 93.0) (and (and (< _returnvalue_3 299.0) (> _returnvalue_3 84.0)) (< (`KismetMathLibrary.Abs` (- (`KismetMathLibrary.Dot_VectorVector` _returnvalue_2 (`KismetMathLibrary.GetForwardVector` (`self.SaddleRot`))) 32.0)) 158.0))))
    (else
      (set `self.CanBoard` false)))
  (set `self.CameraBlend` (`KismetMathLibrary.SelectFloat` _returnvalue_15 (`KismetMathLibrary.SelectFloat` 1.0 0.0 (`self.OnFoot`)) _returnvalue_11))
  (set `SpringArmComponent.bUsePawnControlRotation` (`self.CameraBoom`) (not _returnvalue_11))
  (if _returnvalue_11
    (`SceneComponent.K2_SetWorldRotation` (`self.CameraBoom`) (`KismetMathLibrary.MakeRotator` 0.0 (.pitch _returnvalue_10) (+ (.yaw _returnvalue_10) (* (* (* _returnvalue_9 _returnvalue_9) (- 3.0 (* 2.0 _returnvalue_9))) (`self.MountViewYaw`)))) false true))
  (set `SpringArmComponent.TargetOffset` (`self.CameraBoom`) (`KismetMathLibrary.SelectVector` (* (- (`self.FootPos`) (`self.SaddlePos`)) _returnvalue_15) (`KismetMathLibrary.MakeVector` 0.0) _returnvalue_11))
  (if _bsuccess
    (set `/Game/Pulse/ABP_PulseRider.GroundShift` _asabp_pulse_rider (`KismetMathLibrary.SelectFloat` (* (`self.GroundDelta`) (* (* _returnvalue_8 _returnvalue_8) (- 3.0 (* 2.0 _returnvalue_8)))) 0.0 _returnvalue_11))
    (set `/Game/Pulse/ABP_PulseRider.MatchPace` _asabp_pulse_rider (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.FMin` 235.0 (/ (`KismetMathLibrary.Vector_Distance` (`self.ApproachPos`) (`self.FootPos`)) (`KismetMathLibrary.FMax` 0.18 (`self.ApproachTime`)))) 0.0 (`self.Approaching`)))
    (set `/Game/Pulse/ABP_PulseRider.FootBlend` _asabp_pulse_rider (`KismetMathLibrary.SelectFloat` 1.0 0.0 (`self.OnFoot`)))
    (set `/Game/Pulse/ABP_PulseRider.SkyBlend` _asabp_pulse_rider (`KismetMathLibrary.SelectFloat` 1.0 0.0 (`NavMovementComponent.IsFalling` (`self.CharacterMovement`))))
    (set `/Game/Pulse/ABP_PulseRider.VaultSeconds` _asabp_pulse_rider _returnvalue_4)
    (set `/Game/Pulse/ABP_PulseRider.VaultBlend` _asabp_pulse_rider (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.SelectFloat` 1.0 (`KismetMathLibrary.FClamp` (* _returnvalue_4 12.0)) (`self.Boarding`)) 0.0 _returnvalue_11))
    (set `/Game/Pulse/ABP_PulseRider.BoardBlend` _asabp_pulse_rider (`KismetMathLibrary.SelectFloat` 1.0 0.0 (`self.Boarding`)))
    (set `/Game/Pulse/ABP_PulseRider.RightBlend` _asabp_pulse_rider (`KismetMathLibrary.SelectFloat` 1.0 0.0 (`self.Starboard`)))))

(event `FrameSlick`
  (bind _camerablend (`self.CameraBlend`))
  (bind _returnvalue (`KismetMathLibrary.SelectFloat` (* -104.0 (`KismetMathLibrary.Sin` (* _camerablend 3.14159265))) 0.0 (`self.Transferring`)))
  (bind _drawphase (`self.DrawPhase`))
  (bind _returnvalue_2 (* (* _drawphase _drawphase) (- 3.0 (* 2.0 _drawphase))))
  (set `SpringArmComponent.TargetArmLength` (`self.CameraBoom`) (+ _returnvalue (`KismetMathLibrary.Lerp` (`KismetMathLibrary.Lerp` 747.0 482.0 _camerablend) (`KismetMathLibrary.Lerp` 298.0 244.0 _camerablend) _returnvalue_2)))
  (set `SpringArmComponent.SocketOffset` (`self.CameraBoom`) (`KismetMathLibrary.MakeVector` 0.0 (* _returnvalue_2 (`KismetMathLibrary.Lerp` 119.0 72.0 _camerablend)) (+ (* _returnvalue 0.38) (`KismetMathLibrary.Lerp` (`KismetMathLibrary.Lerp` 193.0 89.0 _camerablend) (`KismetMathLibrary.Lerp` 217.0 94.0 _camerablend) _returnvalue_2))))
  (`CameraComponent.SetFieldOfView` (`self.FollowCamera`) (`KismetMathLibrary.Lerp` (`KismetMathLibrary.Lerp` 83.0 76.0 _camerablend) 67.0 _returnvalue_2)))

(event `self.ReceiveAnyDamage`
  (params (Damage :type "Float (single-precision)") (DamageType :type "DamageType Object Reference") (InstigatedBy :type "Controller Object Reference") (DamageCauser :type "Actor Object Reference"))
  (bind _returnvalue (`GameplayStatics.GetTimeSeconds`))
  (if (and (> (`self.RiderHealth`) 0.0) (and (> Damage 0.0) (> (- _returnvalue (`self.LastBite`)) 0.65)))
    (set `self.LastBite` _returnvalue)
    (set `self.RiderHealth` (`KismetMathLibrary.FMax` 0.0 (- (`self.RiderHealth`) Damage)))
    (if (<= (`self.RiderHealth`) 0.0)
      (`KismetSystemLibrary.Delay` 1.65)
      (bind _returnvalue_2 (`GameplayStatics.GetCurrentLevelName` true))
      (`GameplayStatics.OpenLevel` (`KismetStringLibrary.Conv_StringToName` _returnvalue_2)))))

(event `SpawnPulseVFX`
  (`SceneComponent.K2_SetWorldLocation` (`self.PulseLight`) (`self.RayStart`) false true)
  (`NiagaraFunctionLibrary.SpawnSystemAtLocation` "/Game/Pulse/FX/NS_PulseBlaze.NS_PulseBlaze" (`self.RayStart`) (`KismetMathLibrary.FindLookAtRotation` (`self.RayStart`) (`self.RayEnd`)) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0) true true "AutoRelease")
  (if (`self.PulseHit`)
    (`NiagaraFunctionLibrary.SpawnSystemAtLocation` "/Game/Pulse/FX/NS_PulseScatter.NS_PulseScatter" (`self.BurstPos`) (`KismetMathLibrary.MakeRotFromX` (`self.BurstAxis`)) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0) true true "AutoRelease")))

(event `PulseEffects`
  (bind _shotremaining (`self.ShotRemaining`))
  (bind _returnvalue (`KismetMathLibrary.FClamp` (* (- _shotremaining 0.072) 7.8125) 0.005))
  (bind _returnvalue_2 (`KismetMathLibrary.Vector_Distance` (`self.RayStart`) (`self.RayEnd`)))
  (bind _returnvalue_3 (`KismetMathLibrary.FindLookAtRotation` (`self.RayStart`) (`self.RayEnd`)))
  (bind _returnvalue_4 (`KismetMathLibrary.MakeRotFromX` (`self.BurstAxis`)))
  (bind _returnvalue_5 (`KismetMathLibrary.FClamp` (* (- (`self.ShotRemaining`) 0.103) 10.31)))
  (bind _returnvalue_6 (and (`self.PulseHit`) (> _shotremaining 0.007)))
  (bind _returnvalue_7 (+ 0.16 (* _returnvalue 1.43)))
  (bind _returnvalue_8 (+ 7.0 (* 131.0 (- 0.2 _shotremaining))))
  (bind _returnvalue_9 (* 0.78 _shotremaining))
  (bind _returnvalue_10 (* 0.119 _returnvalue))
  (bind _returnvalue_11 (> _shotremaining 0.077))
  (`SceneComponent.SetVisibility` (`self.PulseLight`) (> _returnvalue_5 0.0) false)
  (`LightComponent.SetIntensity` (`self.PulseLight`) (* 3.6 (* _returnvalue_5 _returnvalue_5)))
  (`SceneComponent.SetVisibility` (`self.PulseTrail`) _returnvalue_11 false)
  (if _returnvalue_11
    (`SceneComponent.K2_SetWorldTransform` (`self.PulseTrail`) (`KismetMathLibrary.MakeTransform` (`self.RayStart`) _returnvalue_3 (`KismetMathLibrary.MakeVector` _returnvalue_2 _returnvalue_7 _returnvalue_7)) false true))
  (`SceneComponent.SetVisibility` (`self.PulseCore`) _returnvalue_11 false)
  (if _returnvalue_11
    (`SceneComponent.K2_SetWorldTransform` (`self.PulseCore`) (`KismetMathLibrary.MakeTransform` (`self.RayStart`) _returnvalue_3 (`KismetMathLibrary.MakeVector` _returnvalue_2 _returnvalue _returnvalue)) false true))
  (`SceneComponent.SetVisibility` (`self.PulseFlash`) _returnvalue_11 false)
  (if _returnvalue_11
    (`SceneComponent.K2_SetWorldTransform` (`self.PulseFlash`) (`KismetMathLibrary.MakeTransform` (`self.RayStart`) _returnvalue_3 (`KismetMathLibrary.MakeVector` _returnvalue_10 _returnvalue_10 _returnvalue_10)) false true))
  (`SceneComponent.SetVisibility` (`self.PulseWave`) _returnvalue_6 false)
  (if _returnvalue_6
    (`SceneComponent.K2_SetWorldTransform` (`self.PulseWave`) (`KismetMathLibrary.MakeTransform` (`self.BurstPos`) _returnvalue_4 (`KismetMathLibrary.MakeVector` _returnvalue_8 _returnvalue_8 _returnvalue_8)) false true))
  (`SceneComponent.SetVisibility` (`self.PulseBurst`) _returnvalue_6 false)
  (if _returnvalue_6
    (`SceneComponent.K2_SetWorldTransform` (`self.PulseBurst`) (`KismetMathLibrary.MakeTransform` (`self.BurstPos`) _returnvalue_4 (`KismetMathLibrary.MakeVector` _returnvalue_9 _returnvalue_9 _returnvalue_9)) false true)))

(event `PlayPulseSound`
  (params (Loudness :type "Float (double-precision)"))
  (bind _returnvalue (`KismetMathLibrary.RandomFloatInRange` 0.972 1.028))
  (bind _returnvalue_2 (* Loudness (* 0.25 (`self.SoundStep`))))
  (if (> (`self.SoundStep`) 0)
    (set `self.PulsePick` (+ (`self.PulsePick`) (`KismetMathLibrary.RandomIntegerInRange` 1 (`KismetMathLibrary.SelectInt` 3 2 (== (`self.PulsePick`) 0)))))
    (if (> (`self.PulsePick`) 3)
      (set `self.PulsePick` (- (`self.PulsePick`) 3)))
    (if (== (`self.PulsePick`) 1)
      (`GameplayStatics.PlaySound2D` "/Game/Pulse/S_Pulse.S_Pulse" _returnvalue_2 _returnvalue 0.0 null self false)
      (elif (== (`self.PulsePick`) 2)
        (`GameplayStatics.PlaySound2D` "/Game/Pulse/S_Pulse2.S_Pulse2" _returnvalue_2 _returnvalue 0.0 null self false)
        (else
          (`GameplayStatics.PlaySound2D` "/Game/Pulse/S_Pulse3.S_Pulse3" _returnvalue_2 _returnvalue 0.0 null self false))))))

(event `self.OnLanded`
  (params (Hit :type "HitResult Structure (by ref)"))
  (bind (_bblockinghit _binitialoverlap _time _distance _location _impactpoint) (`GameplayStatics.BreakHitResult` Hit))
  (if (`self.JumpSoundActive`)
    (set `self.JumpSoundActive` false)
    (set `self.FootfallsAfter` (+ (`GameplayStatics.GetTimeSeconds`) 0.14))
    (set `self.RaisedL` false)
    (set `self.RaisedR` false)
    (`self.GroundPulse` _impactpoint 1.55)
    (`self.PlayImpact` (`KismetMathLibrary.SelectFloat` 0.36 0.72 (`self.OnFoot`)))
    (if (< (.z _impactpoint) -0.15)
      (`self.PlaySplash` 0.81))))

(event `self.ReceiveBeginPlay`
  (set `self.RiderHealth` 100.0)
  (set `self.LastBite` -5.0)
  (`Controller.SetControlRotation` (`GameplayStatics.GetPlayerController` 0) (`KismetMathLibrary.MakeRotator` 0.0 -3.0 (.yaw (`self.K2_GetActorRotation`))))
  (`self.RestoreOptions`)
  (`self.SetFieldVolume`)
  (`AudioComponent.Play` (`self.FieldAmbience`) 0.0)
  (`SceneComponent.K2_AttachToComponent` (`self.PulseCaster`) (`self.Mesh`) "pilot_wrist_R" "SnapToTarget" "SnapToTarget" "SnapToTarget" false)
  (`SceneComponent.K2_SetRelativeTransform` (`self.PulseCaster`) (`KismetMathLibrary.MakeTransform` (`KismetMathLibrary.MakeVector` 3.83494 -13.2342 2.55231) (`KismetMathLibrary.MakeRotator` 141.973754 -18.813333 -72.389748) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) false true)
  (`SceneComponent.SetVisibility` (`self.PulseCaster`) false false)
  (`SceneComponent.K2_AttachToComponent` (`self.PulseDock`) (`self.Mesh`) "pilot_thigh_R" "SnapToTarget" "SnapToTarget" "SnapToTarget" false)
  (`SceneComponent.K2_SetRelativeTransform` (`self.PulseDock`) (`KismetMathLibrary.MakeTransform` (`KismetMathLibrary.MakeVector` 3.86211 -19.17727 18.00269) (`KismetMathLibrary.MakeRotator` -105.544263 4.295412 -59.383261) (`KismetMathLibrary.MakeVector` 1.0 1.0 1.0)) false true)
  (`SceneComponent.SetVisibility` (`self.PulseDock`) true false))

(event `StoreOptions`
  (`self.SetFieldVolume`)
  (bind _returnvalue (`GameplayStatics.CreateSaveGameObject` "/Game/Pause/SG_RexOptions.SG_RexOptions_C"))
  (bind (_assg_rex_options _bsuccess) (cast `/Game/Pause/SG_RexOptions` _returnvalue :!pure true))
  (if _bsuccess
    (set `/Game/Pause/SG_RexOptions.SoundStep` _assg_rex_options (`self.SoundStep`))
    (set `/Game/Pause/SG_RexOptions.LookStep` _assg_rex_options (`self.LookStep`))
    (set `/Game/Pause/SG_RexOptions.ReverseY` _assg_rex_options (`self.ReverseY`))
    (`GameplayStatics.SaveGameToSlot` _assg_rex_options "RexSettings_01")))

(event `self.ReceiveTick`
  (params (DeltaSeconds :type "Float (single-precision)"))
  (bind (_asabp_pulse_rider _bsuccess) (cast `/Game/Pulse/ABP_PulseRider` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`)) :!pure true))
  (bind _drawphase (`self.DrawPhase`))
  (`self.TickTransfer` DeltaSeconds)
  (if (> (`self.RexBiteRemaining`) 0.0)
    (`self.TickRexBite` DeltaSeconds))
  (`self.FrameSlick`)
  (if (not (`self.Transferring`))
    (`self.TrackSteps`))
  (if (or (`self.PulseDrawn`) (> (`self.DrawPhase`) 0.0) (> (`self.ShotRemaining`) 0.0))
    (set `self.ShotRemaining` (`KismetMathLibrary.FMax` 0.0 (- (`self.ShotRemaining`) DeltaSeconds)))
    (set `self.DrawPhase` (`KismetMathLibrary.FInterpTo_Constant` (`self.DrawPhase`) (`KismetMathLibrary.SelectFloat` 1.0 0.0 (`self.PulseDrawn`)) DeltaSeconds 2.05))
    (set `self.SideBlend` (`KismetMathLibrary.FClamp` (* (`self.DrawPhase`) 2.5)))
    (set `self.RaiseBlend` (`KismetMathLibrary.FClamp` (/ (- (`self.DrawPhase`) 0.4) 0.6)))
    (`SceneComponent.SetVisibility` (`self.PulseCaster`) (>= _drawphase 0.4) false)
    (`SceneComponent.SetVisibility` (`self.PulseDock`) (< _drawphase 0.4) false)
    (if (and (`self.PulseDrawn`) (>= (`self.DrawPhase`) 0.999) (<= (`self.ShotRemaining`) 0.0) (or (`self.PulseQueued`) (`self.PulseHeld`)))
      (`self.EmitPulse`))
    (if _bsuccess
      (set `/Game/Pulse/ABP_PulseRider.ReachWeight` _asabp_pulse_rider (`self.SideBlend`))
      (set `/Game/Pulse/ABP_PulseRider.AimWeight` _asabp_pulse_rider (`self.RaiseBlend`))
      (set `/Game/Pulse/ABP_PulseRider.PulsePitch` _asabp_pulse_rider (`KismetMathLibrary.FClamp` (- (- 12.75 (`KismetMathLibrary.NormalizeAxis` (.pitch (`self.GetControlRotation`)))) (* (`KismetMathLibrary.FClamp` (* (- (`self.ShotRemaining`) 0.082) 8.475)) 10.0)) -58.0 52.0)))
    (`self.PulseEffects`)))

(event `PlayStep`
  (params (Loudness :type "Float (double-precision)"))
  (bind _returnvalue (`KismetMathLibrary.RandomFloatInRange` 0.94 1.04))
  (bind _returnvalue_2 (* Loudness (* 0.25 (`self.SoundStep`))))
  (if (> (`self.SoundStep`) 0)
    (set `self.StepPick` (+ (`self.StepPick`) (`KismetMathLibrary.RandomIntegerInRange` 1 2)))
    (if (> (`self.StepPick`) 3)
      (set `self.StepPick` (- (`self.StepPick`) 3)))
    (if (== (`self.StepPick`) 1)
      (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Step1.S_Step1" _returnvalue_2 _returnvalue 0.0 null self false)
      (elif (== (`self.StepPick`) 2)
        (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Step2.S_Step2" _returnvalue_2 _returnvalue 0.0 null self false)
        (else
          (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Step3.S_Step3" _returnvalue_2 _returnvalue 0.0 null self false))))))

(event `PlaySplash`
  (params (Loudness :type "Float (double-precision)"))
  (bind _returnvalue (`KismetMathLibrary.RandomFloatInRange` 0.955 1.06))
  (bind _returnvalue_2 (* Loudness (* 0.25 (`self.SoundStep`))))
  (if (> (`self.SoundStep`) 0)
    (set `self.SplashPick` (+ (`self.SplashPick`) (`KismetMathLibrary.RandomIntegerInRange` 1 2)))
    (if (> (`self.SplashPick`) 3)
      (set `self.SplashPick` (- (`self.SplashPick`) 3)))
    (if (== (`self.SplashPick`) 1)
      (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Splash1.S_Splash1" _returnvalue_2 _returnvalue 0.0 null self false)
      (elif (== (`self.SplashPick`) 2)
        (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Splash2.S_Splash2" _returnvalue_2 _returnvalue 0.0 null self false)
        (else
          (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Splash3.S_Splash3" _returnvalue_2 _returnvalue 0.0 null self false))))))

(event `PlayGrunt`
  (params (Loudness :type "Float (double-precision)"))
  (bind _returnvalue (`KismetMathLibrary.RandomFloatInRange` 0.97 1.03))
  (bind _returnvalue_2 (* Loudness (* 0.25 (`self.SoundStep`))))
  (if (> (`self.SoundStep`) 0)
    (set `self.GruntPick` (+ (`self.GruntPick`) (`KismetMathLibrary.RandomIntegerInRange` 1 2)))
    (if (> (`self.GruntPick`) 3)
      (set `self.GruntPick` (- (`self.GruntPick`) 3)))
    (if (== (`self.GruntPick`) 1)
      (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Grunt1.S_Grunt1" _returnvalue_2 _returnvalue 0.0 null self false)
      (elif (== (`self.GruntPick`) 2)
        (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Grunt2.S_Grunt2" _returnvalue_2 _returnvalue 0.0 null self false)
        (else
          (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Grunt3.S_Grunt3" _returnvalue_2 _returnvalue 0.0 null self false))))))

(event `PlayImpact`
  (params (Loudness :type "Float (double-precision)"))
  (bind _returnvalue (`KismetMathLibrary.RandomFloatInRange` 0.955 1.03))
  (bind _returnvalue_2 (* Loudness (* 0.25 (`self.SoundStep`))))
  (if (> (`self.SoundStep`) 0)
    (set `self.ImpactPick` (+ (`self.ImpactPick`) (`KismetMathLibrary.RandomIntegerInRange` 1 2)))
    (if (> (`self.ImpactPick`) 3)
      (set `self.ImpactPick` (- (`self.ImpactPick`) 3)))
    (if (== (`self.ImpactPick`) 1)
      (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Impact1.S_Impact1" _returnvalue_2 _returnvalue 0.0 null self false)
      (elif (== (`self.ImpactPick`) 2)
        (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Impact2.S_Impact2" _returnvalue_2 _returnvalue 0.0 null self false)
        (else
          (`GameplayStatics.PlaySound2D` "/Game/RainAudio/S_Impact3.S_Impact3" _returnvalue_2 _returnvalue 0.0 null self false))))))

(event `SetFieldVolume`
  (`AudioComponent.SetVolumeMultiplier` (`self.FieldAmbience`) (* 0.14 (* 0.25 (`self.SoundStep`)))))

(event `GroundPulse`
  (params (Position :type "Vector Structure") (Weight :type "Float (double-precision)"))
  (`KismetMaterialLibrary.SetVectorParameterValue` "/Game/Meadow/MPC_Steps.MPC_Steps" (`KismetStringLibrary.Conv_StringToName` (`KismetStringLibrary.Concat_StrStr` "Tremor" (`KismetStringLibrary.Conv_IntToString` (`self.TremorSlot`)))) (`KismetMathLibrary.MakeColor` (.x Position) (.y Position) (`GameplayStatics.GetTimeSeconds`) Weight))
  (set `self.TremorSlot` (+ (`self.TremorSlot`) 1))
  (if (>= (`self.TremorSlot`) 5)
    (set `self.TremorSlot` 0)))

(event `StepAt`
  (params (Point :type "Vector Structure") (Speed :type "Float (double-precision)"))
  (bind _returnvalue (`KismetMathLibrary.FClamp` (* (- Speed 155.0) 0.0037736)))
  (bind (_outhit _returnvalue_2) (`KismetSystemLibrary.LineTraceSingle` (+ Point (`KismetMathLibrary.MakeVector` 0.0 0.0 50.0)) (- Point (`KismetMathLibrary.MakeVector` 0.0 0.0 100.0)) "TraceTypeQuery1" true))
  (`self.GroundPulse` Point (* (`KismetMathLibrary.SelectFloat` 0.56 1.0 (`self.OnFoot`)) (`KismetMathLibrary.Lerp` 1.0 1.27 _returnvalue)))
  (bind _returnvalue_3 (and _returnvalue_2 (< (.z (`.ImpactPoint` (`GameplayStatics.BreakHitResult` _outhit))) -0.15)))
  (`self.PlayStep` (* (* (`KismetMathLibrary.SelectFloat` 0.53 1.0 (`self.OnFoot`)) (`KismetMathLibrary.Lerp` 0.42 0.66 _returnvalue)) (`KismetMathLibrary.SelectFloat` 0.6 1.0 _returnvalue_3)))
  (if _returnvalue_3
    (`self.PlaySplash` (`KismetMathLibrary.Lerp` 0.67 0.83 _returnvalue))))

(event `TrackSteps`
  (bind _returnvalue (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)))
  (bind _returnvalue_2 (`SceneComponent.K2_GetComponentLocation` (`self.Mesh`)))
  (bind _returnvalue_3 (`KismetMathLibrary.SelectVector` (`SceneComponent.GetSocketLocation` (`self.Mesh`) "pilot_boot_L") (`SceneComponent.GetSocketLocation` (`self.Mesh`) "foot_L") (`self.OnFoot`)))
  (bind _returnvalue_4 (`KismetMathLibrary.SelectVector` (`SceneComponent.GetSocketLocation` (`self.Mesh`) "pilot_boot_R") (`SceneComponent.GetSocketLocation` (`self.Mesh`) "foot_R") (`self.OnFoot`)))
  (bind _returnvalue_5 (- (.z _returnvalue_3) (.z _returnvalue_2)))
  (bind _returnvalue_6 (- (.z _returnvalue_4) (.z _returnvalue_2)))
  (if (and (and (> _returnvalue 20.0) (not (`NavMovementComponent.IsFalling` (`self.CharacterMovement`)))) (>= (`GameplayStatics.GetTimeSeconds`) (`self.FootfallsAfter`)))
    (if (> _returnvalue_5 (`KismetMathLibrary.SelectFloat` 26.0 23.0 (`self.OnFoot`)))
      (set `self.RaisedL` true)
      (elif (and (`self.RaisedL`) (<= _returnvalue_5 (`KismetMathLibrary.SelectFloat` 21.3 18.2 (`self.OnFoot`))))
        (set `self.RaisedL` false)
        (`self.StepAt` _returnvalue_3 _returnvalue)))
    (if (> _returnvalue_6 (`KismetMathLibrary.SelectFloat` 26.0 23.0 (`self.OnFoot`)))
      (set `self.RaisedR` true)
      (elif (and (`self.RaisedR`) (<= _returnvalue_6 (`KismetMathLibrary.SelectFloat` 21.3 18.2 (`self.OnFoot`))))
        (set `self.RaisedR` false)
        (`self.StepAt` _returnvalue_4 _returnvalue)))
    (else
      (set `self.RaisedL` false)
      (set `self.RaisedR` false))))

(event `self.OnJumped`
  (set `self.JumpSoundActive` true)
  (set `self.RaisedL` false)
  (set `self.RaisedR` false)
  (if (not (`self.OnFoot`))
    (`self.PlayGrunt` 0.53)))

(event `EnhancedInput|/Game/Input/Actions/IA_MouseLook`
  (params (ActionValue :type "Vector2D Structure") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_MouseLook.IA_MouseLook"))
  (bind _returnvalue (`self.GetGameTimeSinceCreation`))
  (:`Triggered`
    (if (and (>= _returnvalue 0.28) (or (>= _returnvalue 1.25) (and (< (`KismetMathLibrary.Abs` ActionValue_X) 45.0) (< (`KismetMathLibrary.Abs` ActionValue_Y) 45.0))))
      (`self.Aim` ActionValue_X ActionValue_Y))))

(event `ResumeRiding`
  (bind _returnvalue (`GameplayStatics.GetPlayerController` 0))
  (set `self.ResumeLockUntil` (+ (`GameplayStatics.GetTimeSeconds`) 0.12))
  (set `self.MenuPage` 0)
  (set `self.MouseRow` -1)
  (set `PlayerController.bShowMouseCursor` _returnvalue false)
  (`WidgetBlueprintLibrary.SetInputMode_GameOnly` _returnvalue)
  (`GameplayStatics.SetGamePaused` false))

(event `EnhancedInput|/Game/Pulse/IA_FirePulse`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Pulse/IA_FirePulse.IA_FirePulse"))
  (:`Started`
    (if (>= (`GameplayStatics.GetTimeSeconds`) (`self.ResumeLockUntil`))
      (if (`self.PulseDrawn`)
        (set `self.PulseHeld` true)
        (set `self.PulseQueued` true)
        (else
          (`self.StartRexBite`)))))
  (:`Canceled`
    (set `self.PulseHeld` false)
    (set `self.PulseQueued` false))
  (:`Completed`
    (set `self.PulseHeld` false)))

(event `EnhancedInput|/Game/Input/Actions/IA_Jump`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Jump.IA_Jump"))
  (:`Started`
    (if (and (not (`self.Transferring`)) (>= (`GameplayStatics.GetTimeSeconds`) (`self.ResumeLockUntil`)))
      (`self.Jump` :!label _label_3)))
  (:`Completed`
    (`self.StopJumping` :!label _label_4)))

(event `self.Touch Jump Start`
  (goto _label_3))

(event `self.Touch Jump End`
  (goto _label_4))

(event `EnhancedInput|/Game/Pulse/IA_TogglePulse`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Pulse/IA_TogglePulse.IA_TogglePulse"))
  (:`Started`
    (if (and (not (`self.Transferring`)) (== (`self.MenuPage`) 0))
      (set `self.PulseDrawn` (not (`self.PulseDrawn`)))
      (set `self.PulseHeld` false)
      (set `self.PulseQueued` false)
      (set `CharacterMovementComponent.RotationRate` (`self.CharacterMovement`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`KismetMathLibrary.SelectFloat` 560.0 220.0 (`self.PulseDrawn`))))
      (set `CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) (not (`self.PulseDrawn`)))
      (set `CharacterMovementComponent.bUseControllerDesiredRotation` (`self.CharacterMovement`) (`self.PulseDrawn`))
      (if (`self.PulseDrawn`)
        (`GameplayStatics.PlaySound2D` "/Game/Pulse/S_Draw.S_Draw" (* 0.34 (* 0.25 (`self.SoundStep`))))
        (else
          (`GameplayStatics.PlaySound2D` "/Game/Pulse/S_Stow.S_Stow" (* 0.32 (* 0.25 (`self.SoundStep`)))))))))

(event `RestoreOptions`
  (set `self.SoundStep` 4)
  (set `self.LookStep` 2)
  (set `self.ReverseY` false)
  (set `self.MouseRow` -1)
  (bind _returnvalue (`GameplayStatics.DoesSaveGameExist` "RexSettings_01"))
  (if _returnvalue
    (bind _returnvalue_2 (`GameplayStatics.LoadGameFromSlot` "RexSettings_01"))
    (bind (_assg_rex_options _bsuccess) (cast `/Game/Pause/SG_RexOptions` _returnvalue_2 :!pure true))
    (if _bsuccess
      (set `self.SoundStep` (`KismetMathLibrary.Clamp` (`/Game/Pause/SG_RexOptions.SoundStep` _assg_rex_options) 0 4))
      (set `self.LookStep` (`KismetMathLibrary.Clamp` (`/Game/Pause/SG_RexOptions.LookStep` _assg_rex_options) 0 4))
      (set `self.ReverseY` (`/Game/Pause/SG_RexOptions.ReverseY` _assg_rex_options)))))

(event `PauseRiding`
  (bind _returnvalue (`GameplayStatics.GetPlayerController` 0))
  (set `self.PulseHeld` false)
  (set `self.PulseQueued` false)
  (set `self.MouseRow` -1)
  (set `self.MenuIndex` 0)
  (set `self.MenuPage` 1)
  (`GameplayStatics.SetGamePaused` true)
  (set `PlayerController.bShowMouseCursor` _returnvalue true)
  (`WidgetBlueprintLibrary.SetInputMode_GameAndUIEx` _returnvalue null "DoNotLock" false))

(event `MenuReturn`
  (if (== (`self.MenuPage`) 1)
    (`self.ResumeRiding`)
    (elif (> (`self.MenuPage`) 1)
      (set `self.MenuIndex` (`KismetMathLibrary.SelectInt` 2 (`KismetMathLibrary.SelectInt` 1 3 (== (`self.MenuPage`) 3)) (== (`self.MenuPage`) 2)))
      (set `self.MenuPage` 1)
      (set `self.MouseRow` -1))))

(event `MenuNavigate`
  (params (Direction :type Integer))
  (bind _returnvalue (`KismetMathLibrary.SelectInt` 1 3 (> (`self.MenuPage`) 2)))
  (bind _returnvalue_2 (+ (`self.MenuIndex`) Direction))
  (if (> (`self.MenuPage`) 0)
    (set `self.MenuIndex` (`KismetMathLibrary.SelectInt` 0 (`KismetMathLibrary.SelectInt` _returnvalue _returnvalue_2 (< _returnvalue_2 0)) (> _returnvalue_2 _returnvalue)))))

(event `MenuAdjust`
  (params (Direction :type Integer) (Cycle :type Boolean))
  (bind _returnvalue (== (`self.MenuIndex`) 0))
  (bind _returnvalue_2 (+ (`KismetMathLibrary.SelectInt` (`self.SoundStep`) (`self.LookStep`) _returnvalue) Direction))
  (bind _returnvalue_3 (`KismetMathLibrary.SelectInt` 0 (`KismetMathLibrary.Clamp` _returnvalue_2 0 4) (and Cycle (> _returnvalue_2 4))))
  (if (== (`self.MenuPage`) 2)
    (if _returnvalue
      (set `self.SoundStep` _returnvalue_3)
      (elif (== (`self.MenuIndex`) 1)
        (set `self.LookStep` _returnvalue_3)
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
        (else
          (`self.MenuAdjust` (`KismetMathLibrary.SelectInt` -1 1 (and Pointer (`self.MouseMinus`))) (not Pointer))))
      (elif (> (`self.MenuPage`) 2)
        (if (== (`self.MenuIndex`) 0)
          (`self.MenuReturn`)
          (elif (== (`self.MenuPage`) 3)
            (`self.ResumeRiding`)
            (bind _returnvalue (`GameplayStatics.GetCurrentLevelName` true))
            (`GameplayStatics.OpenLevel` (`KismetStringLibrary.Conv_StringToName` _returnvalue))
            (else
              (`KismetSystemLibrary.QuitGame` (`GameplayStatics.GetPlayerController` 0)))))))))

(event `EnhancedInput|/Game/Pause/IA_Pause`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Pause/IA_Pause.IA_Pause"))
  (:`Started`
    (if (== (`self.MenuPage`) 0)
      (`self.PauseRiding`)
      (else
        (`self.MenuReturn`)))))

(event `EnhancedInput|/Game/Pause/IA_MenuUp`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Pause/IA_MenuUp.IA_MenuUp"))
  (:`Started`
    (`self.MenuNavigate` -1)))

(event `EnhancedInput|/Game/Pause/IA_MenuDown`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Pause/IA_MenuDown.IA_MenuDown"))
  (:`Started`
    (`self.MenuNavigate` 1)))

(event `EnhancedInput|/Game/Pause/IA_MenuLeft`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Pause/IA_MenuLeft.IA_MenuLeft"))
  (:`Started`
    (`self.MenuAdjust` -1)))

(event `EnhancedInput|/Game/Pause/IA_MenuRight`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Pause/IA_MenuRight.IA_MenuRight"))
  (:`Started`
    (`self.MenuAdjust` 1)))

(event `EnhancedInput|/Game/Pause/IA_MenuBack`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Pause/IA_MenuBack.IA_MenuBack"))
  (:`Started`
    (`self.MenuReturn`)))

(event `EnhancedInput|/Game/Pause/IA_MenuSelect`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Pause/IA_MenuSelect.IA_MenuSelect"))
  (:`Started`
    (`self.MenuChoose` false)))

(event `EnhancedInput|/Game/Pause/IA_MenuClick`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Pause/IA_MenuClick.IA_MenuClick"))
  (:`Started`
    (if (and (> (`self.MenuPage`) 0) (>= (`self.MouseRow`) 0))
      (set `self.MenuIndex` (`self.MouseRow`))
      (`self.MenuChoose` true))))

(event `EnhancedInput|/Game/Input/Actions/IA_Sprint`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Sprint.IA_Sprint"))
  (:`Started`
    (set `self.WantsSprint` true)
    (`self.DriveSpeed`))
  (:`Canceled`
    (set `self.WantsSprint` false)
    (`self.DriveSpeed`))
  (:`Completed`
    (set `self.WantsSprint` false)
    (`self.DriveSpeed`)))

(event `EnhancedInput|/Game/Input/Actions/IA_Move`
  (params (ActionValue :type "Vector2D Structure") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Move.IA_Move"))
  (:`Triggered`
    (`self.Move` ActionValue_X ActionValue_Y)))

(event `EnhancedInput|/Game/Input/Actions/IA_Look`
  (params (ActionValue :type "Vector2D Structure") (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Look.IA_Look"))
  (:`Triggered`
    (`self.Aim` ActionValue_X ActionValue_Y)))

(event `self.Primary Thumbstick`
  (params (Axis :type "Vector2D Structure"))
  ; A basic Character with a controllable, orbiting Third Person camera.
  _
  (`self.Move` Axis_X Axis_Y))

(event `self.Secondary Thumbstick`
  (params (Axis :type "Vector2D Structure"))
  (`self.Aim` Axis_X Axis_Y))

(fn `Aim`
  (params (`X Axis` :type "Float (single-precision)") (`Y Axis` :type "Float (double-precision)"))
  (bind _returnvalue (+ 0.5 (* 0.25 (`self.LookStep`))))
  (`self.AddControllerYawInput` (* `X Axis` _returnvalue))
  (`self.AddControllerPitchInput` (* (* `Y Axis` _returnvalue) (`KismetMathLibrary.SelectFloat` -1.0 1.0 (`self.ReverseY`)))))

(fn `Move`
  (params (`X Axis` :type "Float (double-precision)") (`Y Axis` :type "Float (double-precision)"))
  ;[0.15 0.15 0.15 0.5 14] Left/Right
  (`self.AddMovementInput` (`KismetMathLibrary.GetRightVector` (`KismetMathLibrary.MakeRotator` (.roll (`self.GetControlRotation`)) 0.0 (.yaw (`self.GetControlRotation`)))) `X Axis`)
  ;[0.15 0.15 0.15 0.5 14] Forward / Backward
  (`self.AddMovementInput` (`KismetMathLibrary.GetForwardVector` (`KismetMathLibrary.MakeRotator` 0.0 0.0 (.yaw (`self.GetControlRotation`)))) `Y Axis`))

(fn `UserConstructionScript`)
