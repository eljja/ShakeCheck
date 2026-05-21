"""Offline e-Check and TEE conflict simulation.

This module models the product question, not a production TEE. It assumes a
hardware wallet can decrement an offline spend bucket and sign a check, then
tests what happens when a compromised issuer produces conflicting checks.
"""

from __future__ import annotations

import hashlib
import hmac
import math
from dataclasses import dataclass, replace
from typing import Iterable


@dataclass(frozen=True)
class PhysicalEvidence:
    independent_witnesses: int
    rf_entropy: float
    spatiotemporal_density: float
    hardware_assurance: float
    freshness: float

    def integrity_score(self) -> float:
        witness_score = 1.0 - math.exp(-0.55 * max(0, self.independent_witnesses))
        return _clamp(
            0.26 * witness_score
            + 0.22 * self.rf_entropy
            + 0.24 * self.spatiotemporal_density
            + 0.18 * self.hardware_assurance
            + 0.10 * self.freshness
        )


@dataclass(frozen=True)
class OfflineECheck:
    issuer_id: str
    receiver_id: str
    serial: int
    amount: float
    issued_at: int
    evidence: PhysicalEvidence
    signature: str

    @property
    def conflict_key(self) -> tuple[str, int]:
        return (self.issuer_id, self.serial)

    @property
    def integrity_score(self) -> float:
        return self.evidence.integrity_score()


@dataclass(frozen=True)
class TEEWallet:
    issuer_id: str
    offline_balance: float
    bond: float
    secret: bytes
    counter: int = 0
    hardware_assurance: float = 0.92

    def issue_echeck(
        self,
        *,
        receiver_id: str,
        amount: float,
        issued_at: int,
        evidence: PhysicalEvidence,
    ) -> tuple["TEEWallet", OfflineECheck]:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self.offline_balance:
            raise ValueError("insufficient offline TEE balance")
        serial = self.counter + 1
        adjusted_evidence = replace(
            evidence,
            hardware_assurance=max(evidence.hardware_assurance, self.hardware_assurance),
        )
        check = OfflineECheck(
            issuer_id=self.issuer_id,
            receiver_id=receiver_id,
            serial=serial,
            amount=amount,
            issued_at=issued_at,
            evidence=adjusted_evidence,
            signature=_sign(
                self.secret,
                self.issuer_id,
                receiver_id,
                str(serial),
                f"{amount:.8f}",
                str(issued_at),
            ),
        )
        next_wallet = replace(
            self,
            offline_balance=round(self.offline_balance - amount, 8),
            counter=serial,
        )
        return next_wallet, check


@dataclass(frozen=True)
class ClearingDecision:
    check: OfflineECheck
    status: str
    reason: str
    accepted_amount: float
    slashed_bond: float


def make_conflicting_check(
    original: OfflineECheck,
    *,
    receiver_id: str,
    evidence: PhysicalEvidence,
    attacker_secret: bytes,
) -> OfflineECheck:
    """Create a same-serial conflict to model TEE compromise or rollback."""

    return replace(
        original,
        receiver_id=receiver_id,
        evidence=evidence,
        signature=_sign(
            attacker_secret,
            original.issuer_id,
            receiver_id,
            str(original.serial),
            f"{original.amount:.8f}",
            str(original.issued_at),
        ),
    )


def clear_offline_echecks(
    checks: Iterable[OfflineECheck],
    *,
    issuer_bonds: dict[str, float],
    conflict_margin: float = 0.08,
) -> list[ClearingDecision]:
    grouped: dict[tuple[str, int], list[OfflineECheck]] = {}
    for check in checks:
        grouped.setdefault(check.conflict_key, []).append(check)

    decisions: list[ClearingDecision] = []
    for (issuer_id, _serial), group in grouped.items():
        if len(group) == 1:
            check = group[0]
            decisions.append(
                ClearingDecision(
                    check=check,
                    status="ACCEPTED",
                    reason="unique serial",
                    accepted_amount=check.amount,
                    slashed_bond=0.0,
                )
            )
            continue

        ranked = sorted(group, key=lambda item: item.integrity_score, reverse=True)
        winner = ranked[0]
        runner_up = ranked[1]
        slashable = min(issuer_bonds.get(issuer_id, 0.0), winner.amount * 1.5)
        if winner.integrity_score - runner_up.integrity_score < conflict_margin:
            for check in group:
                decisions.append(
                    ClearingDecision(
                        check=check,
                        status="DISPUTED",
                        reason="conflict too close for automatic clearing",
                        accepted_amount=0.0,
                        slashed_bond=slashable / len(group),
                    )
                )
            continue

        decisions.append(
            ClearingDecision(
                check=winner,
                status="ACCEPTED_CONFLICT_WINNER",
                reason="highest spatiotemporal integrity",
                accepted_amount=winner.amount,
                slashed_bond=slashable,
            )
        )
        for loser in ranked[1:]:
            decisions.append(
                ClearingDecision(
                    check=loser,
                    status="REJECTED_DOUBLE_SPEND",
                    reason="same TEE serial lost conflict resolution",
                    accepted_amount=0.0,
                    slashed_bond=0.0,
                )
            )

    return decisions


def render_offline_echeck_report() -> str:
    wallet = TEEWallet(
        issuer_id="issuer-a",
        offline_balance=120.0,
        bond=80.0,
        secret=b"issuer-a-secret",
    )
    honest_evidence = PhysicalEvidence(
        independent_witnesses=4,
        rf_entropy=0.84,
        spatiotemporal_density=0.88,
        hardware_assurance=0.90,
        freshness=0.92,
    )
    weak_evidence = PhysicalEvidence(
        independent_witnesses=1,
        rf_entropy=0.31,
        spatiotemporal_density=0.28,
        hardware_assurance=0.35,
        freshness=0.55,
    )
    wallet, honest = wallet.issue_echeck(
        receiver_id="receiver-real",
        amount=35.0,
        issued_at=1,
        evidence=honest_evidence,
    )
    forged = make_conflicting_check(
        honest,
        receiver_id="receiver-colluder",
        evidence=weak_evidence,
        attacker_secret=b"compromised-rollback-secret",
    )
    decisions = clear_offline_echecks([honest, forged], issuer_bonds={"issuer-a": wallet.bond})

    lines = [
        "# Offline e-Check / TEE Conflict Simulation",
        "",
        "목적: 인터넷 단절 상태에서 발행된 e-Check가 정산 계층에 뒤늦게 도착할 때, "
        "동일 TEE serial 충돌을 어떻게 판정해야 하는지 검증한다.",
        "",
        "## 핵심 가정",
        "",
        "- 실제 TEE는 이 모듈에 구현되어 있지 않다. 여기서는 `offline_balance`, `counter`, `signature`를 가진 TEE 유사 상태기계로 모델링한다.",
        "- 동일 발행자와 동일 serial의 e-Check가 2개 이상 도착하면 이중지불 충돌로 본다.",
        "- 자동 정산은 더 조밀한 witness, RF entropy, spatio-temporal density, hardware assurance를 가진 수표를 우선한다.",
        "- 점수 차이가 작으면 자동 승인하지 않고 dispute로 보류한다.",
        "",
        "## 수식",
        "",
        "`I_check = 0.26 W + 0.22 E_rf + 0.24 D_st + 0.18 H + 0.10 F`",
        "",
        "`W = 1 - exp(-0.55 * independent_witnesses)`",
        "",
        "## 데모 결과",
        "",
        "| receiver | status | integrity | accepted | slashed | reason |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for decision in decisions:
        lines.append(
            "| "
            f"{decision.check.receiver_id} | {decision.status} | {decision.check.integrity_score:.3f} | "
            f"{decision.accepted_amount:.2f} | {decision.slashed_bond:.2f} | {decision.reason} |"
        )
    lines.extend(
        [
            "",
            "## 개발 방향 판정",
            "",
            "Offline e-Check는 소프트웨어 서명만으로는 충분하지 않다. 배포 전에는 Android StrongBox, "
            "Apple Secure Enclave, TPM 계열의 monotonic counter/rollback 방어 가능성을 실제 기기에서 확인해야 한다. "
            "다만 정산 계층의 충돌 판정 로직은 이 시뮬레이터처럼 `serial uniqueness + integrity score + bond slashing`으로 먼저 검증할 수 있다.",
        ]
    )
    return "\n".join(lines) + "\n"


def _sign(secret: bytes, *parts: str) -> str:
    payload = "|".join(parts).encode("utf-8")
    return hmac.new(secret, payload, hashlib.sha256).hexdigest()


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, value))
