# Drive Organizer v2.0 - Índice Completo

## 📦 Estructura de Proyecto

```
drive_organizer/
├── 📄 main.py                    Punto de entrada principal (575 líneas)
├── 🚀 run.py                     Script de ejecución con diagnósticos (270 líneas)
├── 📚 examples.py                11 ejemplos completos de uso (380 líneas)
├── ⚙️ config.json                Configuración centralizada
├── 📋 requirements.txt           Dependencias del proyecto
│
├── 📖 DOCUMENTACIÓN
│   ├── README.md                 Descripción general y características
│   ├── SETUP.md                  Guía paso a paso de instalación
│   ├── CHANGELOG.md              Cambios y mejoras v2.0
│   ├── INDEX.md                  Este archivo
│   └── LICENSE.md                (Por crear)
│
├── 📂 core/                      Módulos principales de lógica
│   ├── __init__.py               Exportar módulos
│   ├── drive_service.py          Google Drive API (240 líneas)
│   ├── matcher.py                Fuzzy matching (170 líneas)
│   ├── ai_analyzer.py            Ollama IA integration (180 líneas)
│   └── classifier.py             (Opcional - por implementar)
│
├── 📂 storage/                   Almacenamiento y persistencia
│   ├── __init__.py
│   ├── history_manager.py        Historial SQLite (220 líneas)
│   └── decision_cache.py         Caché en memoria (110 líneas)
│
├── 📂 ui/                        Interfaz de usuario (futura)
│   ├── __init__.py
│   ├── dashboard.py              (Por crear)
│   ├── dialogs.py                (Por crear)
│   └── system_tray.py            (Por crear)
│
├── 📂 reporting/                 Generación de reportes
│   ├── __init__.py
│   └── reporter.py               Reportes PDF/CSV/JSON (220 líneas)
│
├── 📂 utils/                     Utilidades y helpers
│   ├── __init__.py
│   ├── logger.py                 Logging configurado (40 líneas)
│   ├── config_loader.py          Carga de configuración (110 líneas)
│   └── file_utils.py             (Por crear)
│
└── 📂 .gitignore                 Archivos ignorados por git
```

## 📊 Estadísticas del Código

| Componente | Líneas | Descripción |
|---|---|---|
| main.py | 575 | Agente principal |
| drive_service.py | 240 | Google Drive API |
| history_manager.py | 220 | Historial con SQLite |
| reporter.py | 220 | Generación de reportes |
| ai_analyzer.py | 180 | Análisis Ollama |
| matcher.py | 170 | Fuzzy matching |
| run.py | 270 | Script de ejecución |
| examples.py | 380 | Ejemplos de uso |
| config_loader.py | 110 | Loader de configuración |
| decision_cache.py | 110 | Caché inteligente |
| logger.py | 40 | Setup de logging |
| **TOTAL** | **2515** | **Código funcional** |

## 🎯 Funcionalidad por Módulo

### 1. **core/drive_service.py** (Google Drive API)
- Autenticación OAuth 2.0
- Listar archivos y carpetas
- Crear carpetas
- Mover/renombrar/eliminar archivos
- Descargar contenido
- Reintentos automáticos con backoff exponencial
- Caché de carpetas

**Funciones públicas:**
```python
authenticate()                      # Autenticarse con Drive
list_files_in_folder(folder_id)    # Listar archivos
list_folders(parent_id)            # Listar carpetas
create_folder(name, parent_id)     # Crear carpeta
move_file(id, dest, current)       # Mover archivo
rename_file(id, new_name)          # Renombrar
delete_file(id)                    # Enviar a papelera
get_file_content(id)               # Descargar archivo
```

### 2. **core/matcher.py** (Fuzzy Matching)
- Comparación de similitud entre strings
- Detección de clientes por nombre
- Extracción de nombres de contenido
- Detección de patrones de adversarios
- Normalización de texto

**Funciones públicas:**
```python
find_matching_client(filename, clients)    # Buscar cliente
find_multiple_matches(filename, clients)   # Top N coincidencias
detect_adversary_patterns(content)         # Detectar adversarios
extract_names_from_content(content, entities)  # Extraer nombres
```

### 3. **core/ai_analyzer.py** (Ollama IA)
- Análisis de archivos con LLM
- Detección de adversarios en contenido
- Clasificación automática
- Parsing de respuestas JSON
- Fallback inteligente

**Funciones públicas:**
```python
analyze_file(filename, content, clients)   # Clasificar archivo
detect_adversaries(content)                 # Detectar adversarios
```

### 4. **storage/history_manager.py** (Historial)
- Almacenamiento SQLite de acciones
- Registro de movimientos, renombrados, eliminados
- Estadísticas de operaciones
- Limpieza automática de antiguos
- Soporte para undo

**Funciones públicas:**
```python
add_entry(action, file_id, filename, ...)   # Registrar acción
update_status(entry_id, status)             # Actualizar estado
get_recent_entries(limit)                   # Historial reciente
get_last_successful_action()                # Para undo
get_statistics()                            # Estadísticas
```

### 5. **storage/decision_cache.py** (Caché)
- Caché en memoria de decisiones
- TTL configurable
- Límite de tamaño automático
- Limpieza de expirados

**Funciones públicas:**
```python
get(file_key)                              # Recuperar decisión
set(file_key, decision, confidence)        # Guardar decisión
invalidate(pattern)                        # Limpiar caché
get_stats()                                # Estadísticas caché
```

### 6. **reporting/reporter.py** (Reportes)
- Generación de resúmenes en texto
- Exportación a JSON
- Exportación a CSV
- Estadísticas detalladas
- Reportes por cliente
- Limpieza de reportes antiguos

**Funciones públicas:**
```python
generate_summary(stats, entries)           # Resumen texto
export_json(data, filename)                # Exportar JSON
export_csv(entries, filename)              # Exportar CSV
generate_statistics_report(entries)        # Estadísticas
generate_client_report(client_stats)       # Reporte por cliente
```

### 7. **main.py** (Agente Principal)
- Inicialización del sistema
- Bucle de procesamiento
- Aplicación de decisiones
- Integración de todos los módulos
- Estadísticas en tiempo real

**Funciones públicas:**
```python
initialize()                               # Setup inicial
start()                                    # Iniciar agente
stop()                                     # Detener agente
_process_inbox()                           # Procesar archivos
_get_classification_decision()             # Clasificar archivo
```

### 8. **utils/config_loader.py** (Configuración)
- Carga de config.json
- Acceso con notación de puntos
- Validación de configuración
- Guardado de cambios

**Funciones públicas:**
```python
load()                                     # Cargar config
get(key, default)                          # Obtener valor
set(key, value)                            # Establecer valor
save()                                     # Guardar config
validate()                                 # Validar config
```

### 9. **utils/logger.py** (Logging)
- Setup de logger con rotación
- Handlers para consola y archivo
- Formato configurable

**Funciones públicas:**
```python
setup_logger(name, log_file, level, ...)  # Configurar logger
```

## 🔄 Flujos Principales

### Flujo 1: Inicialización
```
run.py
  └─> diagnostics()
  └─> main.DriveOrganizerAgent()
      └─> authenticate()
      └─> setup_root_folders()
      └─> load_clients()
```

### Flujo 2: Procesamiento de Archivos
```
start()
  └─> while running:
      └─> _process_inbox()
          └─> for each file:
              └─> cache.get()  [Si está cacheado, aplicar]
              └─> _get_classification_decision()
                  ├─> _check_auto_rules()
                  ├─> matcher.find_matching_client()
                  └─> ai.analyze_file()
              └─> _apply_decision()
                  ├─> drive.create_folder()
                  ├─> drive.move_file()
                  └─> history.add_entry()
```

### Flujo 3: Reportes
```
generate_report()
  └─> history.get_recent_entries()
  └─> reporter.generate_summary()
  └─> reporter.export_json()
  └─> reporter.export_csv()
```

## 🔌 Dependencias Externas

| Paquete | Versión | Uso |
|---|---|---|
| google-auth-oauthlib | 1.2.0 | Autenticación OAuth Google |
| google-api-python-client | 2.108.0 | API Google Drive |
| ollama | 0.1.48 | Modelo LLM local |
| customtkinter | 5.2.1 | Interfaz GUI (preparado) |
| PyMuPDF | 1.23.12 | Extracción de PDFs |
| python-docx | 0.8.11 | Lectura de DOCX |

## ⚙️ Configuración (config.json)

### Estructura completa:
```json
{
  "drive": {
    "inbox_folder_id": "root",
    "cases_folder": "Casos Activos",
    "root_folders": [...]
  },
  "clients": {
    "auto_detect": true,
    "refresh_interval_hours": 6
  },
  "ai": {
    "ollama_model": "llama3.2",
    "confidence_threshold": 70,
    "auto_move_threshold": 85
  },
  "extensions": {...},
  "rules": [...],
  "limits": {...},
  "ui": {...},
  "logging": {...},
  "features": {...},
  "reporting": {...}
}
```

## 🧪 Testing

### Ejecutar ejemplos:
```bash
python examples.py 1    # Drive Service
python examples.py 2    # Fuzzy Matching
python examples.py 3    # AI Analysis
python examples.py 4    # History
python examples.py 5    # Cache
python examples.py 6    # Reporting
python examples.py 7    # Config
python examples.py 8    # Full Agent
python examples.py 9    # Adversary Detection
python examples.py 10   # Manual Classification
python examples.py 11   # Statistics
```

### Modo diagnósticos:
```bash
python run.py --diagnostics
```

### Modo dry-run:
```bash
python run.py --dry-run
```

## 🚀 Ejecutar el Sistema

### Opción 1: Script automático
```bash
python run.py
```

### Opción 2: Directo
```bash
python main.py
```

### Opción 3: Módulo
```python
from main import DriveOrganizerAgent
agent = DriveOrganizerAgent()
agent.initialize()
agent.start()
```

## 📈 Mejoras Implementadas vs v1.0

✅ Modularidad (1 archivo → 13 módulos)
✅ Configuración centralizada
✅ Historial persistente
✅ Función de undo/redo
✅ Fuzzy matching de clientes
✅ Detección de adversarios
✅ Reportes generables
✅ Caché inteligente
✅ Logging profesional
✅ Documentación completa
✅ Ejemplos de uso
✅ Reintentos mejorados
✅ Validación de configuración

## 🔮 Por Implementar (v2.1+)

- [ ] Dashboard en tiempo real
- [ ] API REST
- [ ] Interfaz web
- [ ] Integración Slack/Discord
- [ ] OCR para imágenes
- [ ] Machine Learning
- [ ] Encriptación
- [ ] Multiperfil de usuarios

---

**Total: ~2500 líneas de código + 1000+ líneas de documentación**

**Versión: 2.0.0**
**Estado: ✅ Producción lista**
**Última actualización: 2024**
