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
    ObservationMode,
    PaymentStatus,
    PhysicalAssurance,
    PublicProofEnvelope,
    ShakeIntent,
)
from .app_protocol import (
    AppNodeManifest,
    AppRole,
    NodeMode,
    RelayFailureKind,
    RelayRetryPolicy,
    TreasureEpochContract,
    default_manifest,
)
from .beacon import (
    RotatingPseudonymConfig,
    ShakeBeaconFrame,
    assert_beacon_public_safe,
    build_beacon_frame,
    derive_rotating_pseudonym,
)
from .active_challenge import (
    EncounterChallenge,
    EncounterChallengeReceipt,
    EncounterChallengeResponse,
    create_encounter_challenge,
    respond_to_encounter_challenge,
    verify_encounter_challenge_response,
)
from .decision import Decision, RiskPolicy, decide_receipt
from .envelope import build_public_envelope, public_envelope_dict
from .context import ContextPolicy, RawObservation, assert_public_context_safe, summarize_observation
from .receipt import SDKDevice, SDKProofReceipt, SDKWitnessReceipt, create_proof_receipt, verify_proof_receipt
from .scoring import (
    ProofEvaluation,
    ScoreWeights,
    action_threshold,
    context_score,
    evaluate_action,
    physical_assurance_score,
    weighted_auth_score,
)
from .state_machine import PaymentStateMachine, StateTransitionError

__all__ = [
    "ActionPurpose",
    "AppNodeManifest",
    "AppRole",
    "AuthConfidence",
    "DeviceBinding",
    "Decision",
    "DecisionStatus",
    "EncounterChallenge",
    "EncounterChallengeReceipt",
    "EncounterChallengeResponse",
    "LocalContextSummary",
    "NodeMode",
    "ObservationMode",
    "PaymentStatus",
    "PhysicalAssurance",
    "PublicProofEnvelope",
    "RelayFailureKind",
    "RelayRetryPolicy",
    "RotatingPseudonymConfig",
    "ShakeIntent",
    "ShakeBeaconFrame",
    "TreasureEpochContract",
    "PaymentStateMachine",
    "ProofEvaluation",
    "ContextPolicy",
    "RawObservation",
    "RiskPolicy",
    "StateTransitionError",
    "ScoreWeights",
    "SDKDevice",
    "SDKProofReceipt",
    "SDKWitnessReceipt",
    "action_threshold",
    "assert_public_context_safe",
    "assert_beacon_public_safe",
    "build_public_envelope",
    "build_beacon_frame",
    "context_score",
    "create_proof_receipt",
    "create_encounter_challenge",
    "default_manifest",
    "derive_rotating_pseudonym",
    "decide_receipt",
    "evaluate_action",
    "physical_assurance_score",
    "public_envelope_dict",
    "summarize_observation",
    "respond_to_encounter_challenge",
    "verify_encounter_challenge_response",
    "verify_proof_receipt",
    "weighted_auth_score",
]
