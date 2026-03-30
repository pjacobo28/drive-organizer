#!/usr/bin/env python3
"""
Script para ejecutar Drive Organizer con validaciones previas
"""
import os
import sys
import argparse
from pathlib import Path

def check_requirements():
    """Verifica que las dependencias estén instaladas"""
    required = [
        ('google.oauth2', 'google-auth-oauthlib'),
        ('googleapiclient', 'google-api-python-client'),
        ('ollama', 'ollama'),
        ('docx', 'python-docx'),
    ]

    optional = [
        ('customtkinter', 'customtkinter'),
        ('pypdf', 'pypdf'),
    ]

    missing = []
    for module, package in required:
        try:
            __import__(module)
        except ImportError:
            missing.append(package)

    missing_optional = []
    for module, package in optional:
        try:
            __import__(module)
        except ImportError:
            missing_optional.append(package)

    if missing:
        print("❌ Dependencias FALTANTES:")
        for pkg in missing:
            print(f"   pip install {pkg}")
        return False

    if missing_optional:
        print("⚠️ Dependencias opcionales faltantes:")
        for pkg in missing_optional:
            print(f"   pip install {pkg}")
        print("   (Sistema funcionará sin estas, pero con funcionalidad limitada)")

    print("✅ Dependencias principales instaladas")
    return True


def check_credentials():
    """Verifica que credentials.json exista"""
    if not Path("credentials.json").exists():
        print("❌ Archivo 'credentials.json' no encontrado")
        print("   Sigue la guía en SETUP.md para configurar Google Drive API")
        return False

    print("✅ Credenciales de Google Drive encontradas")
    return True


def check_config():
    """Verifica que config.json exista"""
    if not Path("config.json").exists():
        print("❌ Archivo 'config.json' no encontrado")
        print("   Se debería haber incluido en el proyecto")
        return False

    print("✅ Archivo de configuración encontrado")
    return True


def check_ollama():
    """Verifica si Ollama está disponible"""
    try:
        import ollama
        ollama.list()
        print("✅ Ollama disponible y corriendo")
        return True
    except Exception as e:
        print(f"⚠️ Ollama no está disponible: {e}")
        print("   (Opcional, pero recomendado: https://ollama.ai)")
        return False


def check_python_version():
    """Verifica versión de Python"""
    if sys.version_info < (3, 9):
        print(f"❌ Python 3.9+ requerido (tienes {sys.version_info.major}.{sys.version_info.minor})")
        return False

    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} compatible")
    return True


def run_diagnostics():
    """Ejecuta diagnósticos completos"""
    print("""
╔═══════════════════════════════════════════════════════════╗
║           DRIVE ORGANIZER v2.0 - DIAGNÓSTICOS           ║
╚═══════════════════════════════════════════════════════════╝
""")

    checks = [
        ("Python", check_python_version),
        ("Dependencias", check_requirements),
        ("Credenciales", check_credentials),
        ("Configuración", check_config),
        ("Ollama", check_ollama),
    ]

    results = []
    for name, check_func in checks:
        print(f"\n🔍 Verificando {name}...")
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ Error: {e}")
            results.append((name, False))

    print(f"\n{'═'*59}")
    print("RESUMEN:")
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")

    all_ok = all(result for _, result in results)

    if all_ok:
        print("\n✅ Todos los requisitos cumplidos. Listo para ejecutar!")
        return True
    else:
        print("\n❌ Algunos requisitos faltan. Ver arriba para solucionar.")
        return False


def run_agent(config_file="config.json", dry_run=False):
    """Ejecuta el agente principal"""
    print(f"""
╔═══════════════════════════════════════════════════════════╗
║           DRIVE ORGANIZER v2.0 - INICIANDO               ║
║           Config: {config_file:<40}
║           Modo: {"DRY RUN (SIN CAMBIOS)" if dry_run else "NORMAL":<40}
╚═══════════════════════════════════════════════════════════╝
""")

    try:
        from main import DriveOrganizerAgent

        agent = DriveOrganizerAgent(config_file)

        if dry_run:
            # Activar modo dry-run
            agent.config.set('features.dry_run_mode', True)
            print("⚠️ MODO DRY RUN: Los cambios NO serán aplicados")

        if not agent.initialize():
            print("❌ Error inicializando agente")
            return False

        print("\n▶️ Agente iniciado")
        print("   Presiona Ctrl+C para detener\n")

        agent.start()
        return True

    except KeyboardInterrupt:
        print("\n\n⏹️ Agente detenido")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Función principal"""
    parser = argparse.ArgumentParser(
        description="Drive Organizer v2.0 - Sistema Inteligente de Organización",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python run.py                    Ejecutar con config.json
  python run.py --dry-run          Simular sin hacer cambios
  python run.py --diagnostics      Solo verificar requisitos
  python run.py --config custom.json  Usar configuración personalizada
        """
    )

    parser.add_argument(
        '--config',
        default='config.json',
        help='Archivo de configuración (default: config.json)'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Modo simulación (no hace cambios reales)'
    )

    parser.add_argument(
        '--diagnostics',
        action='store_true',
        help='Solo ejecutar diagnósticos y salir'
    )

    parser.add_argument(
        '--examples',
        action='store_true',
        help='Mostrar ejemplos de uso'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='Drive Organizer v2.0'
    )

    args = parser.parse_args()

    # Ejecutar diagnósticos
    if not run_diagnostics():
        if not args.diagnostics:
            print("\n💡 Ejecuta 'python run.py --diagnostics' para más detalles")
        return 1

    # Si solo se pidieron diagnósticos
    if args.diagnostics:
        return 0

    # Si se pidieron ejemplos
    if args.examples:
        print("\n📚 Ejecutando ejemplos...")
        print("   python examples.py 1   - Drive Service")
        print("   python examples.py 2   - Fuzzy Matching")
        print("   python examples.py 3   - AI Analysis")
        print("   python examples.py 4   - History & Undo")
        print("   python examples.py 5   - Decision Cache")
        print("   python examples.py 6   - Reporting")
        print("   python examples.py 7   - Configuration")
        print("   python examples.py 8   - Full Agent")
        print("   python examples.py 9   - Adversary Detection")
        print("   python examples.py 10  - Manual Classification")
        print("   python examples.py 11  - Custom Statistics")
        return 0

    # Ejecutar agente
    success = run_agent(args.config, args.dry_run)
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
