"""Run phases and alchemy upgrade rules."""

from dataclasses import dataclass

from neo_ronin.config import ALCHEMY_CHOICE_SECONDS, BOSS_START_SECONDS


@dataclass(frozen=True)
class Phase:
    name: str
    starts_at: float
    background_index: int
    enemy_weights: tuple[tuple[str, float], ...]


@dataclass(frozen=True)
class Upgrade:
    key: str
    name: str
    description: str


PHASES = (
    Phase("NEON MARKET", 0, 0, (("soldier", 0.7), ("drone", 1.0))),
    Phase("SPIRIT RIFT", 20, 1, (("spirit", 0.55), ("skeleton", 1.0))),
    Phase(
        "RIFT COLLAPSE",
        40,
        2,
        (("soldier", 0.3), ("spirit", 0.55), ("skeleton", 0.8), ("drone", 1.0)),
    ),
    Phase("KANE: GILDED BEAST", BOSS_START_SECONDS, 2, ()),
)

UPGRADES = (
    Upgrade("gilded_edge", "GILDED EDGE", "+25% attack damage"),
    Upgrade("riftstep", "RIFTSTEP", "+15% speed, 20% faster attacks"),
    Upgrade("blood_ward", "BLOOD WARD", "+25 maximum HP and heal 25"),
)


def phase_for_elapsed(elapsed):
    phase = PHASES[0]
    for candidate in PHASES[1:]:
        if elapsed < candidate.starts_at:
            break
        phase = candidate
    return phase


def enemy_kind_for_roll(phase, roll):
    if not 0 <= roll <= 1:
        raise ValueError("roll must be between 0 and 1")
    for kind, upper_bound in phase.enemy_weights:
        if roll <= upper_bound:
            return kind
    return None


def choice_due(elapsed, upgrades_taken):
    if upgrades_taken >= len(ALCHEMY_CHOICE_SECONDS):
        return False
    return elapsed >= ALCHEMY_CHOICE_SECONDS[upgrades_taken]


def apply_upgrade(player, state, upgrade_index):
    upgrade = UPGRADES[upgrade_index]
    if upgrade.key == "gilded_edge":
        player.damage *= 1.25
    elif upgrade.key == "riftstep":
        player.speed *= 1.15
        state.attack_cooldown_scale *= 0.8
    elif upgrade.key == "blood_ward":
        player.max_hp += 25
        player.hp = min(player.max_hp, player.hp + 25)
    state.upgrades.append(upgrade.key)
