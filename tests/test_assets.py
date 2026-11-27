import importlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


class AssetStoreTests(unittest.TestCase):
    def setUp(self):
        self.pygame = MagicMock()
        self.converted = MagicMock()
        self.pygame.image.load.return_value.convert_alpha.return_value = self.converted
        sys.modules.pop("neo_ronin.assets", None)
        with patch.dict(sys.modules, {"pygame": self.pygame}):
            self.assets_module = importlib.import_module("neo_ronin.assets")

    def test_image_paths_are_rooted_and_cached(self):
        with tempfile.TemporaryDirectory() as root:
            store = self.assets_module.AssetStore(root)

            first = store.image("assets/hero.png")
            second = store.image("assets/hero.png")

            expected = str(Path(root) / "assets" / "hero.png")
            self.pygame.image.load.assert_called_once_with(expected)
            self.assertIs(first, self.converted)
            self.assertIs(second, self.converted)


if __name__ == "__main__":
    unittest.main()
