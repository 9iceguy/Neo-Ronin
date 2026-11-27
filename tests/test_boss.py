import unittest

from neo_ronin.boss import (
    PATTERN_ORDER,
    PATTERNS,
    BossPatternState,
    advance_boss_pattern,
    volley_positions,
)


class BossPatternTests(unittest.TestCase):
    def test_patterns_cycle_in_a_readable_order(self):
        state = BossPatternState(timer=0)

        transition = advance_boss_pattern(state, 0, (100, 200), 1.0)
        self.assertEqual(transition, "telegraph")
        self.assertEqual(state.pattern, PATTERN_ORDER[0])
        self.assertEqual((state.target_x, state.target_y), (100, 200))

        state.timer = 0
        self.assertEqual(advance_boss_pattern(state, 0, (0, 0), 1.0), "execute")
        state.timer = 0
        self.assertEqual(advance_boss_pattern(state, 0, (0, 0), 1.0), "recover")
        state.timer = 0
        advance_boss_pattern(state, 0, (300, 400), 1.0)
        self.assertEqual(state.pattern, PATTERN_ORDER[1])

    def test_enrage_shortens_the_warning_window(self):
        normal = BossPatternState(timer=0)
        enraged = BossPatternState(timer=0)

        advance_boss_pattern(normal, 0, (0, 0), 1.0)
        advance_boss_pattern(enraged, 0, (0, 0), 0.5)

        self.assertFalse(normal.enraged)
        self.assertTrue(enraged.enraged)
        self.assertLess(enraged.timer, normal.timer)
        self.assertEqual(normal.timer, PATTERNS["lunge"].telegraph_time)

    def test_volley_has_three_dodge_zones(self):
        self.assertEqual(
            volley_positions(400, 300),
            ((260, 300), (400, 300), (540, 300)),
        )


if __name__ == "__main__":
    unittest.main()
