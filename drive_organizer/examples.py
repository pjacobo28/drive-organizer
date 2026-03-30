"""
Ejemplos de uso del Drive Organizer v2.0
"""

# ============================================================================
# EJEMPLO 1: Uso básico del Drive Service
# ============================================================================
def example_drive_service():
    """Ejemplo básico de operaciones con Google Drive"""
    from core.drive_service import DriveService

    drive = DriveService()
    if not drive.authenticate():
        print("❌ Error de autenticación")
        return

    # Listar carpetas en root
    folders = drive.list_folders("root")
    for folder in folders:
        print(f"📁 {folder['name']} (ID: {folder['id']})")

    # Crear carpeta
    folder_id = drive.create_folder("Mi Carpeta Especial", "root")
    print(f"✅ Carpeta creada: {folder_id}")

    # Listar archivos en una carpeta
    files = drive.list_files_in_folder("root")
    for file in files[:5]:  # Primeros 5
        print(f"📄 {file['name']} ({file.get('size', 0)} bytes)")


# ============================================================================
# EJEMPLO 2: Matching de clientes
# ============================================================================
def example_fuzzy_matching():
    """Ejemplo de matching fuzzy para encontrar clientes"""
    from core.matcher import FuzzyMatcher

    matcher = FuzzyMatcher(threshold=0.70)

    # Clientes disponibles
    clients = ["Juan García", "María López", "Empresa ABC S.A.", "Carlos Pérez"]

    # Archivos a clasificar
    test_files = [
        "Contrato_Juan_Garcia_2024.pdf",
        "Demanda_Maria_Lopez.docx",
        "Propuesta_ABC.xlsx",
        "Desconocido.txt"
    ]

    for filename in test_files:
        client, confidence = matcher.find_matching_client(filename, clients)
        if client:
            print(f"✅ {filename} → {client} ({confidence*100:.1f}%)")
        else:
            print(f"❌ {filename} → Sin coincidencia")


# ============================================================================
# EJEMPLO 3: Análisis con IA (Ollama)
# ============================================================================
def example_ai_analysis():
    """Ejemplo de análisis de IA"""
    from core.ai_analyzer import OllamaAnalyzer

    analyzer = OllamaAnalyzer(model="llama3.2")

    # Contenido de prueba
    content = """
    Demanda civil contra Carlos Pérez García
    Caso: Incumplimiento de contrato
    El demandante (Juan García) reclama daños y perjuicios
    contra el demandado (Carlos Pérez García) por
    incumplimiento de obligaciones contractuales.
    """

    decision = analyzer.analyze_file(
        filename="Demanda_Carlos_Perez.pdf",
        content=content,
        clients=["Juan García", "María López"],
        system_rules="Demandas → Casos Activos/Cliente"
    )

    print(f"📁 Carpeta: {decision['folder_path']}")
    print(f"🎯 Confianza: {decision['confidence']}%")
    print(f"📝 Razón: {decision['reason']}")
    print(f"⚖️ Adversarios: {', '.join(decision['detected_adversaries'])}")


# ============================================================================
# EJEMPLO 4: Historial y Undo
# ============================================================================
def example_history():
    """Ejemplo de gestión de historial"""
    from storage.history_manager import HistoryManager

    history = HistoryManager()

    # Agregar entrada
    entry_id = history.add_entry(
        action="move",
        file_id="abc123",
        filename="Contrato.pdf",
        source_folder="Root",
        destination_folder="Casos Activos/Juan García",
        metadata={"confidence": 95, "reason": "IA"}
    )

    # Actualizar estado
    history.update_status(entry_id, "success")

    # Obtener últimas entradas
    recent = history.get_recent_entries(limit=10)
    for entry in recent:
        print(f"[{entry.timestamp}] {entry.action}: {entry.filename}")

    # Obtener estadísticas
    stats = history.get_statistics()
    print(f"\n📊 Estadísticas:")
    print(f"  Total: {stats['total']}")
    print(f"  Exitosas: {stats['successful']}")
    print(f"  Por acción: {stats['by_action']}")


# ============================================================================
# EJEMPLO 5: Caché de decisiones
# ============================================================================
def example_cache():
    """Ejemplo de caché de decisiones"""
    from storage.decision_cache import DecisionCache

    cache = DecisionCache(max_size=500, ttl_minutes=60)

    # Guardar decisión
    decision = {
        "folder_path": "Casos Activos/Juan García",
        "confidence": 95,
        "reason": "IA"
    }
    cache.set("file_abc123", decision, confidence=95)

    # Recuperar decisión
    cached = cache.get("file_abc123")
    if cached:
        print(f"✅ Decisión encontrada en caché: {cached['folder_path']}")

    # Estadísticas
    stats = cache.get_stats()
    print(f"📊 Caché: {stats['valid_entries']}/{stats['capacity']}")


# ============================================================================
# EJEMPLO 6: Generar reportes
# ============================================================================
def example_reporting():
    """Ejemplo de generación de reportes"""
    from reporting.reporter import Reporter
    from storage.history_manager import HistoryManager

    history = HistoryManager()
    reporter = Reporter(export_dir="./reports")

    # Obtener historial
    entries = history.get_recent_entries(limit=100)

    # Generar resumen
    stats = reporter.generate_statistics_report(entries)
    summary = reporter.generate_summary(stats, entries)
    print(summary)

    # Exportar a JSON
    json_file = reporter.export_json(stats)
    print(f"✅ JSON exportado: {json_file}")

    # Exportar a CSV
    csv_file = reporter.export_csv(entries)
    print(f"✅ CSV exportado: {csv_file}")


# ============================================================================
# EJEMPLO 7: Configuración
# ============================================================================
def example_config():
    """Ejemplo de carga y manejo de configuración"""
    from utils.config_loader import ConfigLoader

    config = ConfigLoader("config.json")

    # Obtener valores específicos
    inbox_id = config.get("drive.inbox_folder_id")
    model = config.get("ai.ollama_model")
    threshold = config.get("ai.confidence_threshold")

    print(f"📋 Configuración:")
    print(f"  Inbox ID: {inbox_id}")
    print(f"  Modelo IA: {model}")
    print(f"  Threshold: {threshold}%")

    # Obtener toda la configuración
    all_config = config.get_all()
    print(f"\n✅ Configuración completamente cargada")

    # Validar configuración
    if config.validate():
        print("✅ Configuración válida")


# ============================================================================
# EJEMPLO 8: Agente completo
# ============================================================================
def example_full_agent():
    """Ejemplo de uso del agente completo"""
    from main import DriveOrganizerAgent
    import threading

    agent = DriveOrganizerAgent("config.json")

    if not agent.initialize():
        print("❌ Error inicializando agente")
        return

    # Ejecutar en thread
    agent_thread = threading.Thread(target=agent.start, daemon=True)
    agent_thread.start()

    # Dejar corriendo 10 segundos de prueba
    import time
    time.sleep(10)

    # Detener
    agent.stop()
    print(f"✅ Agente detenido. Procesos: {agent.stats}")


# ============================================================================
# EJEMPLO 9: Detección de adversarios
# ============================================================================
def example_adversary_detection():
    """Ejemplo de detección de adversarios"""
    from core.matcher import FuzzyMatcher

    matcher = FuzzyMatcher()

    content = """
    Sentencia: Demanda contra Juan Pérez Martínez
    El tribunal ha resuelto a favor del demandante.
    El demandado, Juan Pérez Martínez, deberá pagar
    los daños conforme a lo solicitado.
    La parte apelante, Empresa ABC S.A., puede apelar dentro de 30 días.
    """

    adversaries = matcher.detect_adversary_patterns(
        content,
        keywords=[
            "contra",
            "demanda",
            "demandado",
            "apelante"
        ]
    )

    print(f"⚖️ Adversarios detectados:")
    for adv in adversaries:
        print(f"  - {adv}")


# ============================================================================
# EJEMPLO 10: Búsqueda y clasificación manual
# ============================================================================
def example_manual_classification():
    """Ejemplo de clasificación manual de un archivo"""
    from main import DriveOrganizerAgent

    agent = DriveOrganizerAgent("config.json")
    agent.initialize()

    # Crear decisión manual
    decision = {
        "folder_path": "Casos Activos/Juan García/Demandas",
        "confidence": 100,
        "reason": "Clasificación manual del usuario",
        "detected_adversaries": ["Carlos Pérez"],
        "ask_user": False
    }

    # Simular archivo
    file = {
        "id": "file_123",
        "name": "Demanda_manual.pdf",
        "size": 1024000,
        "mimeType": "application/pdf"
    }

    # Aplicar decisión
    result = agent._apply_decision(file, decision)
    print(f"✅ Archivo clasificado manualmente: {result}")


# ============================================================================
# EJEMPLO 11: Estadísticas personalizadas
# ============================================================================
def example_custom_statistics():
    """Ejemplo de generación de estadísticas personalizadas"""
    from storage.history_manager import HistoryManager

    history = HistoryManager()

    # Generar estadísticas generales
    stats = history.get_statistics()

    print(f"""
    📊 ESTADÍSTICAS DEL SISTEMA
    {'='*50}
    Total de operaciones:        {stats.get('total', 0):>20}
    Exitosas:                    {stats.get('successful', 0):>20}
    Fallidas:                    {stats.get('failed', 0):>20}

    Por tipo de acción:
    """)

    for action, count in stats.get('by_action', {}).items():
        print(f"      {action:<20} {count:>20}")


# ============================================================================
# EJECUTAR EJEMPLOS
# ============================================================================
if __name__ == "__main__":
    import sys

    examples = {
        "1": ("Drive Service", example_drive_service),
        "2": ("Fuzzy Matching", example_fuzzy_matching),
        "3": ("AI Analysis", example_ai_analysis),
        "4": ("History & Undo", example_history),
        "5": ("Decision Cache", example_cache),
        "6": ("Reporting", example_reporting),
        "7": ("Configuration", example_config),
        "8": ("Full Agent", example_full_agent),
        "9": ("Adversary Detection", example_adversary_detection),
        "10": ("Manual Classification", example_manual_classification),
        "11": ("Custom Statistics", example_custom_statistics),
    }

    print("Drive Organizer v2.0 - Ejemplos\n")
    print("Disponibles:")
    for num, (name, _) in examples.items():
        print(f"  {num}. {name}")

    if len(sys.argv) > 1:
        choice = sys.argv[1]
        if choice in examples:
            name, func = examples[choice]
            print(f"\n▶️ Ejecutando: {name}\n")
            try:
                func()
            except Exception as e:
                print(f"❌ Error: {e}")
        else:
            print(f"❌ Opción inválida: {choice}")
    else:
        print("\nUso: python examples.py <número>")
        print("Ejemplo: python examples.py 2")
