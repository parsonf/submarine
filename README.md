# Submarine Game

A recreation of a classic GW-BASIC submarine shooting game, built with Python and Pygame.

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Generate sound effects:
```bash
python generate_sounds.py
```

4. Run the game:
```bash
python main.py
```

## How to Play

- Use **Arrow Keys** to select game mode (Classic or Modern)
- Press **Space** to start the game
- Press **Space** to fire missiles at passing ships
- Try to hit all 10 ships!
- The more accurate your hit, the more points you earn

## Scoring

- **Perfect Hit** (within 15 pixels): 100 points
- **Close Hit** (within 30 pixels): 50 points
- **Hit** (within 50 pixels): 25 points

## Game Modes

### Classic Mode
Retro-style graphics using simple colored shapes, reminiscent of the original GW-BASIC version.

### Modern Mode
Enhanced graphics with gradients and visual effects while maintaining the same gameplay.

## Building Windows Executable

To create a standalone .exe file for Windows:

```bash
pyinstaller submarine.spec
```

The executable will be created in the `dist/` folder.

## Project Structure

```
submarine/
├── main.py              # Main game file
├── config.py            # Game configuration and constants
├── generate_sounds.py   # Sound effect generator
├── requirements.txt     # Python dependencies
├── submarine.spec       # PyInstaller configuration
├── sounds/             # Sound effects folder
│   ├── shoot.wav
│   ├── hit.wav
│   └── miss.wav
└── high_scores.json    # High scores (created automatically)
```

## Requirements

- Python 3.8+
- pygame 2.5.2+
- numpy (for sound generation)
- pyinstaller 6.3.0+ (for building .exe)

## License

This is a personal project recreation of a classic game.
