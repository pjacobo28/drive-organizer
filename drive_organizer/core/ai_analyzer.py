"""
Analizador de IA - Ollama integrado para análisis inteligente
"""
import json
import logging
from typing import Optional, Dict, List
import ollama
import time

# Soporte PDF (opcional)
try:
    from pypdf import PdfReader
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

logger = logging.getLogger(__name__)


class OllamaAnalyzer:
    """Analizador de contenido usando Ollama"""

    def __init__(self, model: str = "llama3.2", timeout: int = 30):
        self.model = model
        self.timeout = timeout
        self.available = self._check_availability()

    def _check_availability(self) -> bool:
        """Verifica si Ollama está disponible"""
        try:
            ollama.list()
            logger.info(f"✅ Ollama disponible ({self.model})")
            return True
        except Exception as e:
            logger.warning(f"⚠️ Ollama no disponible: {e}")
            return False

    def analyze_file(
        self,
        filename: str,
        content: str,
        clients: List[str] = None,
        system_rules: str = ""
    ) -> Dict:
        """
        Analiza un archivo y retorna recomendación de clasificación
        Retorna: {
            "folder_path": "Cliente/Subcarpeta",
            "confidence": 85,
            "reason": "Explicación",
            "detected_adversaries": ["Adversario 1", ...],
            "ask_user": False
        }
        """
        if not self.available:
            logger.warning("Ollama no disponible, retornando análisis por defecto")
            return self._default_analysis(filename)

        try:
            prompt = self._build_prompt(filename, content, clients, system_rules)
            response = ollama.chat(
                model=self.model,
                messages=[{'role': 'user', 'content': prompt}],
                stream=False
            )

            result = self._parse_response(response.message.content)
            return result
        except Exception as e:
            logger.error(f"Error analizando archivo: {e}")
            return self._default_analysis(filename)

    def _build_prompt(self, filename: str, content: str, clients: List[str], rules: str) -> str:
        """Construye prompt optimizado para Ollama"""
        clients_str = ", ".join(clients) if clients else "Sin información de clientes"

        prompt = f"""CONTEXTO LEGAL:
{rules}

CLIENTES DISPONIBLES: {clients_str}

ARCHIVO A CLASIFICAR:
Nombre: {filename}
Contenido (primeros 5000 caracteres):
{content[:5000]}

INSTRUCCIONES:
1. Analiza si el archivo pertenece a alguno de los clientes disponibles
2. Detecta nombres de adversarios mencionados en el contenido
3. Retorna SOLO JSON válido, sin texto adicional

RESPUESTA (solo JSON válido):
{{
  "folder_path": "Cliente/Subcarpeta o Carpeta_Principal",
  "confidence": 85,
  "reason": "Breve explicación de por qué se clasifica aquí",
  "detected_adversaries": ["Nombre Adversario 1", "Nombre Adversario 2"],
  "ask_user": false
}}"""
        return prompt

    def _parse_response(self, response_text: str) -> Dict:
        """Parsea respuesta JSON de Ollama"""
        try:
            # Limpiar markdown
            response_text = response_text.strip()
            for prefix in ('```json', '```'):
                if response_text.startswith(prefix):
                    response_text = response_text[len(prefix):]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            response_text = response_text.strip()

            result = json.loads(response_text)

            # Validar campos
            if 'folder_path' not in result:
                result['folder_path'] = "pendientes de organiza o eliminar"
            if 'confidence' not in result:
                result['confidence'] = 50
            if 'reason' not in result:
                result['reason'] = "Análisis completado"
            if 'detected_adversaries' not in result:
                result['detected_adversaries'] = []
            if 'ask_user' not in result:
                result['ask_user'] = result['confidence'] < 70

            result['confidence'] = max(0, min(100, int(result['confidence'])))
            return result
        except json.JSONDecodeError as e:
            logger.error(f"Error parseando JSON: {e}")
            return self._default_analysis("")

    def _default_analysis(self, filename: str) -> Dict:
        """Análisis por defecto cuando falla Ollama"""
        return {
            "folder_path": "pendientes de organiza o eliminar",
            "confidence": 40,
            "reason": "Análisis manual requerido",
            "detected_adversaries": [],
            "ask_user": True
        }

    def detect_adversaries(self, content: str, known_adversaries: List[str] = None) -> List[str]:
        """
        Detecta adversarios específicos en el contenido
        """
        if not self.available or not content:
            return []

        try:
            prompt = f"""Analiza el siguiente texto legal y extrae nombres de adversarios, demandados,
acusados o partes contrarias. Retorna SOLO un JSON con array de nombres.

TEXTO:
{content[:3000]}

RESPUESTA (solo JSON):
{{"adversaries": ["Nombre 1", "Nombre 2"]}}"""

            response = ollama.chat(
                model=self.model,
                messages=[{'role': 'user', 'content': prompt}],
                stream=False
            )

            result = json.loads(response.message.content.strip())
            return result.get('adversaries', [])
        except Exception as e:
            logger.debug(f"Error detectando adversarios: {e}")
            return []
