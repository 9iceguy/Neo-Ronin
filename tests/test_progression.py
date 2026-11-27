import unittest

from neo_ronin.progression import (
    UPGRADES,
    apply_upgrade,
    choice_due,
    enemy_kind_for_roll,
    phase_for_elapsed,
)
from neo_ronin.state import RunState


class DummyPlayer:
    damage = 20.0
    speed = 200.0
    hp = 50
    max_hp = 100


class ProgressionTests(unittest.TestCase):
    def test_phase_boundaries(self):
        self.assertEqual(phase_for_elapsed(0).name, "NEON MARKET")
        self.assertEqual(phase_for_elapsed(20).name, "SPIRIT RIFT")
        self.assertEqual(phase_for_elapsed(40).name, "RIFT COLLAPSE")
        self.assertEqual(phase_for_elapsed(58).name, "KANE: GILDED BEAST")

    def test_phase_specific_enemy_selection(self):
        neon = phase_for_elapsed(0)
        spirit = phase_for_elapsed(20)

        self.assertEqual(enemy_kind_for_roll(neon, 0.2), "soldier")
        self.assertEqual(enemy_kind_for_roll(neon, 0.9), "drone")
        self.assertEqual(enemy_kind_for_roll(spirit, 0.2), "spirit")
        self.assertEqual(enemy_kind_for_roll(spirit, 0.9), "skeleton")

    def test_choices_are_due_once_at_each_threshold(self):
        self.assertFalse(choice_due(19.9, 0))
        self.assertTrue(choice_due(20, 0))
        self.assertFalse(choice_due(39.9, 1))
        self.assertTrue(choice_due(40, 1))
        self.assertFalse(choice_due(75, 2))

    def test_upgrades_modify_player_and_record_choice(self):
        player = DummyPlayer()
        state = RunState()

        apply_upgrade(player, state, 0)
        apply_upgrade(player, state, 1)
        apply_upgrade(player, state, 2)

        self.assertEqual(len(UPGRADES), 3)
        self.assertEqual(player.damage, 25)
        self.assertAlmostEqual(player.speed, 230)
        self.assertEqual(player.max_hp, 125)
        self.assertEqual(player.hp, 75)
        self.assertAlmostEqual(state.attack_cooldown_scale, 0.8)
        self.assertEqual(state.upgrades, ["gilded_edge", "riftstep", "blood_ward"])


if __name__ == "__main__":
    unittest.main()
