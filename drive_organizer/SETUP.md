# Guía de Instalación - Drive Organizer v2.0

## 📋 Requisitos Previos

- Python 3.9 o superior
- Acceso a Google Drive
- Cuenta de Google Cloud Console
- Ollama instalado (opcional pero muy recomendado)

## ✅ Paso 1: Preparar el Ambiente Python

### Windows
```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### macOS/Linux
```bash
# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

## 🔑 Paso 2: Configurar Google Drive API

### 2.1 Crear proyecto en Google Cloud
1. Ir a: https://console.cloud.google.com/
2. Click en "Seleccionar un proyecto" → "Nuevo proyecto"
3. Nombre: "Drive Organizer"
4. Click "Crear"

### 2.2 Habilitar API de Google Drive
1. En el panel de búsqueda, escribir "Google Drive API"
2. Click en "Google Drive API"
3. Click en "Habilitar"

### 2.3 Crear credenciales OAuth 2.0
1. Click en "Crear credenciales"
2. Seleccionar:
   - Tipo de aplicación: **Aplicación de escritorio**
   - Datos de usuario: **Crear credencial OAuth 2.0**
3. Nombre: "Drive Organizer Desktop"
4. Email de soporte: tu email
5. Click "Crear y continuar"
6. Click "Crear credenciales" → "Crear aplicación cliente OAuth"

### 2.4 Descargar credenciales
1. Click en el nombre de la credencial creada
2. Click en "Descargar JSON" (icono de descarga arriba a la derecha)
3. Guardar como `credentials.json` en la carpeta raíz del proyecto:
   ```
   drive_organizer/
   ├── credentials.json  ← Aquí
   ├── main.py
   ├── config.json
   └── ...
   ```

## 🤖 Paso 3: Instalar y Configurar Ollama (Recomendado)

### Descargar Ollama
1. Ir a: https://ollama.ai
2. Descargar versión para tu sistema operativo
3. Instalar y ejecutar

### Descargar modelo LLM
```bash
# Abrir terminal/cmd
ollama pull llama3.2

# Iniciar servidor Ollama (si no se inicia automáticamente)
ollama serve
```

El servidor correrá en `http://localhost:11434`

## ⚙️ Paso 4: Configurar el Proyecto

### 4.1 Verificar credenciales
```bash
# Ejecutar una vez
python main.py
```

Abrirá navegador para autenticación. Autorizar acceso a Google Drive.
Esto creará `token.json` automáticamente.

### 4.2 Personalizar `config.json`

#### Ejemplo básico (lista de clientes)
```json
{
  "clients": {
    "cached_clients": [
      "Juan García",
      "María López",
      "Empresa ABC S.A."
    ]
  },
  "ai": {
    "confidence_threshold": 70,
    "auto_move_threshold": 85
  }
}
```

#### Agregar adversarios conocidos
```json
{
  "adversaries": {
    "database": "adversaries.db",
    "keywords": [
      "contra",
      "demanda",
      "demandante",
      "acusado"
    ]
  }
}
```

#### Personalizar carpetas
```json
{
  "drive": {
    "root_folders": [
      "Archivo Muerto",
      "Casos Activos",
      "leyes codigos y reglamentos",
      "Mi Carpeta Especial"
    ]
  }
}
```

## 🚀 Paso 5: Prueba Inicial

### Test 1: Verificar autenticación
```bash
python -c "from core.drive_service import DriveService; d = DriveService(); d.authenticate(); print('✅ Autenticación exitosa')"
```

### Test 2: Verificar Ollama
```bash
python -c "from core.ai_analyzer import OllamaAnalyzer; a = OllamaAnalyzer(); print('Ollama disponible:', a.available)"
```

### Test 3: Ejecutar en dry-run
Editar `config.json`:
```json
{
  "features": {
    "dry_run_mode": true
  }
}
```

Ejecutar:
```bash
python main.py
```

Observar logs sin que se muevan archivos reales.

## 📁 Paso 6: Preparar Drive

### Crear estructura en Google Drive
```
Mi Drive/
├── Casos Activos/
│   ├── Juan García/
│   ├── María López/
│   └── Empresa ABC/
├── Archivo Muerto/
├── leyes codigos y reglamentos/
├── Personales/
└── pendientes de organiza o eliminar/
```

El sistema creará automáticamente si no existen.

## 🎯 Paso 7: Ejecución Normal

### Opción A: Ejecución continua
```bash
python main.py
```
Procesará archivos cada 30 segundos indefinidamente.

### Opción B: Con configuración personalizada
```bash
python main.py --config config_custom.json
```

### Opción C: En background (Windows)
```bash
# Crear archivo run.bat
echo python main.py
exit
```
Doble click en run.bat

### Opción D: En background (Linux/Mac)
```bash
nohup python main.py > drive_organizer.log 2>&1 &
```

## 🔍 Monitoreo y Logs

### Ver logs en tiempo real
```bash
# Windows
type drive_organizer.log

# Linux/Mac
tail -f drive_organizer.log
```

### Ver estadísticas
El archivo `drive_organizer.log` contiene:
- Archivos procesados
- Errores y reintentos
- Decisiones de IA (confianza)
- Adversarios detectados

## ⚠️ Troubleshooting

### "ModuleNotFoundError: No module named 'ollama'"
```bash
pip install ollama
```

### "Error de autenticación con Google Drive"
```bash
# Eliminar token corrupto
rm token.json

# Ejecutar nuevamente (pedirá re-autenticación)
python main.py
```

### "Ollama no disponible"
```bash
# Verificar que Ollama está corriendo
curl http://localhost:11434/api/tags

# Si no está corriendo, ejecutar
ollama serve
```

### "BD SQLite corrupta"
```bash
# Limpiar y reiniciar
rm history.db
python main.py
```

### "El drive API retorna 403"
```bash
# Verificar que la API está habilitada en Google Cloud Console
# Y que el token no está expirado:
rm token.json
python main.py
```

## 📊 Próximos Pasos

1. ✅ Dejar corriendo por 24 horas para evaluar precisión
2. 📋 Revisar log de decisiones
3. 🎯 Ajustar `confidence_threshold` si es necesario
4. 📈 Generar reportes periódicos
5. 🔄 Crear respaldos automáticos

## 🆘 ¿Necesita ayuda?

Verificar:
- [ ] `credentials.json` existe en carpeta raíz
- [ ] `python main.py` se ejecuta sin errores
- [ ] `token.json` fue creado (indica autenticación exitosa)
- [ ] Ollama está corriendo en `localhost:11434`
- [ ] Versión Python >= 3.9 (`python --version`)

---

**¡Listo para comenzar! 🚀**
