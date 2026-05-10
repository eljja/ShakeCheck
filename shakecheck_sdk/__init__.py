"""ShakeCheck shared SDK prototype.

This package is the app-facing API layer. It wraps the simulator prototype
into stable models and state machines that Android, iOS, desktop, and future
node implementations can share.
"""

from .models import (
    ActionPurpose,
    AuthConfidence,
    DecisionStatus,
    DeviceBinding,
    LocalContextSummary,
    PaymentStatus,
    PublicProofEnvelope,
    ShakeIntent,
)
from .decision import Decision, RiskPolicy, decide_receipt
from .envelope import build_public_envelope, public_envelope_dict
from .receipt import SDKDevice, SDKProofReceipt, SDKWitnessReceipt, create_proof_receipt, verify_proof_receipt
from .scoring import ProofEvaluation, ScoreWeights, action_threshold, context_score, evaluate_action, weighted_auth_score
from .state_machine import PaymentStateMachine, StateTransitionError

__all__ = [
    "ActionPurpose",
    "AuthConfidence",
    "DeviceBinding",
    "Decision",
    "DecisionStatus",
    "LocalContextSummary",
    "PaymentStatus",
    "PublicProofEnvelope",
    "ShakeIntent",
    "PaymentStateMachine",
    "ProofEvaluation",
    "RiskPolicy",
    "StateTransitionError",
    "ScoreWeights",
    "SDKDevice",
    "SDKProofReceipt",
    "SDKWitnessReceipt",
    "action_threshold",
    "build_public_envelope",
    "context_score",
    "create_proof_receipt",
    "decide_receipt",
    "evaluate_action",
    "public_envelope_dict",
    "verify_proof_receipt",
    "weighted_auth_score",
]
