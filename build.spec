# -*- mode: python ; coding: utf-8 -*-
import os
from PyInstaller.building.build_main import Analysis, PYZ, EXE, COLLECT

block_cipher = None

# Find streamlit path without importing in spec
import sys
import site
streamlit_path = None
for path in sys.path:
    candidate = os.path.join(path, 'streamlit')
    if os.path.exists(candidate):
        streamlit_path = candidate
        break

if not streamlit_path:
    # Try user site packages
    user_site = site.getusersitepackages()
    candidate = os.path.join(user_site, 'streamlit')
    if os.path.exists(candidate):
        streamlit_path = candidate

if not streamlit_path:
    raise RuntimeError("Could not find streamlit package")

datas = [('app.py', '.')]
if streamlit_path:
    datas.extend([
        (os.path.join(streamlit_path, 'static'), 'streamlit/static'),
        (os.path.join(streamlit_path, 'runtime'), 'streamlit/runtime'),
    ])

a = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'streamlit',
        'streamlit.web.bootstrap',
        'streamlit.runtime',
        'streamlit.runtime.scriptrunner',
        'streamlit.runtime.caching',
        'streamlit.runtime.credentials',
        'pandas',
        'pandas.io.excel',
        'pandas.io.formats.excel',
        'openpyxl',
        'openpyxl.cell',
        'openpyxl.styles',
        'openpyxl.utils',
        'openpyxl.workbook',
        'openpyxl.worksheet',
        'openpyxl.reader',
        'xlsxwriter',
        'numpy',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'scipy', 'sklearn'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='工业经济增速计算器',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='工业经济计算器'
)
