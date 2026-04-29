import io
import logging
import os
import pickle

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload

SCOPES = [
    'https://www.googleapis.com/auth/drive.file',
    'https://www.googleapis.com/auth/drive.readonly',
]


def _find_existing_path(file_name: str) -> str:
    root_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(root_dir, file_name),
        os.path.join(root_dir, 'config', file_name),
    ]
    for candidate in candidates:
        if os.path.exists(candidate):
            return candidate
    return candidates[-1]


class GoogleDriveService:
    @staticmethod
    def get_service():
        creds = None
        token_path = _find_existing_path('token.pickle')
        credentials_path = _find_existing_path('credentials.json')

        if os.path.exists(token_path):
            with open(token_path, 'rb') as token_file:
                creds = pickle.load(token_file)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as exc:
                    logging.error(f'Erro ao atualizar token do Google Drive: {exc}')
                    creds = None

            if not creds:
                if not os.path.exists(credentials_path):
                    logging.warning('Arquivo credentials.json nao encontrado. Update via Google Drive desabilitado.')
                    return None

                try:
                    flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
                    creds = flow.run_local_server(port=0)
                except Exception as exc:
                    logging.error(f'Erro no fluxo de autenticacao do Google Drive: {exc}')
                    return None

            try:
                os.makedirs(os.path.dirname(token_path), exist_ok=True)
                with open(token_path, 'wb') as token_file:
                    pickle.dump(creds, token_file)
            except Exception as exc:
                logging.error(f'Erro ao salvar token do Google Drive: {exc}')

        try:
            return build('drive', 'v3', credentials=creds)
        except Exception as exc:
            logging.error(f'Erro ao construir servico Drive: {exc}')
            return None

    @staticmethod
    def search_files(query):
        service = GoogleDriveService.get_service()
        if not service:
            return []

        try:
            response = service.files().list(
                q=query,
                pageSize=10,
                fields='nextPageToken, files(id, name, createdTime, modifiedTime, size, version)',
            ).execute()
            return response.get('files', [])
        except Exception as exc:
            logging.error(f'Erro ao pesquisar arquivos no Google Drive: {exc}')
            return []

    @staticmethod
    def download_file(file_id, destination_path):
        service = GoogleDriveService.get_service()
        if not service:
            return False

        try:
            request = service.files().get_media(fileId=file_id)
            with io.FileIO(destination_path, 'wb') as file_handle:
                downloader = MediaIoBaseDownload(file_handle, request)
                done = False
                while not done:
                    _, done = downloader.next_chunk()
            return True
        except Exception as exc:
            logging.error(f'Erro ao baixar arquivo do Google Drive: {exc}')
            return False

    @staticmethod
    def upload_file(file_path, folder_id=None):
        service = GoogleDriveService.get_service()
        if not service:
            return None

        if not os.path.exists(file_path):
            logging.error(f'Arquivo nao encontrado para upload: {file_path}')
            return None

        metadata = {'name': os.path.basename(file_path)}
        if folder_id:
            metadata['parents'] = [folder_id]

        media = MediaFileUpload(file_path, resumable=True)
        try:
            response = service.files().create(body=metadata, media_body=media, fields='id').execute()
            return response.get('id')
        except Exception as exc:
            logging.error(f'Erro ao enviar arquivo ao Google Drive: {exc}')
            return None