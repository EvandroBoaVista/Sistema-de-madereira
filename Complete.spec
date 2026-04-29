# -*- mode: python ; coding: utf-8 -*-
"""
Configuração UNIFICADA do PyInstaller
Compila Launcher.exe e MadereiraSystem.exe compartilhando o mesmo _internal/

ESTRUTURA FINAL:
dist/MadereiraSystem_Complete/
├── Launcher.exe              ← Usuário executa este
├── MadereiraSystem.exe       ← Chamado pelo Launcher
├── version.txt
├── arconfig.cfg
└── _internal/                ← COMPARTILHADO por ambos (sem duplicação!)
"""

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# =====================================================
# DADOS E IMPORTS DO SISTEMA PRINCIPAL
# =====================================================

datas_main = [
    ('app/templates', 'app/templates'),
    ('app/static', 'app/static'),
    ('migrations', 'migrations'),
]

# Adicionar dados da biblioteca brazilfiscalreport (fontes, templates, etc)
datas_main += collect_data_files('brazilfiscalreport')
datas_main += collect_data_files('fpdf2')
datas_main += collect_data_files('signxml')   # Schemas XSD indispensáveis para assinatura NF-e
datas_main += collect_data_files('barcode')   # Fonte DejaVuSansMono.ttf para código de barras

hiddenimports_main = [
    'flask',
    'flask_sqlalchemy',
    'flask_migrate',
    'flask_login',
    'flask_wtf',
    'flask_limiter',
    'flask_talisman',
    'wtforms',
    'wtforms.validators',
    'wtforms.fields',
    'sqlalchemy',
    'sqlalchemy.dialects.mysql',
    'sqlalchemy.dialects.sqlite',
    'pymysql',
    'cryptography',
    'cryptography.fernet',
    'cryptography.hazmat',
    'cryptography.hazmat.primitives',
    'cryptography.hazmat.backends',
    'pystray',
    'PIL',
    # Módulos importados por arquivos compilados (Cython) que o PyInstaller não detecta
    'app.auth.forms',
    'app.auth',
    'app.models',
    'app.security',
    'zoneinfo',
    'PIL._tkinter_finder',
    'waitress',
    'xmltodict',
    'email_validator',
    'dns',
    'dns.resolver',
    'jinja2',
    'click',
    'werkzeug',
    'werkzeug.security',
    'markupsafe',
    'alembic',
    'alembic.runtime',
    'alembic.script',
    'mako',
    'dateutil',
    'configparser',
    'decimal',
    'html5lib',
    'apscheduler',
    'apscheduler.schedulers',
    'apscheduler.schedulers.background',
    'apscheduler.triggers',
    'apscheduler.triggers.interval',
]

# Coleta AUTOMÁTICA de todos os submodulos do reportlab e xhtml2pdf para evitar erros de importação
hiddenimports_main += collect_submodules('reportlab')
hiddenimports_main += collect_submodules('xhtml2pdf')
hiddenimports_main += collect_submodules('google_auth_oauthlib')

# Biblioteca profissional para geração de DANFE (NF-e)
hiddenimports_main += collect_submodules('brazilfiscalreport')
hiddenimports_main += collect_submodules('fpdf2')
hiddenimports_main += collect_submodules('barcode')          # python-barcode (nome do módulo: barcode)
hiddenimports_main += ['phonenumbers', 'defusedxml', 'fontTools']

# Módulos não detectados automaticamente pelo PyInstaller
hiddenimports_main += [
    'dotenv',                  # python-dotenv — load_dotenv()
    'OpenSSL',                 # pyOpenSSL — SSL/TLS certificados NF-e
    'OpenSSL.SSL',
    'OpenSSL.crypto',
    'qrcode',                  # QR Code na DANFE
    'qrcode.image.pure',
    'qrcode.image.svg',
    'lxml',                    # Parsing XML NF-e
    'lxml.etree',
    'lxml._elementpath',
]
hiddenimports_main += collect_submodules('signxml')  # Assinatura digital XML NF-e (tem hook embutido)

hiddenimports_main += collect_submodules('app')
hiddenimports_main += collect_submodules('app.auth')
hiddenimports_main += collect_submodules('app.main')
hiddenimports_main += collect_submodules('app.customers')
hiddenimports_main += collect_submodules('app.products')
hiddenimports_main += collect_submodules('app.sales')
hiddenimports_main += collect_submodules('app.purchases')
hiddenimports_main += collect_submodules('app.suppliers')
hiddenimports_main += collect_submodules('app.services')
hiddenimports_main += collect_submodules('app.service_orders')
hiddenimports_main += collect_submodules('app.cashier')
hiddenimports_main += collect_submodules('app.financial')
hiddenimports_main += collect_submodules('app.receivables')
hiddenimports_main += collect_submodules('app.payables')
hiddenimports_main += collect_submodules('app.reports')
hiddenimports_main += collect_submodules('app.settings')
hiddenimports_main += collect_submodules('app.fiscal')

# =====================================================
# IMPORTS DO LAUNCHER (minimalista)
# =====================================================

hiddenimports_launcher = [
    'tkinter',
    'tkinter.ttk',
    'tkinter.messagebox',
    'requests',
    'json',
    'hashlib',
    'subprocess',
    'threading',
    # Google Drive Dependencies
    'googleapiclient',
    'googleapiclient.discovery',
    'googleapiclient.http',
    'google_auth_oauthlib',
    'google_auth_oauthlib.flow',
    'google.auth',
    'google.auth.transport.requests',
    'google.oauth2.credentials',
    # App modules needed by launcher
    'drive_utils',
] + collect_submodules('google_auth_oauthlib')

# =====================================================
# ANÁLISE 1: MadereiraSystem (Sistema Principal)
# =====================================================

a_main = Analysis(
    ['run.py'],
    pathex=[],
    binaries=[],
    datas=datas_main,
    hiddenimports=hiddenimports_main,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz_main = PYZ(a_main.pure, a_main.zipped_data, cipher=block_cipher)

exe_main = EXE(
    pyz_main,
    a_main.scripts,
    [],
    exclude_binaries=True,
    name='MadereiraSystem',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='app/static/favicon.ico',
)

# =====================================================
# ANÁLISE 2: Launcher (Leve)
# =====================================================

a_launcher = Analysis(
    ['launcher.py'],
    pathex=[],
    binaries=[],
    datas=[],  # Launcher não precisa de arquivos extras
    hiddenimports=hiddenimports_launcher,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'flask',  # Launcher não precisa de Flask
        'sqlalchemy',
        'waitress',
        'jinja2',
        'alembic',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz_launcher = PYZ(a_launcher.pure, a_launcher.zipped_data, cipher=block_cipher)

exe_launcher = EXE(
    pyz_launcher,
    a_launcher.scripts,
    [],
    exclude_binaries=True,
    name='Launcher',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='app/static/favicon.ico',
)

# =====================================================
# COLLECT: MESCLA AMBOS OS EXECUTÁVEIS
# Compartilha o mesmo _internal/ (sem duplicação!)
# =====================================================

coll = COLLECT(
    # Executável 1: Launcher
    exe_launcher,
    a_launcher.binaries,
    a_launcher.zipfiles,
    a_launcher.datas,
    
    # Executável 2: MadereiraSystem
    exe_main,
    a_main.binaries,
    a_main.zipfiles,
    a_main.datas,
    
    strip=False,
    upx=True,
    upx_exclude=[],
    name='MadereiraSystem_Complete',
)
