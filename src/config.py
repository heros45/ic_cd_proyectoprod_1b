"""
Configuración centralizada y catálogo de fuentes del proyecto
"Monitor Cívico de Riesgo Extorsivo".

Permite configurar la ruta de datos crudos mediante la variable de entorno
`RAW_DATA_DIR` para facilitar la replicación del pipeline en otras PCs.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = Path(os.getenv("RAW_DATA_DIR", str(BASE_DIR / "fuente_datos"))).resolve()
CLEAN_DIR = BASE_DIR / "data" / "clean"
AUDIT_DIR = BASE_DIR / "data" / "audit"
DOCS_DIR = BASE_DIR / "docs"
DUCKDB_TMP_DIR = AUDIT_DIR / "duckdb_tmp"
DB_PATH = CLEAN_DIR / "monitor_extorsion.duckdb"
MANIFEST_PATH = BASE_DIR / "sources_manifest.json"

YEARS = [2022, 2023, 2024, 2025, 2026]
RENAMU_YEARS = [2022, 2023, 2024, 2025]
PARTIAL_YEAR = 2026

MEF_FILES = {
    2022: RAW_DIR / "2022-Gasto.csv",
    2023: RAW_DIR / "2023-Gasto.csv",
    2024: RAW_DIR / "2024-Gasto.csv",
    2025: RAW_DIR / "2025-Gasto-Mensual.csv",
    2026: RAW_DIR / "2026-Gasto-Mensual.csv",
}
MEF_COMPARATIVO_FILE = RAW_DIR / "comparativo_gastos_2022_2026.csv"
SUNAT_FILE = RAW_DIR / "padron_reducido_ruc.txt"
SIDPOL_FILE = RAW_DIR / "SIDPOL_Peru_2018_2026.xlsx"
POBLACION_FILE = (
    RAW_DIR
    / "6894980-peru-poblacion-total-proyectada-al-30-de-junio-de-cada-ano-segun-departamento-provincia-y-distrito-2018-2026.xlsx"
)
RENAMU_DIR = RAW_DIR / "inei_renamu_2022_2023_2024_2025_csv"
RENAMU_FILES = {
    2022: RENAMU_DIR / "Base_RENAMU_2022_f.csv",
    2023: RENAMU_DIR / "Base-Datos_2023_f.csv",
    2024: RENAMU_DIR / "Base-Datos_2024_f.csv",
    2025: RENAMU_DIR / "Base-Datos_2025_f_.csv",
}


@dataclass(frozen=True)
class SourceSpec:
    """Describe una fuente cruda esperada por el pipeline y su origen oficial."""

    key: str
    relative_path: str
    portal_url: str
    description: str
    required_for_etl: bool = True


SOURCES_REGISTRY: tuple[SourceSpec, ...] = (
    SourceSpec(
        key="mef_2022",
        relative_path="2022-Gasto.csv",
        portal_url="https://datosabiertos.mef.gob.pe/dataset/presupuesto-y-ejecucion-de-gasto",
        description="MEF Presupuesto y Ejecución de Gasto 2022",
    ),
    SourceSpec(
        key="mef_2023",
        relative_path="2023-Gasto.csv",
        portal_url="https://datosabiertos.mef.gob.pe/dataset/presupuesto-y-ejecucion-de-gasto",
        description="MEF Presupuesto y Ejecución de Gasto 2023",
    ),
    SourceSpec(
        key="mef_2024",
        relative_path="2024-Gasto.csv",
        portal_url="https://datosabiertos.mef.gob.pe/dataset/presupuesto-y-ejecucion-de-gasto",
        description="MEF Presupuesto y Ejecución de Gasto 2024",
    ),
    SourceSpec(
        key="mef_2025",
        relative_path="2025-Gasto-Mensual.csv",
        portal_url="https://datosabiertos.mef.gob.pe/dataset/presupuesto-y-ejecucion-de-gasto",
        description="MEF Presupuesto y Ejecución de Gasto Mensual 2025",
    ),
    SourceSpec(
        key="mef_2026",
        relative_path="2026-Gasto-Mensual.csv",
        portal_url="https://datosabiertos.mef.gob.pe/dataset/presupuesto-y-ejecucion-de-gasto/resource/1904862a-a8c8-4b0f-ae2e-49e577996588",
        description="MEF Presupuesto y Ejecución de Gasto Mensual 2026 (parcial)",
    ),
    SourceSpec(
        key="mef_comparativo",
        relative_path="comparativo_gastos_2022_2026.csv",
        portal_url="https://datosabiertos.mef.gob.pe/dataset/comparacion-de-presupuesto-ejecucion-gasto",
        description="MEF Comparativo 2022-2026 (solo usado en Fase 1 para auditoría)",
        required_for_etl=False,
    ),
    SourceSpec(
        key="sidpol",
        relative_path="SIDPOL_Peru_2018_2026.xlsx",
        portal_url="https://observatorio.mininter.gob.pe/",
        description="Mininter / SIDPOL Denuncias Policiales 2018-2026",
    ),
    SourceSpec(
        key="inei_poblacion",
        relative_path="6894980-peru-poblacion-total-proyectada-al-30-de-junio-de-cada-ano-segun-departamento-provincia-y-distrito-2018-2026.xlsx",
        portal_url="https://www.gob.pe/institucion/inei/informes-publicaciones/6894980-peru-poblacion-total-proyectada-al-30-de-junio-de-cada-ano-segun-departamento-provincia-y-distrito-2018-2026",
        description="INEI Población Proyectada Distrital 2018-2026 y Catálogo UBIGEO",
    ),
    SourceSpec(
        key="sunat_ruc",
        relative_path="padron_reducido_ruc.txt",
        portal_url="https://www.sunat.gob.pe/descargaPRR/mrc137_padron_reducido.html",
        description="SUNAT Padrón Reducido RUC",
    ),
    SourceSpec(
        key="renamu_2022",
        relative_path="inei_renamu_2022_2023_2024_2025_csv/Base_RENAMU_2022_f.csv",
        portal_url="https://proyectos.inei.gob.pe/microdatos/",
        description="INEI RENAMU 2022",
    ),
    SourceSpec(
        key="renamu_2023",
        relative_path="inei_renamu_2022_2023_2024_2025_csv/Base-Datos_2023_f.csv",
        portal_url="https://proyectos.inei.gob.pe/microdatos/",
        description="INEI RENAMU 2023",
    ),
    SourceSpec(
        key="renamu_2024",
        relative_path="inei_renamu_2022_2023_2024_2025_csv/Base-Datos_2024_f.csv",
        portal_url="https://proyectos.inei.gob.pe/microdatos/",
        description="INEI RENAMU 2024",
    ),
    SourceSpec(
        key="renamu_2025",
        relative_path="inei_renamu_2022_2023_2024_2025_csv/Base-Datos_2025_f_.csv",
        portal_url="https://proyectos.inei.gob.pe/microdatos/",
        description="INEI RENAMU 2025",
    ),
)
