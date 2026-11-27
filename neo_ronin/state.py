"""Mutable state for one arcade run."""

from dataclasses import dataclass, field

from neo_ronin.boss import BossPatternState


@dataclass
class FrameInput:
    quit_requested: bool = False
    attack_requested: bool = False
    dog_switches: int = 0
    move: int = 0
    choice_selection: int | None = None
    hero_ability_requested: bool = False
    dog_ability_requested: bool = False


@dataclass
class RunState:
    enemies: list = field(default_factory=list)
    shards: list = field(default_factory=list)
    effects: list = field(default_factory=list)
    score: int = 0
    shards_collected: int = 0
    combo: float = 0
    elapsed: float = 0
    spawn_timer: float = 0
    boss_spawned: bool = False
    boss_cleared: bool = False
    active_dog: str = "kuro"
    dog_timer: float = 0
    dog_cooldowns: dict[str, float] = field(
        default_factory=lambda: {"kuro": 0.0, "shiro": 0.0}
    )
    hero_cooldown: float = 0
    barrier_timer: float = 0
    boss_pattern: BossPatternState = field(default_factory=BossPatternState)
    boss_hazards: list = field(default_factory=list)
    invulnerable: float = 0
    result: str | None = None
    background_index: int = 0
    attack_pending: bool = False
    pending_choice: bool = False
    upgrades: list[str] = field(default_factory=list)
    attack_cooldown_scale: float = 1.0

    def advance(self, dt):
        self.elapsed += dt
        self.spawn_timer -= dt
        self.dog_timer -= dt
        self.invulnerable -= dt
        self.hero_cooldown = max(0, self.hero_cooldown - dt)
        self.barrier_timer = max(0, self.barrier_timer - dt)
        for dog in self.dog_cooldowns:
            self.dog_cooldowns[dog] = max(0, self.dog_cooldowns[dog] - dt)
        self.combo = max(0, self.combo - dt * 0.35)
