import unittest

from neo_ronin.abilities import DOG_ABILITIES, HERO_ABILITIES


class AbilityDefinitionTests(unittest.TestCase):
    def test_each_hero_has_a_distinct_cooldown_ability(self):
        self.assertEqual(set(HERO_ABILITIES), {"ronin", "shinobi", "cyborg"})
        self.assertEqual(len({ability.name for ability in HERO_ABILITIES.values()}), 3)
        self.assertTrue(all(ability.cooldown > 0 for ability in HERO_ABILITIES.values()))

    def test_companions_have_distinct_cooldown_roles(self):
        self.assertEqual(set(DOG_ABILITIES), {"kuro", "shiro"})
        self.assertNotEqual(DOG_ABILITIES["kuro"].description, DOG_ABILITIES["shiro"].description)
        self.assertTrue(all(ability.cooldown > 0 for ability in DOG_ABILITIES.values()))


if __name__ == "__main__":
    unittest.main()
