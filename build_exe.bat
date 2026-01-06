@echo off
echo Installing requirements...
pip install -r requirements.txt

echo Cleaning up previous builds...
rmdir /s /q build dist
del /q *.spec

echo Building EXE...
pyinstaller --noconsole --onefile --name "KingbaseToWord" src/gui.py

echo Done! The executable is located in the "dist" folder.
pause
