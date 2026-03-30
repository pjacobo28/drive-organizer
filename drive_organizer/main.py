"""
Drive Organizer v2.0 - Sistema Inteligente de Organización
"""
import os
import sys
import time
import logging
import threading
from pathlib import Path
from typing import List, Optional, Dict

# Imports de módulos propios
from core.drive_service import DriveService, DriveAPIError
from core.matcher import FuzzyMatcher
from core.ai_analyzer import OllamaAnalyzer
from storage.history_manager import HistoryManager
from storage.decision_cache import DecisionCache
from reporting.reporter import Reporter
from utils.logger import setup_logger
from utils.config_loader import ConfigLoader

# Configurar logging
logger = setup_logger('DriveOrganizer', log_file='drive_organizer.log')


class DriveOrganizerAgent:
    """Agente principal de organización de Google Drive"""

    def __init__(self, config_file: str = "config.json"):
        """Inicializa el agente"""
        self.config = ConfigLoader(config_file)
        if not self.config.validate():
            logger.error("Configuración inválida. Abortando...")
            raise ValueError("Configuración inválida")

        self.drive = DriveService()
        self.matcher = FuzzyMatcher(threshold=0.70)
        self.ai = OllamaAnalyzer(
            model=self.config.get('ai.ollama_model', 'llama3.2'),
            timeout=self.config.get('ai.timeout_seconds', 30)
        )
        self.history = HistoryManager()
        self.cache = DecisionCache(
            max_size=self.config.get('limits.max_ignored_files', 500),
            ttl_minutes=60
        )
        self.reporter = Reporter(
            export_dir=self.config.get('reporting.export_directory', './reports')
        )

        self.running = False
        self.stats = {
            'processed': 0,
            'successful': 0,
            'failed': 0,
            'skipped': 0,
            'ignored': 0
        }
        self.clients: List[str] = []
        self.inbox_folder_id = self.config.get('drive.inbox_folder_id', 'root')

    def initialize(self) -> bool:
        """Inicializa el agente - autenticación y setup"""
        logger.info("🚀 Inicializando Drive Organizer v2.0...")

        # Autenticar
        if not self.drive.authenticate():
            logger.error("❌ Error de autenticación con Google Drive")
            return False

        # Crear carpetas raíz
        self._setup_root_folders()

        # Cargar clientes
        self._load_clients()

        logger.info("✅ Inicialización completada")
        return True

    def _setup_root_folders(self):
        """Crea las carpetas raíz si no existen"""
        try:
            root_folders = self.config.get('drive.root_folders', [])
            for folder in root_folders:
                self.drive.create_folder(folder, self.inbox_folder_id)
            logger.info(f"✅ {len(root_folders)} carpetas raíz creadas/verificadas")
        except DriveAPIError as e:
            logger.error(f"Error creando carpetas raíz: {e}")

    def _load_clients(self):
        """Carga lista de clientes desde 'Casos Activos'"""
        try:
            cases_folder_name = self.config.get('drive.cases_folder', 'Casos Activos')

            # Buscar ID de la carpeta Casos Activos
            folders = self.drive.list_folders(self.inbox_folder_id)
            cases_folder_id = None
            for folder in folders:
                if folder['name'] == cases_folder_name:
                    cases_folder_id = folder['id']
                    break

            if not cases_folder_id:
                logger.warning(f"⚠️ Carpeta '{cases_folder_name}' no encontrada")
                return

            # Obtener subcarpetas (clientes)
            client_folders = self.drive.list_folders(cases_folder_id)
            self.clients = [f['name'] for f in client_folders]

            logger.info(f"✅ {len(self.clients)} clientes cargados: {', '.join(self.clients[:5])}...")
        except Exception as e:
            logger.error(f"Error cargando clientes: {e}")

    def start(self):
        """Inicia el agente en modo continuo"""
        self.running = True
        logger.info("▶️ Agente iniciado - monitoreando cada {} segundos".format(
            self.config.get('limits.processing_interval_seconds', 30)
        ))

        try:
            while self.running:
                self._process_inbox()
                time.sleep(self.config.get('limits.processing_interval_seconds', 30))
        except KeyboardInterrupt:
            logger.info("⏹️ Agente detenido (Ctrl+C)")
            self._print_final_stats()

    def stop(self):
        """Detiene el agente"""
        self.running = False
        logger.info("Deteniendo agente...")

    def _process_inbox(self):
        """Procesa archivos en la bandeja de entrada"""
        try:
            files = self.drive.list_files_in_folder(
                self.inbox_folder_id,
                query_filter="mimeType != 'application/vnd.google-apps.folder'"
            )

            if not files:
                return

            logger.info(f"📂 Encontrados {len(files)} archivos para procesar")

            for file in files:
                try:
                    self._process_file(file)
                except Exception as e:
                    logger.error(f"Error procesando {file['name']}: {e}")
                    self.stats['failed'] += 1

            # Estadísticas cada 100 archivos
            total_processed = self.stats['processed'] + self.stats['skipped'] + self.stats['failed']
            if total_processed % 10 == 0:
                self._print_stats()

        except DriveAPIError as e:
            logger.error(f"Error en ciclo principal: {e}")
            time.sleep(60)

    def _process_file(self, file: Dict):
        """Procesa un archivo individual"""
        file_id = file['id']
        filename = file['name']
        file_size = int(file.get('size', 0))

        logger.info(f"📄 Procesando: {filename} ({file_size / (1024*1024):.2f} MB)")

        # Verificar caché
        cache_result = self.cache.get(file_id)
        if cache_result:
            self._apply_decision(file, cache_result)
            self.stats['processed'] += 1
            return

        # Obtener decisión
        decision = self._get_classification_decision(file)

        # Cachear si tiene confianza alta
        if decision.get('confidence', 0) >= self.config.get('ai.auto_move_threshold', 85):
            self.cache.set(file_id, decision, decision.get('confidence', 0))

        # Aplicar decisión
        if decision.get('ask_user', False) or decision.get('confidence', 0) < 70:
            logger.warning(f"⚠️ Requiere revisión: {filename}")
            # Aquí iría el popup en versión UI
            self.stats['skipped'] += 1
        else:
            self._apply_decision(file, decision)
            self.stats['processed'] += 1

    def _get_classification_decision(self, file: Dict) -> Dict:
        """Obtiene la clasificación del archivo"""
        filename = file['name']
        file_id = file['id']

        # 1. Verificar reglas automáticas
        auto_decision = self._check_auto_rules(filename)
        if auto_decision:
            return auto_decision

        # 2. Matching fuzzy con clientes
        if self.clients:
            client, confidence = self.matcher.find_matching_client(filename, self.clients)
            if client and confidence >= 0.70:
                return {
                    'folder_path': f"Casos Activos/{client}",
                    'confidence': self.matcher.get_confidence_percentage(confidence),
                    'reason': f"Coincidencia con cliente: {client}",
                    'detected_adversaries': [],
                    'ask_user': False
                }

        # 3. Análisis con IA
        content = self._extract_file_content(file)
        decision = self.ai.analyze_file(
            filename,
            content,
            clients=self.clients,
            system_rules=self._get_system_rules()
        )

        # 4. Detección de adversarios
        if content and self.config.get('ai.enable_adversary_detection', True):
            adversaries = self.ai.detect_adversaries(content)
            decision['detected_adversaries'] = adversaries

        return decision

    def _check_auto_rules(self, filename: str) -> Optional[Dict]:
        """Verifica reglas automáticas"""
        rules = self.config.get('rules', [])
        extensions = self.config.get('extensions', {})

        file_ext = Path(filename).suffix.lower()

        # Verificar por extensión
        for rule_type, exts in extensions.items():
            if file_ext in exts:
                folder_map = {
                    'installers': 'Instaladores',
                    'archives': 'Archivos Zip y Comprimidos',
                    'multimedia': 'Multimedia y Audios',
                    'documents': 'pendientes de organiza o eliminar'
                }
                return {
                    'folder_path': folder_map.get(rule_type, 'pendientes de organiza o eliminar'),
                    'confidence': 100,
                    'reason': f"Regla automática por extensión: {file_ext}",
                    'detected_adversaries': [],
                    'ask_user': False
                }

        # Verificar por patrón personalizado
        for rule in rules:
            if 'pattern' in rule and self._match_pattern(filename, rule['pattern']):
                return {
                    'folder_path': rule.get('folder', 'pendientes de organiza o eliminar'),
                    'confidence': rule.get('confidence', 80),
                    'reason': f"Regla personalizada: {rule['pattern']}",
                    'detected_adversaries': [],
                    'ask_user': False
                }

        return None

    def _match_pattern(self, filename: str, pattern: str) -> bool:
        """Verifica si un archivo coincide con un patrón"""
        import fnmatch
        return fnmatch.fnmatch(filename.lower(), pattern.lower())

    def _extract_file_content(self, file: Dict) -> str:
        """Extrae contenido de texto de un archivo"""
        # Este es un placeholder - implementar con pymupdf para PDFs, etc.
        logger.debug(f"Extrayendo contenido de {file['name']}")
        return ""  # TODO: Implementar extracción real

    def _apply_decision(self, file: Dict, decision: Dict) -> bool:
        """Aplica la decisión de clasificación al archivo"""
        try:
            file_id = file['id']
            filename = file['name']
            folder_path = decision.get('folder_path', 'pendientes de organiza o eliminar')

            # Crear estructura de carpetas
            parts = [p.strip() for p in folder_path.strip('/').split('/') if p.strip()]
            current_parent = self.inbox_folder_id

            for part in parts:
                current_parent = self.drive.create_folder(part, current_parent)

            # Mover archivo
            self.drive.move_file(file_id, current_parent, self.inbox_folder_id)

            # Registrar en historial
            self.history.add_entry(
                action='move',
                file_id=file_id,
                filename=filename,
                source_folder='Inbox',
                destination_folder=folder_path,
                metadata={
                    'confidence': decision.get('confidence', 0),
                    'reason': decision.get('reason', '')
                }
            )
            self.history.update_status(file_id, 'success')

            logger.info(f"✅ {filename} → {folder_path}")
            self.stats['successful'] += 1
            return True

        except DriveAPIError as e:
            logger.error(f"Error aplicando decisión: {e}")
            self.stats['failed'] += 1
            return False

    def _get_system_rules(self) -> str:
        """Obtiene las reglas del sistema en formato texto"""
        return """
REGLAS DE ORGANIZACIÓN:
- Documentos antiguos o cerrados → Archivo Muerto
- Casos en curso, clientes activos → Casos Activos (por cliente)
- Leyes, códigos, reglamentos → leyes codigos y reglamentos
- Todo lo relacionado con Oficina51 → Oficina51
- Documentos personales → Personales
- Archivos dudosos → pendientes de organiza o eliminar
"""

    def _print_stats(self):
        """Imprime estadísticas actuales"""
        total = sum(self.stats.values())
        logger.info(f"""
📊 ESTADÍSTICAS:
  Procesados: {self.stats['processed']}
  Exitosos: {self.stats['successful']}
  Fallidos: {self.stats['failed']}
  Ignorados: {self.stats['ignored']}
  Total: {total}
""")

    def _print_final_stats(self):
        """Imprime estadísticas finales"""
        logger.info(f"""
╔════════════════════════════════════════════╗
║         ESTADÍSTICAS FINALES               ║
╠════════════════════════════════════════════╣
║ Procesados:     {self.stats['processed']:>27} ║
║ Exitosos:       {self.stats['successful']:>27} ║
║ Fallidos:       {self.stats['failed']:>27} ║
║ Ignorados:      {self.stats['ignored']:>27} ║
║ Pendientes:     {self.stats['skipped']:>27} ║
╚════════════════════════════════════════════╝
""")


def main():
    """Punto de entrada principal"""
    try:
        agent = DriveOrganizerAgent('config.json')
        if agent.initialize():
            agent.start()
    except Exception as e:
        logger.error(f"Error fatal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
