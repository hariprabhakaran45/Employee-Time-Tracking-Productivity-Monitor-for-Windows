# build.spec
import sys
from PyInstaller.utils.hooks import collect_all

block_cipher = None

datas = [('logo.png', '.')]
hiddenimports = [
    'pynput.keyboard._win32',
    'pynput.mouse._win32',
    'PIL',
    'PIL._imaging',
    'PIL._imagingft',
    'pyautogui',
    'pyscreeze',
    'pythoncom',
    'pywintypes',
]

for package in ['pynput', 'PIL', 'pyautogui', 'pyscreeze']:
    data, hidden, _ = collect_all(package)
    datas.extend(data)
    hiddenimports.extend(hidden)

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='CTION',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Set to True for debugging
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='logo.ico',
)