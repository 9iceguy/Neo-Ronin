import unittest

from neo_ronin.state import FrameInput, RunState


class RunStateTests(unittest.TestCase):
    def test_frame_input_defaults_to_no_action(self):
        frame_input = FrameInput()

        self.assertFalse(frame_input.quit_requested)
        self.assertFalse(frame_input.attack_requested)
        self.assertEqual(frame_input.dog_switches, 0)
        self.assertEqual(frame_input.move, 0)
        self.assertIsNone(frame_input.choice_selection)

    def test_collections_are_not_shared_between_runs(self):
        first = RunState()
        second = RunState()

        first.enemies.append("enemy")
        first.dog_cooldowns["kuro"] = 5
        first.boss_pattern.sequence_index = 2
        first.boss_hazards.append("hazard")

        self.assertEqual(second.enemies, [])
        self.assertEqual(second.dog_cooldowns["kuro"], 0)
        self.assertEqual(second.boss_pattern.sequence_index, 0)
        self.assertEqual(second.boss_hazards, [])

    def test_advance_updates_timers(self):
        state = RunState(
            elapsed=24.5,
            spawn_timer=1.0,
            dog_timer=1.0,
            invulnerable=1.0,
            combo=2.0,
            hero_cooldown=2.0,
            barrier_timer=1.0,
            dog_cooldowns={"kuro": 3.0, "shiro": 0.0},
        )

        state.advance(0.5)

        self.assertEqual(state.elapsed, 25.0)
        self.assertEqual(state.spawn_timer, 0.5)
        self.assertEqual(state.dog_timer, 0.5)
        self.assertEqual(state.invulnerable, 0.5)
        self.assertEqual(state.combo, 1.825)
        self.assertEqual(state.hero_cooldown, 1.5)
        self.assertEqual(state.barrier_timer, 0.5)
        self.assertEqual(state.dog_cooldowns["kuro"], 2.5)


if __name__ == "__main__":
    unittest.main()
