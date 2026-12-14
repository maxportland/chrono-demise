(event `EnhancedInput|/Game/Input/Actions/IA_Sprint`
  (params (ActionValue :type Boolean) (ElapsedSeconds :type "Float (double-precision)") (TriggeredSeconds :type "Float (double-precision)") (InputAction :type "InputAction Object Reference" :default "/Game/Input/Actions/IA_Sprint.IA_Sprint"))
  (:`Started`
    (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) 420.0))
  (:`Completed`
    (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) 155.0))
  (:`Canceled`
    (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) 155.0)))
