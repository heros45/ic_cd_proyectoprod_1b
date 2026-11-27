"""
Orquestador modular del pipeline "Monitor Cívico de Riesgo Extorsivo".

Permite ejecutar el flujo completo (Fases 0 a 6) o etapas individuales:
    python src/run_pipeline.py --all
    python src/run_pipeline.py --steps fetch etl validate package eda model
    python src/run_pipeline.py --steps eda model
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import RAW_DIR


ALL_STEPS = ["fetch", "inspect", "etl", "validate", "eda", "model", "package", "web"]
DEFAULT_STEPS = ["fetch", "etl", "validate", "eda", "model", "package", "web"]

STEP_FILES = {
    "inspect": SRC_DIR / "01_inspect_sources.py",
    "etl": SRC_DIR / "02_etl_duckdb.py",
    "validate": SRC_DIR / "03_validate_data.py",
    "package": SRC_DIR / "04_package_and_backup.py",
    "eda": SRC_DIR / "05_descriptive_eda.py",
    "model": SRC_DIR / "06_risk_gap_model.py",
    "web": SRC_DIR / "07_export_web_data.py",
}


def load_step_module(name: str, file_path: Path) -> ModuleType:
    """Carga dinámicamente un módulo de etapa del pipeline por ruta."""
    spec = importlib.util.spec_from_file_location(name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"No se pudo cargar el módulo: {file_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_fetch(download_missing: bool) -> None:
    fetch_mod = load_step_module("fetch_sources", SRC_DIR / "00_fetch_sources.py")
    summary = fetch_mod.ensure_sources(download_missing=download_missing)
    print(
        f"[fetch] RAW_DIR={summary['raw_dir']} | "
        f"Presentes={summary['present_count']} | Descargadas={summary['downloaded_count']} | "
        f"Faltantes={len(summary['missing'])}"
    )
    if not summary["ready"]:
        for item in summary["missing"]:
            print(f"  - Falta: {item['key']} -> {item['expected_path']}")
            print(f"    Portal oficial: {item['portal_url']}")
            print(f"    Mirror directo: {item['download_url']}")
        raise SystemExit(
            "Faltan archivos crudos requeridos. Colócalos en RAW_DIR o configura "
            "`download_url` en sources_manifest.json y usa --download-missing."
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Pipeline reproducible Monitor Cívico de Riesgo Extorsivo (DuckDB out-of-core)."
    )
    parser.add_argument(
        "--steps",
        nargs="+",
        choices=ALL_STEPS,
        default=DEFAULT_STEPS,
        help="Etapas a ejecutar en orden (por defecto: fetch etl validate eda model package web).",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Ejecuta todas las etapas en orden: fetch, inspect, etl, validate, eda, model, package, web.",
    )
    parser.add_argument(
        "--download-missing",
        action="store_true",
        help="Intenta descargar fuentes faltantes desde sources_manifest.json.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    steps = ALL_STEPS if args.all else args.steps
    print("=== Pipeline Monitor Cívico de Riesgo Extorsivo ===")
    print(f"RAW_DIR: {RAW_DIR}")
    print(f"Etapas seleccionadas: {steps}\n")

    for step in steps:
        print(f">>> Ejecutando etapa: {step}")
        if step == "fetch":
            run_fetch(download_missing=args.download_missing)
        else:
            mod = load_step_module(f"step_{step}", STEP_FILES[step])
            mod.main()
        print()


if __name__ == "__main__":
    main()
