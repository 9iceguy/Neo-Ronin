import unittest

from neo_ronin.state import FrameInput, RunState


class RunStateTests(unittest.TestCase):
    def test_frame_input_defaults_to_no_action(self):
        frame_input = FrameInput()

        self.assertFalse(frame_input.quit_requested)
        self.assertFalse(frame_input.attack_requested)
        self.assertEqual(frame_input.dog_switches, 0)
        self.assertEqual(frame_input.move, 0)

    def test_collections_are_not_shared_between_runs(self):
        first = RunState()
        second = RunState()

        first.enemies.append("enemy")

        self.assertEqual(second.enemies, [])

    def test_advance_updates_timers_and_background(self):
        state = RunState(
            elapsed=24.5,
            spawn_timer=1.0,
            dog_timer=1.0,
            invulnerable=1.0,
            combo=2.0,
        )

        state.advance(0.5)

        self.assertEqual(state.elapsed, 25.0)
        self.assertEqual(state.spawn_timer, 0.5)
        self.assertEqual(state.dog_timer, 0.5)
        self.assertEqual(state.invulnerable, 0.5)
        self.assertEqual(state.combo, 1.825)
        self.assertEqual(state.background_index, 1)


if __name__ == "__main__":
    unittest.main()
