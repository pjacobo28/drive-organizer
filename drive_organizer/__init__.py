"""
Drive Organizer v2.0 - Sistema Inteligente de Organización de Google Drive
"""

__version__ = "2.0.0"
__author__ = "Drive Organizer Team"
__description__ = "Sistema automático e inteligente para organizar Google Drive usando IA y matching fuzzy"

from core.drive_service import DriveService
from core.matcher import FuzzyMatcher
from core.ai_analyzer import OllamaAnalyzer
from storage.history_manager import HistoryManager
from storage.decision_cache import DecisionCache
from reporting.reporter import Reporter
from utils.config_loader import ConfigLoader
from utils.logger import setup_logger

__all__ = [
    'DriveService',
    'FuzzyMatcher',
    'OllamaAnalyzer',
    'HistoryManager',
    'DecisionCache',
    'Reporter',
    'ConfigLoader',
    'setup_logger',
]
