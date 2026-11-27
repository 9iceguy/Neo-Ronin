"""Path-safe, cached image loading."""

from pathlib import Path

import pygame


PROJECT_ROOT = Path(__file__).resolve().parent.parent


class AssetStore:
    def __init__(self, root=PROJECT_ROOT):
        self.root = Path(root)
        self._images = {}

    def image(self, path, size=None):
        relative_path = Path(path)
        cache_key = (relative_path.as_posix(), size)
        if cache_key not in self._images:
            image = pygame.image.load(str(self.root / relative_path)).convert_alpha()
            if size:
                image = pygame.transform.smoothscale(image, size)
            self._images[cache_key] = image
        return self._images[cache_key]

    def sequence(self, folder, names, size):
        return [self.image(Path(folder) / name, size) for name in names]
