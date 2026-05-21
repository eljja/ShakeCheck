"""Blind treasure Proof-of-Encounter simulation."""

from __future__ import annotations

import hashlib
import hmac
import random
from dataclasses import dataclass
from typing import Iterable

from .economics import reward_by_rank


@dataclass(frozen=True)
class TreasureDevice:
    device_id: str
    person_cluster: str
    secret: bytes

    def pseudonym(self, epoch_id: str) -> str:
        return hmac.new(self.secret, epoch_id.encode("utf-8"), hashlib.sha256).hexdigest()


@dataclass(frozen=True)
class TreasureEpoch:
    epoch_id: str
    epoch_salt: str
    commitment: str
    hidden_treasure_device_id: str
    reward_budget: float


@dataclass(frozen=True)
class TreasureEncounter:
    finder_id: str
    peer_pseudonym: str
    seconds_after_epoch: int
    rank: int
    physical_score: float


@dataclass(frozen=True)
class TreasureMatch:
    finder_id: str
    matched: bool
    reward: float
    reason: str
    physical_score: float


def create_treasure_epoch(
    devices: Iterable[TreasureDevice],
    *,
    epoch_id: str,
    seed: int,
    reward_budget: float = 100.0,
) -> TreasureEpoch:
    device_list = list(devices)
    if not device_list:
        raise ValueError("devices must not be empty")
    rng = random.Random(seed)
    treasure = rng.choice(device_list)
    epoch_salt = hashlib.sha256(f"{epoch_id}:{seed}:salt".encode("utf-8")).hexdigest()
    commitment = treasure_commitment(treasure.pseudonym(epoch_id), epoch_salt)
    return TreasureEpoch(
        epoch_id=epoch_id,
        epoch_salt=epoch_salt,
        commitment=commitment,
        hidden_treasure_device_id=treasure.device_id,
        reward_budget=reward_budget,
    )


def treasure_commitment(pseudonym: str, epoch_salt: str) -> str:
    return hashlib.sha256(f"{pseudonym}:{epoch_salt}".encode("utf-8")).hexdigest()


def evaluate_treasure_encounter(
    epoch: TreasureEpoch,
    encounter: TreasureEncounter,
    *,
    min_physical_score: float = 0.62,
) -> TreasureMatch:
    if treasure_commitment(encounter.peer_pseudonym, epoch.epoch_salt) != epoch.commitment:
        return TreasureMatch(
            finder_id=encounter.finder_id,
            matched=False,
            reward=0.0,
            reason="commitment mismatch",
            physical_score=encounter.physical_score,
        )
    if encounter.physical_score < min_physical_score:
        return TreasureMatch(
            finder_id=encounter.finder_id,
            matched=False,
            reward=0.0,
            reason="physical score below reveal threshold",
            physical_score=encounter.physical_score,
        )
    reward = reward_by_rank(
        budget=epoch.reward_budget,
        rank=encounter.rank,
        minutes_after_first=encounter.seconds_after_epoch / 60.0,
    )
    return TreasureMatch(
        finder_id=encounter.finder_id,
        matched=True,
        reward=reward,
        reason="blind treasure bingo",
        physical_score=encounter.physical_score,
    )


def render_blind_treasure_report() -> str:
    devices = (
        TreasureDevice("alice-phone", "alice", b"alice-secret"),
        TreasureDevice("bob-phone", "bob", b"bob-secret"),
        TreasureDevice("carol-phone", "carol", b"carol-secret"),
        TreasureDevice("dave-phone", "dave", b"dave-secret"),
    )
    epoch = create_treasure_epoch(devices, epoch_id="2026-05-22T00", seed=9)
    hidden = next(device for device in devices if device.device_id == epoch.hidden_treasure_device_id)
    non_hidden = next(device for device in devices if device.device_id != epoch.hidden_treasure_device_id)
    encounters = (
        TreasureEncounter(
            finder_id="finder-1",
            peer_pseudonym=non_hidden.pseudonym(epoch.epoch_id),
            seconds_after_epoch=95,
            rank=1,
            physical_score=0.91,
        ),
        TreasureEncounter(
            finder_id="finder-2",
            peer_pseudonym=hidden.pseudonym(epoch.epoch_id),
            seconds_after_epoch=220,
            rank=1,
            physical_score=0.89,
        ),
        TreasureEncounter(
            finder_id="finder-3",
            peer_pseudonym=hidden.pseudonym(epoch.epoch_id),
            seconds_after_epoch=620,
            rank=2,
            physical_score=0.68,
        ),
    )
    matches = [evaluate_treasure_encounter(epoch, encounter) for encounter in encounters]

    lines = [
        "# Blind Treasure Proof-of-Encounter Simulation",
        "",
        "목적: 보물이 장소가 아니라 암호화된 기기/peer일 때, 사전 추적 없이 근접 link 순간에만 "
        "보물 여부를 판정하는 구조를 검증한다.",
        "",
        "## 공개되는 값과 숨겨지는 값",
        "",
        "- 공개: `epoch_id`, `epoch_salt`, `commitment`, reward rule",
        "- 비공개: 실제 보물 기기 ID, 안정 MAC/기기 ID, 위치 이력, 사회적 연결",
        "- 로컬 판정: `Hash(peer_pseudonym || epoch_salt) == commitment`",
        "",
        "## 데모 결과",
        "",
        "| finder | matched | reward | physical | reason |",
        "|---|---:|---:|---:|---|",
    ]
    for match in matches:
        lines.append(
            f"| {match.finder_id} | {match.matched} | {match.reward:.3f} | "
            f"{match.physical_score:.3f} | {match.reason} |"
        )
    lines.extend(
        [
            "",
            "## 개발 방향 판정",
            "",
            "이 방식은 GPS 좌표를 보물로 쓰지 않으므로 GPS spoofing의 직접 수익성을 낮춘다. "
            "다만 BLE relay, 에뮬레이터, 다중 기기 농장은 여전히 가능하므로 실제 채굴 인정은 "
            "`commitment match`만이 아니라 active challenge, hardware-backed key, RF 다양성, 반복 조합 감쇠를 함께 통과해야 한다.",
        ]
    )
    return "\n".join(lines) + "\n"
