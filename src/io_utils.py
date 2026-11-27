"""
Utilidades compartidas de conexión DuckDB, limpieza de texto y formateo de reportes.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

import duckdb

from config import CLEAN_DIR, DB_PATH, DUCKDB_TMP_DIR, RAW_DIR


def sql_path(path: Path) -> str:
    """Escapa una ruta de archivo para incrustarla en sentencias SQL de DuckDB."""
    return str(path).replace("\\", "/").replace("'", "''")


def make_duckdb_conn(
    db_path: Path | None = None,
    read_only: bool = False,
    memory_limit: str = "4GB",
) -> duckdb.DuckDBPyConnection:
    """
    Crea una conexión DuckDB configurada para procesamiento out-of-core.
    Si `db_path` es None, abre una sesión `:memory:`.
    """
    DUCKDB_TMP_DIR.mkdir(parents=True, exist_ok=True)
    target = str(db_path) if db_path is not None else ":memory:"
    con = duckdb.connect(target, read_only=read_only)
    con.execute(f"SET memory_limit='{memory_limit}'")
    con.execute(f"SET temp_directory='{sql_path(DUCKDB_TMP_DIR)}'")
    con.execute("SET preserve_insertion_order=false")
    return con


def clean_inei_name(raw_name: Any) -> str:
    """Elimina uno o más superíndices de notas al pie (ej. 'EL PORVENIR 18/ 20/') y espacios múltiples."""
    text = str(raw_name or "").strip()
    text = re.sub(r"(?:\s*\d+/)+\s*$", "", text)
    return re.sub(r"\s{2,}", " ", text).strip()


def fmt_num(val: Any, decimals: int = 2) -> str:
    """Formatea números con separador de miles para tablas Markdown."""
    if val is None:
        return "NULL"
    if isinstance(val, bool):
        return "TRUE" if val else "FALSE"
    if isinstance(val, int):
        return f"{val:,}"
    if isinstance(val, float):
        return f"{val:,.{decimals}f}"
    return str(val)


def md_table(headers: list[str], rows: list[list[Any]]) -> str:
    """Construye una tabla Markdown escapando caracteres pipe y saltos de línea."""
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for r in rows:
        cells = [str(c).replace("|", "\\|").replace("\n", " ") for c in r]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _sanitize_json_value(obj: Any) -> Any:
    """Convierte NaN/Infinity flotantes a None para producir JSON RFC-8259 estricto."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: _sanitize_json_value(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize_json_value(v) for v in obj]
    return obj


def write_json(path: Path, payload: dict[str, Any]) -> None:
    """Serializa un diccionario de auditoría a JSON UTF-8 estricto (sin NaN)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    clean_payload = _sanitize_json_value(payload)
    path.write_text(
        json.dumps(clean_payload, ensure_ascii=False, indent=2, default=str, allow_nan=False),
        encoding="utf-8",
    )


def compute_storage_summary() -> dict[str, Any]:
    """Calcula tamaños reales en disco de fuentes crudas, DuckDB y todos los Parquets."""
    raw_bytes = sum(p.stat().st_size for p in RAW_DIR.rglob("*") if p.is_file())
    db_bytes = DB_PATH.stat().st_size if DB_PATH.exists() else 0
    parquets = list(CLEAN_DIR.glob("*.parquet"))
    pq_bytes = sum(p.stat().st_size for p in parquets)
    mart_pq = CLEAN_DIR / "mart_monitor_extorsion.parquet"
    mart_bytes = mart_pq.stat().st_size if mart_pq.exists() else 0
    return {
        "raw_total_bytes": raw_bytes,
        "raw_total_gb_bin": round(raw_bytes / (1024 ** 3), 2),
        "raw_total_gb_dec": round(raw_bytes / (1000 ** 3), 2),
        "duckdb_size_kb": round(db_bytes / 1024, 2),
        "duckdb_size_mb_bin": round(db_bytes / (1024 ** 2), 2),
        "duckdb_size_mb_dec": round(db_bytes / (1000 ** 2), 2),
        "parquet_count": len(parquets),
        "parquet_total_mb_bin": round(pq_bytes / (1024 ** 2), 2),
        "mart_parquet_kb": round(mart_bytes / 1024, 2),
    }
