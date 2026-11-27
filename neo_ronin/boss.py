"""Kane's deterministic, telegraphed boss-pattern state machine."""

from dataclasses import dataclass


@dataclass(frozen=True)
class BossPattern:
    name: str
    telegraph_time: float
    execute_time: float
    recovery_time: float


@dataclass
class BossPatternState:
    pattern: str | None = None
    stage: str = "recover"
    timer: float = 0.8
    sequence_index: int = 0
    target_x: float = 0
    target_y: float = 0
    hit_applied: bool = False
    enraged: bool = False


@dataclass
class BossHazard:
    x: float
    y: float
    radius: float = 58
    timer: float = 0.7
    damage: float = 16


PATTERN_ORDER = ("lunge", "slam", "volley")
PATTERNS = {
    "lunge": BossPattern("GILDED LUNGE", 0.65, 0.38, 0.6),
    "slam": BossPattern("RIFT SLAM", 0.8, 0.15, 0.7),
    "volley": BossPattern("GOLDEN VOLLEY", 0.75, 0.15, 0.65),
}


def advance_boss_pattern(state, dt, player_position, health_ratio):
    state.enraged = health_ratio <= 0.5
    state.timer -= dt
    if state.timer > 0:
        return None

    if state.stage == "recover":
        state.pattern = PATTERN_ORDER[state.sequence_index % len(PATTERN_ORDER)]
        state.sequence_index += 1
        state.stage = "telegraph"
        state.target_x, state.target_y = player_position
        warning_scale = 0.72 if state.enraged else 1.0
        state.timer = PATTERNS[state.pattern].telegraph_time * warning_scale
        return "telegraph"

    if state.stage == "telegraph":
        state.stage = "execute"
        state.timer = PATTERNS[state.pattern].execute_time
        state.hit_applied = False
        return "execute"

    state.stage = "recover"
    state.timer = PATTERNS[state.pattern].recovery_time
    return "recover"


def volley_positions(target_x, target_y):
    return (
        (target_x - 140, target_y),
        (target_x, target_y),
        (target_x + 140, target_y),
    )
