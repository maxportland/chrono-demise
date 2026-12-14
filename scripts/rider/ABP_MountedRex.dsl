(animgraph `AnimGraph`
  (bind Locomotion (`StateMachine` :`Machine` `RexMovement`))
  (bind Output (`Root` :`Result` Locomotion)))

(statemachine `RexMovement`
  (entry `Ground`)
  (state `Airborne` :`bAlwaysResetOnEntry` true
    (bind Flight (`SequenceEvaluator` :`ExplicitTime` (`KismetMathLibrary.FClamp` (- 0.5 (* (.z (`PropertyAccess|TryGetPawnOwner.GetVelocity`)) 0.001))) :`Sequence` /Game/MountedRex/A_Mounted_Jump.A_Mounted_Jump :`bShouldLoop` false))
    (bind Out (`StateResult` :`Result` Flight)))
  (state `Ground`
    (bind _returnvalue (`KismetMathLibrary.VSizeXY` (`PropertyAccess|TryGetPawnOwner.GetVelocity`)))
    (bind _returnvalue_2 (`KismetMathLibrary.FClamp` (/ (- _returnvalue 165.0) 195.0)))
    (bind _returnvalue_3 (/ _returnvalue (+ 147.4 (* 132.6 _returnvalue_2))))
    (bind Idle (`SequencePlayer` :`Sequence` /Game/MountedRex/A_Mounted_Idle.A_Mounted_Idle))
    (bind Walk (`SequencePlayer` :`PlayRate` (* _returnvalue_3 1.06666667) :`GroupName` RexFeet :`Method` SyncGroup :`Sequence` /Game/MountedRex/A_Mounted_Walk.A_Mounted_Walk :`StartPosition` 0.323))
    (bind Run (`SequencePlayer` :`PlayRate` (* _returnvalue_3 0.66666667) :`GroupName` RexFeet :`Method` SyncGroup :`Sequence` /Game/MountedRex/A_Mounted_Run.A_Mounted_Run :`StartPosition` 0.342))
    (bind Stride (`TwoWayBlend` :`A` Walk :`B` Run :`Alpha` _returnvalue_2))
    (bind Gait (`TwoWayBlend` :`A` Idle :`B` Stride :`Alpha` (`KismetMathLibrary.FClamp` (/ _returnvalue 55.0)) :`AlphaScaleBiasClamp` (struct :`bInterpResult` true :`InterpSpeedIncreasing` 16.0 :`InterpSpeedDecreasing` 12.0)))
    (bind Out (`StateResult` :`Result` Gait)))
  (state `Landing` :`bAlwaysResetOnEntry` true
    (bind _returnvalue (`KismetMathLibrary.VSizeXY` (`PropertyAccess|TryGetPawnOwner.GetVelocity`)))
    (bind Recover (`SequencePlayer` :`Sequence` /Game/MountedRex/A_Mounted_Land.A_Mounted_Land :`bLoopAnimation` false))
    (bind Step (`SequencePlayer` :`Sequence` /Game/MountedRex/A_Mounted_LandStride.A_Mounted_LandStride :`bLoopAnimation` false))
    (bind SprintStep (`SequencePlayer` :`Sequence` /Game/MountedRex/A_Mounted_LandRun.A_Mounted_LandRun :`bLoopAnimation` false))
    (bind RecoverStride (`TwoWayBlend` :`A` Step :`B` SprintStep :`Alpha` (`KismetMathLibrary.FClamp` (/ (- _returnvalue 155.0) 265.0)) :`bAlwaysUpdateChildren` true :`AlphaScaleBiasClamp` (struct :`bInterpResult` true :`InterpSpeedIncreasing` 14.0 :`InterpSpeedDecreasing` 14.0)))
    (bind Contact (`TwoWayBlend` :`A` Recover :`B` RecoverStride :`Alpha` (`KismetMathLibrary.FClamp` (/ _returnvalue 155.0)) :`bAlwaysUpdateChildren` true :`AlphaScaleBiasClamp` (struct :`bInterpResult` true :`InterpSpeedIncreasing` 14.0 :`InterpSpeedDecreasing` 14.0)))
    (bind Out (`StateResult` :`Result` Contact)))
  (transition `Airborne` `Landing` :`CrossfadeDuration` 0.01 (rule (not (`PropertyAccess|TryGetPawnOwner.GetMovementComponent.IsFalling`))))
  (transition `Ground` `Airborne` :`CrossfadeDuration` 0.075 (rule (`PropertyAccess|TryGetPawnOwner.GetMovementComponent.IsFalling`)))
  (transition `Landing` `Airborne` :`CrossfadeDuration` 0.065 (rule (`PropertyAccess|TryGetPawnOwner.GetMovementComponent.IsFalling`)))
  (transition `Landing` `Ground` :`PriorityOrder` 2 :`CrossfadeDuration` 0.14 (rule (> (`TransitionGetter|ElapsedStateTime`) 0.275))))

