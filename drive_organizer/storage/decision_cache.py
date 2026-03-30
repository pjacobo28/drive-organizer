"""
Caché de Decisiones - Evita reprocesar archivos similares
"""
import json
import logging
from typing import Optional, Dict
from datetime import datetime, timedelta
from collections import OrderedDict

logger = logging.getLogger(__name__)


class DecisionCache:
    """Caché en memoria de decisiones recientes"""

    def __init__(self, max_size: int = 500, ttl_minutes: int = 60):
        self.max_size = max_size
        self.ttl = timedelta(minutes=ttl_minutes)
        self.cache: OrderedDict[str, Dict] = OrderedDict()

    def get(self, file_key: str) -> Optional[Dict]:
        """Obtiene una decisión en caché si existe y es válida"""
        if file_key not in self.cache:
            return None

        cached = self.cache[file_key]
        if datetime.now() > cached['expires_at']:
            del self.cache[file_key]
            logger.debug(f"Caché expirado para: {file_key}")
            return None

        logger.info(f"✅ Decisión encontrada en caché: {file_key}")
        return cached['decision']

    def set(self, file_key: str, decision: Dict, confidence: int = 0):
        """Almacena una decisión en caché"""
        if len(self.cache) >= self.max_size:
            # Eliminar la entrada más antigua (FIFO)
            oldest_key = next(iter(self.cache))
            del self.cache[oldest_key]
            logger.debug(f"Caché lleno, eliminando: {oldest_key}")

        self.cache[file_key] = {
            'decision': decision,
            'confidence': confidence,
            'created_at': datetime.now(),
            'expires_at': datetime.now() + self.ttl
        }
        logger.debug(f"Decisión cacheada: {file_key} (confianza: {confidence}%)")

    def invalidate(self, pattern: str = None):
        """Invalida caché (opcionalmente por patrón)"""
        if pattern is None:
            self.cache.clear()
            logger.info("🧹 Caché completamente limpiado")
        else:
            keys_to_delete = [k for k in self.cache.keys() if pattern in k]
            for key in keys_to_delete:
                del self.cache[key]
            logger.info(f"🧹 Caché limpiado para patrón: {pattern}")

    def get_stats(self) -> Dict:
        """Obtiene estadísticas de caché"""
        valid_entries = sum(1 for e in self.cache.values() if datetime.now() <= e['expires_at'])
        return {
            'total_entries': len(self.cache),
            'valid_entries': valid_entries,
            'expired_entries': len(self.cache) - valid_entries,
            'capacity': f"{len(self.cache)}/{self.max_size}"
        }

    def cleanup(self):
        """Elimina entradas expiradas"""
        expired_keys = [
            k for k, v in self.cache.items()
            if datetime.now() > v['expires_at']
        ]
        for key in expired_keys:
            del self.cache[key]

        if expired_keys:
            logger.info(f"🧹 {len(expired_keys)} entradas expiradas eliminadas")
