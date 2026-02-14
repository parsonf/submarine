# Build Instructions

## For Windows Users (Creating .exe)

### On Windows:
```bash
# Install dependencies
pip install -r requirements.txt

# Generate sounds
python generate_sounds.py

# Build executable
pyinstaller submarine.spec

# The executable will be in dist/Submarine.exe
```

### Cross-compile from Mac/Linux:
```bash
# Install dependencies
pip install -r requirements.txt

# Generate sounds
python generate_sounds.py

# Build for Windows (may have limitations)
pyinstaller submarine.spec --target-platform=win
```

**Note**: For best results, build the .exe on an actual Windows machine. Cross-compilation may not always work perfectly with PyInstaller.

## Testing Before Building

Always test the game first:
```bash
python main.py
```

## Distribution

After building, distribute the entire `dist/Submarine/` folder (or just `dist/Submarine.exe` if using --onefile mode).

## Troubleshooting

### Missing DLLs on Windows
If the .exe complains about missing DLLs, make sure to distribute the entire folder created by PyInstaller, not just the .exe file.

### Sound files not found
Make sure the `sounds/` folder with .wav files is included. The submarine.spec file should handle this automatically.

### Game won't start
- Check that Python 3.8+ is installed
- Verify pygame is properly installed: `pip show pygame`
- Try running `python main.py` first to see detailed error messages
