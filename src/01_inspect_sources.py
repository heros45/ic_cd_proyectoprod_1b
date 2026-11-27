"""
Fase 1: Inspección técnica de fuentes crudas y generación de diccionario preliminar.

Restricción técnica:
- Los archivos masivos del MEF (8-10 GB c/u) y SUNAT (1.5 GB) se procesan
  exclusivamente out-of-core con DuckDB (sin cargar tablas completas en Pandas).
- Pandas / openpyxl se usan únicamente para los archivos Excel pequeños
  (SIDPOL y Población Proyectada INEI) y para formatear muestras/resúmenes.

Salidas:
- data/audit/01_inspection_summary.json
- docs/01_diccionario_preliminar.md
"""

from __future__ import annotations

import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import duckdb
import openpyxl
import pandas as pd

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import (
    AUDIT_DIR,
    DOCS_DIR,
    MEF_COMPARATIVO_FILE,
    MEF_FILES,
    POBLACION_FILE,
    RENAMU_DIR,
    SIDPOL_FILE,
    SUNAT_FILE,
)
from io_utils import fmt_num, make_duckdb_conn, md_table, sql_path, write_json

MEF_INDIVIDUAL_FILES = list(MEF_FILES.values())


def detect_file_format(path: Path) -> dict[str, Any]:
    """Inspecciona los primeros bytes de un archivo texto/CSV para encoding y BOM."""
    with path.open("rb") as fh:
        head = fh.read(65536)

    has_bom = head.startswith(b"\xef\xbb\xbf")
    encoding = "utf-8-sig" if has_bom else "utf-8"
    try:
        head.decode(encoding)
    except UnicodeDecodeError:
        encoding = "cp1252"

    first_line = head.splitlines()[0].decode(encoding, errors="replace") if head else ""
    candidates = {",": first_line.count(","), ";": first_line.count(";"), "|": first_line.count("|"), "\t": first_line.count("\t")}
    sep = max(candidates, key=candidates.get)

    return {
        "encoding_detected": encoding,
        "duckdb_encoding": "utf-8" if encoding.startswith("utf-8") else "cp1252",
        "has_utf8_bom": has_bom,
        "delimiter": sep,
        "size_bytes": path.stat().st_size,
        "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
    }


def duckdb_schema_and_sample(
    con: duckdb.DuckDBPyConnection,
    path: Path,
    delim: str,
    encoding: str,
    sample_rows: int = 3,
    no_quotes: bool = False,
) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    """Obtiene esquema inferido (DESCRIBE) y filas de muestra sin cargar el archivo completo."""
    p = sql_path(path)
    enc_opt = f", encoding='{encoding}'" if encoding != "utf-8" else ""
    quote_opt = ", quote='', escape='', null_padding=true" if no_quotes else ", quote='\"', escape='\"'"

    # 1. Inferencia de tipos vía DESCRIBE sobre muestra de 20,000 filas (no lee todo el archivo)
    try:
        desc_rows = con.sql(
            f"DESCRIBE SELECT * FROM read_csv('{p}', delim='{delim}', header=true, "
            f"auto_detect=true, sample_size=20000{enc_opt}{quote_opt})"
        ).fetchall()
        schema = [{"column": r[0], "dtype_inferred": r[1]} for r in desc_rows]
    except duckdb.Error:
        desc_rows = con.sql(
            f"DESCRIBE SELECT * FROM read_csv('{p}', delim='{delim}', header=true, "
            f"all_varchar=true{enc_opt}{quote_opt})"
        ).fetchall()
        schema = [{"column": r[0], "dtype_inferred": r[1]} for r in desc_rows]

    # 2. Muestras reales en modo all_varchar=true para evitar ConversionException y preservar ceros
    rel = con.sql(
        f"SELECT * FROM read_csv('{p}', delim='{delim}', header=true, "
        f"all_varchar=true{enc_opt}{quote_opt}) LIMIT {sample_rows}"
    )
    rows = rel.fetchall()
    samples = [dict(zip(rel.columns, [None if v is None else str(v) for v in r])) for r in rows]
    return schema, samples


def inspect_mef_individual(con: duckdb.DuckDBPyConnection, path: Path) -> dict[str, Any]:
    """Inspecciona en una sola pasada un archivo CSV individual del MEF."""
    t0 = time.time()
    fmt = detect_file_format(path)
    schema, samples = duckdb_schema_and_sample(
        con, path, fmt["delimiter"], fmt["duckdb_encoding"], sample_rows=3, no_quotes=False
    )
    col_names = [s["column"] for s in schema]
    p = sql_path(path)
    src = f"read_csv('{p}', delim='{fmt['delimiter']}', header=true, all_varchar=true, quote='\"', escape='\"')"

    # Consulta única sobre todo el archivo (out-of-core)
    agg = con.sql(
        f"""
        SELECT
            COUNT(*) AS total_rows,
            COUNT(DISTINCT ANO_EJE) AS n_anios,
            LIST(DISTINCT ANO_EJE ORDER BY ANO_EJE) AS anios,
            COUNT(DISTINCT MES_EJE) AS n_meses,
            LIST(DISTINCT TRY_CAST(MES_EJE AS INT) ORDER BY TRY_CAST(MES_EJE AS INT)) AS meses,
            SUM(CASE WHEN NIVEL_GOBIERNO IS NULL OR TRIM(NIVEL_GOBIERNO) = '' THEN 1 ELSE 0 END) AS null_nivel_gob,
            SUM(CASE WHEN DEPARTAMENTO_EJECUTORA IS NULL OR TRIM(DEPARTAMENTO_EJECUTORA) = '' THEN 1 ELSE 0 END) AS null_dpto,
            SUM(CASE WHEN PROVINCIA_EJECUTORA IS NULL OR TRIM(PROVINCIA_EJECUTORA) = '' THEN 1 ELSE 0 END) AS null_prov,
            SUM(CASE WHEN DISTRITO_EJECUTORA IS NULL OR TRIM(DISTRITO_EJECUTORA) = '' THEN 1 ELSE 0 END) AS null_dist,
            SUM(CASE WHEN PROGRAMA_PPTO IS NULL OR TRIM(PROGRAMA_PPTO) = '' THEN 1 ELSE 0 END) AS null_pp,
            SUM(CASE WHEN TRIM(NIVEL_GOBIERNO) = 'M' THEN 1 ELSE 0 END) AS rows_gob_local,
            SUM(CASE WHEN TRIM(NIVEL_GOBIERNO) = 'M' AND TRIM(PROGRAMA_PPTO) = '0030' THEN 1 ELSE 0 END) AS rows_gob_local_pp0030,
            SUM(TRY_CAST(MONTO_PIA AS DOUBLE)) AS total_pia,
            SUM(TRY_CAST(MONTO_PIM AS DOUBLE)) AS total_pim,
            SUM(TRY_CAST(MONTO_DEVENGADO AS DOUBLE)) AS total_devengado,
            SUM(CASE WHEN TRIM(NIVEL_GOBIERNO) = 'M' AND TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_PIA AS DOUBLE) ELSE 0 END) AS gl_pp0030_pia,
            SUM(CASE WHEN TRIM(NIVEL_GOBIERNO) = 'M' AND TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_PIM AS DOUBLE) ELSE 0 END) AS gl_pp0030_pim,
            SUM(CASE WHEN TRIM(NIVEL_GOBIERNO) = 'M' AND TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_DEVENGADO AS DOUBLE) ELSE 0 END) AS gl_pp0030_devengado
        FROM {src}
        """
    ).fetchall()[0]

    by_nivel = con.sql(
        f"""
        SELECT
            TRIM(NIVEL_GOBIERNO) AS nivel,
            ANY_VALUE(TRIM(NIVEL_GOBIERNO_NOMBRE)) AS nivel_nombre,
            COUNT(*) AS filas,
            SUM(TRY_CAST(MONTO_PIM AS DOUBLE)) AS pim,
            SUM(TRY_CAST(MONTO_DEVENGADO AS DOUBLE)) AS devengado
        FROM {src}
        GROUP BY TRIM(NIVEL_GOBIERNO)
        ORDER BY filas DESC
        """
    ).fetchall()

    by_mes_pp0030 = con.sql(
        f"""
        SELECT
            TRY_CAST(MES_EJE AS INT) AS mes,
            COUNT(*) AS filas_gl_pp0030,
            SUM(TRY_CAST(MONTO_PIM AS DOUBLE)) AS pim,
            SUM(TRY_CAST(MONTO_DEVENGADO AS DOUBLE)) AS devengado
        FROM {src}
        WHERE TRIM(NIVEL_GOBIERNO) = 'M' AND TRIM(PROGRAMA_PPTO) = '0030'
        GROUP BY TRY_CAST(MES_EJE AS INT)
        ORDER BY mes
        """
    ).fetchall()

    elapsed = round(time.time() - t0, 2)
    return {
        "file": path.name,
        "format": fmt,
        "schema": schema,
        "column_names": col_names,
        "sample_rows": samples,
        "elapsed_sec": elapsed,
        "stats": {
            "total_rows": agg[0],
            "n_anios": agg[1],
            "anios": agg[2],
            "n_meses": agg[3],
            "meses": agg[4],
            "null_nivel_gob": agg[5],
            "null_dpto": agg[6],
            "null_prov": agg[7],
            "null_dist": agg[8],
            "null_pp": agg[9],
            "rows_gob_local": agg[10],
            "rows_gob_local_pp0030": agg[11],
            "total_pia": agg[12],
            "total_pim": agg[13],
            "total_devengado": agg[14],
            "gl_pp0030_pia": agg[15],
            "gl_pp0030_pim": agg[16],
            "gl_pp0030_devengado": agg[17],
        },
        "by_nivel_gobierno": [
            {"nivel": r[0], "nombre": r[1], "filas": r[2], "pim": r[3], "devengado": r[4]}
            for r in by_nivel
        ],
        "by_mes_gl_pp0030": [
            {"mes": r[0], "filas": r[1], "pim": r[2], "devengado": r[3]}
            for r in by_mes_pp0030
        ],
    }


def inspect_mef_comparativo(con: duckdb.DuckDBPyConnection, path: Path) -> dict[str, Any]:
    """Inspecciona comparativo_gastos_2022_2026.csv en una sola pasada con DuckDB."""
    t0 = time.time()
    fmt = detect_file_format(path)
    schema, samples = duckdb_schema_and_sample(
        con, path, fmt["delimiter"], fmt["duckdb_encoding"], sample_rows=3, no_quotes=False
    )
    col_names = [s["column"] for s in schema]
    p = sql_path(path)
    src = f"read_csv('{p}', delim='{fmt['delimiter']}', header=true, all_varchar=true, quote='\"', escape='\"')"

    years = [2022, 2023, 2024, 2025, 2026]
    year_exprs = []
    for y in years:
        year_exprs.append(f"SUM(TRY_CAST(PIA_{y} AS DOUBLE)) AS total_pia_{y}")
        year_exprs.append(f"SUM(TRY_CAST(PIM_{y} AS DOUBLE)) AS total_pim_{y}")
        year_exprs.append(f"SUM(TRY_CAST(DEVENGADO_{y} AS DOUBLE)) AS total_dev_{y}")
        year_exprs.append(
            f"SUM(CASE WHEN TRIM(NIVEL_GOBIERNO)='M' AND TRIM(PROGRAMA_PPTO)='0030' THEN TRY_CAST(PIA_{y} AS DOUBLE) ELSE 0 END) AS gl_pp0030_pia_{y}"
        )
        year_exprs.append(
            f"SUM(CASE WHEN TRIM(NIVEL_GOBIERNO)='M' AND TRIM(PROGRAMA_PPTO)='0030' THEN TRY_CAST(PIM_{y} AS DOUBLE) ELSE 0 END) AS gl_pp0030_pim_{y}"
        )
        year_exprs.append(
            f"SUM(CASE WHEN TRIM(NIVEL_GOBIERNO)='M' AND TRIM(PROGRAMA_PPTO)='0030' THEN TRY_CAST(DEVENGADO_{y} AS DOUBLE) ELSE 0 END) AS gl_pp0030_dev_{y}"
        )

    row = con.sql(
        f"""
        SELECT
            COUNT(*) AS total_rows,
            COUNT(DISTINCT KEY_VALUE) AS distinct_keys,
            SUM(CASE WHEN TRIM(NIVEL_GOBIERNO) = 'M' THEN 1 ELSE 0 END) AS rows_gob_local,
            SUM(CASE WHEN TRIM(NIVEL_GOBIERNO) = 'M' AND TRIM(PROGRAMA_PPTO) = '0030' THEN 1 ELSE 0 END) AS rows_gob_local_pp0030,
            SUM(CASE WHEN DISTRITO_EJECUTORA IS NULL OR TRIM(DISTRITO_EJECUTORA) = '' THEN 1 ELSE 0 END) AS null_dist,
            {', '.join(year_exprs)}
        FROM {src}
        """
    ).fetchall()[0]

    yearly_totals = {}
    idx = 5
    for y in years:
        yearly_totals[str(y)] = {
            "total_pia": row[idx],
            "total_pim": row[idx + 1],
            "total_devengado": row[idx + 2],
            "gl_pp0030_pia": row[idx + 3],
            "gl_pp0030_pim": row[idx + 4],
            "gl_pp0030_devengado": row[idx + 5],
        }
        idx += 6

    by_nivel = con.sql(
        f"""
        SELECT
            TRIM(NIVEL_GOBIERNO) AS nivel,
            ANY_VALUE(TRIM(NIVEL_GOBIERNO_NOMBRE)) AS nivel_nombre,
            COUNT(*) AS filas
        FROM {src}
        GROUP BY TRIM(NIVEL_GOBIERNO)
        ORDER BY filas DESC
        """
    ).fetchall()

    elapsed = round(time.time() - t0, 2)
    return {
        "file": path.name,
        "format": fmt,
        "schema": schema,
        "column_names": col_names,
        "sample_rows": samples,
        "elapsed_sec": elapsed,
        "stats": {
            "total_rows": row[0],
            "distinct_keys": row[1],
            "rows_gob_local": row[2],
            "rows_gob_local_pp0030": row[3],
            "null_dist": row[4],
        },
        "yearly_totals": yearly_totals,
        "by_nivel_gobierno": [{"nivel": r[0], "nombre": r[1], "filas": r[2]} for r in by_nivel],
    }


def inspect_sunat(con: duckdb.DuckDBPyConnection, path: Path) -> dict[str, Any]:
    """Inspecciona padron_reducido_ruc.txt con DuckDB (encoding cp1252, pipe-delimited)."""
    t0 = time.time()
    fmt = detect_file_format(path)
    p = sql_path(path)
    schema, samples = duckdb_schema_and_sample(
        con, path, fmt["delimiter"], fmt["duckdb_encoding"], sample_rows=3, no_quotes=True
    )

    src = (
        f"read_csv('{p}', delim='|', header=true, encoding='cp1252', "
        f"all_varchar=true, quote='', escape='', null_padding=true)"
    )

    agg = con.sql(
        f"""
        SELECT
            COUNT(*) AS total_rows,
            COUNT(DISTINCT RUC) AS distinct_ruc,
            SUM(CASE WHEN UBIGEO IS NULL OR TRIM(UBIGEO) IN ('', '-') THEN 1 ELSE 0 END) AS ubigeo_vacio_guion,
            SUM(CASE WHEN REGEXP_MATCHES(TRIM(COALESCE(UBIGEO, '')), '^[0-9]{{6}}$') THEN 1 ELSE 0 END) AS ubigeo_6digitos,
            SUM(CASE WHEN TRIM("ESTADO DEL CONTRIBUYENTE") = 'ACTIVO' AND TRIM("CONDICIÓN DE DOMICILIO") = 'HABIDO' THEN 1 ELSE 0 END) AS activo_habido,
            SUM(CASE WHEN TRIM("ESTADO DEL CONTRIBUYENTE") = 'ACTIVO' AND TRIM("CONDICIÓN DE DOMICILIO") = 'HABIDO'
                      AND REGEXP_MATCHES(TRIM(COALESCE(UBIGEO, '')), '^[0-9]{{6}}$') THEN 1 ELSE 0 END) AS activo_habido_ubigeo_ok
        FROM {src}
        """
    ).fetchall()[0]

    top_estados = con.sql(
        f"""
        SELECT TRIM("ESTADO DEL CONTRIBUYENTE") AS estado, COUNT(*) AS n
        FROM {src}
        GROUP BY 1
        ORDER BY n DESC
        LIMIT 10
        """
    ).fetchall()

    top_cond = con.sql(
        f"""
        SELECT TRIM("CONDICIÓN DE DOMICILIO") AS cond, COUNT(*) AS n
        FROM {src}
        GROUP BY 1
        ORDER BY n DESC
        LIMIT 10
        """
    ).fetchall()

    ubigeo_patterns = con.sql(
        f"""
        SELECT
            CASE
                WHEN UBIGEO IS NULL THEN '<NULL>'
                WHEN TRIM(UBIGEO) = '-' THEN '-'
                WHEN TRIM(UBIGEO) = '' THEN '<EMPTY>'
                WHEN REGEXP_MATCHES(TRIM(UBIGEO), '^[0-9]{{6}}$') THEN '6_DIGITOS_NUMERICOS'
                ELSE 'OTRO_LEN_' || CAST(LENGTH(TRIM(UBIGEO)) AS VARCHAR)
            END AS patron_ubigeo,
            COUNT(*) AS n,
            ANY_VALUE(TRIM(UBIGEO)) AS ejemplo
        FROM {src}
        GROUP BY 1
        ORDER BY n DESC
        """
    ).fetchall()

    elapsed = round(time.time() - t0, 2)
    return {
        "file": path.name,
        "format": fmt,
        "schema": schema,
        "sample_rows": samples,
        "elapsed_sec": elapsed,
        "stats": {
            "total_rows": agg[0],
            "distinct_ruc": agg[1],
            "ubigeo_vacio_guion": agg[2],
            "ubigeo_6digitos": agg[3],
            "activo_habido": agg[4],
            "activo_habido_ubigeo_ok": agg[5],
        },
        "top_estados": [{"estado": r[0], "n": r[1]} for r in top_estados],
        "top_condiciones": [{"condicion": r[0], "n": r[1]} for r in top_cond],
        "ubigeo_patterns": [{"patron": r[0], "n": r[1], "ejemplo": r[2]} for r in ubigeo_patterns],
    }


def inspect_renamu(con: duckdb.DuckDBPyConnection, renamu_dir: Path) -> dict[str, Any]:
    """Inspecciona todos los CSV de INEI RENAMU y compara sus esquemas."""
    csv_files = sorted(renamu_dir.glob("*.csv"))
    pdf_files = sorted(renamu_dir.glob("*.pdf"))
    files_info = []

    for path in csv_files:
        fmt = detect_file_format(path)
        p = sql_path(path)
        schema, samples = duckdb_schema_and_sample(
            con, path, fmt["delimiter"], fmt["duckdb_encoding"], sample_rows=3
        )
        src = f"read_csv('{p}', delim='{fmt['delimiter']}', header=true, all_varchar=true, quote='\"', escape='\"')"
        agg = con.sql(
            f"""
            SELECT
                COUNT(*) AS total_rows,
                COUNT(DISTINCT Ubigeo) AS distinct_ubigeo,
                LIST(DISTINCT "Año" ORDER BY "Año") AS anios,
                SUM(CASE WHEN Ubigeo IS NULL OR TRIM(Ubigeo) = '' THEN 1 ELSE 0 END) AS null_ubigeo,
                SUM(CASE WHEN REGEXP_MATCHES(TRIM(COALESCE(Ubigeo, '')), '^[0-9]{{6}}$') THEN 1 ELSE 0 END) AS ubigeo_6dig,
                MIN(LENGTH(TRIM(Ubigeo))) AS min_len_ubigeo,
                MAX(LENGTH(TRIM(Ubigeo))) AS max_len_ubigeo
            FROM {src}
            """
        ).fetchall()[0]

        # Muestra reducida (primeras 12 columnas) para legibilidad en reporte
        short_samples = [
            {k: v for i, (k, v) in enumerate(row.items()) if i < 12}
            for row in samples
        ]

        files_info.append(
            {
                "file": path.name,
                "format": fmt,
                "num_columns": len(schema),
                "schema": schema,
                "sample_rows_first12": short_samples,
                "stats": {
                    "total_rows": agg[0],
                    "distinct_ubigeo": agg[1],
                    "anios": agg[2],
                    "null_ubigeo": agg[3],
                    "ubigeo_6dig": agg[4],
                    "min_len_ubigeo": agg[5],
                    "max_len_ubigeo": agg[6],
                },
            }
        )

    return {
        "pdf_dictionaries": [p.name for p in pdf_files],
        "csv_files": files_info,
    }


def inspect_sidpol(path: Path) -> dict[str, Any]:
    """Inspecciona todas las hojas de SIDPOL_Peru_2018_2026.xlsx con openpyxl/pandas."""
    t0 = time.time()
    xl = pd.ExcelFile(path, engine="openpyxl")
    sheets_out = []

    for sheet in xl.sheet_names:
        df = xl.parse(sheet_name=sheet, dtype=str)
        # Normalizar espacios en nombres de columna sin alterar el nombre original en reporte
        cols_info = []
        for col in df.columns:
            ser = df[col]
            non_null = int(ser.notna().sum())
            nulls = int(ser.isna().sum())
            n_unique = int(ser.nunique(dropna=True))
            cols_info.append(
                {
                    "column": str(col),
                    "dtype_pandas_raw": str(ser.dtype),
                    "non_null": non_null,
                    "nulls": nulls,
                    "n_unique": n_unique,
                }
            )

        samples = df.head(3).fillna("<NULL>").to_dict(orient="records")

        # Detección de columnas clave
        unique_summary: dict[str, Any] = {}
        for col in df.columns:
            cu = str(col).upper()
            if any(k in cu for k in ["ANIO", "AÑO", "DELITO", "TIPO", "MODALIDAD", "PMODAL"]):
                vc = df[col].fillna("<NULL>").value_counts().to_dict()
                unique_summary[str(col)] = {str(k): int(v) for k, v in vc.items()}

        # Verificar cobertura de meses por año si existe ANIO y MES
        anio_col = next((c for c in df.columns if str(c).upper() in ("ANIO", "AÑO")), None)
        mes_col = next((c for c in df.columns if str(c).upper() == "MES"), None)
        meses_por_anio = {}
        if anio_col and mes_col:
            for y, grp in df.groupby(anio_col, dropna=False):
                meses = sorted(
                    {str(m).strip() for m in grp[mes_col].dropna().unique()},
                    key=lambda x: (int(x) if x.isdigit() else 999, x),
                )
                meses_por_anio[str(y)] = meses

        # Verificar columnas geográficas / UBIGEO
        geo_summary: dict[str, Any] = {}
        for col in df.columns:
            cu = str(col).upper()
            if any(k in cu for k in ["UBI", "DPTO", "DEP", "PROV", "DIST"]):
                ser = df[col].dropna().astype(str).str.strip()
                lens = ser.str.len().value_counts().to_dict()
                geo_summary[str(col)] = {
                    "n_unique": int(ser.nunique()),
                    "lengths": {str(k): int(v) for k, v in lens.items()},
                    "examples": ser.drop_duplicates().head(8).tolist(),
                }

        sheets_out.append(
            {
                "sheet": sheet,
                "rows": int(len(df)),
                "cols": int(len(df.columns)),
                "columns_info": cols_info,
                "sample_rows": samples,
                "unique_summary": unique_summary,
                "meses_por_anio": meses_por_anio,
                "geo_summary": geo_summary,
            }
        )

    return {
        "file": path.name,
        "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
        "sheet_names": xl.sheet_names,
        "elapsed_sec": round(time.time() - t0, 2),
        "sheets": sheets_out,
    }


def inspect_poblacion(path: Path) -> dict[str, Any]:
    """Inspecciona el Excel de población proyectada INEI 2018-2026."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet_names = list(wb.sheetnames)
    sheet_name = sheet_names[0]
    ws = wb[sheet_name]
    raw_rows = list(ws.iter_rows(values_only=True))
    wb.close()

    # Localizar fila de inicio de datos (donde aparece '000000' o UBIGEO de 6 dígitos)
    header_idx = None
    data_start_idx = None
    for idx, row in enumerate(raw_rows):
        if row and str(row[0]).strip().upper() == "UBIGEO":
            header_idx = idx
        if row and isinstance(row[0], str) and re.fullmatch(r"\d{6}", row[0].strip()):
            data_start_idx = idx
            break

    # Construir tabla limpia desde data_start_idx (y verificar notas al pie al final)
    years = [str(x) for x in raw_rows[header_idx + 1][2:11]] if header_idx is not None else []
    columns = ["UBIGEO", "Departamento_Provincia_Distrito"] + [f"pob_{y}" for y in years]

    valid_rows = []
    trailing_notes = []
    for row in raw_rows[data_start_idx:]:
        ub = row[0] if row else None
        if ub is not None and re.fullmatch(r"\d{6}", str(ub).strip()):
            valid_rows.append(list(row[: len(columns)]))
        elif row and any(c is not None for c in row):
            trailing_notes.append([c for c in row if c is not None])

    df = pd.DataFrame(valid_rows, columns=columns)
    ub_str = df["UBIGEO"].astype(str).str.strip()
    n_nacional = int((ub_str == "000000").sum())
    n_dpto = int(((ub_str != "000000") & ub_str.str.endswith("0000")).sum())
    n_prov = int((~ub_str.str.endswith("0000") & ub_str.str.endswith("00")).sum())
    n_dist = int((~ub_str.str.endswith("00")).sum())

    # Muestras específicamente de filas distritales + primeras 3 filas de datos
    dist_samples = df[~ub_str.str.endswith("00")].head(3).to_dict(orient="records")
    top_samples = df.head(3).to_dict(orient="records")

    non_numeric_examples = []
    cols_info = []
    for c in df.columns:
        if c.startswith("pob_"):
            num = pd.to_numeric(df[c], errors="coerce")
            non_num_mask = df[c].notna() & num.isna()
            non_num_cnt = int(non_num_mask.sum())
            if non_num_cnt > 0:
                for val in df.loc[non_num_mask, c].astype(str).unique()[:3]:
                    non_numeric_examples.append(f"{c}: {val}")
            cols_info.append({
                "column": c,
                "dtype": f"{df[c].dtype} (no-num: {non_num_cnt})" if non_num_cnt else "int64",
                "nulls": int(df[c].isna().sum()),
                "non_numeric": non_num_cnt,
                "min": str(int(num.min())) if num.notna().any() else None,
                "max": str(int(num.max())) if num.notna().any() else None,
            })
        else:
            cols_info.append({
                "column": c,
                "dtype": str(df[c].dtype),
                "nulls": int(df[c].isna().sum()),
                "non_numeric": 0,
                "min": None,
                "max": None,
            })

    footnote_names_count = int(df["Departamento_Provincia_Distrito"].astype(str).str.contains(r"\d+/\s*$", regex=True).sum())

    return {
        "file": path.name,
        "size_mb": round(path.stat().st_size / (1024 * 1024), 2),
        "sheet_names": sheet_names,
        "header_rows_detected": {
            "title_rows": [list(r[:4]) for r in raw_rows[: data_start_idx]],
            "data_start_excel_row_1based": data_start_idx + 1,
        },
        "total_data_rows": int(len(df)),
        "breakdown_ubigeo": {
            "nacional_000000": n_nacional,
            "departamentos_XX0000": n_dpto,
            "provincias_XXYY00": n_prov,
            "distritos_XXYYZZ": n_dist,
            "distinct_ubigeo": int(ub_str.nunique()),
        },
        "quality_notes": {
            "non_numeric_pob_examples": non_numeric_examples,
            "names_with_footnote_suffix": footnote_names_count,
        },
        "columns_info": cols_info,
        "sample_rows_top": top_samples,
        "sample_rows_distritos": dist_samples,
        "trailing_notes": trailing_notes,
    }


def write_markdown_dictionary(data: dict[str, Any], out_path: Path) -> None:
    """Genera docs/01_diccionario_preliminar.md a partir de los resultados de inspección."""
    lines: list[str] = []
    add = lines.append

    add("# Diccionario Preliminar de Datos y Diagnóstico Inicial (Fase 1)")
    add("")
    add(f"- **Proyecto:** Monitor Cívico de Riesgo Extorsivo")
    add(f"- **Fecha de inspección:** {data['generated_at']}")
    add(f"- **Motor de inspección:** DuckDB {data['versions']['duckdb']} (out-of-core para CSV/TXT masivos) + pandas {data['versions']['pandas']} / openpyxl {data['versions']['openpyxl']} (Excel)")
    add("")
    add("## 1. Resumen Ejecutivo de Fuentes Recibidas")
    add("")

    summary_rows = []
    for m in data["mef_individual"]:
        summary_rows.append([
            f"MEF Individual (`{m['file']}`)",
            f"{m['format']['size_mb']:,.2f} MB",
            m["format"]["encoding_detected"],
            repr(m["format"]["delimiter"]),
            fmt_num(m["stats"]["total_rows"]),
            len(m["schema"]),
            f"Años: {m['stats']['anios']}; Meses: {m['stats']['meses']}",
        ])
    comp = data["mef_comparativo"]
    summary_rows.append([
        f"MEF Comparativo (`{comp['file']}`)",
        f"{comp['format']['size_mb']:,.2f} MB",
        comp["format"]["encoding_detected"],
        repr(comp["format"]["delimiter"]),
        fmt_num(comp["stats"]["total_rows"]),
        len(comp["schema"]),
        "Columnas anuales 2022–2026 (pivoteado)",
    ])
    sunat = data["sunat"]
    summary_rows.append([
        f"SUNAT Padrón RUC (`{sunat['file']}`)",
        f"{sunat['format']['size_mb']:,.2f} MB",
        sunat["format"]["encoding_detected"],
        repr(sunat["format"]["delimiter"]),
        fmt_num(sunat["stats"]["total_rows"]),
        len(sunat["schema"]),
        "Pipe final genera columna vacía extra",
    ])
    sid = data["sidpol"]
    total_sid_rows = sum(s["rows"] for s in sid["sheets"])
    summary_rows.append([
        f"SIDPOL (`{sid['file']}`)",
        f"{sid['size_mb']:,.2f} MB",
        "XLSX (openpyxl)",
        "Excel",
        f"{fmt_num(total_sid_rows)} (7 hojas)",
        "5–6 por hoja",
        "7 hojas (`Temp2`..`Temp7`); verificar UBIGEO",
    ])
    pob = data["poblacion"]
    summary_rows.append([
        f"INEI Población (`{pob['file'][:40]}...xlsx`)",
        f"{pob['size_mb']:,.2f} MB",
        "XLSX (openpyxl)",
        "Excel",
        fmt_num(pob["total_data_rows"]),
        len(pob["columns_info"]),
        f"{pob['breakdown_ubigeo']['distritos_XXYYZZ']} distritos + totales nac/dep/prov",
    ])
    for r in data["renamu"]["csv_files"]:
        summary_rows.append([
            f"INEI RENAMU (`{r['file']}`)",
            f"{r['format']['size_mb']:,.2f} MB",
            r["format"]["encoding_detected"],
            repr(r["format"]["delimiter"]),
            fmt_num(r["stats"]["total_rows"]),
            r["num_columns"],
            f"Año(s): {r['stats']['anios']}",
        ])

    add(md_table(
        ["Fuente / Archivo", "Tamaño", "Encoding", "Separador", "Registros", "Columnas", "Observación clave"],
        summary_rows,
    ))
    add("")

    # ------------------------------------------------------------------
    # SECCIÓN 2: COMPARACIÓN MEF INDIVIDUALES VS COMPARATIVO
    # ------------------------------------------------------------------
    add("## 2. Reconciliación MEF: `comparativo_gastos_2022_2026.csv` vs. 5 Archivos Individuales")
    add("")

    # Comparación de esquemas entre los 5 individuales
    base_cols = data["mef_individual"][0]["column_names"]
    schema_diffs_indiv = []
    for m in data["mef_individual"][1:]:
        cset = m["column_names"]
        if cset != base_cols:
            only_base = [c for c in base_cols if c not in cset]
            only_cur = [c for c in cset if c not in base_cols]
            schema_diffs_indiv.append(f"- `{m['file']}` difiere de `2022-Gasto.csv`: solo en 2022={only_base}, solo en {m['file']}={only_cur}")
    if not schema_diffs_indiv:
        add("- **Esquema entre los 5 archivos individuales (2022–2026):** Idéntico (exactamente las mismas **63 columnas** en el mismo orden).")
    else:
        add("\n".join(schema_diffs_indiv))

    comp_cols = set(comp["column_names"])
    indiv_cols = set(base_cols)
    only_indiv = [c for c in base_cols if c not in comp_cols]
    only_comp = [c for c in comp["column_names"] if c not in indiv_cols]
    common_cols = [c for c in base_cols if c in comp_cols]

    add(f"- **Columnas comunes:** {len(common_cols)} columnas descriptivas/clasificadoras.")
    add(f"- **Columnas exclusivas de los archivos individuales (`{len(only_indiv)}`):** `{', '.join(only_indiv)}`")
    add(f"- **Columnas exclusivas de `comparativo_gastos_2022_2026.csv` (`{len(only_comp)}`):** `KEY_VALUE` + 35 columnas anuales (`PIA_2022`..`GIRADO_2026`, 7 métricas × 5 años).")
    add("")

    # Tabla comparativa numérica año por año
    reconcil_rows = []
    for m in data["mef_individual"]:
        yr = str(m["stats"]["anios"][0]) if m["stats"]["anios"] else "?"
        cy = comp["yearly_totals"].get(yr, {})
        st = m["stats"]
        diff_gl_pim = (st["gl_pp0030_pim"] or 0.0) - (cy.get("gl_pp0030_pim") or 0.0)
        diff_gl_dev = (st["gl_pp0030_devengado"] or 0.0) - (cy.get("gl_pp0030_devengado") or 0.0)
        reconcil_rows.append([
            yr,
            m["file"],
            str(st["meses"]),
            fmt_num(st["rows_gob_local_pp0030"]),
            fmt_num(st["gl_pp0030_pim"]),
            fmt_num(cy.get("gl_pp0030_pim")),
            fmt_num(diff_gl_pim),
            fmt_num(st["gl_pp0030_devengado"]),
            fmt_num(cy.get("gl_pp0030_devengado")),
            fmt_num(diff_gl_dev),
        ])

    add("### 2.1 Comparación Cuantitativa (Gobiernos Locales `NIVEL_GOBIERNO='M'` + `PROGRAMA_PPTO='0030'`)")
    add("")
    add(md_table(
        [
            "Año",
            "Archivo Individual",
            "MES_EJE únicos",
            "Filas GL+PP0030 (Indiv)",
            "PIM Indiv (S/)",
            "PIM Comparativo (S/)",
            "Diff PIM (Indiv - Comp)",
            "Devengado Indiv (S/)",
            "Devengado Comparativo (S/)",
            "Diff Dev (Indiv - Comp)",
        ],
        reconcil_rows,
    ))
    add("")

    # Desglose mensual para detectar si 2025/2026 mensual es flujo o acumulado
    add("### 2.2 Verificación de `MES_EJE` en archivos individuales (GL + PP 0030)")
    add("")
    for m in data["mef_individual"]:
        meses_info = m["by_mes_gl_pp0030"]
        add(f"**`{m['file']}`** ({len(meses_info)} valor(es) de `MES_EJE` en GL+PP0030):")
        add("")
        add(md_table(
            ["MES_EJE", "Filas GL+PP0030", "Suma MONTO_PIM (S/)", "Suma MONTO_DEVENGADO (S/)"],
            [[r["mes"], fmt_num(r["filas"]), fmt_num(r["pim"]), fmt_num(r["devengado"])] for r in meses_info],
        ))
        add("")

    # ------------------------------------------------------------------
    # SECCIÓN 3: DICCIONARIO DE VARIABLES POR FUENTE
    # ------------------------------------------------------------------
    add("## 3. Diccionario Preliminar de Variables por Fuente")
    add("")

    # 3.1 MEF Individual
    add("### 3.1 MEF — Archivos Individuales de Gasto (`2022-Gasto.csv` a `2026-Gasto-Mensual.csv`)")
    add("")
    mef0 = data["mef_individual"][0]
    add(f"- **Esquema:** 63 columnas idénticas en los 5 archivos (UTF-8, separador `,`, comillas dobles).")
    add("- **Distribución por archivo:**")
    for m in data["mef_individual"]:
        st = m["stats"]
        add(
            f"  - `{m['file']}`: {fmt_num(st['total_rows'])} filas totales | "
            f"{fmt_num(st['rows_gob_local'])} filas GL (`M`) | "
            f"{fmt_num(st['rows_gob_local_pp0030'])} filas GL+PP0030 | "
            f"nulos en `DISTRITO_EJECUTORA`: {fmt_num(st['null_dist'])}"
        )
    add("")
    add(md_table(
        ["#", "Columna", "Tipo inferido (DuckDB)", "Descripción preliminar / rol"],
        [[i + 1, c["column"], c["dtype_inferred"], "Campo oficial Consulta Amigable MEF"] for i, c in enumerate(mef0["schema"])],
    ))
    add("")
    add("**3 filas de muestra (`2025-Gasto-Mensual.csv`):**")
    add("")
    mef25 = next((m for m in data["mef_individual"] if "2025" in m["file"]), mef0)
    add("```json")
    add(json.dumps(mef25["sample_rows"], ensure_ascii=False, indent=2))
    add("```")
    add("")

    # 3.2 MEF Comparativo
    add("### 3.2 MEF — Consolidado Comparativo (`comparativo_gastos_2022_2026.csv`)")
    add("")
    add(
        f"- **Registros:** {fmt_num(comp['stats']['total_rows'])} filas "
        f"({fmt_num(comp['stats']['distinct_keys'])} `KEY_VALUE` distintos) | "
        f"GL (`M`): {fmt_num(comp['stats']['rows_gob_local'])} | "
        f"GL + PP 0030: {fmt_num(comp['stats']['rows_gob_local_pp0030'])} | "
        f"nulos en `DISTRITO_EJECUTORA`: {fmt_num(comp['stats']['null_dist'])}"
    )
    add("")
    add(md_table(
        ["#", "Columna", "Tipo inferido (DuckDB)"],
        [[i + 1, c["column"], c["dtype_inferred"]] for i, c in enumerate(comp["schema"])],
    ))
    add("")
    add("**3 filas de muestra (`comparativo_gastos_2022_2026.csv`):**")
    add("")
    add("```json")
    add(json.dumps(comp["sample_rows"], ensure_ascii=False, indent=2))
    add("```")
    add("")

    # 3.3 SIDPOL
    add("### 3.3 SIDPOL (`SIDPOL_Peru_2018_2026.xlsx`)")
    add("")
    add(f"- **Hojas detectadas ({len(sid['sheet_names'])}):** `{', '.join(sid['sheet_names'])}`")
    add("")
    for sh in sid["sheets"]:
        add(f"#### Hoja `{sh['sheet']}` ({fmt_num(sh['rows'])} filas × {sh['cols']} columnas)")
        add("")
        add(md_table(
            ["Columna", "Tipo lectura", "No nulos", "Nulos", "Valores únicos"],
            [[c["column"], c["dtype_pandas_raw"], fmt_num(c["non_null"]), fmt_num(c["nulls"]), fmt_num(c["n_unique"])] for c in sh["columns_info"]],
        ))
        add("")
        if sh["unique_summary"]:
            add("**Valores únicos de años / delitos / modalidades:**")
            add("")
            for cname, vc in sh["unique_summary"].items():
                items_str = ", ".join([f"`{k}` ({fmt_num(v)})" for k, v in vc.items()])
                add(f"- **{cname}:** {items_str}")
            add("")
        if sh["meses_por_anio"]:
            add("**Cobertura de meses (`MES`) por `ANIO`:**")
            add("")
            for y, ms in sorted(sh["meses_por_anio"].items()):
                add(f"- `{y}`: {len(ms)} mes(es) -> `{ms}`")
            add("")
        if sh["geo_summary"]:
            add("**Columnas geográficas / UBIGEO en esta hoja:**")
            add("")
            for gcol, ginfo in sh["geo_summary"].items():
                add(f"- `{gcol}`: {ginfo['n_unique']} únicos | longitudes={ginfo['lengths']} | ejemplos={ginfo['examples']}")
            add("")
        add("**3 filas de muestra:**")
        add("")
        add("```json")
        add(json.dumps(sh["sample_rows"], ensure_ascii=False, indent=2))
        add("```")
        add("")

    # 3.4 INEI Población
    add("### 3.4 INEI Población Proyectada (`6894980-...xlsx`)")
    add("")
    add(f"- **Hoja:** `{pob['sheet_names'][0]}` | Filas de cabecera institucional antes de datos: filas 1–{pob['header_rows_detected']['data_start_excel_row_1based'] - 1}")
    add(
        f"- **Registros válidos de UBIGEO:** {fmt_num(pob['total_data_rows'])} "
        f"(Nacional: {pob['breakdown_ubigeo']['nacional_000000']}, "
        f"Departamentos: {pob['breakdown_ubigeo']['departamentos_XX0000']}, "
        f"Provincias: {pob['breakdown_ubigeo']['provincias_XXYY00']}, "
        f"Distritos: {pob['breakdown_ubigeo']['distritos_XXYYZZ']})"
    )
    add(
        f"- **Calidad detectada:** {pob['quality_notes']['names_with_footnote_suffix']} nombres con superíndice de nota (`1/`, `7/`, etc.); "
        f"valores no numéricos en columnas de población: `{pob['quality_notes']['non_numeric_pob_examples']}`"
    )
    add("")
    add(md_table(
        ["Columna normalizada", "Tipo", "Nulos", "Mínimo", "Máximo"],
        [[c["column"], c["dtype"], c["nulls"], c["min"] or "-", c["max"] or "-"] for c in pob["columns_info"]],
    ))
    add("")
    add("**3 filas de muestra (nivel distrital):**")
    add("")
    add("```json")
    add(json.dumps(pob["sample_rows_distritos"], ensure_ascii=False, indent=2))
    add("```")
    add("")

    # 3.5 SUNAT
    add("### 3.5 SUNAT — Padrón Reducido RUC (`padron_reducido_ruc.txt`)")
    add("")
    ss = sunat["stats"]
    add(
        f"- **Registros totales:** {fmt_num(ss['total_rows'])} ({fmt_num(ss['distinct_ruc'])} RUC distintos) | "
        f"Encoding: `{sunat['format']['encoding_detected']}` | Delimitador: `|` (con `|` final en cada línea)"
    )
    add(
        f"- **Subconjunto `ACTIVO` y `HABIDO`:** {fmt_num(ss['activo_habido'])} | "
        f"Con UBIGEO válido (6 dígitos): {fmt_num(ss['activo_habido_ubigeo_ok'])}"
    )
    add("")
    add(md_table(
        ["#", "Columna", "Tipo inferido (DuckDB)"],
        [[i + 1, c["column"], c["dtype_inferred"]] for i, c in enumerate(sunat["schema"])],
    ))
    add("")
    add("**Distribución `ESTADO DEL CONTRIBUYENTE` (Top 10):**")
    add("")
    add(md_table(["Estado", "Registros"], [[x["estado"], fmt_num(x["n"])] for x in sunat["top_estados"]]))
    add("")
    add("**Distribución `CONDICIÓN DE DOMICILIO` (Top 10):**")
    add("")
    add(md_table(["Condición", "Registros"], [[x["condicion"], fmt_num(x["n"])] for x in sunat["top_condiciones"]]))
    add("")
    add("**Formato de `UBIGEO` en SUNAT:**")
    add("")
    add(md_table(["Patrón", "Registros", "Ejemplo"], [[x["patron"], fmt_num(x["n"]), x["ejemplo"]] for x in sunat["ubigeo_patterns"]]))
    add("")
    add("**3 filas de muestra (`padron_reducido_ruc.txt`):**")
    add("")
    add("```json")
    add(json.dumps(sunat["sample_rows"], ensure_ascii=False, indent=2))
    add("```")
    add("")

    # 3.6 INEI RENAMU
    add("### 3.6 INEI RENAMU (`inei_renamu_2022_2023_2024_2025_csv/`)")
    add("")
    add(f"- **Diccionarios PDF adjuntos:** `{', '.join(data['renamu']['pdf_dictionaries'])}`")
    add("")
    for rf in data["renamu"]["csv_files"]:
        st = rf["stats"]
        add(f"#### `{rf['file']}`")
        add(
            f"- **Registros:** {fmt_num(st['total_rows'])} | UBIGEOs únicos: {fmt_num(st['distinct_ubigeo'])} | "
            f"Columnas: {rf['num_columns']} | Año(s): `{st['anios']}` | "
            f"UBIGEO 6 dígitos: {fmt_num(st['ubigeo_6dig'])} (min_len={st['min_len_ubigeo']}, max_len={st['max_len_ubigeo']}, nulos={st['null_ubigeo']})"
        )
        add("")
        add("**3 filas de muestra (primeras 12 columnas):**")
        add("")
        add("```json")
        add(json.dumps(rf["sample_rows_first12"], ensure_ascii=False, indent=2))
        add("```")
        add("")
        add("<details>")
        add(f"<summary>Listado completo de las {rf['num_columns']} variables recibidas en {rf['file']}</summary>")
        add("")
        add(md_table(
            ["#", "Columna", "Tipo inferido (DuckDB)"],
            [[i + 1, c["column"], c["dtype_inferred"]] for i, c in enumerate(rf["schema"])],
        ))
        add("")
        add("</details>")
        add("")

    # ------------------------------------------------------------------
    # SECCIÓN 4: OBSERVACIONES INICIALES DE CALIDAD Y ALERTAS PARA FASE 2
    # ------------------------------------------------------------------
    add("## 4. Observaciones Iniciales de Calidad y Decisiones Requeridas antes de Fase 2")
    add("")
    add("1. **Formato de UBIGEO por fuente:**")
    add("   - **MEF:** No trae una columna `UBIGEO` única de 6 dígitos, sino 3 columnas separadas (`DEPARTAMENTO_EJECUTORA`, `PROVINCIA_EJECUTORA`, `DISTRITO_EJECUTORA`, cada una de 2 dígitos). Además existen filas de nivel Gobierno Regional (`R`) y Gobierno Nacional (`E`) o ejecutoras provinciales (`XXYY01`).")
    add("   - **SUNAT:** `UBIGEO` viene en formato texto, con valores `'-'` o vacíos para contribuyentes sin domicilio ubicado; los válidos tienen 6 dígitos.")
    add("   - **INEI Población:** Contiene 6 dígitos (`000000` nacional, `XX0000` departamento, `XXYY00` provincia, `XXYYZZ` distrito); deben filtrarse únicamente los registros distritales (`NOT LIKE '%00'`) y conservar el cero a la izquierda (`CHAR(6)`).")
    add("   - **INEI RENAMU:** Trae `Ubigeo` de 6 dígitos además de `ccdd`, `ccpp`, `ccdi` separados.")
    add("   - **SIDPOL:** Ver sección 3.3 para confirmar qué nivel geográfico trae exactamente cada hoja (departamento vs. provincia/distrito/UBIGEO).")
    add("2. **Encoding y delimitadores heterogéneos:**")
    add("   - MEF y RENAMU usan UTF-8 / UTF-8 con BOM (`\\xef\\xbb\\xbf`), separados por `,` y `;` respectivamente.")
    add("   - SUNAT `padron_reducido_ruc.txt` usa `CP1252` / `Latin-1`, separador `|` y un pipe extra al final de cada línea.")
    add("3. **Integridad de MEF comparativo vs. archivos individuales:** Revisar sección 2.1 y 2.2 para confirmar la fuente canónica del ETL.")
    add("")

    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    t_start = time.time()
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    con = make_duckdb_conn()
    results: dict[str, Any] = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "versions": {
            "duckdb": duckdb.__version__,
            "pandas": pd.__version__,
            "openpyxl": openpyxl.__version__,
        },
    }

    print("[1/5] Inspeccionando 5 archivos individuales del MEF con DuckDB...")
    results["mef_individual"] = []
    for path in MEF_INDIVIDUAL_FILES:
        print(f"   -> {path.name}")
        res = inspect_mef_individual(con, path)
        results["mef_individual"].append(res)
        print(f"      {res['stats']['total_rows']:,} filas en {res['elapsed_sec']}s")

    print("[2/5] Inspeccionando comparativo_gastos_2022_2026.csv con DuckDB...")
    results["mef_comparativo"] = inspect_mef_comparativo(con, MEF_COMPARATIVO_FILE)
    print(f"   -> {results['mef_comparativo']['stats']['total_rows']:,} filas en {results['mef_comparativo']['elapsed_sec']}s")

    print("[3/5] Inspeccionando padron_reducido_ruc.txt (SUNAT) con DuckDB...")
    results["sunat"] = inspect_sunat(con, SUNAT_FILE)
    print(f"   -> {results['sunat']['stats']['total_rows']:,} filas en {results['sunat']['elapsed_sec']}s")

    print("[4/5] Inspeccionando CSVs de INEI RENAMU con DuckDB...")
    results["renamu"] = inspect_renamu(con, RENAMU_DIR)
    for rf in results["renamu"]["csv_files"]:
        print(f"   -> {rf['file']}: {rf['stats']['total_rows']:,} filas, {rf['num_columns']} cols")

    print("[5/5] Inspeccionando archivos Excel (SIDPOL y Población INEI)...")
    results["sidpol"] = inspect_sidpol(SIDPOL_FILE)
    print(f"   -> {SIDPOL_FILE.name}: {len(results['sidpol']['sheets'])} hojas en {results['sidpol']['elapsed_sec']}s")
    results["poblacion"] = inspect_poblacion(POBLACION_FILE)
    print(f"   -> {POBLACION_FILE.name}: {results['poblacion']['total_data_rows']:,} filas")

    con.close()

    json_path = AUDIT_DIR / "01_inspection_summary.json"
    json_path.write_text(json.dumps(results, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    md_path = DOCS_DIR / "01_diccionario_preliminar.md"
    write_markdown_dictionary(results, md_path)

    print(f"\nFase 1 completada en {round(time.time() - t_start, 2)}s.")
    print(f"JSON auditoría: {json_path}")
    print(f"Diccionario MD: {md_path}")


if __name__ == "__main__":
    main()
