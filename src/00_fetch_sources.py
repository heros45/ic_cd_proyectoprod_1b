"""
Verificador y descargador modular de fuentes crudas.

Comprueba si los archivos requeridos existen en `RAW_DIR`. Si faltan y existe
una `download_url` directa configurada en `sources_manifest.json`, descarga el
archivo (y descomprime `.zip` si corresponde) para replicar el pipeline en otra PC.
"""

from __future__ import annotations

import json
import sys
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

from config import MANIFEST_PATH, RAW_DIR, SOURCES_REGISTRY


def load_manifest_urls() -> dict[str, dict[str, Any]]:
    """Carga URLs directas opcionales desde `sources_manifest.json`."""
    if not MANIFEST_PATH.exists():
        return {}
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {item["key"]: item for item in data.get("sources", []) if "key" in item}


def download_stream(url: str, dest: Path, chunk_size: int = 1024 * 1024) -> None:
    """Descarga un archivo por streaming sin cargarlo completo en memoria."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "MonitorExtorsionPipeline/1.0"})
    downloaded = 0
    with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as out:
        total = resp.headers.get("Content-Length")
        total_mb = int(total) / (1024 * 1024) if total and total.isdigit() else None
        while True:
            chunk = resp.read(chunk_size)
            if not chunk:
                break
            out.write(chunk)
            downloaded += len(chunk)
            if total_mb:
                pct = 100.0 * (downloaded / (1024 * 1024)) / total_mb
                print(f"\r      Descargando {dest.name}: {pct:5.1f}%", end="", flush=True)
    if total_mb:
        print()


def ensure_sources(download_missing: bool = False, include_optional: bool = False) -> dict[str, Any]:
    """
    Verifica la disponibilidad local de todas las fuentes.
    Retorna un resumen con archivos presentes, descargados y faltantes.
    """
    manifest = load_manifest_urls()
    present: list[str] = []
    downloaded: list[str] = []
    missing: list[dict[str, str]] = []

    for spec in SOURCES_REGISTRY:
        if not include_optional and not spec.required_for_etl:
            continue

        target_path = RAW_DIR / spec.relative_path
        if target_path.exists():
            present.append(spec.relative_path)
            continue

        entry = manifest.get(spec.key, {})
        direct_url = (entry.get("download_url") or "").strip()

        if download_missing and direct_url:
            print(f"   -> Faltante '{spec.relative_path}'. Intentando descarga desde {direct_url}...")
            if direct_url.lower().endswith(".zip") and not spec.relative_path.lower().endswith(".zip"):
                zip_tmp = target_path.parent / f"_{spec.key}.zip"
                download_stream(direct_url, zip_tmp)
                with zipfile.ZipFile(zip_tmp, "r") as zf:
                    zf.extractall(target_path.parent)
                zip_tmp.unlink(missing_ok=True)
            else:
                download_stream(direct_url, target_path)

            if target_path.exists():
                downloaded.append(spec.relative_path)
                continue

        missing.append(
            {
                "key": spec.key,
                "expected_path": str(target_path),
                "portal_url": spec.portal_url,
                "download_url": direct_url or "(no configurada en sources_manifest.json)",
            }
        )

    return {
        "raw_dir": str(RAW_DIR),
        "present_count": len(present),
        "downloaded_count": len(downloaded),
        "missing": missing,
        "ready": len(missing) == 0,
    }


def main() -> None:
    download_flag = "--download" in sys.argv
    include_opt = "--include-optional" in sys.argv
    summary = ensure_sources(download_missing=download_flag, include_optional=include_opt)
    print(f"Directorio de datos crudos: {summary['raw_dir']}")
    print(f"Fuentes presentes: {summary['present_count']} | Descargadas: {summary['downloaded_count']} | Faltantes: {len(summary['missing'])}")
    for item in summary["missing"]:
        print(f"  [FALTA] {item['key']} -> {item['expected_path']}")
        print(f"          Portal oficial: {item['portal_url']}")
        print(f"          URL directa:    {item['download_url']}")
    if not summary["ready"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
