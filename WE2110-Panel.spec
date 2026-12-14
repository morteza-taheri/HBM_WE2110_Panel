# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['we2110_panel_qt.py'],
    pathex=[],
    binaries=[],
    datas=[('assets/we2110.ico', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='WE2110-Panel',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    icon='assets/we2110.ico',
    version='version_info.txt',
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
