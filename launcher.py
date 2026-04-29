"""Launcher com Auto-Update via Google Drive
- Verifica atualizações no Google Drive
- Baixa e aplica atualizações automaticamente
- Inicia o sistema principal
"""
import os
import sys
import json
import time
import subprocess
import threading
import tkinter as tk
from tkinter import messagebox, ttk

# Adiciona o diretório atual ao path para importar módulos do app
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.append(ROOT)

try:
    from drive_utils import GoogleDriveService
except ImportError:
    GoogleDriveService = None

VERSION_FILE = os.path.join(ROOT, 'version.json')
UPDATE_CONFIG_FILE = 'madereira_update_info.json' # Nome do arquivo no Drive

def get_local_version():
    if os.path.exists(VERSION_FILE):
        try:
            with open(VERSION_FILE, 'r') as f:
                data = json.load(f)
                return data.get('version', '0.0.0')
        except:
            pass
    return '0.0.0'

def save_local_version(version):
    data = {'version': version, 'channel': 'stable'}
    with open(VERSION_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def compare_versions(v1, v2):
    """Retorna True se v1 > v2"""
    def normalize(v):
        return [int(x) for x in v.split(".")]
    try:
        return normalize(v1) > normalize(v2)
    except:
        return v1 > v2

class LauncherApp:
    def __init__(self, root):
        self.root = root
        self.root.title('Launcher - Madereira System')
        self.root.geometry('450x250')
        self.root.resizable(False, False)
        
        # Estilo
        style = ttk.Style()
        style.configure('TButton', font=('Segoe UI', 10))
        style.configure('TLabel', font=('Segoe UI', 10))
        style.configure('Header.TLabel', font=('Segoe UI', 14, 'bold'))
        
        # UI Elements
        self.header = ttk.Label(root, text='Sistema Madereira', style='Header.TLabel')
        self.header.pack(pady=15)
        
        self.status_label = ttk.Label(root, text='Verificando atualizações...', foreground='blue')
        self.status_label.pack(pady=5)
        
        self.progress = ttk.Progressbar(root, orient='horizontal', length=300, mode='determinate')
        self.progress.pack(pady=10)
        
        self.btn_launch = ttk.Button(root, text='Iniciar Sistema', command=self.launch_app, state='disabled')
        self.btn_launch.pack(pady=10)
        
        self.version_label = ttk.Label(root, text=f'Versão Local: {get_local_version()}', font=('Segoe UI', 8))
        self.version_label.pack(side='bottom', pady=5)

        # Iniciar verificação em thread
        if GoogleDriveService:
            threading.Thread(target=self.check_updates, daemon=True).start()
        else:
            self.status_label.config(text='Erro: Módulo Google Drive não encontrado.')
            self.btn_launch.config(state='normal')

    def check_updates(self):
        try:
            self.update_status("Conectando ao Google Drive...")
            # service = GoogleDriveService() # Não precisa instanciar se for estático, mas ok
            
            # 1. Procurar arquivo de info de atualização
            query = f"name = '{UPDATE_CONFIG_FILE}' and trashed = false"
            files = GoogleDriveService.search_files(query)
            
            if not files:
                self.update_status("Sistema atualizado.")
                self.enable_launch()
                return

            # Pegar o arquivo mais recente
            remote_info_file = files[0]
            
            # Baixar o json temporariamente
            temp_json = os.path.join(ROOT, 'temp_update_info.json')
            if GoogleDriveService.download_file(remote_info_file['id'], temp_json):
                with open(temp_json, 'r') as f:
                    remote_data = json.load(f)
                
                try:
                    os.remove(temp_json)
                except:
                    pass
                
                remote_version = remote_data.get('version', '0.0.0')
                local_version = get_local_version()
                
                if compare_versions(remote_version, local_version):
                    self.update_status(f"Nova versão encontrada: {remote_version}")
                    if messagebox.askyesno("Atualização", f"Nova versão {remote_version} disponível. Deseja atualizar agora?"):
                        self.do_update(remote_data)
                    else:
                        self.enable_launch()
                else:
                    self.update_status("Sistema atualizado.")
                    self.enable_launch()
            else:
                self.update_status("Erro ao verificar versão.")
                self.enable_launch()

        except Exception as e:
            print(f"Erro no update: {e}")
            self.update_status("Erro na verificação. Iniciando offline...")
            self.enable_launch()

    def do_update(self, remote_data):
        file_id = remote_data.get('file_id')
        file_name = remote_data.get('file_name', 'MadereiraSystem.exe')
        
        if not file_id:
            self.update_status("Erro: ID do arquivo não encontrado.")
            self.enable_launch()
            return

        self.update_status(f"Baixando {file_name}...")
        self.progress['mode'] = 'indeterminate'
        self.progress.start()
        
        temp_exe = os.path.join(ROOT, file_name + '.new')
        
        if GoogleDriveService.download_file(file_id, temp_exe):
            self.progress.stop()
            self.progress['mode'] = 'determinate'
            self.progress['value'] = 100
            
            self.update_status("Instalando atualização...")
            
            # Script bat para substituir o arquivo em uso (se fosse o próprio launcher, mas aqui é o app alvo)
            # Se o launcher estiver separado do app, podemos substituir direto.
            # Assumindo que MadereiraSystem.exe é o alvo.
            
            target_exe = os.path.join(ROOT, file_name)
            backup_exe = os.path.join(ROOT, file_name + '.bak')
            
            try:
                if os.path.exists(target_exe):
                    if os.path.exists(backup_exe):
                        os.remove(backup_exe)
                    os.rename(target_exe, backup_exe)
                
                os.rename(temp_exe, target_exe)
                save_local_version(remote_data.get('version'))
                
                messagebox.showinfo("Sucesso", "Atualização concluída com sucesso!")
                self.version_label.config(text=f"Versão Local: {remote_data.get('version')}")
                self.enable_launch()
                
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao substituir arquivos: {e}")
                # Tentar reverter
                if os.path.exists(backup_exe) and not os.path.exists(target_exe):
                    os.rename(backup_exe, target_exe)
                self.enable_launch()
        else:
            self.update_status("Falha no download.")
            self.enable_launch()

    def update_status(self, text):
        self.status_label.config(text=text)
        self.root.update()

    def enable_launch(self):
        self.btn_launch.config(state='normal')
        self.progress.stop()
        self.progress['value'] = 0

    def launch_app(self):
        exe_path = os.path.join(ROOT, 'MadereiraSystem.exe')
        try:
            if os.path.exists(exe_path):
                subprocess.Popen([exe_path])
            else:
                # Fallback para desenvolvimento
                python = sys.executable or 'python'
                subprocess.Popen([python, os.path.join(ROOT, 'run.py')])
            self.root.destroy()
        except Exception as e:
            messagebox.showerror('Erro', f'Falha ao iniciar o aplicativo:\n{e}')

def main():
    root = tk.Tk()
    app = LauncherApp(root)
    root.mainloop()

if __name__ == '__main__':
    main()
