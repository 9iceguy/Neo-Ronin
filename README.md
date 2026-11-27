# NEO-RONIN: Rift Alchemy

A fast, replayable Pygame arcade-action prototype for the Mavuly Hackathon 2026.

## The idea

In Neo-Edo, 2099, Cyrus broke reality while attempting alchemy. The Rift merged feudal Japan, a cyberpunk future, and a fantasy world. Jor, the last ronin, fights through the Neon Market with Kuro and Shiro.

## Controls

- Choose Jor, Kira, or Nyx
- Move: **A/D** or **Left/Right arrows**
- Attack: **J**, **X**, or **K**
- Hero ability: **L** or **C**
- Activate the current dog: **E**
- Switch between Kuro and Shiro: **T**
- On touch/mobile devices: use the **J**, **L**, **E**, and **T** buttons
- Enter/Space starts and restarts runs

## Objective

Fight through the Neon Market, Spirit Rift, and Rift Collapse. Choose an Alchemy mutation at 20 and 40 seconds, then defeat Kane's telegraphed lunge, slam, and rift-volley patterns before the 75-second limit. Kuro attacks nearby enemies; Shiro heals and raises a temporary ward. Each companion has its own cooldown.

## Run

```bash
py -3.12 -m pip install pygame
py -3.12 main.py
```

Run from the project directory so the `assets` paths resolve correctly.
