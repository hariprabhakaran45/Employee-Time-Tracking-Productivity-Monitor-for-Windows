# CTION Desktop Tracker 

A comprehensive desktop application for tracking employee work hours, breaks, and productivity with automatic idle detection and keyboard monitoring.

##  Available as Standalone Application

The application is now available as a compiled executable file (.exe) that can run directly on Windows systems without requiring Python installation.

### Download and Run
1. Download the `CTION.exe` file
2. Double-click to launch the application
3. No additional installation or dependencies required

## Features

### Core Functionality
- **Real-time Timer Tracking**: Monitor active work hours with live timer display
- **Break Management**: Manual break controls with customizable break types
- **Automatic Idle Detection**: System automatically detects inactivity and triggers breaks
- **Keyboard Monitoring**: Detects repetitive key presses and triggers breaks to prevent burnout

### Authentication & Security
- Secure employee login with company code verification
- Token-based authentication session management
- Automatic session expiration handling

### Work Reporting
- **Daily Work Summary**: Tasks completed, achievements, and concerns tracking
- **Automated Break Logging**: Both manual and system-triggered breaks
- **Comprehensive Reporting**: Detailed work session data for analysis

### User Experience
- Modern, intuitive UI with gradient designs
- Responsive controls and real-time status updates
- Professional branding with company logo support

## Installation Options

### Option 1: Use Pre-built Executable (Recommended)
1. Download `CTION.exe` from the distribution folder
2. Place the executable in your desired location
3. Double-click to run immediately
4. No installation or technical setup required

### Option 2: Run from Source Code
#### Prerequisites
- Python 3.7 or higher
- Windows OS (required for system idle detection)

#### Step 1: Install Dependencies
```bash
pip install -r requirements.txt 

#build the application
pyinstaller --onefile --windowed --add-data "logo.png;." --hidden-import=pynput.keyboard._win32 --hidden-import=pynput.mouse._win32 --hidden-import=PIL --hidden-import=PIL._imaging --hidden-import=PIL._imagingft --hidden-import=pyautogui --hidden-import=pyscreeze --hidden-import=pythoncom --hidden-import=pywintypes --collect-all pynput --collect-all PIL --collect-all pyautogui --collect-all pyscreeze --name CTION main.py

#or 
pyinstaller build.spec