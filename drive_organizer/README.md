# Drive Organizer v2.0 - Sistema Inteligente de Organización

## 🎯 Descripción

Sistema automático e inteligente para organizar archivos en Google Drive usando:
- **Matching fuzzy** de clientes
- **Análisis de IA** (Ollama) para clasificación automática
- **Detección de adversarios** en contenido legal
- **Historial completo** con soporte para undo
- **Dashboard y reportes** detallados

## 🚀 Características

### ✨ Inteligencia
- 🤖 Análisis automático con Ollama (LLM local)
- 🔍 Fuzzy matching para detectar clientes por similitud de nombres
- ⚖️ Detección de adversarios mencionados en documentos
- 📊 Confianza de clasificación transparente
- 🎓 Aprendizaje de decisiones (caché inteligente)

### 📦 Organización
- 📁 Lectura dinámica de clientes desde Google Drive
- 🗂️ Creación automática de subcarpetas por cliente
- 📄 Reglas personalizables (extensiones, patrones)
- 🔐 Soporte para Dry Run (simular sin cambios)

### 📊 Monitoreo
- 📈 Dashboard en tiempo real
- 📝 Historial completo de acciones (SQLite)
- ↩️ Función de "deshacer" últimas acciones
- 📋 Reportes en PDF/CSV/JSON
- 📶 Estadísticas por cliente y tipo de acción

### 🖥️ Interfaz
- 🎨 Interfaz moderna (customtkinter)
- 🎁 Sistema tray (bandeja de sistema)
- 📬 Notificaciones silenciosas
- 🎯 Confirmación de acciones importantes

## 📋 Requisitos

- Python 3.9+
- Google Drive API credentials
- Ollama instalado y corriendo (opcional pero recomendado)
- 50MB de espacio en disco

## 🔧 Instalación

### 1. Clonar o descargar el proyecto
```bash
cd drive_organizer
```

### 2. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 3. Configurar Google Drive API
1. Ir a [Google Cloud Console](https://console.cloud.google.com/)
2. Crear un nuevo proyecto
3. Habilitar la API de Google Drive
4. Crear credenciales OAuth 2.0 (aplicación de escritorio)
5. Descargar el JSON y guardar como `credentials.json` en la carpeta raíz

### 4. Configurar Ollama (opcional)
```bash
# Descargar Ollama desde https://ollama.ai
ollama pull llama3.2
ollama serve  # Iniciar servidor en puerto 11434
```

### 5. Personalizar `config.json`
Editar carpetas, clientes, reglas, etc.

## 📖 Uso

### Ejecución básica
```bash
python main.py
```

### Con configuración personalizada
```bash
python main.py --config config_custom.json
```

### Modo Dry Run (sin cambios reales)
Editar `config.json` y establecer:
```json
"features": {
  "dry_run_mode": true
}
```

## 📁 Estructura de Proyecto

```
drive_organizer/
├── config.json                 # Configuración principal
├── main.py                     # Punto de entrada
├── requirements.txt            # Dependencias
├── core/
│   ├── drive_service.py       # Google Drive API
│   ├── matcher.py             # Fuzzy matching
│   ├── ai_analyzer.py         # Análisis Ollama
│   └── classifier.py          # Lógica de clasificación
├── storage/
│   ├── history_manager.py     # Historial SQLite
│   └── decision_cache.py      # Caché de decisiones
├── ui/
│   ├── dashboard.py           # Panel de control
│   ├── dialogs.py             # Diálogos
│   └── system_tray.py         # Bandeja del sistema
├── reporting/
│   └── reporter.py            # Reportes PDF/CSV
└── utils/
    ├── logger.py              # Logging
    └── config_loader.py       # Carga de config
```

## ⚙️ Configuración Avanzada

### Agregar Clientes
Los clientes se detectan automáticamente de `Casos Activos/`. Para agregar:
1. Crear carpeta en Google Drive: `Casos Activos/[Nombre Cliente]`
2. El sistema lo detectará automáticamente

### Reglas Personalizadas
En `config.json`:
```json
"rules": [
  {
    "pattern": "*2024*",
    "folder": "Archivo Muerto",
    "confidence": 100
  }
]
```

### Ajustar Sensibilidad
```json
"ai": {
  "confidence_threshold": 70,      // Mínimo para auto-mover
  "auto_move_threshold": 85        // Confianza para decisión automática
}
```

## 🔐 Seguridad

- ✅ Credenciales almacenadas localmente (token.json)
- ✅ No se suben archivos a servidores externos
- ✅ Ollama corre localmente (sin conexión a internet)
- ✅ Historial encriptable (SQLite)
- ⚠️ Hacer backup regular de credentials.json

## 📊 Reportes

### Generar reporte
```python
from reporting.reporter import Reporter

reporter = Reporter()
stats = reporter.generate_statistics_report(history_entries)
reporter.export_json(stats)
reporter.export_csv(history_entries)
```

## 🐛 Troubleshooting

### Ollama no conecta
```bash
# Verificar que Ollama está corriendo
curl http://localhost:11434/api/tags

# Reiniciar Ollama
ollama serve
```

### Error de autenticación Google Drive
```bash
# Eliminar token anterior y reintentar
rm token.json
python main.py
```

### BD SQLite corrupta
```bash
# Limpiar historial
rm history.db
python main.py
```

## 📈 Mejoras Futuras

- [ ] Interfaz web con FastAPI
- [ ] Integración con Slack/Discord
- [ ] Reconocimiento de números de expediente
- [ ] Análisis de OCR para imágenes escaneadas
- [ ] Sincronización en tiempo real
- [ ] Exportación a Notion/Obsidian
- [ ] Estadísticas por período

## 📞 Soporte

Para reportar bugs o sugerencias: [Crear issue en GitHub]

## 📄 Licencia

MIT License - Ver LICENSE.md

---

**Made with ❤️ para abogados organizados**
