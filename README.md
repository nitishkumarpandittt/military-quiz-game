# Military Quiz Game

A 2D side-scrolling shooter and trivia game built with Python and Pygame, bundled with a companion tile-based level editor for creating CSV levels.

![Military Quiz Game gameplay](./screenshots/gameplay.png)

## Screenshots

### Timed Quiz Overlay
Triggered when an enemy is defeated — gameplay pauses until you answer (`1`–`4`) or the timer runs out.

![Timed Quiz Overlay](./screenshots/quiz.png)

### Main Menu
![Main Menu](./screenshots/menu.png)

### Companion Tile Level Editor
Built-in Pygame editor (`LevelEditor-main/`) for painting tiles, placing enemies/pickups, and saving/loading CSV levels.

![Level Editor](./screenshots/level-editor.png)

## Features

- **2D Platformer & Shooter Combat:** Run, jump, shoot, and throw grenades across 4 tile-based levels with gravity, velocity, and collision handling.
- **Integrated Quiz Mechanic:** Defeating an enemy pauses gameplay and presents a timed multiple-choice question (answer using keys `1`–`4`). Answering correctly resumes the game; a wrong answer or timeout ends the run.
- **Pickups & HUD:** Health bar plus collectible health, ammo, and grenade boxes.
- **Parallax Backgrounds & Audio:** Layered scrolling backgrounds (`sky_cloud`, `mountain`, `pine1`, `pine2`), animated sprites (`Idle`, `Run`, `Jump`, `Death`), explosion effects, and `.wav` sound effects.
- **CSV-Driven Levels:** 4 levels (`level1_data.csv`–`level4_data.csv`) loaded from external CSV files.
- **Companion Level Editor:** Separate Pygame editor (`LevelEditor-main/`) to paint tiles, place entities, and save/load level CSVs.

## Tech Stack

- **Language:** Python 3
- **Library:** Pygame (graphics, sprites, audio, input)
- **Level Data:** CSV

## Repository Structure

```text
military-quiz-game/
├── military-quiz/
│   ├── main.py                  # Main game loop, entities, combat, and quiz logic
│   ├── button.py                # Reusable UI button helper
│   ├── level1_data.csv … level4_data.csv
│   ├── img/                     # Backgrounds, tiles, player/enemy sprites, icons, UI
│   ├── audio/                   # jump.wav, shot.wav, grenade.wav
│   ├── PROJECT_INSIGHTS.md      # Project overview and design reflections
│   └── SYSTEM_DESIGN.md         # Architecture and class breakdown
└── LevelEditor-main/
    ├── level_editor_mil_quiz.py # Tile-based CSV level editor
    ├── button.py
    ├── level1_data.csv … level4_data.csv
    └── img/                     # Editor tiles, backgrounds, save/load buttons
```

## Getting Started

### Prerequisites

- Python 3.8+
- `pygame`

```bash
git clone https://github.com/nitishkumarpandittt/military-quiz-game.git
cd military-quiz-game
pip install pygame
```

### Run the Game

```bash
cd military-quiz
python main.py
```

### Run the Level Editor

```bash
cd LevelEditor-main
python level_editor_mil_quiz.py
```

> **Linux/macOS note:** Asset paths in `main.py` reference `img/Background/` and `img/Tile/` (written on Windows). On case-sensitive filesystems, ensure the directory casing matches `img/background/` and `img/tile/` before running.

## Controls

### Game (`military-quiz/main.py`)

| Key | Action |
| --- | --- |
| `A` / `D` | Move left / right |
| `W` | Jump |
| `Space` | Shoot |
| `Q` | Throw grenade |
| `1` – `4` | Answer the active quiz question |
| `Esc` | Quit |

### Level Editor (`LevelEditor-main/level_editor_mil_quiz.py`)

| Key | Action |
| --- | --- |
| `Left` / `Right` | Scroll level horizontally |
| `Right Shift` | Hold to scroll faster |
| `Up` / `Down` | Switch active level number |

Use the on-screen palette and **Save / Load** buttons to edit and persist `level<N>_data.csv`.

## Documentation

- [`military-quiz/PROJECT_INSIGHTS.md`](./military-quiz/PROJECT_INSIGHTS.md)
- [`military-quiz/SYSTEM_DESIGN.md`](./military-quiz/SYSTEM_DESIGN.md)
