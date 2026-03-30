"""
Servicio de Google Drive - Operaciones y manejo de API
"""
import os
import functools
import random
import time
import logging
from typing import Optional, List, Dict, Tuple
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)

SCOPES = ['https://www.googleapis.com/auth/drive']


class DriveAPIError(Exception):
    """Excepción personalizada para errores de Drive API"""
    pass


def drive_api_retry(max_retries: int = 3, base_delay: float = 2.0):
    """Decorador para reintentos automáticos con backoff exponencial"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except HttpError as e:
                    is_irrecoverable = e.resp.status in [400, 401, 403, 404]
                    if is_irrecoverable or attempt == max_retries - 1:
                        logger.error(f"Error irrecuperable en {func.__name__}: {e}")
                        raise DriveAPIError(f"Error de Drive API: {e}") from e

                    jitter = random.uniform(0, 1)
                    delay = (base_delay ** attempt) + jitter
                    logger.warning(f"Intento {attempt + 1} fallido en {func.__name__}. Reintentando en {delay:.2f}s...")
                    time.sleep(delay)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise
                    jitter = random.uniform(0, 1)
                    delay = (base_delay ** attempt) + jitter
                    logger.warning(f"Error en {func.__name__}: {e}. Reintentando en {delay:.2f}s...")
                    time.sleep(delay)
        return wrapper
    return decorator


class DriveService:
    """Servicio centralizado para operaciones de Google Drive"""

    def __init__(self, credentials_file: str = 'credentials.json', token_file: str = 'token.json'):
        self.service = None
        self.credentials_file = credentials_file
        self.token_file = token_file
        self._folder_cache: Dict[str, str] = {}
        self._file_cache: Dict[str, Dict] = {}

    def authenticate(self) -> bool:
        """Autentica con Google Drive API"""
        try:
            creds = None
            if os.path.exists(self.token_file):
                creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)

            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
                with open(self.token_file, 'w') as f:
                    f.write(creds.to_json())
            elif not creds or not creds.valid:
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)
                with open(self.token_file, 'w') as f:
                    f.write(creds.to_json())

            self.service = build('drive', 'v3', credentials=creds)
            logger.info("✅ Autenticación exitosa con Google Drive")
            return True
        except Exception as e:
            logger.error(f"❌ Error de autenticación: {e}")
            return False

    @drive_api_retry(max_retries=3, base_delay=2)
    def list_files_in_folder(self, folder_id: str, query_filter: str = "") -> List[Dict]:
        """Lista archivos en una carpeta"""
        try:
            query = f"'{folder_id}' in parents and trashed=false"
            if query_filter:
                query += f" and {query_filter}"

            results = self.service.files().list(
                q=query,
                fields="files(id, name, mimeType, size, createdTime, modifiedTime)",
                pageSize=100
            ).execute()

            return results.get('files', [])
        except Exception as e:
            logger.error(f"Error listando archivos: {e}")
            raise

    @drive_api_retry(max_retries=3, base_delay=2)
    def list_folders(self, parent_id: str = "root") -> List[Dict]:
        """Lista carpetas bajo un padre"""
        try:
            query = f"'{parent_id}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false"
            results = self.service.files().list(
                q=query,
                fields="files(id, name)",
                pageSize=100
            ).execute()

            folders = results.get('files', [])
            for folder in folders:
                self._folder_cache[folder['name']] = folder['id']
            return folders
        except Exception as e:
            logger.error(f"Error listando carpetas: {e}")
            raise

    @drive_api_retry(max_retries=3, base_delay=2)
    def create_folder(self, folder_name: str, parent_id: str = "root") -> Optional[str]:
        """Crea una carpeta (o retorna ID si ya existe)"""
        try:
            # Verificar si ya existe
            escaped = folder_name.replace("\\", "\\\\").replace("'", "\\'")
            query = f"name='{escaped}' and mimeType='application/vnd.google-apps.folder' and '{parent_id}' in parents and trashed=false"
            results = self.service.files().list(q=query, fields="files(id)").execute()

            if results.get('files'):
                folder_id = results['files'][0]['id']
                self._folder_cache[folder_name] = folder_id
                return folder_id

            # Crear nueva carpeta
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder',
                'parents': [parent_id]
            }
            folder = self.service.files().create(body=file_metadata, fields='id').execute()
            folder_id = folder.get('id')
            self._folder_cache[folder_name] = folder_id
            logger.info(f"📁 Carpeta creada: {folder_name}")
            return folder_id
        except Exception as e:
            logger.error(f"Error creando carpeta {folder_name}: {e}")
            raise

    @drive_api_retry(max_retries=3, base_delay=2)
    def move_file(self, file_id: str, destination_folder_id: str, current_parent_id: str = "root") -> bool:
        """Mueve un archivo a otra carpeta"""
        try:
            self.service.files().update(
                fileId=file_id,
                addParents=destination_folder_id,
                removeParents=current_parent_id,
                fields='id'
            ).execute()
            logger.info(f"✅ Archivo movido a {destination_folder_id}")
            return True
        except Exception as e:
            logger.error(f"Error moviendo archivo: {e}")
            raise

    @drive_api_retry(max_retries=3, base_delay=2)
    def rename_file(self, file_id: str, new_name: str) -> bool:
        """Renombra un archivo"""
        try:
            self.service.files().update(
                fileId=file_id,
                body={'name': new_name},
                fields='id'
            ).execute()
            logger.info(f"✏️ Archivo renombrado a: {new_name}")
            return True
        except Exception as e:
            logger.error(f"Error renombrando archivo: {e}")
            raise

    @drive_api_retry(max_retries=3, base_delay=2)
    def delete_file(self, file_id: str) -> bool:
        """Envía archivo a papelera"""
        try:
            self.service.files().trash(fileId=file_id).execute()
            logger.info(f"🗑️ Archivo movido a papelera")
            return True
        except Exception as e:
            logger.error(f"Error eliminando archivo: {e}")
            raise

    @drive_api_retry(max_retries=2, base_delay=3)
    def get_file_content(self, file_id: str, max_size_bytes: int = 33554432) -> Optional[bytes]:
        """Descarga contenido de un archivo"""
        try:
            request = self.service.files().get_media(fileId=file_id)
            content = request.execute()

            if len(content) > max_size_bytes:
                logger.warning(f"Archivo muy grande: {len(content)} bytes")
                return None

            return content
        except Exception as e:
            logger.error(f"Error descargando archivo: {e}")
            return None

    def get_folder_path(self, file_id: str) -> str:
        """Obtiene ruta completa de una carpeta"""
        try:
            file = self.service.files().get(fileId=file_id, fields='parents, name').execute()
            name = file.get('name', '')
            parents = file.get('parents', [])

            if not parents or parents[0] == 'root':
                return name

            parent_path = self.get_folder_path(parents[0])
            return f"{parent_path}/{name}" if parent_path else name
        except Exception as e:
            logger.error(f"Error obteniendo ruta: {e}")
            return ""

    def clear_cache(self):
        """Limpia caché de carpetas"""
        self._folder_cache.clear()
        self._file_cache.clear()
        logger.info("🧹 Caché limpiado")
