"""Hero and companion ability definitions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Ability:
    name: str
    cooldown: float
    description: str


HERO_ABILITIES = {
    "ronin": Ability("COUNTER ARC", 5.0, "A guarded 360° blade burst"),
    "shinobi": Ability("RIFT DASH", 4.0, "Dash through enemies in your path"),
    "cyborg": Ability("OVERDRIVE", 6.0, "A damaging knockback shockwave"),
}

DOG_ABILITIES = {
    "kuro": Ability("KURO HUNT", 5.0, "Damage nearby enemies"),
    "shiro": Ability("SHIRO WARD", 9.0, "Heal and reduce incoming damage"),
}
