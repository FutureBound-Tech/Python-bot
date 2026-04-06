@echo off
echo Installing required dependencies...
pip install -r requirements.txt

echo.
echo Building Crypto Downfall Sentinel for Windows...
pyinstaller --noconfirm --onedir --windowed --name "CryptoSentinel" ^
    --hidden-import "plyer.platforms.win.notification" ^
    "gui_app.py"

echo.
echo Build complete! You can find the executable inside the 'dist/CryptoSentinel' folder.
pause
