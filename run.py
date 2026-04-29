# -*- coding: utf-8 -*-
import os
import sys
import time
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import configparser
from config import config
import subprocess
import winreg
import logging
import multiprocessing

from PIL import Image, ImageDraw
import pystray

from app import create_app

# class RedirectText(object):
# ...

class RedirectText(object):
    def __init__(self, text_ctrl, root):
        self.output = text_ctrl
        self.root = root
        self.max_lines = 2000  # Evita vazamento de memória acumulando milhões de linhas de log

    def write(self, string):
        # Garante que a atualização da GUI ocorra na thread principal
        self.root.after(0, lambda: self._append(string))

    def _append(self, string):
        try:
            self.output.insert(tk.END, string)
            
            # Limita a quantidade de linhas no widget
            lines = int(self.output.index('end-1c').split('.')[0])
            if lines > self.max_lines:
                # Remove as 500 primeiras linhas para dar respiro (não apaga 1 a 1 para melhor performance)
                self.output.delete('1.0', f'{lines - (self.max_lines - 500)}.0')
                
            self.output.see(tk.END)
        except Exception:
            pass

    def flush(self):
        pass

class PasswordEncryption:
    """Classe para criptografar/descriptografar senhas"""
    
    @staticmethod
    def _get_encryption_key():
        """Delegar para config.py para manter consistência"""
        return config._get_encryption_key()
    
    @staticmethod
    def encrypt_password(password):
        """Criptografa uma senha"""
        return config._encrypt_password(password)
    
    @staticmethod
    def decrypt_password(encrypted_password):
        """Descriptografa uma senha"""
        return config._decrypt_password(encrypted_password)

class ServerGUI:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.server_thread = None
        self.scheduler_thread = None
        self._wsgi_server = None
        self.icon = None
        self.root.title("🌲 Servidor Madereira & Serralheria")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)
        
        # Configurar estilo moderno
        self.setup_styles()
        
        # Configurar Ícone da Janela
        resources_dir = self._resources_dir()
        icon_path = os.path.join(resources_dir, 'app', 'static', 'favicon.ico')
        
        if os.path.exists(icon_path):
            try:
                self.root.iconbitmap(icon_path)
            except Exception as e:
                print(f"Erro ao carregar ícone da janela: {e}")
                import traceback
                traceback.print_exc()
        
        # Configurar fechamento da janela
        self.root.protocol('WM_DELETE_WINDOW', self.hide_window)
        
        # Container principal com padding
        main_container = ttk.Frame(root, padding="15")
        main_container.pack(fill=tk.BOTH, expand=True)

        # Botões de Controle (Criado antes para ficar fixo no rodapé)
        self.create_control_buttons(main_container)

        # Header com logo/título
        self.create_header(main_container)
        
        # Status Card
        self.create_status_card(main_container)

        # Configuração do Banco (MySQL)
        self.create_database_config(main_container)

        # Área de Logs
        self.create_log_area(main_container)

        # Redirecionar stdout e stderr (Thread-safe)
        sys.stdout = RedirectText(self.text_area, self.root)
        sys.stderr = RedirectText(self.text_area, self.root)
        
        # Redirecionar logs do Python/Flask/Werkzeug para a GUI
        self.redirect_logging()

        # Configurar System Tray
        self.create_tray_icon()

        # Tentar iniciar automaticamente se a conexão estiver OK
        if self.test_db_connection(show_dialog=False):
            self.start_server_if_needed()
            # Minimizar automaticamente se a opção estiver marcada
            if self.auto_minimize_var.get():
                self.root.after(1000, self.hide_window)  # Aguarda 1 segundo antes de minimizar
    
    def redirect_logging(self):
        """Redireciona handlers de log existentes para a GUI e Arquivo"""
        # Configurar formato básico
        log_format = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        # Handler que escreve no sys.stdout (que já está redirecionado para a GUI)
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setFormatter(log_format)
        
        # Handler de Arquivo
        try:
            log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs')
            os.makedirs(log_dir, exist_ok=True)
            file_handler = logging.FileHandler(os.path.join(log_dir, 'server.log'), encoding='utf-8')
            file_handler.setFormatter(log_format)
            handlers = [stream_handler, file_handler]
        except Exception as e:
            print(f"Erro ao criar log em arquivo: {e}")
            handlers = [stream_handler]
        
        # Configurar Root Logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        
        # Remover handlers antigos para evitar duplicação
        for handler in root_logger.handlers[:]:
            root_logger.removeHandler(handler)
            
        for h in handlers:
            root_logger.addHandler(h)
        
        # Configurar Werkzeug Logger (Logs de acesso HTTP)
        werkzeug_logger = logging.getLogger('werkzeug')
        werkzeug_logger.setLevel(logging.INFO)
        
        # Remover handlers antigos do Werkzeug
        for handler in werkzeug_logger.handlers[:]:
            werkzeug_logger.removeHandler(handler)
            
        for h in handlers:
            werkzeug_logger.addHandler(h)

    def setup_styles(self):
        """Configura estilos modernos para os widgets"""
        style = ttk.Style()
        style.theme_use('clam')  # Tema moderno
        
        # Cores do tema
        bg_color = '#f5f5f5'
        card_bg = '#ffffff'
        primary_color = '#0d6efd'
        success_color = '#198754'
        danger_color = '#dc3545'
        text_color = '#212529'
        
        # Configurar cores de fundo
        self.root.configure(bg=bg_color)
        
        # Estilo para frames
        style.configure('Card.TFrame', background=card_bg, relief='flat')
        style.configure('Main.TFrame', background=bg_color)
        
        # Estilo para labels
        style.configure('Title.TLabel', font=('Segoe UI', 16, 'bold'), 
                       background=bg_color, foreground=text_color)
        style.configure('Subtitle.TLabel', font=('Segoe UI', 11), 
                       background=bg_color, foreground='#6c757d')
        style.configure('Header.TLabel', font=('Segoe UI', 12, 'bold'), 
                       background=card_bg, foreground=text_color)
        style.configure('Card.TLabel', background=card_bg, foreground=text_color)
        style.configure('Status.Success.TLabel', font=('Segoe UI', 10, 'bold'),
                       background=card_bg, foreground=success_color)
        style.configure('Status.Error.TLabel', font=('Segoe UI', 10, 'bold'),
                       background=card_bg, foreground=danger_color)
        
        # Estilo para LabelFrame
        style.configure('Card.TLabelframe', background=card_bg, 
                       relief='flat', borderwidth=0)
        style.configure('Card.TLabelframe.Label', font=('Segoe UI', 11, 'bold'),
                       background=card_bg, foreground=text_color)
        
        # Estilo para botões
        style.configure('Primary.TButton', font=('Segoe UI', 10))
        style.configure('Success.TButton', font=('Segoe UI', 10))
        style.configure('Danger.TButton', font=('Segoe UI', 10))
        
        # Estilo para Checkbutton
        style.configure('Card.TCheckbutton', font=('Segoe UI', 10),
                       background=card_bg, foreground=text_color)
        
    def create_header(self, parent):
        """Cria o header com logo e título"""
        header_frame = ttk.Frame(parent, style='Main.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Título
        title_label = ttk.Label(
            header_frame,
            text="🌲 Servidor Madereira & Serralheria",
            style='Title.TLabel'
        )
        title_label.pack(side=tk.LEFT)
        
        # Versão
        version_label = ttk.Label(
            header_frame,
            text="v2.2.1",
            style='Subtitle.TLabel'
        )
        version_label.pack(side=tk.LEFT, padx=(10, 0))
    
    def create_status_card(self, parent):
        """Cria card de status do servidor"""
        # Card com sombra simulada
        card_container = ttk.Frame(parent, style='Main.TFrame')
        card_container.pack(fill=tk.X, pady=(0, 15))
        
        status_card = ttk.Frame(card_container, style='Card.TFrame', relief='solid', borderwidth=1)
        status_card.pack(fill=tk.X, padx=2, pady=2)
        
        # Padding interno
        inner_frame = ttk.Frame(status_card, style='Card.TFrame', padding="15")
        inner_frame.pack(fill=tk.BOTH, expand=True)
        
        # Ícone e status
        status_header = ttk.Frame(inner_frame, style='Card.TFrame')
        status_header.pack(fill=tk.X)
        
        icon_label = ttk.Label(
            status_header,
            text="🚀",
            font=('Segoe UI', 20),
            style='Card.TLabel'
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 10))
        
        status_text_frame = ttk.Frame(status_header, style='Card.TFrame')
        status_text_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        status_title = ttk.Label(
            status_text_frame,
            text="Status do Servidor",
            style='Header.TLabel'
        )
        status_title.pack(anchor='w')
        
        self.status_label = ttk.Label(
            status_text_frame,
            text=f"🔴 Aguardando configuração do banco de dados",
            style='Card.TLabel'
        )
        self.status_label.pack(anchor='w')
        
        # Linha separadora
        separator = ttk.Separator(inner_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=10)
        
        # Info de acesso
        access_frame = ttk.Frame(inner_frame, style='Card.TFrame')
        access_frame.pack(fill=tk.X)
        
        access_label = ttk.Label(
            access_frame,
            text="🌐 Acesso Local:",
            font=('Segoe UI', 9, 'bold'),
            style='Card.TLabel'
        )
        access_label.pack(side=tk.LEFT)
        
        self.url_label = ttk.Label(
            access_frame,
            text=f"http://localhost:{self._server_port()}",
            font=('Segoe UI', 9),
            foreground='#0d6efd',
            style='Card.TLabel'
        )
        self.url_label.pack(side=tk.LEFT, padx=(5, 0))
    
    def create_database_config(self, parent):
        """Cria card de configuração do banco de dados"""
        # Card container
        card_container = ttk.Frame(parent, style='Main.TFrame')
        card_container.pack(fill=tk.X, pady=(0, 15))
        
        self.db_frame = ttk.LabelFrame(
            card_container,
            text="⚙️ Configuração MySQL",
            style='Card.TLabelframe',
            padding="15"
        )
        self.db_frame.pack(fill=tk.X, padx=2, pady=2)
        
        # Variáveis
        self.db_host_var = tk.StringVar(value="localhost")
        self.db_port_var = tk.StringVar(value="3306")
        self.db_name_var = tk.StringVar(value="")
        self.db_user_var = tk.StringVar(value="root")
        self.db_password_var = tk.StringVar(value="")
        self.db_no_password_var = tk.BooleanVar(value=False)
        self.auto_start_var = tk.BooleanVar(value=self.is_auto_start_enabled())
        self.auto_minimize_var = tk.BooleanVar(value=True)
        
        # Carregar configuração existente
        self._load_db_config()
        
        # Construir formulário
        self._build_db_form(self.db_frame)

    def _load_db_config(self):
        """Carrega configuração do banco de dados do arconfig.cfg"""
        try:
            config_path = self._config_path()
            if not os.path.exists(config_path):
                print(f"ℹ️  Arquivo de configuração não encontrado: {config_path}")
                return
            
            parser = configparser.ConfigParser()
            parser.read(config_path, encoding='utf-8')
            
            if 'DATABASE' not in parser:
                print("ℹ️  Seção DATABASE não encontrada no arquivo de configuração")
                return
            
            db_config = parser['DATABASE']
            
            # Carregar valores
            host = db_config.get('host', 'localhost').strip()
            port = db_config.get('port', '3306').strip()
            name = db_config.get('name', '').strip()
            user = db_config.get('user', 'root').strip()
            encrypted_password = db_config.get('password', '').strip()
            no_password = db_config.get('no_password', 'False').strip().lower() == 'true'
            
            # Descriptografar senha
            password = PasswordEncryption.decrypt_password(encrypted_password) if encrypted_password else ''
            
            # Atualizar variáveis
            self.db_host_var.set(host)
            self.db_port_var.set(port)
            self.db_name_var.set(name)
            self.db_user_var.set(user)
            self.db_password_var.set(password)
            self.db_no_password_var.set(no_password)
            
            print(f"[OK] Configuracao carregada: {host}:{port}/{name} (usuario: {user})")
        except Exception as e:
            print(f"[AVISO] Erro ao carregar configuracao: {e}")
            import traceback
            traceback.print_exc()

    def _build_db_form(self, parent):
        """Constrói formulário moderno de configuração do banco"""
        # Grid para organização
        form_grid = ttk.Frame(parent, style='Card.TFrame')
        form_grid.pack(fill=tk.X, pady=(0, 10))
        
        # Linha 1: Host e Porta
        row1 = ttk.Frame(form_grid, style='Card.TFrame')
        row1.pack(fill=tk.X, pady=3)
        
        ttk.Label(row1, text="Host/IP:", width=12, anchor='w', style='Card.TLabel').pack(side=tk.LEFT)
        host_entry = ttk.Entry(row1, textvariable=self.db_host_var, width=25)
        host_entry.pack(side=tk.LEFT, padx=(0, 15))
        
        ttk.Label(row1, text="Porta:", width=8, anchor='w', style='Card.TLabel').pack(side=tk.LEFT)
        port_entry = ttk.Entry(row1, textvariable=self.db_port_var, width=10)
        port_entry.pack(side=tk.LEFT)
        
        # Linha 2: Banco e Usuário
        row2 = ttk.Frame(form_grid, style='Card.TFrame')
        row2.pack(fill=tk.X, pady=3)
        
        ttk.Label(row2, text="Banco:", width=12, anchor='w', style='Card.TLabel').pack(side=tk.LEFT)
        db_entry = ttk.Entry(row2, textvariable=self.db_name_var, width=25)
        db_entry.pack(side=tk.LEFT, padx=(0, 15))
        
        ttk.Label(row2, text="Usuário:", width=8, anchor='w', style='Card.TLabel').pack(side=tk.LEFT)
        user_entry = ttk.Entry(row2, textvariable=self.db_user_var, width=20)
        user_entry.pack(side=tk.LEFT)
        
        # Linha 3: Senha
        row3 = ttk.Frame(form_grid, style='Card.TFrame')
        row3.pack(fill=tk.X, pady=3)
        
        ttk.Label(row3, text="Senha:", width=12, anchor='w', style='Card.TLabel').pack(side=tk.LEFT)
        self.password_entry = ttk.Entry(row3, textvariable=self.db_password_var, width=25, show='●')
        self.password_entry.pack(side=tk.LEFT, padx=(0, 15))
        
        self.no_password_chk = ttk.Checkbutton(
            row3,
            text="Sem senha",
            variable=self.db_no_password_var,
            command=self._toggle_password_entry,
            style='Card.TCheckbutton'
        )
        self.no_password_chk.pack(side=tk.LEFT)
        
        # Linha 4: Botões de ação
        btn_frame = ttk.Frame(parent, style='Card.TFrame')
        btn_frame.pack(fill=tk.X, pady=(5, 0))
        
        self.btn_save_db = ttk.Button(
            btn_frame,
            text="💾 Salvar configuração",
            command=self.save_db_config,
            style='Primary.TButton',
            width=22
        )
        self.btn_save_db.pack(side=tk.LEFT, padx=(0, 8))
        
        self.btn_test_db = ttk.Button(
            btn_frame,
            text="🔌 Testar conexão",
            command=lambda: self.test_db_connection(show_dialog=True),
            style='Primary.TButton',
            width=18
        )
        self.btn_test_db.pack(side=tk.LEFT, padx=(0, 8))
        
        self.btn_apply_start = ttk.Button(
            btn_frame,
            text="🚀 Aplicar e iniciar",
            command=self.apply_and_start,
            style='Success.TButton',
            width=18
        )
        self.btn_apply_start.pack(side=tk.LEFT)
        
        self._toggle_password_entry()
        
        # Separador
        separator = ttk.Separator(self.db_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=10)
        
        # Frame para checkboxes de configuração
        config_frame = ttk.Frame(self.db_frame, style='Card.TFrame')
        config_frame.pack(fill=tk.X, pady=(0, 5))
        
        # Checkbox de Auto-start
        self.auto_start_chk = ttk.Checkbutton(
            config_frame,
            text="⚙️ Iniciar automaticamente com o Windows",
            variable=self.auto_start_var,
            command=self.toggle_auto_start,
            style='Card.TCheckbutton'
        )
        self.auto_start_chk.pack(anchor='w', pady=2)
        
        # Checkbox de Auto-minimizar
        self.auto_minimize_chk = ttk.Checkbutton(
            config_frame,
            text="📱 Minimizar automaticamente na bandeja ao iniciar",
            variable=self.auto_minimize_var,
            style='Card.TCheckbutton'
        )
        self.auto_minimize_chk.pack(anchor='w', pady=2)
    
    def create_log_area(self, parent):
        """Cria área moderna de logs"""
        log_container = ttk.Frame(parent, style='Main.TFrame')
        log_container.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Header dos logs
        log_header = ttk.Frame(log_container, style='Main.TFrame')
        log_header.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(
            log_header,
            text="📋 Log do Servidor",
            style='Header.TLabel'
        ).pack(side=tk.LEFT)
        
        # Área de texto com borda
        text_container = ttk.Frame(log_container, relief='solid', borderwidth=1)
        text_container.pack(fill=tk.BOTH, expand=True)
        
        self.text_area = scrolledtext.ScrolledText(
            text_container,
            state='normal',
            height=10,
            bg="#1e1e1e",
            fg="#d4d4d4",
            font=("Consolas", 9),
            insertbackground='white',
            relief='flat',
            padx=10,
            pady=10
        )
        self.text_area.pack(fill=tk.BOTH, expand=True)
        
        # Tags para colorir mensagens
        self.text_area.tag_config("success", foreground="#4ec9b0")
        self.text_area.tag_config("error", foreground="#f48771")
        self.text_area.tag_config("warning", foreground="#ce9178")
        self.text_area.tag_config("info", foreground="#569cd6")
    
    def create_control_buttons(self, parent):
        """Cria botões de controle modernos"""
        btn_container = ttk.Frame(parent, style='Main.TFrame')
        btn_container.pack(side=tk.BOTTOM, fill=tk.X, pady=(0, 0))
        
        # Frame para centralizar botões
        btn_frame = ttk.Frame(btn_container, style='Main.TFrame')
        btn_frame.pack(side=tk.RIGHT)
        
        self.btn_hide = ttk.Button(
            btn_frame,
            text="⬇️ Minimizar para Bandeja",
            command=self.hide_window,
            style='Primary.TButton',
            width=25
        )
        self.btn_hide.pack(side=tk.LEFT, padx=(0, 8))
        
        self.btn_quit = ttk.Button(
            btn_frame,
            text="🛑 Encerrar Servidor",
            command=self.quit_app,
            style='Danger.TButton',
            width=20
        )
        self.btn_quit.pack(side=tk.LEFT)

    def _toggle_password_entry(self):
        if self.db_no_password_var.get():
            self.password_entry.config(state='disabled')
        else:
            self.password_entry.config(state='normal')

    def _runtime_dir(self) -> str:
        if getattr(sys, 'frozen', False):
            return os.path.dirname(sys.executable)
        return os.path.dirname(os.path.abspath(__file__))

    def _resources_dir(self) -> str:
        return os.path.dirname(os.path.abspath(__file__))

    def _config_path(self) -> str:
        base = self._runtime_dir()
        # Tenta pasta config primeiro (Ambiente Dev)
        p_config = os.path.join(base, 'config', 'arconfig.cfg')
        if os.path.exists(p_config):
            return p_config
        # Fallback para raiz (Ambiente Prod/Frozen)
        return os.path.join(base, 'arconfig.cfg')

    def _server_host(self) -> str:
        return (os.environ.get('SERVER_HOST') or '0.0.0.0').strip()

    def _server_port(self) -> int:
        port_raw = (os.environ.get('SERVER_PORT') or '8080').strip()
        try:
            port = int(port_raw)
        except Exception:
            port = 8080
        return port

    def _server_threads(self) -> int:
        # Default inteligente baseada em CPU
        # i3 N305: 8 E-cores (Gracemont) sem hyperthreading → cpu_count=8
        # E-cores têm menor throughput single-thread que P-cores; multiplicador
        # 3x balanceia concorrência I/O vs overhead de troca de contexto no Windows.
        try:
            cpu_count = multiprocessing.cpu_count()
            default_threads = cpu_count * 3   # 24 para N305 (era 4x=32)
        except Exception:
            cpu_count = 4
            default_threads = 4

        threads_raw = (os.environ.get('SERVER_THREADS') or str(default_threads)).strip()
        try:
            threads = int(threads_raw)
        except Exception:
            threads = default_threads

        if threads < 4:
            threads = 4
        if threads > 64:
            threads = 64

        print(f"ℹ️  CPU Cores detectados: {cpu_count}. Threads configuradas: {threads}")
        return threads

    def _ensure_windows_firewall_rule(self, port: int) -> None:
        """Tenta liberar a porta no Firewall do Windows (best-effort).

        Pode falhar sem privilégio de administrador; nesse caso, apenas loga instruções.
        """
        if sys.platform != 'win32':
            return

        rule_name = f"MadereiraSystem (TCP {port})"
        try:
            # Verifica se regra já existe
            check = subprocess.run(
                ['netsh', 'advfirewall', 'firewall', 'show', 'rule', f'name={rule_name}'],
                check=False,
                capture_output=True,
                text=True,
                timeout=5,
            )
            if check.returncode == 0 and ('No rules match' not in (check.stdout or '')):
                return

            add = subprocess.run(
                [
                    'netsh', 'advfirewall', 'firewall', 'add', 'rule',
                    f'name={rule_name}',
                    'dir=in',
                    'action=allow',
                    'protocol=TCP',
                    f'localport={port}',
                ],
                check=False,
                capture_output=True,
                text=True,
                timeout=10,
            )
            if add.returncode == 0:
                print(f"Firewall: porta {port} liberada (entrada TCP).")
            else:
                print("Firewall: nao foi possivel criar regra automaticamente.")
                if add.stderr:
                    print(add.stderr.strip())
                print(
                    "Para liberar manualmente (como Administrador): "
                    f"netsh advfirewall firewall add rule name=\"{rule_name}\" dir=in action=allow protocol=TCP localport={port}"
                )
        except Exception as e:
            print(f"Firewall: tentativa automatica falhou ({e}).")
            print(
                "Para liberar manualmente (como Administrador): "
                f"netsh advfirewall firewall add rule name=\"{rule_name}\" dir=in action=allow protocol=TCP localport={port}"
            )

    def load_db_config(self):
        try:
            config_path = self._config_path()
            if not os.path.exists(config_path):
                return

            parser = configparser.ConfigParser()
            parser.read(config_path, encoding='utf-8')
            if 'DATABASE' not in parser:
                return

            db_cfg = parser['DATABASE']
            self.db_host_var.set(db_cfg.get('host', 'localhost'))
            self.db_port_var.set(db_cfg.get('port', '3306'))
            self.db_name_var.set(db_cfg.get('name', ''))
            self.db_user_var.set(db_cfg.get('user', 'root'))

            no_password = db_cfg.get('no_password', 'False').strip().lower() in ('true', '1', 'yes', 'y')
            self.db_no_password_var.set(no_password)
            self.db_password_var.set(db_cfg.get('password', '') if not no_password else '')
            self._toggle_password_entry()
        except Exception as e:
            print(f"Erro ao carregar arconfig.cfg: {e}")

    def save_db_config(self):
        try:
            config_path = self._config_path()
            parser = configparser.ConfigParser()
            if os.path.exists(config_path):
                parser.read(config_path, encoding='utf-8')

            if 'DATABASE' not in parser:
                parser['DATABASE'] = {}

            port = (self.db_port_var.get() or '3306').strip()
            no_password = bool(self.db_no_password_var.get())
            password = '' if no_password else (self.db_password_var.get() or '')
            
            # Criptografar senha antes de salvar
            encrypted_password = PasswordEncryption.encrypt_password(password) if password else ''

            parser['DATABASE']['host'] = (self.db_host_var.get() or 'localhost').strip()
            parser['DATABASE']['port'] = port
            parser['DATABASE']['name'] = (self.db_name_var.get() or '').strip()
            parser['DATABASE']['user'] = (self.db_user_var.get() or '').strip()
            parser['DATABASE']['no_password'] = 'True' if no_password else 'False'
            parser['DATABASE']['password'] = encrypted_password

            with open(config_path, 'w', encoding='utf-8') as f:
                parser.write(f)

            print(f"✅ Configuração salva em: {config_path} (senha criptografada)")
            messagebox.showinfo("Configuração", "✅ Configuração do MySQL salva com sucesso.\n🔒 Senha criptografada.")
        except Exception as e:
            print(f"❌ Erro ao salvar arconfig.cfg: {e}")
            messagebox.showerror("Erro", f"❌ Falha ao salvar configuração:\n{e}")

    def test_db_connection(self, show_dialog: bool) -> bool:
        try:
            import pymysql

            host = (self.db_host_var.get() or 'localhost').strip()
            port_str = (self.db_port_var.get() or '3306').strip()
            user = (self.db_user_var.get() or '').strip()
            database = (self.db_name_var.get() or '').strip()
            password = '' if self.db_no_password_var.get() else (self.db_password_var.get() or '')

            port = int(port_str) if port_str.isdigit() else 3306

            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database,
                connect_timeout=3,
                read_timeout=3,
                write_timeout=3,
                charset='utf8mb4',
            )
            try:
                with conn.cursor() as cursor:
                    cursor.execute('SELECT 1')
                    cursor.fetchone()
            finally:
                conn.close()

            print("Conexão com MySQL: OK")
            self.status_label.config(
                text=f"✅ MySQL conectado. Servidor pronto!",
                foreground="#198754"
            )

            if show_dialog:
                messagebox.showinfo("Banco de Dados", "✅ Conexão com MySQL: OK")
            return True
        except Exception as e:
            print(f"Conexao com MySQL: FALHOU - {e}")
            self.status_label.config(
                text="[ERRO] Erro: nao foi possivel conectar ao MySQL",
                foreground="#dc3545"
            )
            if show_dialog:
                messagebox.showerror(
                    "Erro de Banco de Dados",
                    "[ERRO] Nao foi possivel conectar ao MySQL.\n\n"
                    "Verifique Host/IP, Porta, Banco, Usuario e Senha\ne se o MySQL esta em execucao.",
                )
            return False

    def apply_and_start(self):
        self.save_db_config()
        if self.test_db_connection(show_dialog=True):
            self.start_server_if_needed(recreate_app=True)

    def _start_blacklist_scheduler(self):
        """Inicia thread para atualizar blacklist a cada 24h"""
        if self.scheduler_thread and self.scheduler_thread.is_alive():
            return

        def scheduler_loop():
            print("[SEGURANCA] Agendador de seguranca iniciado (Atualizacao diaria da Blacklist)")
            while True:
                try:
                    # Importação tardia para evitar problemas de contexto
                    from app.security import update_blacklist
                    # Cria um novo contexto de app para a thread
                    with self.app.app_context():
                        update_blacklist()
                except Exception as e:
                    print(f"❌ Erro no agendador de blacklist: {e}")
                
                # Espera 24 horas (86400 segundos)
                time.sleep(86400)

        self.scheduler_thread = threading.Thread(target=scheduler_loop, daemon=True)
        self.scheduler_thread.start()

    def start_server_if_needed(self, recreate_app: bool = False):
        if self.server_thread and self.server_thread.is_alive():
            print("[AVISO] Servidor ja esta em execucao.")
            return

        if recreate_app:
            # Recriar app para aplicar a configuração salva no arconfig.cfg
            self.app = create_app()
        
        # Atualizar status
        self.status_label.config(
            text=f"🚀 Servidor iniciado com sucesso!",
            foreground="#198754"
        )

        self.server_thread = threading.Thread(target=self.run_server)
        self.server_thread.daemon = True
        self.server_thread.start()

        # Iniciar agendador de segurança
        self._start_blacklist_scheduler()

    def stop_server(self):
        server = self._wsgi_server
        if server is None:
            return

        try:
            print("🛑 Encerrando servidor...")
            server.close()
            self.status_label.config(
                text=f"⏹️ Servidor encerrado",
                foreground="#dc3545"
            )
        except Exception as e:
            print(f"❌ Falha ao encerrar servidor: {e}")
        finally:
            self._wsgi_server = None

    def is_auto_start_enabled(self):
        """Verifica se o auto-start está habilitado no Windows"""
        try:
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            app_name = "MadereiraSerralheria"
            
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                key_path,
                0,
                winreg.KEY_QUERY_VALUE
            )
            
            try:
                winreg.QueryValueEx(key, app_name)
                winreg.CloseKey(key)
                return True
            except FileNotFoundError:
                winreg.CloseKey(key)
                return False
                
        except Exception as e:
            print(f"⚠️  Erro ao verificar auto-start: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def toggle_auto_start(self):
        """Alterna o estado do auto-start baseado no checkbox"""
        if self.auto_start_var.get():
            self.register_auto_start()
        else:
            self.unregister_auto_start()
    
    def register_auto_start(self):
        """Registra o aplicativo para iniciar automaticamente com o Windows"""
        try:
            # Obter caminho do executável atual
            if getattr(sys, 'frozen', False):
                # Se for um executável compilado com PyInstaller
                app_path = sys.executable
            else:
                # Se estiver rodando como script Python
                python_path = sys.executable
                script_path = os.path.abspath(__file__)
                app_path = f'"{python_path}" "{script_path}"'
            
            # Chave do registro para auto-start
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            app_name = "MadereiraSerralheria"
            
            # Abrir/criar a chave no registro
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                key_path,
                0,
                winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE
            )
            
            # Verificar se já está registrado
            try:
                existing_value = winreg.QueryValueEx(key, app_name)[0]
                if existing_value == app_path:
                    print("[OK] Auto-start ja esta configurado")
                    winreg.CloseKey(key)
                    return
            except FileNotFoundError:
                pass  # Não existe ainda, vamos criar
            
            # Registrar o aplicativo
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, app_path)
            winreg.CloseKey(key)
            print("[OK] Auto-start configurado com sucesso!")
            
        except Exception as e:
            print(f"[AVISO] Nao foi possivel configurar auto-start: {e}")
            import traceback
            traceback.print_exc()
    
    def unregister_auto_start(self):
        """Remove o aplicativo do auto-start do Windows"""
        try:
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            app_name = "MadereiraSerralheria"
            
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                key_path,
                0,
                winreg.KEY_SET_VALUE
            )
            
            try:
                winreg.DeleteValue(key, app_name)
                print("[OK] Auto-start removido com sucesso!")
            except FileNotFoundError:
                print("[AVISO] Auto-start ja estava desativado")
            
            winreg.CloseKey(key)
            
        except Exception as e:
            print(f"⚠️  Erro ao remover auto-start: {e}")
            import traceback
            traceback.print_exc()

    def create_tray_icon(self):
        # Tentar carregar o ícone do arquivo
        resources_dir = self._resources_dir()
        icon_path = os.path.join(resources_dir, 'app', 'static', 'favicon.ico')
        image = None
        
        if os.path.exists(icon_path):
            try:
                image = Image.open(icon_path)
            except Exception as e:
                print(f"Erro ao carregar imagem para tray: {e}")
                import traceback
                traceback.print_exc()
        
        # Fallback: Criar um ícone simples programaticamente se falhar
        if image is None:
            width = 64
            height = 64
            color1 = "orange"
            color2 = "brown"
            
            image = Image.new('RGB', (width, height), color1)
            dc = ImageDraw.Draw(image)
            dc.rectangle((width // 2, 0, width, height // 2), fill=color2)
            dc.rectangle((0, height // 2, width // 2, height), fill=color2)
        
        menu = (pystray.MenuItem('Abrir', self.show_window), pystray.MenuItem('Sair', self.quit_app))
        self.icon = pystray.Icon("name", image, "Servidor Madereira", menu)

    def run_server(self):
        # use_reloader=False é necessário para rodar em thread
        try:
            host = self._server_host()
            port = self._server_port()
            threads = self._server_threads()

            # Para acesso externo, a porta precisa estar liberada no firewall.
            self._ensure_windows_firewall_rule(port)

            print("🚀 Iniciando servidor (Waitress/WSGI)...")
            print(f"🌐 Acesse: http://localhost:{port} ou http://<IP-DA-REDE>:{port}")
            print(f"⚙️  Threads do servidor: {threads}")

            try:
                from waitress.server import create_server

                self._wsgi_server = create_server(
                    self.app,
                    host=host,
                    port=port,
                    threads=threads,
                    # Tempo máximo de inatividade por conexão (sem SSE, 20s é suficiente)
                    channel_timeout=20,
                    # Limita conexões simultâneas para proteger os E-cores
                    connection_limit=200,
                    # Tamanho do recv buffer — 16KB é melhor para payloads de formulários
                    recv_bytes=16384,
                )
                self._wsgi_server.run()
            except Exception as e:
                print(f"⚠️  Falha ao iniciar Waitress ({e}). Caindo para servidor do Flask (dev).")
                # IMPORTANTE: debug=False para produção/segurança
                self.app.run(debug=False, host=host, port=port, use_reloader=False) 
        except Exception as e:
            print(f"❌ Erro no servidor: {e}")
            import traceback
            traceback.print_exc()

    def hide_window(self):
        self.root.withdraw()
        if self.icon:
            threading.Thread(target=self.icon.run, daemon=True).start()

    def show_window(self, icon=None, item=None):
        if self.icon:
            self.icon.stop()
        self.root.after(0, self.root.deiconify)

    def quit_app(self, icon=None, item=None):
        """Encerra a aplicação com confirmação"""
        if self.server_thread and self.server_thread.is_alive():
            result = messagebox.askyesno(
                "Confirmar Encerramento",
                "[PARADA] O servidor esta em execucao.\n\nDeseja realmente encerrar?",
                icon='warning'
            )
            if not result:
                return
        
        if self.icon:
            self.icon.stop()
        self.stop_server()
        self.root.destroy()
        sys.exit()

if __name__ == '__main__':
    try:
        app = create_app()
        root = tk.Tk()
        gui = ServerGUI(root, app)
        root.mainloop()
    except Exception as e:
        import traceback
        runtime_dir = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
        error_path = os.path.join(runtime_dir, "error_log.txt")
        with open(error_path, "w", encoding="utf-8") as f:
            f.write(f"❌ Erro fatal: {e}\n")
            traceback.print_exc(file=f)
        # Tentar mostrar erro em janela se possível
        try:
            messagebox.showerror("Erro Fatal", f"❌ Ocorreu um erro:\n{e}")
        except:
            pass
