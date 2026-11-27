import math
import random
import sys

import pygame

from neo_ronin.abilities import DOG_ABILITIES, HERO_ABILITIES
from neo_ronin.assets import AssetStore
from neo_ronin.boss import (
    PATTERNS,
    BossHazard,
    advance_boss_pattern,
    volley_positions,
)
from neo_ronin.config import (
    BOSS_START_SECONDS,
    CYAN,
    FPS,
    GOLD,
    GREEN,
    HEIGHT,
    INK,
    PURPLE,
    RED,
    RUN_SECONDS,
    WHITE,
    WIDTH,
)
from neo_ronin.progression import (
    UPGRADES,
    apply_upgrade,
    choice_due,
    enemy_kind_for_roll,
    phase_for_elapsed,
)
from neo_ronin.state import FrameInput, RunState

pygame.init()
pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
screen = pygame.Surface((WIDTH, HEIGHT))
pygame.display.set_caption("NEO-RONIN: Rift Alchemy")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 18)
bold = pygame.font.SysFont("consolas", 22, bold=True)
title = pygame.font.SysFont("consolas", 46, bold=True)
assets = AssetStore()
load = assets.image
sequence = assets.sequence
alchemy_choice_rects = [pygame.Rect(55 + index * 300, 190, 250, 210) for index in range(3)]

backgrounds = [
    load("assets/power-station-tileset/2 Background/Night/1.png", (WIDTH, HEIGHT)),
    load("assets/power-station-tileset/2 Background/Night/2.png", (WIDTH, HEIGHT)),
    load("assets/power-station-tileset/2 Background/Night/3.png", (WIDTH, HEIGHT)),
]
barricade = load("assets/barricade.png", (170, 80))

fighters = {
    "ronin": {
        "name": "JOR",
        "role": "BALANCED",
        "hp": 120,
        "speed": 260,
        "damage": 26,
        "idle": sequence("assets/samurai/Samurai", [f"Idle-{i}.png" for i in range(1, 4)], (105, 105)),
        "run": sequence("assets/samurai/Samurai", [f"Run-{i}.png" for i in range(1, 9)], (105, 105)),
        "attack": sequence("assets/samurai/Samurai", [f"Attack_1-{i}.png" for i in range(1, 5)], (105, 105)),
        "hurt": sequence("assets/samurai/Samurai", [f"Hurt-{i}.png" for i in range(1, 4)], (105, 105)),
    },
    "shinobi": {
        "name": "KIRA",
        "role": "FAST",
        "hp": 95,
        "speed": 330,
        "damage": 21,
        "idle": sequence("assets/shinobi-sprites/Shinobi", ["Idle.png", "Walk.png"], (105, 105)),
        "run": sequence("assets/shinobi-sprites/Shinobi", ["Run.png", "Walk.png"], (105, 105)),
        "attack": sequence("assets/shinobi-sprites/Shinobi", ["Attack_1.png", "Attack_2.png", "Attack_3.png"], (105, 105)),
        "hurt": sequence("assets/shinobi-sprites/Shinobi", ["Hurt.png", "Idle.png"], (105, 105)),
    },
    "cyborg": {
        "name": "NYX",
        "role": "HEAVY",
        "hp": 145,
        "speed": 220,
        "damage": 31,
        "idle": sequence("assets/cyberpunk-characters/3 Cyborg", ["Cyborg_idle.png", "Cyborg_hurt.png"], (105, 105)),
        "run": sequence("assets/cyberpunk-characters/3 Cyborg", ["Cyborg_run.png", "Cyborg_run_attack.png"], (105, 105)),
        "attack": sequence("assets/cyberpunk-characters/3 Cyborg", ["Cyborg_attack1.png", "Cyborg_attack2.png", "Cyborg_punch.png"], (105, 105)),
        "hurt": sequence("assets/cyberpunk-characters/3 Cyborg", ["Cyborg_hurt.png", "Cyborg_idle.png"], (105, 105)),
    },
}

dog_kuro = {
    "idle": sequence("assets/animal/1 Dog", ["Idle.png", "Walk.png"], (72, 72)),
    "attack": sequence("assets/animal/1 Dog", ["Attack.png", "Walk.png"], (72, 72)),
}
dog_shiro = {
    "idle": sequence("assets/animal/2 Dog 2", ["Idle.png", "Walk.png"], (72, 72)),
    "attack": sequence("assets/animal/2 Dog 2", ["Attack.png", "Walk.png"], (72, 72)),
}

enemy_assets = {
    "soldier": (
        sequence("assets/soldier/Soldier_1", [f"Run-right-{i}.png" for i in range(1, 9)], (92, 92)),
        sequence("assets/soldier/Soldier_1", ["Idle-1.png", "Idle-2.png", "Idle-3.png"], (92, 92)),
    ),
    "spirit": (
        sequence("assets/fantasy-enemies/Fire_Spirit", ["Run.png", "Walk.png", "Flame.png"], (82, 82)),
        sequence("assets/fantasy-enemies/Fire_Spirit", ["Idle.png", "Idle_2.png"], (82, 82)),
    ),
    "skeleton": (
        sequence("assets/fantasy-enemies/Skeleton", ["Run.png", "Walk.png"], (90, 90)),
        sequence("assets/fantasy-enemies/Skeleton", ["Idle.png", "Hurt.png"], (90, 90)),
    ),
    "drone": (
        sequence("assets/drones/1 Drones/3", ["Forward.png", "Idle.png", "Fire1.png"], (72, 72)),
        sequence("assets/drones/1 Drones/3", ["Idle.png", "Back.png"], (72, 72)),
    ),
    "boss": (
        sequence("assets/werewolf/Red_Werewolf", ["Run.png", "Run+Attack.png", "Walk.png"], (170, 170)),
        sequence("assets/werewolf/Red_Werewolf", ["Idle.png", "Attack_1.png", "Attack_2.png"], (170, 170)),
    ),
}
slash_frames = sequence("assets/slash/PNG/7", [f"{i}.png" for i in range(1, 11)], (150, 150))


def viewport():
    window = pygame.display.get_surface()
    window_width, window_height = window.get_size()
    scale = min(window_width / WIDTH, window_height / HEIGHT)
    scaled_size = (max(1, int(WIDTH * scale)), max(1, int(HEIGHT * scale)))
    offset = (
        (window_width - scaled_size[0]) // 2,
        (window_height - scaled_size[1]) // 2,
    )
    return window, scaled_size, offset


def to_logical(position):
    _, scaled_size, offset = viewport()
    x, y = position
    if not pygame.Rect(offset, scaled_size).collidepoint(x, y):
        return -1, -1
    return (
        (x - offset[0]) * WIDTH / scaled_size[0],
        (y - offset[1]) * HEIGHT / scaled_size[1],
    )


def present():
    window, scaled_size, offset = viewport()
    window.fill(INK)
    frame = screen if scaled_size == (WIDTH, HEIGHT) else pygame.transform.smoothscale(screen, scaled_size)
    window.blit(frame, offset)
    pygame.display.flip()


def draw_text(value, pos, color=WHITE, font_obj=font, center=False):
    surface = font_obj.render(str(value), True, color)
    rect = surface.get_rect(topleft=pos)
    if center:
        rect.center = pos
    screen.blit(surface, rect)


def draw_bar(x, y, w, hp, maximum, color):
    pygame.draw.rect(screen, (44, 48, 62), (x, y, w, 9), border_radius=5)
    ratio = max(0, min(1, hp / maximum))
    pygame.draw.rect(screen, color, (x, y, int(w * ratio), 9), border_radius=5)


def draw_button(rect, label, accent=CYAN):
    pygame.draw.rect(screen, (20, 57, 66), rect, border_radius=10)
    pygame.draw.rect(screen, accent, rect, 2, border_radius=10)
    draw_text(label, rect.center, WHITE, bold, True)


def draw_fighter(image, x, y, facing=1, alpha=255):
    if facing < 0:
        image = pygame.transform.flip(image, True, False)
    if alpha != 255:
        image = image.copy()
        image.set_alpha(alpha)
    screen.blit(image, image.get_rect(center=(int(x), int(y))))


class Fighter:
    def __init__(self, kind):
        data = fighters[kind]
        self.kind = kind
        self.x = 180
        self.y = 390
        self.hp = data["hp"]
        self.max_hp = data["hp"]
        self.speed = data["speed"]
        self.damage = data["damage"]
        self.facing = 1
        self.anim = 0
        self.attack = 0
        self.hurt = 0
        self.attack_cooldown = 0


class Enemy:
    def __init__(self, kind, level, boss=False):
        self.kind = kind
        self.boss = boss
        side = random.choice((-1, 1))
        self.x = random.randint(710, 900) if side > 0 else random.randint(60, 210)
        self.y = random.randint(320, 465)
        stats = {
            "soldier": (48, 1.15),
            "spirit": (34, 1.45),
            "skeleton": (42, 1.25),
            "drone": (30, 1.7),
            "boss": (420, 1.1),
        }
        hp, speed = stats[kind]
        self.hp = hp + level * (20 if boss else 4)
        self.max_hp = self.hp
        self.speed = speed
        self.anim = random.random() * 4
        self.facing = 1
        self.hit_flash = 0
        self.attack_cooldown = random.uniform(0.2, 1)

    def rect(self):
        size = 125 if self.boss else 72
        return pygame.Rect(int(self.x - size / 2), int(self.y - size / 2), size, size)

    def update(self, px, py, dt):
        dx, dy = px - self.x, py - self.y
        distance = max(1, math.hypot(dx, dy))
        if distance > (80 if self.boss else 50):
            self.x += dx / distance * self.speed * 60 * dt
            self.y += dy / distance * self.speed * 60 * dt
        self.facing = 1 if dx >= 0 else -1
        self.anim += dt * (8 if self.kind != "boss" else 5)
        self.hit_flash -= dt
        self.attack_cooldown -= dt

    def image(self):
        running, idle = enemy_assets[self.kind]
        pool = running if 0.45 < (self.anim % 2) else idle
        return pool[int(self.anim) % len(pool)]


def character_screen():
    selected = "ronin"
    cards = [
        ("ronin", pygame.Rect(80, 170, 240, 250)),
        ("shinobi", pygame.Rect(360, 170, 240, 250)),
        ("cyborg", pygame.Rect(640, 170, 240, 250)),
    ]
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_1, pygame.K_LEFT):
                    selected = "ronin"
                elif event.key in (pygame.K_2, pygame.K_UP):
                    selected = "shinobi"
                elif event.key in (pygame.K_3, pygame.K_RIGHT):
                    selected = "cyborg"
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return selected
            if event.type == pygame.MOUSEBUTTONDOWN:
                logical_pos = to_logical(event.pos)
                for kind, rect in cards:
                    if rect.collidepoint(logical_pos):
                        if selected == kind:
                            return kind
                        selected = kind

        screen.blit(backgrounds[0], (0, 0))
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((4, 7, 16, 205))
        screen.blit(shade, (0, 0))
        draw_text("CHOOSE YOUR RUNNER", (480, 60), CYAN, title, True)
        draw_text("NEO-EDO, YEAR 2099", (480, 115), GOLD, bold, True)

        for kind, rect in cards:
            data = fighters[kind]
            accent = GOLD if kind == selected else (70, 82, 96)
            pygame.draw.rect(screen, (17, 26, 38), rect, border_radius=14)
            pygame.draw.rect(screen, accent, rect, 3, border_radius=14)
            frame = data["idle"][int(pygame.time.get_ticks() / 180) % len(data["idle"])]
            draw_fighter(frame, rect.centerx, rect.y + 105)
            draw_text(data["name"], (rect.centerx, rect.y + 160), WHITE, bold, True)
            draw_text(data["role"], (rect.centerx, rect.y + 188), CYAN, font, True)
            draw_text(f"HP {data['hp']}  DMG {data['damage']}", (rect.centerx, rect.y + 218), GOLD, font, True)

        draw_button(pygame.Rect(355, 460, 250, 55), "ENTER THE RIFT")
        present()


def opening(selected):
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return True
            if event.type == pygame.MOUSEBUTTONDOWN:
                if pygame.Rect(355, 445, 250, 55).collidepoint(to_logical(event.pos)):
                    return True

        screen.blit(backgrounds[1], (0, 0))
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((4, 7, 16, 175))
        screen.blit(shade, (0, 0))
        draw_text("NEO-RONIN", (480, 85), CYAN, title, True)
        draw_text("RIFT ALCHEMY", (480, 140), GOLD, bold, True)
        draw_text("Cyrus broke reality.", (480, 205), WHITE, font, True)
        draw_text("Close the Rift before Kane turns Neo-Edo to gold.", (480, 235), WHITE, bold, True)
        draw_text("MOVE A/D", (150, 310), CYAN, bold, True)
        draw_text("ATTACK J", (370, 310), CYAN, bold, True)
        draw_text("SKILL L", (580, 310), CYAN, bold, True)
        draw_text("DOG E • SWAP T", (800, 310), CYAN, bold, True)
        draw_text("Transmute at 20s and 40s • defeat Kane by 75s", (480, 365), GOLD, font, True)
        draw_button(pygame.Rect(355, 445, 250, 55), "BEGIN RUN")
        present()


def read_game_input(
    events,
    keys,
    attack_button,
    ability_button,
    dog_button,
    switch_button,
):
    frame_input = FrameInput()
    for event in events:
        if event.type == pygame.QUIT:
            frame_input.quit_requested = True
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_j, pygame.K_x, pygame.K_k):
                frame_input.attack_requested = True
            elif event.key in (pygame.K_l, pygame.K_c):
                frame_input.hero_ability_requested = True
            elif event.key == pygame.K_e:
                frame_input.dog_ability_requested = True
            elif event.key == pygame.K_t:
                frame_input.dog_switches += 1
            elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                frame_input.choice_selection = event.key - pygame.K_1
        elif event.type == pygame.MOUSEBUTTONDOWN:
            logical_pos = to_logical(event.pos)
            if attack_button.collidepoint(logical_pos):
                frame_input.attack_requested = True
            elif ability_button.collidepoint(logical_pos):
                frame_input.hero_ability_requested = True
            elif dog_button.collidepoint(logical_pos):
                frame_input.dog_ability_requested = True
            elif switch_button.collidepoint(logical_pos):
                frame_input.dog_switches += 1
            else:
                for index, rect in enumerate(alchemy_choice_rects):
                    if rect.collidepoint(logical_pos):
                        frame_input.choice_selection = index
                        break

    frame_input.move = int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT]))
    frame_input.move -= int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT]))
    return frame_input


def start_attack(player, state, selected):
    if player.attack_cooldown <= 0:
        player.attack = 0.25
        base_cooldown = 0.42 if selected == "shinobi" else 0.55
        player.attack_cooldown = base_cooldown * state.attack_cooldown_scale
        state.attack_pending = True


def switch_dog(state):
    state.active_dog = "shiro" if state.active_dog == "kuro" else "kuro"
    state.dog_timer = 0.35


def defeat_enemy(state, enemy):
    state.score += 100 if enemy.boss else 10
    if enemy.boss:
        state.boss_cleared = True
        state.boss_hazards.clear()
    for _ in range(3 if enemy.boss else 2):
        state.shards.append(
            [
                enemy.x + random.randint(-35, 35),
                enemy.y + random.randint(-20, 20),
                9,
            ]
        )
    state.enemies.remove(enemy)


def damage_enemy(state, enemy, damage):
    enemy.hp -= damage
    enemy.hit_flash = 0.12
    if enemy.hp <= 0:
        defeat_enemy(state, enemy)


def damage_player(player, state, damage, invulnerability=0.75):
    if state.invulnerable > 0:
        return False
    if state.barrier_timer > 0:
        damage *= 0.5
    player.hp -= damage
    player.hurt = 0.32
    state.invulnerable = invulnerability
    return True


def update_kane(boss, player, state, dt):
    health_ratio = max(0, boss.hp / boss.max_hp)
    transition = advance_boss_pattern(
        state.boss_pattern,
        dt,
        (player.x, player.y),
        health_ratio,
    )
    pattern_state = state.boss_pattern

    boss.anim += dt * (7 if pattern_state.enraged else 5)
    boss.hit_flash -= dt
    boss.attack_cooldown -= dt

    if transition == "execute" and pattern_state.pattern == "slam":
        state.effects.append(
            [pattern_state.target_x, pattern_state.target_y, 0.5, "kane_slam"]
        )
        distance = math.hypot(
            player.x - pattern_state.target_x,
            player.y - pattern_state.target_y,
        )
        if distance < 115:
            damage_player(player, state, 24 if pattern_state.enraged else 20)
    elif transition == "execute" and pattern_state.pattern == "volley":
        damage = 20 if pattern_state.enraged else 16
        for x, y in volley_positions(pattern_state.target_x, pattern_state.target_y):
            state.boss_hazards.append(BossHazard(x, y, damage=damage))

    if pattern_state.pattern == "lunge" and pattern_state.stage == "execute":
        dx = pattern_state.target_x - boss.x
        dy = pattern_state.target_y - boss.y
        distance = max(1, math.hypot(dx, dy))
        speed = 1050 if pattern_state.enraged else 850
        boss.x += dx / distance * speed * dt
        boss.y += dy / distance * speed * dt
        boss.facing = 1 if dx >= 0 else -1
        if not pattern_state.hit_applied and math.hypot(boss.x - player.x, boss.y - player.y) < 85:
            pattern_state.hit_applied = damage_player(
                player,
                state,
                26 if pattern_state.enraged else 22,
            )
    elif pattern_state.stage == "recover":
        dx, dy = player.x - boss.x, player.y - boss.y
        distance = max(1, math.hypot(dx, dy))
        boss.x += dx / distance * boss.speed * 35 * dt
        boss.y += dy / distance * boss.speed * 35 * dt
        boss.facing = 1 if dx >= 0 else -1


def update_boss_hazards(player, state, dt):
    for hazard in state.boss_hazards[:]:
        hazard.timer -= dt
        if hazard.timer <= 0:
            if math.hypot(player.x - hazard.x, player.y - hazard.y) < hazard.radius:
                damage_player(player, state, hazard.damage)
            state.effects.append([hazard.x, hazard.y, 0.4, "kane_burst"])
            state.boss_hazards.remove(hazard)


def activate_hero_ability(player, state, selected):
    if state.hero_cooldown > 0:
        return
    ability = HERO_ABILITIES[selected]
    state.hero_cooldown = ability.cooldown

    if selected == "ronin":
        state.invulnerable = max(state.invulnerable, 0.6)
        state.effects.append([player.x, player.y, 0.45, "ronin_skill"])
        for enemy in state.enemies[:]:
            if math.hypot(enemy.x - player.x, enemy.y - player.y) < 175:
                damage_enemy(state, enemy, player.damage * 2.0)
    elif selected == "shinobi":
        start_x = player.x
        player.x = max(55, min(WIDTH - 55, player.x + player.facing * 180))
        state.invulnerable = max(state.invulnerable, 0.45)
        state.effects.append([player.x, player.y, 0.35, "shinobi_skill"])
        left, right = sorted((start_x, player.x))
        for enemy in state.enemies[:]:
            if left - 45 <= enemy.x <= right + 45 and abs(enemy.y - player.y) < 90:
                damage_enemy(state, enemy, player.damage * 1.5)
    else:
        state.invulnerable = max(state.invulnerable, 0.35)
        state.effects.append([player.x, player.y, 0.5, "cyborg_skill"])
        for enemy in state.enemies[:]:
            distance = math.hypot(enemy.x - player.x, enemy.y - player.y)
            if distance < 210:
                direction = 1 if enemy.x >= player.x else -1
                enemy.x += direction * 70
                damage_enemy(state, enemy, player.damage * 1.6)


def activate_dog_ability(player, state):
    dog = state.active_dog
    if state.dog_cooldowns[dog] > 0:
        return
    state.dog_cooldowns[dog] = DOG_ABILITIES[dog].cooldown
    state.dog_timer = 1.0

    if dog == "kuro":
        state.effects.append([player.x, player.y, 0.45, "kuro_skill"])
        for enemy in state.enemies[:]:
            if math.hypot(enemy.x - player.x, enemy.y - player.y) < 165:
                damage_enemy(state, enemy, player.damage * 0.8)
    else:
        player.hp = min(player.max_hp, player.hp + 25)
        state.barrier_timer = 3.0
        state.effects.append([player.x, player.y, 0.6, "shiro_skill"])


def update_game(player, state, selected, frame_input, dt):
    if state.pending_choice:
        if frame_input.choice_selection is not None:
            apply_upgrade(player, state, frame_input.choice_selection)
            state.pending_choice = False
        return

    state.advance(dt)
    player.attack -= dt
    player.attack_cooldown -= dt
    player.hurt -= dt

    if frame_input.attack_requested:
        start_attack(player, state, selected)
    if frame_input.hero_ability_requested:
        activate_hero_ability(player, state, selected)
    if frame_input.dog_ability_requested:
        activate_dog_ability(player, state)
    for _ in range(frame_input.dog_switches):
        switch_dog(state)

    if frame_input.move:
        next_x = player.x + frame_input.move * player.speed * dt
        player.x = max(55, min(WIDTH - 55, next_x))
        player.facing = frame_input.move

    if choice_due(state.elapsed, len(state.upgrades)):
        state.pending_choice = True
        state.enemies.clear()
        state.effects.append([player.x, player.y, 0.8, "rift"])
        return

    phase = phase_for_elapsed(state.elapsed)
    state.background_index = phase.background_index

    if state.elapsed >= BOSS_START_SECONDS:
        if not state.boss_spawned:
            state.enemies = [Enemy("boss", int(state.elapsed // 20), True)]
            state.boss_spawned = True
            state.effects.append([player.x, player.y, 0.8, "rift"])
    elif (
        not state.boss_spawned
        and state.spawn_timer <= 0
        and len(state.enemies) < 6
    ):
        kind = enemy_kind_for_roll(phase, random.random())
        state.enemies.append(Enemy(kind, int(state.elapsed // 18)))
        state.spawn_timer = random.uniform(0.55, 1.05)

    for enemy in state.enemies:
        if enemy.boss:
            update_kane(enemy, player, state, dt)
        else:
            enemy.update(player.x, player.y, dt)
        player_rect = pygame.Rect(player.x - 38, player.y - 42, 76, 84)
        if enemy.rect().colliderect(player_rect):
            if enemy.attack_cooldown <= 0 and state.invulnerable <= 0:
                damage = 18 if enemy.boss else 7
                if damage_player(player, state, damage):
                    enemy.attack_cooldown = 1.2 if enemy.boss else 0.9

    update_boss_hazards(player, state, dt)

    if state.attack_pending:
        state.attack_pending = False
        attack_rect = pygame.Rect(
            int(player.x + player.facing * 40 - 58),
            int(player.y - 58),
            116,
            116,
        )
        state.effects.append([player.x + player.facing * 65, player.y, 0.22, "slash"])
        for enemy in state.enemies[:]:
            if enemy.rect().colliderect(attack_rect):
                damage = player.damage + (5 if selected == "shinobi" else 0)
                damage_enemy(state, enemy, damage)
                state.combo += 0.25

    for shard in state.shards[:]:
        dx, dy = player.x - shard[0], player.y - shard[1]
        distance = max(1, math.hypot(dx, dy))
        if distance < 95:
            shard[0] += dx / distance * 420 * dt
            shard[1] += dy / distance * 420 * dt
        if distance < 38:
            state.shards_collected += 1
            state.combo += 0.1
            state.shards.remove(shard)

    state.effects = [effect for effect in state.effects if effect[2] > 0]
    for effect in state.effects:
        effect[2] -= dt

    player.anim += dt * 10

    if player.hp <= 0:
        state.result = "lose"
    elif state.boss_cleared:
        state.result = "win"
    elif state.elapsed >= RUN_SECONDS:
        state.result = "lose"


def render_game(
    player,
    state,
    selected,
    move,
    attack_button,
    ability_button,
    dog_button,
    switch_button,
):
    screen.blit(backgrounds[state.background_index], (0, 0))
    screen.blit(barricade, (665, 430))

    render_boss_mechanics(state)

    for shard in state.shards:
        pygame.draw.circle(screen, GOLD, (int(shard[0]), int(shard[1])), shard[2])
        pygame.draw.circle(screen, WHITE, (int(shard[0]), int(shard[1])), 3)

    for effect in state.effects:
        x, y, life, kind = effect
        if kind == "slash":
            frame = slash_frames[min(len(slash_frames) - 1, int((0.22 - life) * 45))]
            draw_fighter(frame, x, y, player.facing)
        elif kind == "rift":
            pygame.draw.circle(screen, PURPLE, (WIDTH // 2, 390), int(110 * life), 3)
        elif kind == "ronin_skill":
            pygame.draw.circle(screen, GOLD, (int(x), int(y)), int(175 * life / 0.45), 6)
        elif kind == "shinobi_skill":
            pygame.draw.circle(screen, CYAN, (int(x), int(y)), int(120 * life / 0.35), 5)
        elif kind == "cyborg_skill":
            pygame.draw.circle(screen, PURPLE, (int(x), int(y)), int(210 * life / 0.5), 7)
        elif kind == "kuro_skill":
            pygame.draw.circle(screen, RED, (int(x), int(y)), int(165 * life / 0.45), 4)
        elif kind == "shiro_skill":
            pygame.draw.circle(screen, GREEN, (int(x), int(y)), int(130 * life / 0.6), 5)
        elif kind == "kane_slam":
            pygame.draw.circle(screen, GOLD, (int(x), int(y)), int(115 * life / 0.5), 8)
        elif kind == "kane_burst":
            pygame.draw.circle(screen, PURPLE, (int(x), int(y)), int(90 * life / 0.4), 7)

    for enemy in state.enemies:
        draw_fighter(enemy.image(), enemy.x, enemy.y, enemy.facing)
        draw_bar(enemy.x - 42, enemy.y - 72, 84, enemy.hp, enemy.max_hp, RED)

    data = fighters[selected]
    if player.attack > 0:
        player_frame = data["attack"][int(player.anim) % len(data["attack"])]
    elif player.hurt > 0:
        player_frame = data["hurt"][int(player.anim) % len(data["hurt"])]
    elif move:
        player_frame = data["run"][int(player.anim) % len(data["run"])]
    else:
        player_frame = data["idle"][int(player.anim) % len(data["idle"])]
    draw_fighter(player_frame, player.x, player.y, player.facing)
    if state.barrier_timer > 0:
        pygame.draw.circle(screen, GREEN, (int(player.x), int(player.y)), 58, 3)

    dog = dog_kuro if state.active_dog == "kuro" else dog_shiro
    dog_frames = dog["attack"] if state.dog_timer > 0 else dog["idle"]
    dog_frame = dog_frames[int(player.anim) % len(dog_frames)]
    draw_fighter(dog_frame, player.x - player.facing * 72, player.y + 28, player.facing)

    draw_bar(24, 22, 220, player.hp, player.max_hp, GREEN)
    draw_text(f"HP {max(0, int(player.hp))}", (28, 38), WHITE)
    draw_text(f"SHARDS {state.shards_collected}", (28, 62), GOLD)
    draw_text(f"SCORE {state.score}", (150, 62), WHITE)
    dog_cooldown = state.dog_cooldowns[state.active_dog]
    dog_status = f"DOG {state.active_dog.upper()} {dog_cooldown:.1f}s"
    draw_text(dog_status, (28, 86), CYAN)
    draw_text(f"RIFT {max(0, int(RUN_SECONDS - state.elapsed))}s", (790, 22), CYAN)
    phase = phase_for_elapsed(state.elapsed)
    draw_text(phase.name, (480, 24), CYAN, bold, True)
    if state.boss_spawned and not state.boss_cleared:
        pattern_state = state.boss_pattern
        if pattern_state.pattern:
            label = PATTERNS[pattern_state.pattern].name
            if pattern_state.enraged:
                label += " • ENRAGED"
            draw_text(label, (480, 54), RED if pattern_state.enraged else GOLD, font, True)
    if state.combo >= 1:
        draw_text(f"CHAIN x{int(state.combo)}", (800, 55), GOLD)

    draw_button(attack_button, "J")
    draw_button(ability_button, "L", PURPLE)
    draw_button(dog_button, "E", GOLD)
    draw_button(switch_button, "T", CYAN)
    ability = HERO_ABILITIES[selected]
    draw_text(f"{ability.name} {state.hero_cooldown:.1f}s", (480, 510), PURPLE, font, True)

    if state.pending_choice:
        render_alchemy_choice(state)

    if state.result:
        shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        shade.fill((4, 7, 16, 205))
        screen.blit(shade, (0, 0))
        if state.result == "win":
            draw_text("THE RIFT IS STABLE", (480, 190), CYAN, title, True)
            draw_text("Cyrus's signal fades beneath Kane's armor.", (480, 250), WHITE, bold, True)
        else:
            draw_text("THE RIFT WON THIS RUN", (480, 190), RED, title, True)
            draw_text("Kane grows stronger. Jor will try again.", (480, 250), WHITE, bold, True)
        summary = f"Alchemy Shards {state.shards_collected}  •  Score {state.score}"
        draw_text(summary, (480, 305), GOLD, bold, True)
        draw_button(pygame.Rect(330, 390, 300, 60), "RUN AGAIN")


def render_boss_mechanics(state):
    pattern_state = state.boss_pattern
    if pattern_state.stage == "telegraph" and pattern_state.pattern:
        boss = next((enemy for enemy in state.enemies if enemy.boss), None)
        if boss and pattern_state.pattern == "lunge":
            pygame.draw.line(
                screen,
                RED,
                (int(boss.x), int(boss.y)),
                (int(pattern_state.target_x), int(pattern_state.target_y)),
                5,
            )
        elif pattern_state.pattern == "slam":
            pygame.draw.circle(
                screen,
                GOLD,
                (int(pattern_state.target_x), int(pattern_state.target_y)),
                115,
                4,
            )
        elif pattern_state.pattern == "volley":
            for x, y in volley_positions(pattern_state.target_x, pattern_state.target_y):
                pygame.draw.circle(screen, PURPLE, (int(x), int(y)), 58, 4)

    for hazard in state.boss_hazards:
        warning = max(2, int(8 * hazard.timer / 0.7))
        pygame.draw.circle(
            screen,
            PURPLE,
            (int(hazard.x), int(hazard.y)),
            int(hazard.radius),
            warning,
        )


def render_alchemy_choice(state):
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((4, 7, 16, 225))
    screen.blit(shade, (0, 0))
    choice_number = len(state.upgrades) + 1
    draw_text(f"ALCHEMY TRANSMUTATION {choice_number}/2", (480, 75), GOLD, title, True)
    draw_text("Choose with 1–3 or tap a sigil", (480, 125), WHITE, bold, True)

    for index, (upgrade, rect) in enumerate(zip(UPGRADES, alchemy_choice_rects)):
        level = state.upgrades.count(upgrade.key)
        pygame.draw.rect(screen, (17, 26, 38), rect, border_radius=14)
        pygame.draw.rect(screen, CYAN, rect, 3, border_radius=14)
        draw_text(str(index + 1), (rect.centerx, rect.y + 32), GOLD, title, True)
        draw_text(upgrade.name, (rect.centerx, rect.y + 92), WHITE, bold, True)
        draw_text(upgrade.description, (rect.centerx, rect.y + 130), CYAN, font, True)
        draw_text(f"CURRENT LEVEL {level}", (rect.centerx, rect.y + 170), GOLD, font, True)


def wait_for_restart():
    restart_button = pygame.Rect(330, 390, 300, 60)
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return "again"
            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_button.collidepoint(to_logical(event.pos)):
                    return "again"


def game_loop(selected):
    player = Fighter(selected)
    state = RunState()
    attack_button = pygame.Rect(WIDTH - 300, HEIGHT - 86, 60, 60)
    ability_button = pygame.Rect(WIDTH - 228, HEIGHT - 86, 60, 60)
    dog_button = pygame.Rect(WIDTH - 156, HEIGHT - 86, 60, 60)
    switch_button = pygame.Rect(WIDTH - 84, HEIGHT - 86, 60, 60)

    while True:
        dt = min(0.033, clock.tick(FPS) / 1000)
        frame_input = read_game_input(
            pygame.event.get(),
            pygame.key.get_pressed(),
            attack_button,
            ability_button,
            dog_button,
            switch_button,
        )
        if frame_input.quit_requested:
            return "quit"

        update_game(player, state, selected, frame_input, dt)
        render_game(
            player,
            state,
            selected,
            frame_input.move,
            attack_button,
            ability_button,
            dog_button,
            switch_button,
        )
        present()

        if state.result:
            return wait_for_restart()


def main():
    while True:
        selected = character_screen()
        if selected is None:
            break
        if not opening(selected):
            break
        result = game_loop(selected)
        if result != "again":
            break
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
