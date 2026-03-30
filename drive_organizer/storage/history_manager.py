"""
Gestor de Historial - Almacenamiento y undo de acciones
"""
import sqlite3
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class HistoryEntry:
    """Representa una acción en el historial"""
    id: int
    timestamp: str
    action: str  # "move", "rename", "delete"
    file_id: str
    filename: str
    source_folder: str
    destination_folder: str
    status: str  # "success", "pending", "failed"
    metadata: str  # JSON


class HistoryManager:
    """Gestiona historial de acciones con soporte para undo"""

    def __init__(self, db_path: str = "history.db"):
        self.db_path = db_path
        self._init_database()

    def _init_database(self):
        """Inicializa la base de datos SQLite"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        action TEXT NOT NULL,
                        file_id TEXT NOT NULL,
                        filename TEXT NOT NULL,
                        source_folder TEXT,
                        destination_folder TEXT,
                        status TEXT DEFAULT 'pending',
                        metadata TEXT,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_file_id ON history(file_id);
                """)
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_timestamp ON history(timestamp);
                """)
                conn.commit()
            logger.info("✅ Base de datos de historial inicializada")
        except Exception as e:
            logger.error(f"Error inicializando BD: {e}")
            raise

    def add_entry(
        self,
        action: str,
        file_id: str,
        filename: str,
        source_folder: str = None,
        destination_folder: str = None,
        metadata: Dict = None
    ) -> int:
        """Agrega una entrada al historial"""
        try:
            timestamp = datetime.now().isoformat()
            metadata_json = json.dumps(metadata or {})

            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO history
                    (timestamp, action, file_id, filename, source_folder, destination_folder, status, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    timestamp,
                    action,
                    file_id,
                    filename,
                    source_folder,
                    destination_folder,
                    'pending',
                    metadata_json
                ))
                conn.commit()
                entry_id = cursor.lastrowid

            logger.info(f"📝 Entrada añadida al historial: {action} - {filename}")
            return entry_id
        except Exception as e:
            logger.error(f"Error añadiendo entrada: {e}")
            raise

    def update_status(self, entry_id: int, status: str, metadata: Dict = None):
        """Actualiza el estado de una entrada"""
        try:
            metadata_json = json.dumps(metadata or {})
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE history
                    SET status = ?, metadata = ?
                    WHERE id = ?
                """, (status, metadata_json, entry_id))
                conn.commit()
            logger.info(f"✅ Entrada actualizada: {entry_id} → {status}")
        except Exception as e:
            logger.error(f"Error actualizando entrada: {e}")

    def get_recent_entries(self, limit: int = 50) -> List[HistoryEntry]:
        """Obtiene las entradas más recientes"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * FROM history
                    ORDER BY id DESC
                    LIMIT ?
                """, (limit,))

                entries = []
                for row in cursor.fetchall():
                    entries.append(HistoryEntry(
                        id=row['id'],
                        timestamp=row['timestamp'],
                        action=row['action'],
                        file_id=row['file_id'],
                        filename=row['filename'],
                        source_folder=row['source_folder'],
                        destination_folder=row['destination_folder'],
                        status=row['status'],
                        metadata=row['metadata']
                    ))
                return entries
        except Exception as e:
            logger.error(f"Error obteniendo historial: {e}")
            return []

    def get_last_successful_action(self) -> Optional[HistoryEntry]:
        """Obtiene la última acción exitosa (para undo)"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * FROM history
                    WHERE status = 'success'
                    ORDER BY id DESC
                    LIMIT 1
                """)

                row = cursor.fetchone()
                if row:
                    return HistoryEntry(
                        id=row['id'],
                        timestamp=row['timestamp'],
                        action=row['action'],
                        file_id=row['file_id'],
                        filename=row['filename'],
                        source_folder=row['source_folder'],
                        destination_folder=row['destination_folder'],
                        status=row['status'],
                        metadata=row['metadata']
                    )
                return None
        except Exception as e:
            logger.error(f"Error obteniendo última acción: {e}")
            return None

    def delete_old_entries(self, days: int = 30):
        """Elimina entradas antiguas para mantener BD limpia"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    DELETE FROM history
                    WHERE datetime(created_at) < datetime('now', '-' || ? || ' days')
                """, (days,))
                conn.commit()
                logger.info(f"🧹 Entradas antiguas eliminadas (>{days} días)")
        except Exception as e:
            logger.error(f"Error eliminando entradas antiguas: {e}")

    def get_statistics(self) -> Dict:
        """Obtiene estadísticas del historial"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # Total de acciones
                cursor.execute("SELECT COUNT(*) FROM history")
                total = cursor.fetchone()[0]

                # Acciones exitosas
                cursor.execute("SELECT COUNT(*) FROM history WHERE status = 'success'")
                successful = cursor.fetchone()[0]

                # Acciones fallidas
                cursor.execute("SELECT COUNT(*) FROM history WHERE status = 'failed'")
                failed = cursor.fetchone()[0]

                # Por tipo de acción
                cursor.execute("""
                    SELECT action, COUNT(*) as count
                    FROM history
                    GROUP BY action
                """)
                by_action = {row[0]: row[1] for row in cursor.fetchall()}

                return {
                    "total": total,
                    "successful": successful,
                    "failed": failed,
                    "by_action": by_action
                }
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas: {e}")
            return {}

    def clear_all(self):
        """Limpia todo el historial (uso con cuidado)"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM history")
                conn.commit()
            logger.warning("🧹 Historial completamente limpiado")
        except Exception as e:
            logger.error(f"Error limpiando historial: {e}")
