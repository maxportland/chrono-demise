(animgraph `AnimGraph`
  (bind Locomotion (`StateMachine` :`Machine` `RexMovement`))
  (bind Output (`Root` :`Result` Locomotion)))
(statemachine `RexMovement`
  (entry `Ground`)
  (state `Ground`
    (bind GroundSpeed (`KismetMathLibrary.VSizeXY` (`PropertyAccess|TryGetPawnOwner.GetVelocity`)))
    (bind Idle (`SequencePlayer` :`Sequence` "/Game/SaddleRex/A_Rex_Idle.A_Rex_Idle" :`bLoopAnimation` true))
    (bind RunWeight (`KismetMathLibrary.FClamp` (/ (- GroundSpeed 165.0) 195.0) 0.0 1.0))
    (bind Cadence (/ GroundSpeed (+ 147.4 (* 132.6 RunWeight))))
    (bind Walk (`SequencePlayer` :`Sequence` "/Game/SaddleRex/A_Rex_Walk.A_Rex_Walk" :`StartPosition` 0.323 :`bLoopAnimation` true :`PlayRate` (* Cadence 1.06666667) :`GroupName` "RexFeet" :`Method` SyncGroup))
    (bind Run (`SequencePlayer` :`Sequence` "/Game/SaddleRex/A_Rex_Run.A_Rex_Run" :`StartPosition` 0.342 :`bLoopAnimation` true :`PlayRate` (* Cadence 0.66666667) :`GroupName` "RexFeet" :`Method` SyncGroup))
    (bind Stride (`TwoWayBlend` :`A` Walk :`B` Run :`Alpha` RunWeight))
    (bind Gait (`TwoWayBlend` :`A` Idle :`B` Stride :`Alpha` (`KismetMathLibrary.FClamp` (/ GroundSpeed 55.0) 0.0 1.0)
         :`AlphaScaleBiasClamp` (struct :`bInterpResult` true :`InterpSpeedIncreasing` 16.0 :`InterpSpeedDecreasing` 12.0)))
    (bind Out (`StateResult` :`Result` Gait)))
  (state `Airborne` :`bAlwaysResetOnEntry` true
    (bind (vx vy vz) (`KismetMathLibrary.BreakVector` (`PropertyAccess|TryGetPawnOwner.GetVelocity`)))
    (bind Flight (`SequenceEvaluator` :`Sequence` "/Game/SaddleRex/A_Rex_Jump.A_Rex_Jump" :`bShouldLoop` false
       :`ExplicitTime` (`KismetMathLibrary.FClamp` (- 0.5 (* vz 0.001)) 0.0 1.0)))
    (bind Out (`StateResult` :`Result` Flight)))
  (state `Landing` :`bAlwaysResetOnEntry` true
    (bind Recover (`SequencePlayer` :`Sequence` "/Game/SaddleRex/A_Rex_Land.A_Rex_Land" :`bLoopAnimation` false))
    (bind Step (`SequencePlayer` :`Sequence` "/Game/SaddleRex/A_Rex_LandStride.A_Rex_LandStride" :`bLoopAnimation` false))
    (bind TouchSpeed (`KismetMathLibrary.VSizeXY` (`PropertyAccess|TryGetPawnOwner.GetVelocity`)))
    (bind SprintStep (`SequencePlayer` :`Sequence` "/Game/SaddleRex/A_Rex_LandRun.A_Rex_LandRun" :`bLoopAnimation` false))
    (bind RecoverStride (`TwoWayBlend` :`A` Step :`B` SprintStep :`bAlwaysUpdateChildren` true
       :`Alpha` (`KismetMathLibrary.FClamp` (/ (- TouchSpeed 155.0) 265.0) 0.0 1.0)
       :`AlphaScaleBiasClamp` (struct :`bInterpResult` true :`InterpSpeedIncreasing` 14.0 :`InterpSpeedDecreasing` 14.0)))
    (bind Contact (`TwoWayBlend` :`A` Recover :`B` RecoverStride :`bAlwaysUpdateChildren` true
       :`Alpha` (`KismetMathLibrary.FClamp` (/ TouchSpeed 155.0) 0.0 1.0)
       :`AlphaScaleBiasClamp` (struct :`bInterpResult` true :`InterpSpeedIncreasing` 14.0 :`InterpSpeedDecreasing` 14.0)))
    (bind Out (`StateResult` :`Result` Contact)))
  (transition `Ground` `Airborne` :`CrossfadeDuration` 0.075 (rule (`PropertyAccess|TryGetPawnOwner.GetMovementComponent.IsFalling`)))
  (transition `Airborne` `Landing` :`CrossfadeDuration` 0.01 (rule (not (`PropertyAccess|TryGetPawnOwner.GetMovementComponent.IsFalling`))))
  (transition `Landing` `Airborne` :`CrossfadeDuration` 0.065 :`PriorityOrder` 1 (rule (`PropertyAccess|TryGetPawnOwner.GetMovementComponent.IsFalling`)))
  (transition `Landing` `Ground` :`CrossfadeDuration` 0.14 :`PriorityOrder` 2 (rule (> (`TransitionGetter|ElapsedStateTime`) 0.275))))
