"""
Matching inteligente de nombres - Detecta clientes y similitudes
"""
import logging
from typing import List, Tuple, Optional
from difflib import SequenceMatcher
import re

logger = logging.getLogger(__name__)


class FuzzyMatcher:
    """Matching fuzzy para nombres de clientes y archivos"""

    def __init__(self, threshold: float = 0.70):
        self.threshold = threshold
        self.client_cache: dict[str, float] = {}

    def similarity_ratio(self, a: str, b: str) -> float:
        """Calcula similitud entre dos strings (0-1)"""
        a_clean = self._normalize(a)
        b_clean = self._normalize(b)
        return SequenceMatcher(None, a_clean, b_clean).ratio()

    def _normalize(self, text: str) -> str:
        """Normaliza texto para comparación"""
        text = text.lower().strip()
        text = re.sub(r'[^\w\s]', '', text)  # Remove special chars
        text = re.sub(r'\s+', ' ', text)     # Normalize spaces
        return text

    def find_matching_client(self, filename: str, available_clients: List[str]) -> Tuple[Optional[str], float]:
        """
        Encuentra el cliente más similar al nombre del archivo
        Retorna: (nombre_cliente, confianza)
        """
        if not available_clients:
            return None, 0.0

        best_match = None
        best_ratio = 0.0

        for client in available_clients:
            ratio = self.similarity_ratio(filename, client)
            if ratio > best_ratio:
                best_ratio = ratio
                best_match = client

        if best_ratio >= self.threshold:
            logger.info(f"✅ Cliente encontrado: {best_match} (confianza: {best_ratio*100:.1f}%)")
            return best_match, best_ratio
        else:
            logger.debug(f"❌ Sin cliente coincidente para {filename}")
            return None, best_ratio

    def find_multiple_matches(self, filename: str, available_clients: List[str], top_n: int = 3) -> List[Tuple[str, float]]:
        """Encuentra múltiples coincidencias ordenadas por confianza"""
        matches = []
        for client in available_clients:
            ratio = self.similarity_ratio(filename, client)
            if ratio >= self.threshold * 0.8:  # 80% del threshold
                matches.append((client, ratio))

        matches.sort(key=lambda x: x[1], reverse=True)
        return matches[:top_n]

    def extract_names_from_content(self, content: str, known_entities: List[str]) -> List[str]:
        """
        Extrae nombres conocidos del contenido
        Busca menciones de clientes y adversarios
        """
        found_names = []
        content_lower = content.lower()

        for entity in known_entities:
            entity_lower = self._normalize(entity)
            # Buscar palabra exacta o cercana
            if entity_lower in content_lower or self.similarity_ratio(content_lower, entity_lower) > 0.85:
                if entity not in found_names:
                    found_names.append(entity)

        return found_names

    def detect_adversary_patterns(self, content: str, keywords: List[str]) -> List[str]:
        """
        Detecta patrones que indican adversarios
        Ej: "demanda contra X" → X es adversario
        """
        adversaries = []
        patterns = [
            r'(?:contra|vs\.?|versus|demanda\s+contra)\s+([A-Za-záéíóúÁÉÍÓÚñÑ\s]+?)(?:\.|,|y)',
            r'(?:demandado|acusado|apelante|querellante)[\s:]+([A-Za-záéíóúÁÉÍÓÚñÑ\s]+?)(?:\.|,|y)',
            r'(?:parte\s+(?:contraria|demandada)|adversario)[\s:]+([A-Za-záéíóúÁÉÍÓÚñÑ\s]+?)(?:\.|,|y)',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                name = match.strip()
                if len(name) > 2 and name not in adversaries:
                    adversaries.append(name)

        return adversaries

    def get_confidence_percentage(self, ratio: float) -> int:
        """Convierte ratio (0-1) a porcentaje (0-100)"""
        return int(ratio * 100)
