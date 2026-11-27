#!/usr/bin/env python3
"""
make_zip.py — Generador de ZIP portable para repositorios Git
=============================================================
Coloca este script en la RAIZ de cualquier repositorio Git y ejecutalo:

    python make_zip.py

El script empaqueta en un .zip UNICAMENTE los archivos que Git incluiria
en un push (respetando .gitignore, .gitattributes y cualquier regla de
exclusion del repo), sin necesidad de que el repo tenga commits previos.

El archivo resultante se crea en el MISMO directorio donde se encuentra
el script, con el nombre del directorio raiz del repositorio.

Requisitos: Python 3.7+ y Git instalado y accesible en el PATH.
"""

import subprocess
import sys
import zipfile
import os
from pathlib import Path
from datetime import datetime


def get_repo_root() -> Path:
    """Devuelve la raiz del repositorio Git que contiene este script."""
    script_dir = Path(__file__).resolve().parent
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=script_dir,
            capture_output=True,
            text=True,
            check=True,
        )
        return Path(result.stdout.strip())
    except subprocess.CalledProcessError:
        print("ERROR: No se encontro un repositorio Git en este directorio.")
        print("   Asegurate de que el script este dentro de un repo inicializado con 'git init'.")
        sys.exit(1)


def get_tracked_files(repo_root: Path) -> list:
    """
    Devuelve todos los archivos que Git incluiria en un commit/push,
    respetando .gitignore, .gitattributes y las reglas de exclusion.

    Combina:
      - git ls-files          -> archivos ya en el indice (staged / tracked)
      - git ls-files --others -> archivos nuevos NO staged pero tampoco ignorados
    """
    def run_ls_files(*extra_flags):
        cmd = ["git", "ls-files", "--exclude-standard"] + list(extra_flags)
        result = subprocess.run(
            cmd,
            cwd=repo_root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode != 0:
            return []
        return [line for line in result.stdout.splitlines() if line.strip()]

    tracked   = run_ls_files()            # archivos ya en el indice
    untracked = run_ls_files("--others")  # archivos nuevos no staged

    # Combinar y deduplicar preservando orden
    seen = set()
    all_files = []
    for rel in tracked + untracked:
        if rel not in seen:
            seen.add(rel)
            full = repo_root / rel
            if full.is_file():   # descarta symlinks rotos o dirs
                all_files.append(full)

    return all_files


def make_zip(repo_root: Path, files: list) -> Path:
    """Crea el archivo ZIP y devuelve su ruta."""
    script_path = Path(__file__).resolve()
    repo_name   = repo_root.name
    timestamp   = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_name    = f"{repo_name}_{timestamp}.zip"
    zip_path    = repo_root / zip_name

    total = len(files)
    print(f"\nCreando  ->  {zip_name}")
    print(f"    Archivos a empaquetar: {total}\n")

    written = 0
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for idx, abs_path in enumerate(files, 1):
            rel_path = abs_path.relative_to(repo_root)
            # No incluir el propio ZIP ni este script en la salida
            if abs_path == zip_path or abs_path.resolve() == script_path:
                continue
            zf.write(abs_path, rel_path)
            written += 1
            # Barra de progreso liviana
            bar_len = 30
            filled  = int(bar_len * idx / total)
            bar     = "#" * filled + "." * (bar_len - filled)
            name_short = str(rel_path)[-50:] if len(str(rel_path)) > 50 else str(rel_path)
            print(f"\r    [{bar}] {idx}/{total}  {name_short:<50}", end="", flush=True)

    size_mb = zip_path.stat().st_size / 1_048_576
    print(f"\n\nZIP generado correctamente:")
    print(f"    {zip_path}")
    print(f"    Tamano: {size_mb:.2f} MB  -  {written} archivos")
    return zip_path


def main() -> None:
    repo_root = get_repo_root()
    print(f"Repositorio detectado: {repo_root}")

    files = get_tracked_files(repo_root)
    if not files:
        print("AVISO: No se encontraron archivos para empaquetar.")
        print("    Verifica que el repositorio tenga archivos o usa 'git add' primero.")
        sys.exit(0)

    make_zip(repo_root, files)


if __name__ == "__main__":
    main()
