# Setup Guide - Panduan Lengkap Instalasi

## Step-by-Step Installation

### Step 1: Install Python 3.8+

#### Windows:
1. Download dari https://www.python.org/
2. Install dengan check "Add Python to PATH"
3. Verify: `python --version`

#### Mac:
```bash
brew install python@3.11
```

#### Linux:
```bash
sudo apt-get update
sudo apt-get install python3.11 python3.11-venv
```

---

### Step 2: Setup Project Directory

```bash
# Navigate to project
cd C:\Users\Dewok\Documents\Python\ai-sudoku-solve

# Create virtual environment
python -m venv venv

# Activate venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Verify activation (should show (venv) prefix)
```

---

### Step 3: Install Python Packages

```bash
# Ensure pip is updated
python -m pip install --upgrade pip

# Install from requirements
pip install -r requirements.txt

# Verify installation
pip list
```

**Expected packages:**
- opencv-python 4.8.1.78
- pytesseract 0.3.10
- Pillow 10.0.1
- numpy 1.24.3
- adb-shell 0.3.3
- ppadb 0.11.4

---

### Step 4: Install Android Platform Tools (ADB)

#### Windows:

**Option A: Using Chocolatey (recommended)**
```bash
# Install Chocolatey first if not installed
# From PowerShell as Administrator:
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# Then install android-sdk
choco install android-sdk
```

**Option B: Manual Download**
1. Download platform-tools from: https://developer.android.com/studio/releases/platform-tools
2. Extract to: `C:\Android\platform-tools\`
3. Add to PATH:
   - Settings → System → Advanced system settings
   - Environment Variables → Path → Edit
   - Add: `C:\Android\platform-tools`
   - Restart terminal

**Option C: From Android Studio**
1. Install Android Studio
2. SDK Manager → Platform Tools
3. Located at: `C:\Users\{Username}\AppData\Local\Android\Sdk\platform-tools`

**Verify:**
```bash
adb version
```

#### Mac:
```bash
brew install android-platform-tools

# Verify
adb version
```

#### Linux:
```bash
# Ubuntu/Debian
sudo apt-get install adb

# Arch
sudo pacman -S android-tools

# Verify
adb version
```

---

### Step 5: Install Tesseract OCR

#### Windows:

**Option A: Pre-built Installer (easiest)**
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Download: `tesseract-ocr-w64-setup-v5.x.x.exe`
3. Run installer, install ke default path: `C:\Program Files\Tesseract-OCR`
4. Program otomatis update path di `ocr_parser.py`

**Option B: Using Chocolatey**
```bash
choco install tesseract
```

**Option C: Using Scoop**
```bash
scoop install tesseract
```

**Verify:**
```bash
tesseract --version
```

#### Mac:
```bash
brew install tesseract

# Verify
tesseract --version
```

#### Linux:
```bash
# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# Arch
sudo pacman -S tesseract

# Verify
tesseract --version
```

---

### Step 6: Setup Smartphone

#### Enable USB Debugging (Android)

1. **Unlock Developer Options:**
   - Settings → About phone
   - Scroll down to "Build number"
   - Tap "Build number" **7 times**
   - You should see "You are now a developer!"

2. **Enable USB Debugging:**
   - Go back to main Settings
   - Developer options (should now appear)
   - Enable "USB Debugging"
   - Enable "Install apps via USB" (if available)

3. **Connect via USB:**
   - Connect phone to PC with USB cable
   - Choose "File Transfer" or "USB Debugging" mode
   - Accept the authorization prompt on phone

4. **Verify connection:**
```bash
adb devices
# Should show your device like:
# LIST OF ATTACHED DEVICES
# ABC123XYZ  device
```

---

### Step 7: Verify Installation

Run test script:

```bash
python quick_test.py
```

Expected output:
```
Testing ADB connection...
✓ Device found: ABC123XYZ
✓ Device connected successfully!
✓ Screen size: 1080x2340
✓ Screenshot saved: test_screenshot.png
```

---

### Step 8: Run Main Program

```bash
python main.py
```

Follow the on-screen instructions:
1. Open sudoku game on phone
2. Let program capture screenshot
3. Review parsed board
4. Confirm to start solving
5. Watch your phone get solved! 🎉

---

## Troubleshooting

### "adb: command not found"
```bash
# Windows - Add to PATH:
# Control Panel → System → Advanced → Environment Variables
# Add C:\Android\platform-tools to PATH

# Mac/Linux - try full path:
/usr/local/bin/adb devices
```

### "tesseract: command not found"
```bash
# Windows - Reinstall with installer
# Make sure to note installation path
# Then update in ocr_parser.py:
pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Mac:
which tesseract

# Linux:
which tesseract
```

### "No device found"
```bash
# Check if phone is recognized:
adb devices

# If not listed:
1. Disconnect and reconnect phone
2. Check USB Debugging is enabled
3. Accept authorization on phone screen
4. Try: adb kill-server && adb devices
```

### "Screenshot failed"
```bash
# Check storage permission:
adb shell ls -l /sdcard/

# Or restart ADB:
adb kill-server
adb start-server
adb devices
```

### "ImportError: No module named cv2"
```bash
# Make sure venv is activated
# Then reinstall:
pip install --upgrade opencv-python
```

---

## System Requirements

- **Processor**: Any modern CPU (Intel/AMD/Apple)
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space
- **USB Port**: For phone connection
- **Python**: 3.8 or newer
- **Android**: 6.0 or newer with USB Debugging

---

## Next Steps

1. Read [README.md](README.md) for usage guide
2. Check [Troubleshooting](#troubleshooting) if issues
3. Run `python main.py` to start solving!

---

## Quick Reference

```bash
# Activate environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Check connection
python quick_test.py

# Run solver
python main.py

# Check ADB status
adb devices

# Take manual screenshot
adb shell screencap -p /sdcard/screenshot.png
adb pull /sdcard/screenshot.png

# Deactivate environment
deactivate
```

---

## Support

If you encounter issues:
1. Check error messages carefully
2. Verify all steps above completed
3. Try restarting ADB: `adb kill-server && adb start-server`
4. Restart phone and computer
5. Check internet connection (for any downloads)

Good luck! 🎮
