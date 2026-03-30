"""
Generador de Reportes - PDF y estadísticas
"""
import logging
import json
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class Reporter:
    """Genera reportes de actividad y estadísticas"""

    def __init__(self, export_dir: str = "./reports"):
        self.export_dir = Path(export_dir)
        self.export_dir.mkdir(exist_ok=True)

    def generate_summary(self, stats: Dict, history_entries: List) -> str:
        """Genera resumen en texto plano"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        summary = f"""
╔══════════════════════════════════════════════════════════════╗
║         REPORTE DE ORGANIZACIÓN - GOOGLE DRIVE              ║
║                                                              ║
║ Generado: {timestamp:<49} ║
╚══════════════════════════════════════════════════════════════╝

📊 ESTADÍSTICAS GENERALES
{'-' * 62}
Total Procesados:    {stats.get('total', 0):>40}
Exitosos:            {stats.get('successful', 0):>40}
Fallidos:            {stats.get('failed', 0):>40}
Pendientes:          {stats.get('pending', 0):>40}
Ignorados:           {stats.get('ignored', 0):>40}

Tasa de Éxito:       {stats.get('success_rate', 0):>39.1f}%
Promedio Confianza:  {stats.get('avg_confidence', 0):>39.1f}%

📁 POR CARPETA
{'-' * 62}
"""
        for folder, count in stats.get('by_folder', {}).items():
            summary += f"{folder:<40} {count:>20}\n"

        summary += f"""
⚡ ACCIONES RECIENTES
{'-' * 62}
"""
        for entry in history_entries[:20]:
            summary += f"[{entry.timestamp[11:19]}] {entry.action}: {entry.filename}\n"
            summary += f"              → {entry.destination_folder}\n"

        summary += f"""
{'-' * 62}
Fin del Reporte
"""
        return summary

    def export_json(self, data: Dict, filename: str = None) -> Optional[str]:
        """Exporta datos en formato JSON"""
        try:
            if filename is None:
                filename = f"reporte_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

            filepath = self.export_dir / filename
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            logger.info(f"✅ Reporte JSON exportado: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error exportando JSON: {e}")
            return None

    def export_csv(self, history_entries: List, filename: str = None) -> Optional[str]:
        """Exporta historial en CSV"""
        try:
            if filename is None:
                filename = f"historial_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

            filepath = self.export_dir / filename

            with open(filepath, 'w', encoding='utf-8', newline='') as f:
                # Headers
                f.write("Fecha,Acción,Archivo,Carpeta Origen,Carpeta Destino,Estado\n")

                # Datos
                for entry in history_entries:
                    timestamp = entry.timestamp[:10]  # Solo fecha
                    f.write(f"{timestamp},{entry.action},\"{entry.filename}\",")
                    f.write(f"\"{entry.source_folder}\",\"{entry.destination_folder}\",{entry.status}\n")

            logger.info(f"✅ Historial CSV exportado: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error exportando CSV: {e}")
            return None

    def generate_statistics_report(self, history_entries: List) -> Dict:
        """Genera estadísticas detalladas"""
        stats = {
            'total': len(history_entries),
            'successful': sum(1 for e in history_entries if e.status == 'success'),
            'failed': sum(1 for e in history_entries if e.status == 'failed'),
            'pending': sum(1 for e in history_entries if e.status == 'pending'),
            'by_action': {},
            'by_folder': {},
            'success_rate': 0.0,
            'generated_at': datetime.now().isoformat()
        }

        # Por tipo de acción
        for entry in history_entries:
            action = entry.action
            stats['by_action'][action] = stats['by_action'].get(action, 0) + 1

            # Por carpeta destino
            if entry.destination_folder:
                folder = entry.destination_folder
                stats['by_folder'][folder] = stats['by_folder'].get(folder, 0) + 1

        # Tasa de éxito
        if stats['total'] > 0:
            stats['success_rate'] = (stats['successful'] / stats['total']) * 100

        return stats

    def generate_client_report(self, client_stats: Dict) -> str:
        """Genera reporte por cliente"""
        report = f"""
╔════════════════════════════════════════════════════════════════╗
║        REPORTE POR CLIENTE - {datetime.now().strftime('%Y-%m-%d')}        ║
╚════════════════════════════════════════════════════════════════╝

"""
        for client, data in sorted(client_stats.items()):
            report += f"\n📋 {client}\n"
            report += f"{'─' * 62}\n"
            report += f"  Archivos:           {data.get('file_count', 0)}\n"
            report += f"  Últimos casos:      {', '.join(data.get('recent_cases', [])[:3])}\n"
            if data.get('adversaries'):
                report += f"  Adversarios:        {', '.join(data.get('adversaries', [])[:5])}\n"
            report += f"  Tasa de actividad:  {data.get('activity_rate', 0):.1f}%\n"

        return report

    def cleanup_old_reports(self, days: int = 30):
        """Elimina reportes antiguos"""
        try:
            import os
            from time import time

            cutoff_time = time() - (days * 86400)
            deleted_count = 0

            for file in self.export_dir.glob("*"):
                if file.is_file() and os.stat(file).st_mtime < cutoff_time:
                    file.unlink()
                    deleted_count += 1

            logger.info(f"🧹 {deleted_count} reportes antiguos eliminados (>{days} días)")
        except Exception as e:
            logger.error(f"Error limpiando reportes antiguos: {e}")
