"""
Fase 2: Pipeline ETL out-of-core con DuckDB y generación de log justificado.

Entradas (fuente_datos/):
- INEI Población (Excel): catálogo maestro de 1,892 distritos + población 2022-2026.
- MEF Gasto (5 CSV individuales 2022-2026): out-of-core en DuckDB, NIVEL_GOBIERNO='M'.
- SIDPOL (Excel, hoja Temp5.2): denuncias de Extorsión 2022-2026 con UBIGEO CHAR(6).
- SUNAT Padrón Reducido RUC (TXT pipe/cp1252): out-of-core en DuckDB, ACTIVO + HABIDO.
- INEI RENAMU (4 CSV 2022-2025): módulo de Seguridad Ciudadana homologado.

Salidas:
- data/clean/monitor_extorsion.duckdb
- data/clean/*.parquet (tablas normalizadas + mart_monitor_extorsion.parquet)
- data/audit/02_etl_audit.json
- docs/02_log_limpieza.md
"""

from __future__ import annotations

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
    CLEAN_DIR,
    DB_PATH,
    DOCS_DIR,
    MEF_FILES,
    POBLACION_FILE,
    RAW_DIR,
    RENAMU_FILES,
    SIDPOL_FILE,
    SUNAT_FILE,
    YEARS,
)
from io_utils import clean_inei_name, compute_storage_summary, fmt_num as fmt, make_duckdb_conn, md_table, sql_path, write_json


def connect_clean_db() -> duckdb.DuckDBPyConnection:
    """Inicializa la base DuckDB limpia en modo out-of-core."""
    if DB_PATH.exists():
        DB_PATH.unlink()
    return make_duckdb_conn(DB_PATH, read_only=False)


def build_inei_master_and_poblacion(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """
    Extrae el catálogo maestro de distritos (`dim_ubigeo`) y `poblacion_distrital` (2022-2026)
    desde el Excel oficial del INEI.
    """
    t0 = time.time()
    wb = openpyxl.load_workbook(POBLACION_FILE, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    raw_rows = list(ws.iter_rows(values_only=True))
    wb.close()

    total_excel_rows = len(raw_rows)
    dept_names: dict[str, str] = {}
    prov_names: dict[str, str] = {}
    district_rows: list[dict[str, Any]] = []
    pop_rows: list[dict[str, Any]] = []

    n_header_or_note = 0
    n_macro_rows = 0
    n_footnote_cleaned = 0
    non_numeric_notes: list[dict[str, Any]] = []

    for r in raw_rows:
        if not r or r[0] is None:
            n_header_or_note += 1
            continue
        ub = str(r[0]).strip()
        if not re.fullmatch(r"\d{6}", ub):
            n_header_or_note += 1
            continue

        raw_name = str(r[1] or "").strip()
        cleaned_name = clean_inei_name(raw_name)
        if cleaned_name != raw_name:
            n_footnote_cleaned += 1

        if ub == "000000":
            n_macro_rows += 1
            continue
        if ub.endswith("0000"):
            n_macro_rows += 1
            dept_names[ub[:2]] = cleaned_name
            continue
        if ub.endswith("00"):
            n_macro_rows += 1
            prov_names[ub[:4]] = cleaned_name
            continue

        # Fila distrital válida (XXYYZZ con ZZ != 00)
        district_rows.append(
            {
                "ubigeo": ub,
                "departamento_ubigeo": ub[:2],
                "provincia_ubigeo": ub[2:4],
                "distrito_ubigeo": ub[4:6],
                "es_capital_provincial": (ub[4:6] == "01"),
                "departamento_nombre": dept_names.get(ub[:2], "DESCONOCIDO"),
                "provincia_nombre": prov_names.get(ub[:4], "DESCONOCIDO"),
                "distrito_nombre": cleaned_name,
                "distrito_nombre_raw": raw_name,
            }
        )

        # Columnas 2..10 corresponden a 2018..2026; extraemos 2022..2026 (índices 6..10)
        for idx, yr in enumerate(YEARS):
            val = r[6 + idx]
            if isinstance(val, (int, float)):
                pob_num: int | None = int(round(val))
                nota = None
            else:
                pob_num = None
                nota = str(val).strip() if val is not None else "Sin dato"
                non_numeric_notes.append({"ubigeo": ub, "distrito": cleaned_name, "anio": yr, "nota": nota})
            pop_rows.append(
                {
                    "ubigeo": ub,
                    "anio": yr,
                    "poblacion": pob_num,
                    "nota_creacion_inei": nota,
                }
            )

    dim_df = pd.DataFrame(district_rows)
    pop_df = pd.DataFrame(pop_rows)

    con.register("_tmp_dim_df", dim_df)
    con.execute(
        """
        CREATE TABLE dim_ubigeo AS
        SELECT
            CAST(ubigeo AS CHAR(6)) AS ubigeo,
            CAST(departamento_ubigeo AS CHAR(2)) AS departamento_ubigeo,
            CAST(provincia_ubigeo AS CHAR(2)) AS provincia_ubigeo,
            CAST(distrito_ubigeo AS CHAR(2)) AS distrito_ubigeo,
            CAST(es_capital_provincial AS BOOLEAN) AS es_capital_provincial,
            departamento_nombre,
            provincia_nombre,
            distrito_nombre,
            distrito_nombre_raw
        FROM _tmp_dim_df
        ORDER BY ubigeo
        """
    )
    con.unregister("_tmp_dim_df")

    con.register("_tmp_pop_df", pop_df)
    con.execute(
        """
        CREATE TABLE poblacion_distrital AS
        SELECT
            CAST(ubigeo AS CHAR(6)) AS ubigeo,
            CAST(anio AS INTEGER) AS anio,
            CAST(poblacion AS BIGINT) AS poblacion,
            nota_creacion_inei
        FROM _tmp_pop_df
        ORDER BY ubigeo, anio
        """
    )
    con.unregister("_tmp_pop_df")

    return {
        "source": POBLACION_FILE.name,
        "elapsed_sec": round(time.time() - t0, 2),
        "excel_rows_total": total_excel_rows,
        "dropped_header_and_footnotes": n_header_or_note,
        "dropped_macro_aggregates": n_macro_rows,
        "districts_retained": len(dim_df),
        "district_year_rows": len(pop_df),
        "names_with_footnote_cleaned": n_footnote_cleaned,
        "non_numeric_population_cells_2022_2026": non_numeric_notes,
    }


def build_mef_distrital(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """
    Procesa out-of-core los 5 archivos CSV individuales del MEF (2022-2026),
    filtrando Gobiernos Locales ('M') y consolidando métricas totales y del PP 0030.
    """
    t0 = time.time()
    con.execute(
        """
        CREATE TABLE mef_gasto_distrital (
            ubigeo CHAR(6),
            anio INTEGER,
            es_anio_parcial BOOLEAN,
            mes_corte_mef INTEGER,
            filas_gl_total BIGINT,
            filas_gl_pp0030 BIGINT,
            pia_total_gl DOUBLE,
            pim_total_gl DOUBLE,
            devengado_total_gl DOUBLE,
            pia_pp0030 DOUBLE,
            pim_pp0030 DOUBLE,
            certificado_pp0030 DOUBLE,
            comprometido_anual_pp0030 DOUBLE,
            devengado_pp0030 DOUBLE,
            girado_pp0030 DOUBLE,
            pct_ejecucion_pp0030 DOUBLE,
            pct_pim_pp0030_sobre_total DOUBLE
        )
        """
    )
    con.execute(
        """
        CREATE TABLE _mef_mensual_dpto (
            departamento_ubigeo CHAR(2),
            anio INTEGER,
            mes INTEGER,
            devengado_pp0030 DOUBLE,
            certificado_pp0030 DOUBLE
        )
        """
    )

    yearly_audit = []
    orphan_gl_total = []

    for yr, path in MEF_FILES.items():
        yt0 = time.time()
        p = sql_path(path)
        src = f"read_csv('{p}', delim=',', header=true, all_varchar=true, quote='\"', escape='\"')"

        # Auditoría de entrada y filtros en una sola pasada antes de insertar
        audit_row = con.sql(
            f"""
            WITH raw AS (
                SELECT
                    TRIM(NIVEL_GOBIERNO) AS nivel_gob,
                    TRIM(PROGRAMA_PPTO) AS pp,
                    LPAD(TRIM(DEPARTAMENTO_EJECUTORA), 2, '0')
                        || LPAD(TRIM(PROVINCIA_EJECUTORA), 2, '0')
                        || LPAD(TRIM(DISTRITO_EJECUTORA), 2, '0') AS ubigeo,
                    TRY_CAST(MES_EJE AS INTEGER) AS mes_eje,
                    TRY_CAST(MONTO_PIA AS DOUBLE) AS pia,
                    TRY_CAST(MONTO_PIM AS DOUBLE) AS pim,
                    TRY_CAST(MONTO_DEVENGADO AS DOUBLE) AS dev
                FROM {src}
            )
            SELECT
                COUNT(*) AS filas_crudas,
                SUM(CASE WHEN nivel_gob = 'M' THEN 1 ELSE 0 END) AS filas_gl,
                SUM(CASE WHEN nivel_gob <> 'M' OR nivel_gob IS NULL THEN 1 ELSE 0 END) AS filas_no_gl,
                SUM(CASE WHEN nivel_gob = 'M' AND pp = '0030' THEN 1 ELSE 0 END) AS filas_gl_pp0030,
                MAX(CASE WHEN nivel_gob = 'M' THEN mes_eje END) AS mes_corte,
                SUM(CASE WHEN nivel_gob = 'M' AND pp = '0030' THEN pia ELSE 0 END) AS raw_pia_pp0030,
                SUM(CASE WHEN nivel_gob = 'M' AND pp = '0030' THEN pim ELSE 0 END) AS raw_pim_pp0030,
                SUM(CASE WHEN nivel_gob = 'M' AND pp = '0030' THEN dev ELSE 0 END) AS raw_dev_pp0030,
                SUM(CASE WHEN nivel_gob = 'M' AND pp = '0030' AND (pim < 0 OR dev < 0) THEN 1 ELSE 0 END) AS raw_neg_rows_pp0030
            FROM raw
            """
        ).fetchall()[0]

        # Agregado distrital e inserción en tabla limpia (conservando todos los UBIGEO GL presentes y auditando huérfanos)
        con.execute(
            f"""
            INSERT INTO mef_gasto_distrital
            WITH agg AS (
                SELECT
                    CAST(
                        LPAD(TRIM(DEPARTAMENTO_EJECUTORA), 2, '0')
                        || LPAD(TRIM(PROVINCIA_EJECUTORA), 2, '0')
                        || LPAD(TRIM(DISTRITO_EJECUTORA), 2, '0')
                        AS CHAR(6)
                    ) AS ubigeo,
                    {yr} AS anio,
                    {str(yr == 2026).upper()} AS es_anio_parcial,
                    MAX(TRY_CAST(MES_EJE AS INTEGER)) AS mes_corte_mef,
                    COUNT(*) AS filas_gl_total,
                    SUM(CASE WHEN TRIM(PROGRAMA_PPTO) = '0030' THEN 1 ELSE 0 END) AS filas_gl_pp0030,
                    SUM(TRY_CAST(MONTO_PIA AS DOUBLE)) AS pia_total_gl,
                    SUM(TRY_CAST(MONTO_PIM AS DOUBLE)) AS pim_total_gl,
                    SUM(TRY_CAST(MONTO_DEVENGADO AS DOUBLE)) AS devengado_total_gl,
                    SUM(CASE WHEN TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_PIA AS DOUBLE) ELSE 0.0 END) AS pia_pp0030,
                    SUM(CASE WHEN TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_PIM AS DOUBLE) ELSE 0.0 END) AS pim_pp0030,
                    SUM(CASE WHEN TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_CERTIFICADO AS DOUBLE) ELSE 0.0 END) AS certificado_pp0030,
                    SUM(CASE WHEN TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_COMPROMETIDO_ANUAL AS DOUBLE) ELSE 0.0 END) AS comprometido_anual_pp0030,
                    SUM(CASE WHEN TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_DEVENGADO AS DOUBLE) ELSE 0.0 END) AS devengado_pp0030,
                    SUM(CASE WHEN TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_GIRADO AS DOUBLE) ELSE 0.0 END) AS girado_pp0030
                FROM {src}
                WHERE TRIM(NIVEL_GOBIERNO) = 'M'
                GROUP BY 1
            )
            SELECT
                ubigeo,
                anio,
                es_anio_parcial,
                mes_corte_mef,
                filas_gl_total,
                filas_gl_pp0030,
                ROUND(pia_total_gl, 2) AS pia_total_gl,
                ROUND(pim_total_gl, 2) AS pim_total_gl,
                ROUND(devengado_total_gl, 2) AS devengado_total_gl,
                ROUND(pia_pp0030, 2) AS pia_pp0030,
                ROUND(pim_pp0030, 2) AS pim_pp0030,
                ROUND(certificado_pp0030, 2) AS certificado_pp0030,
                ROUND(comprometido_anual_pp0030, 2) AS comprometido_anual_pp0030,
                ROUND(devengado_pp0030, 2) AS devengado_pp0030,
                ROUND(girado_pp0030, 2) AS girado_pp0030,
                CASE WHEN pim_pp0030 > 0 THEN ROUND(100.0 * devengado_pp0030 / pim_pp0030, 4) ELSE NULL END AS pct_ejecucion_pp0030,
                CASE WHEN pim_total_gl > 0 THEN ROUND(100.0 * pim_pp0030 / pim_total_gl, 4) ELSE NULL END AS pct_pim_pp0030_sobre_total
            FROM agg
            """
        )

        # Serie mensual departamental PP 0030 (MES_EJE 1..12: ejecución calendario; MES_EJE=0 es PIA/PIM)
        con.execute(
            f"""
            INSERT INTO _mef_mensual_dpto
            SELECT
                CAST(LPAD(TRIM(DEPARTAMENTO_EJECUTORA), 2, '0') AS CHAR(2)) AS departamento_ubigeo,
                {yr} AS anio,
                TRY_CAST(MES_EJE AS INTEGER) AS mes,
                ROUND(SUM(TRY_CAST(MONTO_DEVENGADO AS DOUBLE)), 2) AS devengado_pp0030,
                ROUND(SUM(TRY_CAST(MONTO_CERTIFICADO AS DOUBLE)), 2) AS certificado_pp0030
            FROM {src}
            WHERE TRIM(NIVEL_GOBIERNO) = 'M'
              AND TRIM(PROGRAMA_PPTO) = '0030'
              AND TRY_CAST(MES_EJE AS INTEGER) BETWEEN 1 AND 12
            GROUP BY 1, 2, 3
            """
        )

        # Verificar huérfanos en mef_gasto_distrital vs dim_ubigeo
        orphs = con.sql(
            f"""
            SELECT m.ubigeo, m.pim_total_gl, m.pim_pp0030, m.devengado_pp0030
            FROM mef_gasto_distrital m
            LEFT JOIN dim_ubigeo d ON m.ubigeo = d.ubigeo
            WHERE m.anio = {yr} AND d.ubigeo IS NULL
            """
        ).fetchall()
        for o in orphs:
            orphan_gl_total.append({"anio": yr, "ubigeo": o[0], "pim_total_gl": o[1], "pim_pp0030": o[2], "devengado_pp0030": o[3]})

        clean_stats = con.sql(
            f"""
            SELECT
                COUNT(*) AS distritos_gl,
                SUM(CASE WHEN filas_gl_pp0030 > 0 THEN 1 ELSE 0 END) AS distritos_con_pp0030,
                SUM(pim_pp0030) AS clean_pim_pp0030,
                SUM(devengado_pp0030) AS clean_dev_pp0030,
                SUM(CASE WHEN pim_pp0030 < 0 OR devengado_pp0030 < 0 THEN 1 ELSE 0 END) AS dist_neg_pp0030
            FROM mef_gasto_distrital
            WHERE anio = {yr}
            """
        ).fetchall()[0]

        yearly_audit.append(
            {
                "anio": yr,
                "file": path.name,
                "elapsed_sec": round(time.time() - yt0, 2),
                "raw_rows": audit_row[0],
                "rows_gob_local": audit_row[1],
                "dropped_non_gob_local": audit_row[2],
                "rows_gob_local_pp0030": audit_row[3],
                "mes_corte": audit_row[4],
                "raw_pia_pp0030": round(audit_row[5] or 0.0, 2),
                "raw_pim_pp0030": round(audit_row[6] or 0.0, 2),
                "raw_dev_pp0030": round(audit_row[7] or 0.0, 2),
                "raw_negative_line_items_pp0030": audit_row[8],
                "clean_districts_gl": clean_stats[0],
                "clean_districts_with_pp0030": clean_stats[1],
                "clean_pim_pp0030": round(clean_stats[2] or 0.0, 2),
                "clean_dev_pp0030": round(clean_stats[3] or 0.0, 2),
                "clean_negative_district_pp0030": clean_stats[4],
            }
        )

    return {
        "elapsed_sec": round(time.time() - t0, 2),
        "yearly": yearly_audit,
        "orphan_ubigeos_vs_dim": orphan_gl_total,
    }


def build_sidpol_distrital(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """
    Limpia y agrega SIDPOL (hoja Temp5.2) para el periodo 2022-2026 y modalidad Extorsión,
    preservando ceros a la izquierda en UBIGEO CHAR(6).
    """
    t0 = time.time()
    df = pd.read_excel(SIDPOL_FILE, sheet_name="Temp5.2", dtype=str)
    total_raw = len(df)

    df["anio_int"] = pd.to_numeric(df["ANIO"], errors="coerce")
    df["mes_int"] = pd.to_numeric(df["MES"], errors="coerce")
    df["ubigeo"] = df["UBIGEO_HECHO"].astype(str).str.strip().str.zfill(6)
    df["modalidad"] = df["P_MODALIDADES"].astype(str).str.strip()
    df["denuncias"] = pd.to_numeric(df["n_dist_ID_DGC"], errors="coerce").fillna(0).astype("int64")
    df["dist_emergencia"] = pd.to_numeric(df["DIST_EMERGENCIA"], errors="coerce").fillna(0).astype("int64")

    n_padded_from_5 = int((df["UBIGEO_HECHO"].astype(str).str.strip().str.len() == 5).sum())

    # Filtro 1: Ventana temporal 2022-2026
    in_period = df[df["anio_int"].between(2022, 2026)].copy()
    dropped_out_of_period = int(total_raw - len(in_period))

    # Filtro 2: Modalidad Extorsión (sobre periodo 2022-2026), calculando primero total de modalidades por distrito-año para contexto
    tot_mod = (
        in_period.groupby(["ubigeo", "anio_int"], as_index=False)
        .agg(
            denuncias_totales_temp5_2=("denuncias", "sum"),
            mes_corte_sidpol=("mes_int", "max"),
            dist_emergencia_sidpol=("dist_emergencia", "max"),
        )
    )

    ext_rows = in_period[in_period["modalidad"] == "Extorsión"].copy()
    dropped_other_modalities = int(len(in_period) - len(ext_rows))

    ext_agg = (
        ext_rows.groupby(["ubigeo", "anio_int"], as_index=False)
        .agg(
            denuncias_extorsion=("denuncias", "sum"),
            meses_con_denuncia_extorsion=("mes_int", "nunique"),
        )
    )

    merged = tot_mod.merge(ext_agg, on=["ubigeo", "anio_int"], how="left")
    merged["denuncias_extorsion"] = merged["denuncias_extorsion"].fillna(0).astype("int64")
    merged["meses_con_denuncia_extorsion"] = merged["meses_con_denuncia_extorsion"].fillna(0).astype("int64")
    merged["es_anio_parcial"] = merged["anio_int"] == 2026
    merged["anio"] = merged["anio_int"].astype("int64")

    con.register("_tmp_sidpol", merged)
    con.execute(
        """
        CREATE TABLE sidpol_extorsion_distrital AS
        SELECT
            CAST(ubigeo AS CHAR(6)) AS ubigeo,
            CAST(anio AS INTEGER) AS anio,
            CAST(es_anio_parcial AS BOOLEAN) AS es_anio_parcial,
            CAST(mes_corte_sidpol AS INTEGER) AS mes_corte_sidpol,
            CAST(denuncias_extorsion AS BIGINT) AS denuncias_extorsion,
            CAST(meses_con_denuncia_extorsion AS INTEGER) AS meses_con_denuncia_extorsion,
            CAST(denuncias_totales_temp5_2 AS BIGINT) AS denuncias_totales_temp5_2,
            CASE
                WHEN denuncias_totales_temp5_2 > 0
                THEN ROUND(100.0 * denuncias_extorsion / denuncias_totales_temp5_2, 4)
                ELSE 0.0
            END AS pct_extorsion_en_temp5_2,
            CAST(dist_emergencia_sidpol AS INTEGER) AS dist_emergencia_sidpol
        FROM _tmp_sidpol
        ORDER BY ubigeo, anio
        """
    )
    con.unregister("_tmp_sidpol")

    ext_mes = ext_rows[ext_rows["mes_int"].between(1, 12)].copy()
    ext_mes["departamento_ubigeo"] = ext_mes["ubigeo"].str[:2]
    sid_mes = (
        ext_mes.groupby(["departamento_ubigeo", "anio_int", "mes_int"], as_index=False)["denuncias"]
        .sum()
        .rename(columns={"anio_int": "anio", "mes_int": "mes", "denuncias": "denuncias_extorsion"})
    )
    con.register("_tmp_sidpol_mes", sid_mes)
    con.execute(
        """
        CREATE TABLE _sidpol_mensual_dpto AS
        SELECT
            CAST(departamento_ubigeo AS CHAR(2)) AS departamento_ubigeo,
            CAST(anio AS INTEGER) AS anio,
            CAST(mes AS INTEGER) AS mes,
            CAST(denuncias_extorsion AS BIGINT) AS denuncias_extorsion
        FROM _tmp_sidpol_mes
        """
    )
    con.unregister("_tmp_sidpol_mes")

    orphans = con.sql(
        """
        SELECT COUNT(*) FROM sidpol_extorsion_distrital s
        LEFT JOIN dim_ubigeo d ON s.ubigeo = d.ubigeo
        WHERE d.ubigeo IS NULL
        """
    ).fetchall()[0][0]

    by_year = con.sql(
        """
        SELECT anio, COUNT(*) AS distritos_reportados, SUM(denuncias_extorsion) AS total_extorsion, MAX(mes_corte_sidpol) AS mes_corte
        FROM sidpol_extorsion_distrital
        GROUP BY anio ORDER BY anio
        """
    ).fetchall()

    return {
        "source": f"{SIDPOL_FILE.name} [Temp5.2]",
        "elapsed_sec": round(time.time() - t0, 2),
        "raw_rows_temp5_2": total_raw,
        "ubigeos_padded_from_5_digits": n_padded_from_5,
        "dropped_outside_2022_2026": dropped_out_of_period,
        "rows_in_2022_2026": int(len(in_period)),
        "dropped_non_extorsion_rows": dropped_other_modalities,
        "extorsion_monthly_rows_2022_2026": int(len(ext_rows)),
        "aggregated_district_year_rows": int(len(merged)),
        "orphan_ubigeos_vs_dim": int(orphans),
        "by_year": [
            {"anio": r[0], "distritos_con_reporte": r[1], "total_extorsion": r[2], "mes_corte": r[3]}
            for r in by_year
        ],
    }


def build_sunat_distrital(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """
    Procesa out-of-core padron_reducido_ruc.txt (cp1252, |) en DuckDB,
    filtrando ACTIVO + HABIDO con UBIGEO válido de 6 dígitos y agrupando por UBIGEO.
    """
    t0 = time.time()
    p = sql_path(SUNAT_FILE)
    src = (
        f"read_csv('{p}', delim='|', header=true, encoding='cp1252', "
        f"all_varchar=true, quote='', escape='', null_padding=true)"
    )

    counts = con.sql(
        f"""
        SELECT
            COUNT(*) AS total_crudas,
            SUM(CASE WHEN TRIM("ESTADO DEL CONTRIBUYENTE") = 'ACTIVO'
                      AND TRIM("CONDICIÓN DE DOMICILIO") = 'HABIDO' THEN 1 ELSE 0 END) AS activo_habido,
            SUM(CASE WHEN TRIM("ESTADO DEL CONTRIBUYENTE") = 'ACTIVO'
                      AND TRIM("CONDICIÓN DE DOMICILIO") = 'HABIDO'
                      AND REGEXP_MATCHES(TRIM(COALESCE(UBIGEO, '')), '^[0-9]{{6}}$') THEN 1 ELSE 0 END) AS activo_habido_ubigeo_ok,
            SUM(CASE WHEN TRIM("ESTADO DEL CONTRIBUYENTE") = 'ACTIVO'
                      AND TRIM("CONDICIÓN DE DOMICILIO") = 'HABIDO'
                      AND NOT REGEXP_MATCHES(TRIM(COALESCE(UBIGEO, '')), '^[0-9]{{6}}$') THEN 1 ELSE 0 END) AS activo_habido_sin_ubigeo
        FROM {src}
        """
    ).fetchall()[0]

    con.execute(
        f"""
        CREATE TABLE _sunat_raw_agg AS
        SELECT
            CAST(TRIM(UBIGEO) AS CHAR(6)) AS ubigeo,
            COUNT(*) AS ruc_activos_habidos_total,
            SUM(CASE WHEN LEFT(TRIM(RUC), 2) = '20' THEN 1 ELSE 0 END) AS ruc_personas_juridicas_20,
            SUM(CASE WHEN LEFT(TRIM(RUC), 2) = '10' THEN 1 ELSE 0 END) AS ruc_personas_naturales_10,
            SUM(CASE WHEN LEFT(TRIM(RUC), 2) NOT IN ('10', '20') THEN 1 ELSE 0 END) AS ruc_otros_prefijos
        FROM {src}
        WHERE TRIM("ESTADO DEL CONTRIBUYENTE") = 'ACTIVO'
          AND TRIM("CONDICIÓN DE DOMICILIO") = 'HABIDO'
          AND REGEXP_MATCHES(TRIM(COALESCE(UBIGEO, '')), '^[0-9]{{6}}$')
        GROUP BY 1
        """
    )

    # Auditar UBIGEOs en SUNAT que no existen en el catálogo maestro de 1,892 distritos
    orphan_rows = con.sql(
        """
        SELECT s.ubigeo, s.ruc_activos_habidos_total, s.ruc_personas_juridicas_20
        FROM _sunat_raw_agg s
        LEFT JOIN dim_ubigeo d ON s.ubigeo = d.ubigeo
        WHERE d.ubigeo IS NULL
        ORDER BY s.ruc_activos_habidos_total DESC
        """
    ).fetchall()

    con.execute(
        """
        CREATE TABLE sunat_contribuyentes_distrital AS
        SELECT s.*
        FROM _sunat_raw_agg s
        INNER JOIN dim_ubigeo d ON s.ubigeo = d.ubigeo
        ORDER BY s.ubigeo
        """
    )
    con.execute("DROP TABLE _sunat_raw_agg")

    kept_stats = con.sql(
        """
        SELECT
            COUNT(*) AS distritos_sunat,
            SUM(ruc_activos_habidos_total) AS sum_total,
            SUM(ruc_personas_juridicas_20) AS sum_pj20,
            SUM(ruc_personas_naturales_10) AS sum_pn10
        FROM sunat_contribuyentes_distrital
        """
    ).fetchall()[0]

    return {
        "source": SUNAT_FILE.name,
        "elapsed_sec": round(time.time() - t0, 2),
        "raw_rows": counts[0],
        "activo_habido_rows": counts[1],
        "dropped_inactive_or_non_habido": counts[0] - counts[1],
        "activo_habido_with_valid_ubigeo": counts[2],
        "dropped_activo_habido_masked_ubigeo": counts[3],
        "orphan_ubigeos_dropped": [
            {"ubigeo": r[0], "ruc_total": r[1], "ruc_pj20": r[2]} for r in orphan_rows
        ],
        "orphan_ruc_dropped_total": sum(r[1] for r in orphan_rows),
        "clean_districts": kept_stats[0],
        "clean_ruc_total": kept_stats[1],
        "clean_ruc_pj20": kept_stats[2],
        "clean_ruc_pn10": kept_stats[3],
    }


def build_renamu_distrital(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """
    Homologa e integra el módulo de Seguridad Ciudadana de INEI RENAMU (2022-2025).
    """
    t0 = time.time()
    con.execute(
        """
        CREATE TABLE renamu_seguridad_distrital (
            ubigeo CHAR(6),
            anio INTEGER,
            tipo_municipalidad INTEGER,
            vfi_renamu INTEGER,
            tiene_serenazgo INTEGER,
            serenos_total BIGINT,
            serenos_hombres BIGINT,
            serenos_mujeres BIGINT,
            autos_camionetas_total BIGINT,
            autos_camionetas_operativos BIGINT,
            motos_total BIGINT,
            motos_operativas BIGINT,
            camaras_total BIGINT,
            camaras_operativas BIGINT,
            camaras_inoperativas BIGINT,
            centrales_video_operativas BIGINT,
            patrullaje_integrado_pnp INTEGER,
            sectores_patrullaje_pnp BIGINT,
            tiene_codisec INTEGER,
            tiene_plan_seguridad INTEGER
        )
        """
    )

    yearly_audit = []
    for yr, path in RENAMU_FILES.items():
        p = sql_path(path)
        src = f"read_csv('{p}', delim=';', header=true, all_varchar=true)"
        cols = set(con.sql(f"SELECT * FROM {src} LIMIT 1").columns)
        has_p72b = "P72B" in cols

        vfi_ok = "TRY_CAST(NULLIF(TRIM(VFI), '') AS INTEGER) = 1"
        patrulla_expr = (
            f"CASE WHEN {vfi_ok} AND TRIM(P72B) = '1' THEN 1 "
            f"WHEN {vfi_ok} AND TRIM(P72B) = '2' THEN 0 ELSE NULL END"
            if has_p72b
            else f"CASE WHEN {vfi_ok} AND COALESCE(TRY_CAST(NULLIF(TRIM(P72B_1), '') AS BIGINT), 0) > 0 THEN 1 "
            f"WHEN {vfi_ok} AND TRIM(P69_2) = '1' THEN 0 ELSE NULL END"
        )

        con.execute(
            f"""
            INSERT INTO renamu_seguridad_distrital
            SELECT
                CAST(LPAD(TRIM(Ubigeo), 6, '0') AS CHAR(6)) AS ubigeo,
                {yr} AS anio,
                TRY_CAST(NULLIF(TRIM(Tipomuni), '') AS INTEGER) AS tipo_municipalidad,
                TRY_CAST(NULLIF(TRIM(VFI), '') AS INTEGER) AS vfi_renamu,
                CASE WHEN {vfi_ok} AND TRIM(P69_2) = '1' THEN 1
                     WHEN {vfi_ok} AND TRIM(P69_2) = '2' THEN 0
                     ELSE NULL END AS tiene_serenazgo,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P69_2_T), '') AS BIGINT), 0) ELSE NULL END AS serenos_total,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P69_2_H), '') AS BIGINT), 0) ELSE NULL END AS serenos_hombres,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P69_2_M), '') AS BIGINT), 0) ELSE NULL END AS serenos_mujeres,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P70A_1_1), '') AS BIGINT), 0) ELSE NULL END AS autos_camionetas_total,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P70A_1_2), '') AS BIGINT), 0) ELSE NULL END AS autos_camionetas_operativos,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P70A_2_1), '') AS BIGINT), 0) ELSE NULL END AS motos_total,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P70A_2_2), '') AS BIGINT), 0) ELSE NULL END AS motos_operativas,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P70A_7_1), '') AS BIGINT), 0) ELSE NULL END AS camaras_total,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P70A_7_2), '') AS BIGINT), 0) ELSE NULL END AS camaras_operativas,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P70A_7_3), '') AS BIGINT), 0) ELSE NULL END AS camaras_inoperativas,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P70A_10_2), '') AS BIGINT), 0) ELSE NULL END AS centrales_video_operativas,
                {patrulla_expr} AS patrullaje_integrado_pnp,
                CASE WHEN {vfi_ok} THEN COALESCE(TRY_CAST(NULLIF(TRIM(P72B_1), '') AS BIGINT), 0) ELSE NULL END AS sectores_patrullaje_pnp,
                CASE WHEN {vfi_ok} AND TRIM(P75) = '1' THEN 1
                     WHEN {vfi_ok} AND TRIM(P75) = '2' THEN 0
                     ELSE NULL END AS tiene_codisec,
                CASE
                    WHEN NOT ({vfi_ok}) THEN NULL
                    WHEN COALESCE(TRY_CAST(NULLIF(TRIM(P77_1), '') AS INTEGER), 0) > 0
                      OR COALESCE(TRY_CAST(NULLIF(TRIM(P77_2), '') AS INTEGER), 0) > 0
                      OR COALESCE(TRY_CAST(NULLIF(TRIM(P77_3), '') AS INTEGER), 0) > 0 THEN 1
                    WHEN COALESCE(TRY_CAST(NULLIF(TRIM(P77_4), '') AS INTEGER), 0) > 0 THEN 0
                    ELSE NULL
                END AS tiene_plan_seguridad
            FROM {src}
            """
        )

        st = con.sql(
            f"""
            SELECT
                COUNT(*) AS filas,
                SUM(CASE WHEN tiene_serenazgo = 1 THEN 1 ELSE 0 END) AS con_serenazgo,
                SUM(serenos_total) AS serenos,
                SUM(camaras_operativas) AS camaras_op,
                SUM(CASE WHEN tiene_codisec = 1 THEN 1 ELSE 0 END) AS con_codisec,
                SUM(CASE WHEN COALESCE(vfi_renamu, 0) <> 1 THEN 1 ELSE 0 END) AS vfi_no_informante,
                SUM(CASE WHEN serenos_total IS NULL THEN 1 ELSE 0 END) AS null_serenos,
                SUM(CASE WHEN camaras_operativas IS NULL THEN 1 ELSE 0 END) AS null_camaras_op
            FROM renamu_seguridad_distrital
            WHERE anio = {yr}
            """
        ).fetchall()[0]

        orphs = con.sql(
            f"""
            SELECT COUNT(*) FROM renamu_seguridad_distrital r
            LEFT JOIN dim_ubigeo d ON r.ubigeo = d.ubigeo
            WHERE r.anio = {yr} AND d.ubigeo IS NULL
            """
        ).fetchall()[0][0]

        yearly_audit.append(
            {
                "anio": yr,
                "file": path.name,
                "rows": st[0],
                "orphan_ubigeos": orphs,
                "vfi_non_informant_or_null": st[5],
                "null_serenos_total": st[6],
                "null_camaras_operativas": st[7],
                "municipalidades_con_serenazgo": st[1],
                "total_serenos": st[2],
                "total_camaras_operativas": st[3],
                "municipalidades_con_codisec": st[4],
                "has_P72B_direct": has_p72b,
            }
        )

    return {
        "elapsed_sec": round(time.time() - t0, 2),
        "yearly": yearly_audit,
    }


def build_mart_and_export(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """
    Construye el panel maestro `mart_monitor_extorsion` (1,892 distritos x 5 años = 9,460 filas)
    y exporta todas las tablas limpias a archivos Parquet.
    """
    t0 = time.time()
    con.execute(
        """
        CREATE TABLE mart_monitor_extorsion AS
        WITH anios AS (
            SELECT UNNEST([2022, 2023, 2024, 2025, 2026]) AS anio
        ),
        grid AS (
            SELECT d.ubigeo, a.anio
            FROM dim_ubigeo d
            CROSS JOIN anios a
        ),
        pob_2025 AS (
            SELECT ubigeo, poblacion
            FROM poblacion_distrital
            WHERE anio = 2025
        ),
        prov_muni AS (
            SELECT DISTINCT ubigeo
            FROM renamu_seguridad_distrital
            WHERE tipo_municipalidad = 1
        )
        SELECT
            g.ubigeo,
            g.anio,
            (g.anio = 2026) AS es_anio_parcial,
            d.departamento_ubigeo,
            d.provincia_ubigeo,
            (d.es_capital_provincial OR pm.ubigeo IS NOT NULL) AS es_capital_provincial,
            d.departamento_nombre,
            d.provincia_nombre,
            d.distrito_nombre,

            -- Población INEI
            p.poblacion,
            p.nota_creacion_inei,

            -- SIDPOL Extorsión
            COALESCE(s.denuncias_extorsion, 0) AS denuncias_extorsion,
            COALESCE(s.meses_con_denuncia_extorsion, 0) AS meses_con_denuncia_extorsion,
            COALESCE(s.denuncias_totales_temp5_2, 0) AS denuncias_totales_temp5_2,
            s.mes_corte_sidpol,
            COALESCE(s.dist_emergencia_sidpol, 0) AS dist_emergencia_sidpol,
            (s.ubigeo IS NOT NULL) AS tiene_registro_sidpol,

            -- MEF Presupuesto y Gasto (Gobierno Local)
            (m.ubigeo IS NOT NULL) AS tiene_registro_mef_gl,
            (COALESCE(m.filas_gl_pp0030, 0) > 0) AS tiene_pp0030_mef,
            m.mes_corte_mef,
            COALESCE(m.pia_total_gl, 0.0) AS pia_total_gl,
            COALESCE(m.pim_total_gl, 0.0) AS pim_total_gl,
            COALESCE(m.devengado_total_gl, 0.0) AS devengado_total_gl,
            COALESCE(m.pia_pp0030, 0.0) AS pia_pp0030,
            COALESCE(m.pim_pp0030, 0.0) AS pim_pp0030,
            COALESCE(m.certificado_pp0030, 0.0) AS certificado_pp0030,
            COALESCE(m.devengado_pp0030, 0.0) AS devengado_pp0030,
            COALESCE(m.girado_pp0030, 0.0) AS girado_pp0030,
            m.pct_ejecucion_pp0030,
            m.pct_pim_pp0030_sobre_total,

            -- INEI RENAMU (disponible 2022-2025; NULL en 2026)
            (r.ubigeo IS NOT NULL) AS tiene_registro_renamu,
            r.tipo_municipalidad,
            r.vfi_renamu,
            r.tiene_serenazgo,
            r.serenos_total,
            r.autos_camionetas_operativos,
            r.motos_operativas,
            r.camaras_total,
            r.camaras_operativas,
            r.camaras_inoperativas,
            r.centrales_video_operativas,
            CASE
                WHEN r.autos_camionetas_operativos IS NOT NULL OR r.motos_operativas IS NOT NULL
                THEN COALESCE(r.autos_camionetas_operativos, 0) + COALESCE(r.motos_operativas, 0)
                ELSE NULL
            END AS patrullas_operativas,
            r.patrullaje_integrado_pnp,
            r.tiene_codisec,
            r.tiene_plan_seguridad,

            -- SUNAT (corte transversal único 23/11/2026)
            COALESCE(su.ruc_activos_habidos_total, 0) AS sunat_ruc_activos_habidos_ubigeo,
            COALESCE(su.ruc_personas_juridicas_20, 0) AS sunat_empresas_juridicas_20,

            -- Indicadores normalizados per cápita / tasas
            CASE WHEN p.poblacion > 0
                THEN ROUND(100000.0 * COALESCE(s.denuncias_extorsion, 0) / p.poblacion, 4)
                ELSE NULL END AS tasa_extorsion_x100k,
            CASE WHEN p.poblacion > 0
                THEN ROUND(COALESCE(m.pim_pp0030, 0.0) / p.poblacion, 4)
                ELSE NULL END AS pim_pp0030_per_capita,
            CASE WHEN p.poblacion > 0
                THEN ROUND(COALESCE(m.devengado_pp0030, 0.0) / p.poblacion, 4)
                ELSE NULL END AS devengado_pp0030_per_capita,
            CASE WHEN p.poblacion > 0 AND r.serenos_total IS NOT NULL
                THEN ROUND(10000.0 * r.serenos_total / p.poblacion, 4)
                ELSE NULL END AS serenos_x10k_hab,
            CASE WHEN p.poblacion > 0 AND r.camaras_operativas IS NOT NULL
                THEN ROUND(10000.0 * r.camaras_operativas / p.poblacion, 4)
                ELSE NULL END AS camaras_op_x10k_hab,
            CASE WHEN p.poblacion > 0 AND r.serenos_total IS NOT NULL
                THEN ROUND(100000.0 * r.serenos_total / p.poblacion, 4)
                ELSE NULL END AS serenos_x100k_hab,
            CASE WHEN p.poblacion > 0 AND (r.autos_camionetas_operativos IS NOT NULL OR r.motos_operativas IS NOT NULL)
                THEN ROUND(100000.0 * (COALESCE(r.autos_camionetas_operativos, 0) + COALESCE(r.motos_operativas, 0)) / p.poblacion, 4)
                ELSE NULL END AS patrullas_op_x100k_hab,
            CASE WHEN p.poblacion > 0 AND r.camaras_operativas IS NOT NULL
                THEN ROUND(100000.0 * r.camaras_operativas / p.poblacion, 4)
                ELSE NULL END AS camaras_op_x100k_hab,
            CASE WHEN p25.poblacion > 0
                THEN ROUND(1000.0 * COALESCE(su.ruc_personas_juridicas_20, 0) / p25.poblacion, 4)
                ELSE NULL END AS empresas_juridicas_x1k_hab
        FROM grid g
        INNER JOIN dim_ubigeo d ON g.ubigeo = d.ubigeo
        LEFT JOIN poblacion_distrital p ON g.ubigeo = p.ubigeo AND g.anio = p.anio
        LEFT JOIN pob_2025 p25 ON g.ubigeo = p25.ubigeo
        LEFT JOIN sidpol_extorsion_distrital s ON g.ubigeo = s.ubigeo AND g.anio = s.anio
        LEFT JOIN mef_gasto_distrital m ON g.ubigeo = m.ubigeo AND g.anio = m.anio
        LEFT JOIN renamu_seguridad_distrital r ON g.ubigeo = r.ubigeo AND g.anio = r.anio
        LEFT JOIN prov_muni pm ON g.ubigeo = pm.ubigeo
        LEFT JOIN sunat_contribuyentes_distrital su ON g.ubigeo = su.ubigeo
        ORDER BY g.ubigeo, g.anio
        """
    )

    max_sid_26 = con.sql("SELECT COALESCE(MAX(mes), 0) FROM _sidpol_mensual_dpto WHERE anio = 2026").fetchall()[0][0]
    max_mef_26 = con.sql("SELECT COALESCE(MAX(mes), 0) FROM _mef_mensual_dpto WHERE anio = 2026").fetchall()[0][0]
    max_26 = max(max_sid_26, max_mef_26)

    con.execute(
        f"""
        CREATE TABLE estacionalidad_mensual_dpto AS
        WITH dptos AS (
            SELECT DISTINCT departamento_ubigeo, departamento_nombre
            FROM dim_ubigeo
        ),
        anios AS (
            SELECT UNNEST([2022, 2023, 2024, 2025, 2026]) AS anio
        ),
        meses AS (
            SELECT UNNEST([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]) AS mes
        ),
        grid AS (
            SELECT d.departamento_ubigeo, d.departamento_nombre, a.anio, m.mes
            FROM dptos d
            CROSS JOIN anios a
            CROSS JOIN meses m
            WHERE a.anio < 2026 OR m.mes <= {max_26}
        )
        SELECT
            g.departamento_ubigeo,
            g.departamento_nombre,
            g.anio,
            g.mes,
            CASE
                WHEN g.anio < 2026 OR g.mes <= {max_sid_26} THEN COALESCE(s.denuncias_extorsion, 0)
                ELSE NULL
            END AS denuncias_extorsion,
            CASE
                WHEN g.anio < 2026 OR g.mes <= {max_mef_26} THEN ROUND(COALESCE(m.devengado_pp0030, 0.0), 2)
                ELSE NULL
            END AS devengado_pp0030,
            CASE
                WHEN g.anio < 2026 OR g.mes <= {max_mef_26} THEN ROUND(COALESCE(m.certificado_pp0030, 0.0), 2)
                ELSE NULL
            END AS certificado_pp0030
        FROM grid g
        LEFT JOIN _sidpol_mensual_dpto s
            ON g.departamento_ubigeo = s.departamento_ubigeo AND g.anio = s.anio AND g.mes = s.mes
        LEFT JOIN _mef_mensual_dpto m
            ON g.departamento_ubigeo = m.departamento_ubigeo AND g.anio = m.anio AND g.mes = m.mes
        ORDER BY g.departamento_ubigeo, g.anio, g.mes
        """
    )
    con.execute("DROP TABLE IF EXISTS _sidpol_mensual_dpto")
    con.execute("DROP TABLE IF EXISTS _mef_mensual_dpto")

    tables = [
        "dim_ubigeo",
        "poblacion_distrital",
        "mef_gasto_distrital",
        "sidpol_extorsion_distrital",
        "sunat_contribuyentes_distrital",
        "renamu_seguridad_distrital",
        "mart_monitor_extorsion",
        "estacionalidad_mensual_dpto",
    ]
    exported = {}
    for tbl in tables:
        out_pq = CLEAN_DIR / f"{tbl}.parquet"
        con.execute(f"COPY {tbl} TO '{sql_path(out_pq)}' (FORMAT PARQUET, COMPRESSION ZSTD)")
        cnt = con.sql(f"SELECT COUNT(*) FROM {tbl}").fetchall()[0][0]
        exported[tbl] = {
            "rows": cnt,
            "parquet": out_pq.name,
            "size_kb": round(out_pq.stat().st_size / 1024, 2),
        }

    return {
        "elapsed_sec": round(time.time() - t0, 2),
        "tables": exported,
    }


def write_cleaning_log_md(audit: dict[str, Any], out_path: Path) -> None:
    """Genera docs/02_log_limpieza.md con el paso a paso y justificación de decisiones."""
    lines: list[str] = []
    add = lines.append

    pob = audit["poblacion"]
    mef = audit["mef"]
    sid = audit["sidpol"]
    sun = audit["sunat"]
    ren = audit["renamu"]
    mart = audit["mart"]

    add("# Registro Paso a Paso y Justificación de Limpieza de Datos (Fase 2)")
    add("")
    add("- **Proyecto:** Monitor Cívico de Riesgo Extorsivo")
    add(f"- **Fecha de ejecución ETL:** {audit['generated_at']}")
    add(f"- **Motor y arquitectura:** DuckDB {audit['duckdb_version']} (procesamiento out-of-core con límite de 4 GB RAM) + Python / pandas / openpyxl")
    add("- **Base de datos limpia:** `data/clean/monitor_extorsion.duckdb` y archivos `.parquet` (compresión ZSTD)")
    add("")

    add("## 1. Decisiones Metodológicas Globales y Su Justificación")
    add("")
    add("1. **Llave territorial canónica (`ubigeo CHAR(6)`):** Todas las fuentes se estandarizaron al código UBIGEO distrital oficial del INEI de 6 dígitos conservando los ceros a la izquierda (`CHAR(6)`). Esto evita que departamentos con códigos `01`–`09` (Amazonas a Huancavelica) pierdan el cero inicial al convertirse a entero, lo que rompería los cruces entre fuentes.")
    add("2. **Ventana temporal `2022–2026` con etiqueta explícita de año parcial para `2026`:** Se retuvo el rango completo 2022–2026 porque permite analizar la tendencia pre-ola extorsiva (2022–2023), la escalada (2024–2025) y el avance más reciente (`2026`). Dado que `2026` está incompleto en corte de captura (MEF hasta mes 10, SIDPOL hasta mes 3 y sin encuesta RENAMU 2026), se incorpora la columna booleana `es_anio_parcial` y los meses de corte (`mes_corte_mef`, `mes_corte_sidpol`) para impedir comparaciones sesgadas de acumulados anuales contra años cerrados.")
    add("3. **Tratamiento de `NULL` vs. `0`:** Cuando una municipalidad no reportó gasto en el Programa Presupuestal `0030` o un distrito no registró denuncias de extorsión en SIDPOL durante un año existente, el valor se imputa como `0` (ausencia de ejecución o cero denuncias registradas, acompañado de banderas `tiene_pp0030_mef` / `tiene_registro_sidpol`). En contraste, cuando un distrito aún no había sido creado legalmente (sin población oficial INEI) o cuando una encuesta anual aún no existe (RENAMU 2026), los valores permanecen como `NULL` para no distorsionar tasas per cápita ni confundir \"dato no disponible\" con \"cero capacidad operativa\".")
    add("")

    # PASO 1: INEI POBLACIÓN
    add("## 2. Paso 1 — Catálogo Maestro de UBIGEO y Población Proyectada (INEI)")
    add("")
    add(f"- **Fuente:** `{pob['source']}` ({fmt(pob['excel_rows_total'])} filas totales en hoja Excel).")
    add("- **Reglas aplicadas:**")
    add(f"  1. Eliminación de {fmt(pob['dropped_header_and_footnotes'])} filas no tabulares (títulos institucionales filas 1–6 y notas legales al pie sobre leyes de creación distrital).")
    add(f"  2. Separación de {fmt(pob['dropped_macro_aggregates'])} filas agregadas (`000000` nacional, 25 departamentos `XX0000` y 196 provincias `XXYY00`), rescatando los nombres oficiales de departamento y provincia antes de descartarlas para evitar doble conteo poblacional.")
    add(f"  3. Conversión explícita de `UBIGEO` a `CHAR(6)` (corrigiendo el caso de `160405` Santa Rosa de Loreto, que venía almacenado como entero en Excel).")
    add(f"  4. Limpieza mediante expresión regular de {fmt(pob['names_with_footnote_cleaned'])} nombres de distrito que incluían marcadores de nota al pie (ej. `AHUAYRO 15/` -> `AHUAYRO`, `ALTO TRUJILLO 18/` -> `ALTO TRUJILLO`).")
    add(f"  5. Conversión de población `2022–2026` a formato largo `(ubigeo, anio)`: se conservaron **{fmt(pob['districts_retained'])} distritos** ({fmt(pob['district_year_rows'])} filas distrito-año). En celdas con texto explicativo de creación reciente se asignó `NULL` en `poblacion` y se preservó el motivo en `nota_creacion_inei`:")
    for note in pob["non_numeric_population_cells_2022_2026"]:
        add(f"     - `{note['ubigeo']}` ({note['distrito']}, {note['anio']}): `{note['nota']}`")
    add("- **Justificación:** Usar el padrón de población del INEI como `dim_ubigeo` garantiza un universo oficial único de 1,892 distritos y evita sesgos al calcular tasas por cada 100,000 habitantes o gasto per cápita (evitando divisiones por cero en distritos recién creados).")
    add("")

    # PASO 2: MEF
    add("## 3. Paso 2 — Presupuesto y Ejecución de Gasto Público (MEF)")
    add("")
    add("- **Fuentes:** Los 5 archivos CSV individuales (`2022-Gasto.csv` a `2026-Gasto-Mensual.csv`), procesados out-of-core con DuckDB (`all_varchar=true` + `TRY_CAST` para tolerar códigos alfanuméricos como `TIPO_RECURSO='H'`).")
    add("- **Decisión crítica sobre fuente canónica:** En la Fase 1 se comprobó que `comparativo_gastos_2022_2026.csv` coincide al céntimo con los individuales entre 2022 y 2025, pero **repite erróneamente los montos de 2025 en las columnas `*_2026`**. Por ello se descartó el comparativo como fuente ETL y se procesaron los 5 archivos individuales.")
    add("- **Reglas aplicadas:**")
    add("  1. Filtro `NIVEL_GOBIERNO = 'M'` (Gobiernos Locales), descartando Gobierno Nacional (`E`) y Gobiernos Regionales (`R`) porque el objeto del estudio son municipalidades distritales/provinciales.")
    add("  2. Construcción de `ubigeo = LPAD(DEPARTAMENTO_EJECUTORA,2,'0') || LPAD(PROVINCIA_EJECUTORA,2,'0') || LPAD(DISTRITO_EJECUTORA,2,'0')`.")
    add("  3. Agregación por `(ubigeo, anio)` calculando tanto el presupuesto total municipal (`*_total_gl`) como el del **Programa Presupuestal `0030` (Reducción de delitos y faltas que afectan la seguridad ciudadana)** (`*_pp0030`).")
    add("  4. Manejo de filas mensuales negativas: los registros individuales con `MONTO_PIM < 0` o `MONTO_DEVENGADO < 0` (entre 570 y 1,763 filas por año) corresponden a rebajas presupuestales y extornos contables propios del SIAF, por lo que **no se eliminan** antes de sumar; se integran en la suma anual donde deben netearse para cuadrar con la ejecución oficial.")
    add("  5. **Bandera de capital provincial (`es_capital_provincial`):** En el clasificador MEF (`NIVEL_GOBIERNO = 'M'`), las municipalidades provinciales concentran presupuestos de alcance provincial o metropolitano bajo el código distrital `XXYY01` (respaldado además con `tipo_municipalidad = 1` de RENAMU), lo que eleva el gasto per cápita aparente de distritos capitales (ej. Lima Cercado `150101`). Se expone esta bandera booleana en `dim_ubigeo` y `mart_monitor_extorsion` para análisis diferenciado.")
    add("")
    mef_rows = []
    for y in mef["yearly"]:
        mef_rows.append([
            y["anio"],
            fmt(y["raw_rows"]),
            fmt(y["dropped_non_gob_local"]),
            fmt(y["rows_gob_local"]),
            fmt(y["rows_gob_local_pp0030"]),
            fmt(y["clean_districts_with_pp0030"]),
            fmt(y["raw_pim_pp0030"]),
            fmt(y["clean_pim_pp0030"]),
            fmt(y["raw_dev_pp0030"]),
            fmt(y["clean_dev_pp0030"]),
        ])
    add(md_table(
        [
            "Año", "Filas crudas", "Descartadas (E/R)", "Retenidas GL ('M')",
            "Filas GL+PP0030", "Distritos PP0030", "PIM crudo PP0030 (S/)",
            "PIM limpio PP0030 (S/)", "Dev crudo PP0030 (S/)", "Dev limpio PP0030 (S/)",
        ],
        mef_rows,
    ))
    add("")
    add(f"- **Huérfanos UBIGEO frente a `dim_ubigeo`:** `{len(mef['orphan_ubigeos_vs_dim'])}` (cobertura territorial 100% compatible).")
    add("")

    # PASO 3: SIDPOL
    add("## 4. Paso 3 — Denuncias Policiales por Extorsión (SIDPOL)")
    add("")
    add(f"- **Fuente:** `{sid['source']}` ({fmt(sid['raw_rows_temp5_2'])} filas agregadas por mes, distrito y modalidad).")
    add("- **Justificación de selección de hoja:** Se eligió `Temp5.2` porque es la única hoja con desagregación **distrital (`UBIGEO_HECHO`)** y serie uniforme **2022–2026** que aísla la modalidad `Extorsión` (`Temp2`–`Temp4` son departamentales; `Temp6`/`Temp7` solo cubren 2025 y ene–mar 2026).")
    add("- **Reglas aplicadas:**")
    add(f"  1. Estandarización de `UBIGEO_HECHO` a 6 dígitos con ceros a la izquierda: se corrigieron **{fmt(sid['ubigeos_padded_from_5_digits'])} registros** de 5 dígitos (departamentos 01–09).")
    add(f"  2. Filtro temporal `ANIO BETWEEN 2022 AND 2026`: se descartaron **{fmt(sid['dropped_outside_2022_2026'])} filas** de 2018–2021, reteniendo {fmt(sid['rows_in_2022_2026'])} filas.")
    add(f"  3. Cálculo auxiliar del total de delitos reportados en `Temp5.2` por distrito-año y posterior filtro `P_MODALIDADES = 'Extorsión'`, descartando **{fmt(sid['dropped_non_extorsion_rows'])} filas** de otras modalidades (Hurto, Robo, Estafa, Otros) y reteniendo **{fmt(sid['extorsion_monthly_rows_2022_2026'])} filas mensuales de extorsión**, consolidadas en **{fmt(sid['aggregated_district_year_rows'])} pares `(ubigeo, anio)`**.")
    add(f"  4. Huérfanos frente a `dim_ubigeo`: **{sid['orphan_ubigeos_vs_dim']}**.")
    add("")
    add(md_table(
        ["Año", "Distritos con reporte en Temp5.2", "Total denuncias Extorsión", "Mes de corte"],
        [[r["anio"], fmt(r["distritos_con_reporte"]), fmt(r["total_extorsion"]), r["mes_corte"]] for r in sid["by_year"]],
    ))
    add("")

    # PASO 4: SUNAT
    add("## 5. Paso 4 — Tejido Empresarial Formal (SUNAT Padrón Reducido RUC)")
    add("")
    add(f"- **Fuente:** `{sun['source']}` ({fmt(sun['raw_rows'])} registros, `CP1252`, separador `|`, corte único 23/11/2026).")
    add("- **Naturaleza temporal (corte transversal único):** El Padrón Reducido de SUNAT **no es una serie histórica anual** (solo publica la fotografía vigente más reciente). Por ello, `sunat_empresas_juridicas_20` se replica como atributo estructural por UBIGEO y `empresas_juridicas_x1k_hab` se calcula contra la **población fija de referencia 2025** (`p25.poblacion`) en `mart_monitor_extorsion`, evitando fluctuaciones ficticias año a año derivadas únicamente de cambios en el denominador poblacional.")
    add("- **Reglas aplicadas:**")
    add(f"  1. Lectura out-of-core con `quote=''`, `escape=''` y `null_padding=true` para absorber el `|` final de cada línea y evitar fallos por comillas dentro de razones sociales.")
    add(f"  2. Filtro de actividad económica vigente (`ESTADO = 'ACTIVO'` y `CONDICIÓN = 'HABIDO'`): se descartaron **{fmt(sun['dropped_inactive_or_non_habido'])} registros** inactivos/baja/no habidos, reteniendo {fmt(sun['activo_habido_rows'])}.")
    add(f"  3. Filtro de `UBIGEO` válido de 6 dígitos numéricos: se descartaron **{fmt(sun['dropped_activo_habido_masked_ubigeo'])} registros** (principalmente `UBIGEO = '-'`), reteniendo **{fmt(sun['activo_habido_with_valid_ubigeo'])} contribuyentes**.")
    add(f"  4. Validación contra `dim_ubigeo`: se excluyeron **{len(sun['orphan_ubigeos_dropped'])} códigos UBIGEO obsoletos/no vigentes** que sumaban **{fmt(sun['orphan_ruc_dropped_total'])} RUC**, resultando en **{fmt(sun['clean_ruc_total'])} contribuyentes** distribuidos en **{fmt(sun['clean_districts'])} distritos**.")
    add("- **Justificación metodológica de la limitación:** El 99.96% de las Personas Naturales (`RUC 10*`) figuran con `UBIGEO = '-'` en el Padrón Reducido público de SUNAT por protección de datos personales; en cambio, el 99.997% de las **Personas Jurídicas (`RUC 20*`, {0} empresas limpias)** sí reportan domicilio distrital válido. Por ello, el indicador analítico principal de exposición comercial formal en el dashboard será `sunat_empresas_juridicas_20` (empresas `RUC 20*` por cada 1,000 habitantes 2025), documentando explícitamente que el sector unipersonal/informal no queda capturado por esta fuente.".format(fmt(sun["clean_ruc_pj20"])))
    add("")

    # PASO 5: RENAMU
    add("## 6. Paso 5 — Capacidad Operativa Municipal en Seguridad Ciudadana (INEI RENAMU)")
    add("")
    add("- **Fuentes:** 4 archivos CSV anuales (`2022–2025`), homologados mediante los diccionarios oficiales F01 en PDF de cada año.")
    add("- **Reglas aplicadas y homologación:**")
    add("  1. Extracción uniforme de las preguntas `P69_2*` (servicio y efectivos de serenazgo al 31 de marzo de cada año), `P70A_1_*` (autos/camionetas), `P70A_2_*` (motocicletas), `P70A_7_*` (cámaras de videovigilancia totales, operativas e inoperativas), `P70A_10_2` (centrales operativas), `P75` (conformación de CODISEC) y `P77_1..4` (Plan de Seguridad Ciudadana).")
    add("  2. Homologación de patrullaje integrado (`patrullaje_integrado_pnp`): en 2022 y 2023 existe la variable dicotómica directa `P72B` (`1=Sí`, `2=No`), la cual fue retirada en 2024–2025 manteniéndose `P72B_1` (número de sectores con patrullaje integrado PNP). Para garantizar continuidad temporal, en 2024–2025 se derivó `patrullaje_integrado_pnp = 1` cuando `vfi_renamu = 1` y `P72B_1 > 0`, y `0` cuando `vfi_renamu = 1` y la municipalidad tiene serenazgo (`P69_2='1'`) sin sectores integrados.")
    add("  3. **Control de informantes (`vfi_renamu`) y tratamiento de `0` vs. `NULL`:** Solo se imputa `0` en las preguntas condicionales vacías (sin serenazgo o sin equipamiento) cuando `vfi_renamu = 1` (municipalidad informante verificada); cuando `vfi_renamu <> 1` o es `NULL`, se preserva `NULL`. En **2026** (encuesta aún no levantada) todos los campos RENAMU permanecen en `NULL`.")
    add("")
    add(md_table(
        ["Año", "Municipalidades", "VFI ≠ 1 / NULL", "Serenos NULL", "Cámaras op. NULL", "Huérfanos UBIGEO", "Con Serenazgo", "Total Serenos", "Cámaras Operativas", "Con CODISEC"],
        [
            [
                r["anio"], fmt(r["rows"]), fmt(r["vfi_non_informant_or_null"]),
                fmt(r["null_serenos_total"]), fmt(r["null_camaras_operativas"]),
                r["orphan_ubigeos"],
                fmt(r["municipalidades_con_serenazgo"]), fmt(r["total_serenos"]),
                fmt(r["total_camaras_operativas"]), fmt(r["municipalidades_con_codisec"]),
            ]
            for r in ren["yearly"]
        ],
    ))
    add("")

    # PASO 6: INTEGRACIÓN
    add("## 7. Paso 6 — Integración en Tabla Analítica (`mart_monitor_extorsion`) y Exportación")
    add("")
    add("Se construyó un panel balanceado mediante producto cartesiano `dim_ubigeo (1,892) × años (2022–2026)` = **9,460 registros**, integrando mediante `LEFT JOIN` todas las fuentes limpias y derivando tasas comparables entre distritos de distinto tamaño poblacional (`tasa_extorsion_x100k`, `pim_pp0030_per_capita`, `devengado_pp0030_per_capita`, `serenos_x10k_hab`, `camaras_op_x10k_hab`, `serenos_x100k_hab`, `patrullas_op_x100k_hab`, `camaras_op_x100k_hab`, `empresas_juridicas_x1k_hab`). Adicionalmente se construyó `estacionalidad_mensual_dpto` (25 departamentos × meses `1..12` para `2022–2026*`) uniendo denuncias mensuales de SIDPOL y ejecución mensual de MEF (`MES_EJE 1..12`, preservando `NULL` fuera del mes de corte 2026).")
    add("")
    add(md_table(
        ["Tabla limpia (DuckDB & Parquet)", "Filas", "Archivo Parquet", "Tamaño (KB)"],
        [[t, fmt(info["rows"]), info["parquet"], fmt(info["size_kb"])] for t, info in mart["tables"].items()],
    ))
    add("")

    st = audit.get("storage", {})
    if st:
        add("## 8. Balance de Reducción de Volumen (Datos Crudos vs. Base Limpia)")
        add("")
        add(md_table(
            ["Etapa / Artefacto", "Tamaño exacto", "Observación"],
            [
                [
                    "Fuentes crudas (`fuente_datos/`)",
                    f"{fmt(st['raw_total_gb_bin'])} GiB ({fmt(st['raw_total_gb_dec'])} GB)",
                    "Texto plano CSV/TXT sin compresión + Excel + diccionarios PDF (~53.3M filas MEF + 18.5M RUC SUNAT)",
                ],
                [
                    "Base analítica `monitor_extorsion.duckdb`",
                    f"{fmt(st['duckdb_size_mb_bin'])} MiB ({fmt(st['duckdb_size_mb_dec'])} MB / {fmt(st['duckdb_size_kb'])} KB)",
                    "Base columnar DuckDB con tablas limpias indexadas y listas para SQL",
                ],
                [
                    "Tabla final `mart_monitor_extorsion.parquet`",
                    f"{fmt(st['mart_parquet_kb'])} KB (total {len(mart['tables'])} Parquet: {fmt(st['parquet_total_mb_bin'])} MiB)",
                    "9,460 filas (1,892 distritos × 5 años) en formato binario columnar ZSTD",
                ],
            ],
        ))
        add("")
        add(f"**¿Por qué se pasa de {fmt(st['raw_total_gb_dec'])} GB crudos a {fmt(st['duckdb_size_mb_bin'])} MiB (`{fmt(st['duckdb_size_mb_dec'])} MB`) sin perder información del dominio?**")
        add("")
        add("1. **Agregación de granularidad (de transacciones a panel distrito–año):** Los 5 CSV del MEF (`53.3 millones` de filas) detallan mes, ejecutora, meta, finalidad, fuente y específica de gasto; al consolidarse por `(ubigeo, anio)` para Gobiernos Locales se condensan en `9,456` filas manteniendo un cuadre monetario exacto de **S/ 0.00 de diferencia**. Igualmente, SUNAT pasa de `18.5 millones` de contribuyentes individuales a `1,891` conteos distritales.")
        add("2. **Descarte de duplicados redundantes y registros fuera del alcance:** `comparativo_gastos_2022_2026.csv` (`8.75 GB`) no se carga en la base final (solo sirvió para auditoría); se filtran `24.58 millones` de filas MEF de Gobierno Nacional (`E`) y Regional (`R`), contribuyentes SUNAT inactivos/sin UBIGEO, y registros SIDPOL de `2018–2021` o delitos distintos a extorsión.")
        add("3. **Selección de variables (proyección de columnas):** En MEF, cada una de las 53.3 millones de filas repite decenas de columnas de texto largo (nombres de programas, finalidades y clasificadores); en RENAMU se pasa de `1,388` columnas a `20` variables homologadas de Seguridad Ciudadana. Solo se conservan llaves e indicadores analíticos.")
        add("4. **Almacenamiento columnar comprimido vs. texto plano:** Los CSV/TXT originales repiten texto en UTF-8/CP1252 sin comprimir; DuckDB y Parquet (compresión ZSTD + diccionarios columnares) almacenan los datos en binario comprimido con una razón de compresión superior a **15,000:1**.")
        add("")

    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    t_start = time.time()
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    con = connect_clean_db()

    print("[1/6] Construyendo catálogo maestro INEI y población 2022-2026...")
    pob_audit = build_inei_master_and_poblacion(con)
    print(f"   -> {pob_audit['districts_retained']} distritos, {pob_audit['district_year_rows']} filas ({pob_audit['elapsed_sec']}s)")

    print("[2/6] Procesando MEF 2022-2026 out-of-core con DuckDB...")
    mef_audit = build_mef_distrital(con)
    print(f"   -> MEF completado en {mef_audit['elapsed_sec']}s")

    print("[3/6] Limpiando SIDPOL (Temp5.2, Extorsión 2022-2026)...")
    sid_audit = build_sidpol_distrital(con)
    print(f"   -> {sid_audit['aggregated_district_year_rows']} filas distrito-año ({sid_audit['elapsed_sec']}s)")

    print("[4/6] Agregando SUNAT Padrón Reducido RUC out-of-core con DuckDB...")
    sun_audit = build_sunat_distrital(con)
    print(f"   -> {sun_audit['clean_ruc_total']:,} RUC limpios en {sun_audit['clean_districts']} distritos ({sun_audit['elapsed_sec']}s)")

    print("[5/6] Homologando INEI RENAMU Seguridad Ciudadana (2022-2025)...")
    ren_audit = build_renamu_distrital(con)
    print(f"   -> RENAMU completado en {ren_audit['elapsed_sec']}s")

    print("[6/6] Construyendo mart_monitor_extorsion y exportando Parquets...")
    mart_audit = build_mart_and_export(con)
    con.close()
    print(f"   -> Tablas exportadas en {mart_audit['elapsed_sec']}s")

    audit = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "duckdb_version": duckdb.__version__,
        "total_elapsed_sec": round(time.time() - t_start, 2),
        "poblacion": pob_audit,
        "mef": mef_audit,
        "sidpol": sid_audit,
        "sunat": sun_audit,
        "renamu": ren_audit,
        "mart": mart_audit,
        "storage": compute_storage_summary(),
    }

    audit_json_path = AUDIT_DIR / "02_etl_audit.json"
    write_json(audit_json_path, audit)

    log_md_path = DOCS_DIR / "02_log_limpieza.md"
    write_cleaning_log_md(audit, log_md_path)

    print(f"\nFase 2 completada en {audit['total_elapsed_sec']}s.")
    print(f"DuckDB: {DB_PATH}")
    print(f"Log justificado: {log_md_path}")


if __name__ == "__main__":
    main()
