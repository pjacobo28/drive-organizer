"""
Cargador de Configuración - Gestiona config.json
"""
import json
import logging
from typing import Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class ConfigLoader:
    """Carga y gestiona la configuración de la aplicación"""

    def __init__(self, config_file: str = "config.json"):
        self.config_file = Path(config_file)
        self.config: Dict[str, Any] = {}
        self.load()

    def load(self) -> bool:
        """Carga configuración desde archivo JSON"""
        try:
            if not self.config_file.exists():
                logger.warning(f"⚠️ Archivo de config no encontrado: {self.config_file}")
                self.config = {}
                return False

            with open(self.config_file, 'r', encoding='utf-8') as f:
                self.config = json.load(f)

            logger.info(f"✅ Configuración cargada: {self.config_file}")
            return True
        except json.JSONDecodeError as e:
            logger.error(f"❌ Error parseando JSON: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Error cargando config: {e}")
            return False

    def get(self, key: str, default: Any = None) -> Any:
        """Obtiene valor de config con notación de puntos (ej: 'drive.inbox_folder_id')"""
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default

        return value

    def set(self, key: str, value: Any):
        """Establece valor en config (notación de puntos)"""
        keys = key.split('.')
        current = self.config

        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]

        current[keys[-1]] = value
        logger.debug(f"Config actualizado: {key} = {value}")

    def save(self) -> bool:
        """Guarda configuración a archivo"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            logger.info(f"✅ Configuración guardada: {self.config_file}")
            return True
        except Exception as e:
            logger.error(f"❌ Error guardando config: {e}")
            return False

    def get_all(self) -> Dict[str, Any]:
        """Retorna toda la configuración"""
        return self.config

    def validate(self) -> bool:
        """Valida que la configuración tenga valores requeridos"""
        required_keys = [
            'drive.inbox_folder_id',
            'drive.cases_folder',
            'ai.ollama_model',
            'limits.max_file_size_bytes'
        ]

        missing = []
        for key in required_keys:
            if self.get(key) is None:
                missing.append(key)

        if missing:
            logger.warning(f"⚠️ Claves de config faltantes: {missing}")
            return False

        logger.info("✅ Configuración validada correctamente")
        return True
