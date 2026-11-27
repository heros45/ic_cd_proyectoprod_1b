"""
Fase 3: Suite de Validación de Confiabilidad de Datos.

Verifica sobre `data/clean/monitor_extorsion.duckdb`, los archivos `.parquet`
y los CSV crudos del MEF (out-of-core):
1. Unicidad de llaves (`ubigeo`, `anio`) y detección de duplicados lógicos.
2. Consistencia temporal (rango 2022-2026, etiqueta explícita para 2026 parcial).
3. Cuadre monetario exacto en soles: CSV crudos MEF (PP 0030 y GL) vs. tabla integrada,
   reportando cualquier diferencia en soles y códigos huérfanos entre fuentes.
4. Reglas de negocio (no negatividad, población > 0, coherencia RENAMU, cobertura distrital
   y paridad DuckDB vs. Parquet).

Salidas:
- data/audit/03_validation_report.json
- docs/03_reporte_validacion.md
"""

from __future__ import annotations

import time
from datetime import datetime
from pathlib import Path
from typing import Any

from config import AUDIT_DIR, CLEAN_DIR, DB_PATH, DOCS_DIR, MEF_FILES, YEARS
from io_utils import fmt_num, make_duckdb_conn, md_table, sql_path, write_json


def check_uniqueness(con) -> dict[str, Any]:
    """1. Verifica unicidad de llaves primarias y detecta duplicados lógicos."""
    pk_specs = [
        ("dim_ubigeo", ["ubigeo"], 1892),
        ("poblacion_distrital", ["ubigeo", "anio"], 9460),
        ("mef_gasto_distrital", ["ubigeo", "anio"], None),
        ("sidpol_extorsion_distrital", ["ubigeo", "anio"], None),
        ("sunat_contribuyentes_distrital", ["ubigeo"], None),
        ("renamu_seguridad_distrital", ["ubigeo", "anio"], None),
        ("mart_monitor_extorsion", ["ubigeo", "anio"], 9460),
        ("estacionalidad_mensual_dpto", ["departamento_ubigeo", "anio", "mes"], None),
    ]
    results = []
    for tbl, keys, expected_rows in pk_specs:
        key_expr = ", ".join(keys)
        total = con.sql(f"SELECT COUNT(*) FROM {tbl}").fetchall()[0][0]
        distinct_k = con.sql(f"SELECT COUNT(*) FROM (SELECT DISTINCT {key_expr} FROM {tbl})").fetchall()[0][0]
        null_k = con.sql(
            "SELECT COUNT(*) FROM {tbl} WHERE {cond}".format(
                tbl=tbl,
                cond=" OR ".join(f"{k} IS NULL" for k in keys),
            )
        ).fetchall()[0][0]
        dups = total - distinct_k
        status = "PASS" if (dups == 0 and null_k == 0 and (expected_rows is None or total == expected_rows)) else "FAIL"
        results.append(
            {
                "table": tbl,
                "key_columns": keys,
                "rows": total,
                "distinct_keys": distinct_k,
                "duplicates": dups,
                "null_keys": null_k,
                "expected_rows": expected_rows,
                "status": status,
            }
        )

    # Detección de duplicados lógicos en dim_ubigeo: formato UBIGEO CHAR(6) y nombres repetidos
    invalid_ubigeo = con.sql(
        "SELECT COUNT(*) FROM dim_ubigeo WHERE NOT REGEXP_MATCHES(ubigeo, '^[0-9]{6}$')"
    ).fetchall()[0][0]
    homonym_names = con.sql(
        """
        SELECT departamento_nombre, provincia_nombre, distrito_nombre, COUNT(*) AS n
        FROM dim_ubigeo
        GROUP BY 1, 2, 3
        HAVING COUNT(*) > 1
        """
    ).fetchall()
    same_dist_diff_prov = con.sql(
        """
        SELECT distrito_nombre, COUNT(*) AS n
        FROM dim_ubigeo
        GROUP BY 1
        HAVING COUNT(*) > 1
        ORDER BY n DESC
        """
    ).fetchall()

    return {
        "primary_keys": results,
        "invalid_ubigeo_format_count": invalid_ubigeo,
        "logical_duplicate_dept_prov_dist": len(homonym_names),
        "homonym_district_names_across_provinces": len(same_dist_diff_prov),
        "status": "PASS" if all(r["status"] == "PASS" for r in results) and invalid_ubigeo == 0 and len(homonym_names) == 0 else "FAIL",
    }


def check_temporal_consistency(con) -> dict[str, Any]:
    """2. Verifica ventana temporal 2022-2026 y etiquetado explícito de 2026 parcial."""
    out_of_range = {}
    for tbl, lo, hi in [
        ("poblacion_distrital", 2022, 2026),
        ("mef_gasto_distrital", 2022, 2026),
        ("sidpol_extorsion_distrital", 2022, 2026),
        ("renamu_seguridad_distrital", 2022, 2025),
        ("mart_monitor_extorsion", 2022, 2026),
        ("estacionalidad_mensual_dpto", 2022, 2026),
    ]:
        cnt = con.sql(f"SELECT COUNT(*) FROM {tbl} WHERE anio < {lo} OR anio > {hi}").fetchall()[0][0]
        out_of_range[tbl] = cnt

    partial_check = con.sql(
        """
        SELECT
            anio,
            COUNT(*) AS filas,
            SUM(CASE WHEN es_anio_parcial THEN 1 ELSE 0 END) AS filas_parcial_true,
            MAX(mes_corte_mef) AS max_mes_mef,
            MAX(mes_corte_sidpol) AS max_mes_sidpol,
            SUM(CASE WHEN tiene_registro_renamu THEN 1 ELSE 0 END) AS filas_con_renamu
        FROM mart_monitor_extorsion
        GROUP BY anio
        ORDER BY anio
        """
    ).fetchall()

    bad_partial_flag = con.sql(
        """
        SELECT COUNT(*) FROM mart_monitor_extorsion
        WHERE (anio = 2026 AND NOT es_anio_parcial)
           OR (anio <> 2026 AND es_anio_parcial)
        """
    ).fetchall()[0][0]

    renamu_in_2026 = con.sql(
        """
        SELECT COUNT(*) FROM mart_monitor_extorsion
        WHERE anio = 2026
          AND (
              tiene_registro_renamu
              OR serenos_total IS NOT NULL
              OR camaras_operativas IS NOT NULL
              OR patrullas_operativas IS NOT NULL
              OR centrales_video_operativas IS NOT NULL
          )
        """
    ).fetchall()[0][0]

    passed = (
        all(v == 0 for v in out_of_range.values())
        and bad_partial_flag == 0
        and renamu_in_2026 == 0
    )
    return {
        "out_of_range_counts": out_of_range,
        "bad_partial_flag_count": bad_partial_flag,
        "renamu_non_null_in_2026": renamu_in_2026,
        "by_year": [
            {
                "anio": r[0],
                "filas": r[1],
                "filas_parcial_true": r[2],
                "max_mes_mef": r[3],
                "max_mes_sidpol": r[4],
                "filas_con_renamu": r[5],
            }
            for r in partial_check
        ],
        "status": "PASS" if passed else "FAIL",
    }


def check_monetary_reconciliation(con) -> dict[str, Any]:
    """
    3. Cuadre monetario exacto: compara los 5 CSV crudos del MEF (out-of-core)
    frente a `mef_gasto_distrital` y `mart_monitor_extorsion` en PP 0030 y GL total.
    """
    raw_vs_clean = []
    max_abs_diff = 0.0

    for yr, path in MEF_FILES.items():
        p = sql_path(path)
        raw_row = con.sql(
            f"""
            SELECT
                ROUND(SUM(CASE WHEN TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_PIA AS DOUBLE) ELSE 0.0 END), 2) AS raw_pia_pp0030,
                ROUND(SUM(CASE WHEN TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_PIM AS DOUBLE) ELSE 0.0 END), 2) AS raw_pim_pp0030,
                ROUND(SUM(CASE WHEN TRIM(PROGRAMA_PPTO) = '0030' THEN TRY_CAST(MONTO_DEVENGADO AS DOUBLE) ELSE 0.0 END), 2) AS raw_dev_pp0030,
                ROUND(SUM(TRY_CAST(MONTO_PIM AS DOUBLE)), 2) AS raw_pim_gl,
                ROUND(SUM(TRY_CAST(MONTO_DEVENGADO AS DOUBLE)), 2) AS raw_dev_gl
            FROM read_csv('{p}', delim=',', header=true, all_varchar=true, quote='"', escape='"')
            WHERE TRIM(NIVEL_GOBIERNO) = 'M'
            """
        ).fetchall()[0]

        mef_tbl_row = con.sql(
            f"""
            SELECT
                ROUND(SUM(pia_pp0030), 2),
                ROUND(SUM(pim_pp0030), 2),
                ROUND(SUM(devengado_pp0030), 2),
                ROUND(SUM(pim_total_gl), 2),
                ROUND(SUM(devengado_total_gl), 2)
            FROM mef_gasto_distrital
            WHERE anio = {yr}
            """
        ).fetchall()[0]

        mart_row = con.sql(
            f"""
            SELECT
                ROUND(SUM(pia_pp0030), 2),
                ROUND(SUM(pim_pp0030), 2),
                ROUND(SUM(devengado_pp0030), 2),
                ROUND(SUM(pim_total_gl), 2),
                ROUND(SUM(devengado_total_gl), 2)
            FROM mart_monitor_extorsion
            WHERE anio = {yr}
            """
        ).fetchall()[0]

        diff_pim_mart = round((raw_row[1] or 0.0) - (mart_row[1] or 0.0), 2)
        diff_dev_mart = round((raw_row[2] or 0.0) - (mart_row[2] or 0.0), 2)
        diff_pim_gl = round((raw_row[3] or 0.0) - (mart_row[3] or 0.0), 2)
        diff_dev_gl = round((raw_row[4] or 0.0) - (mart_row[4] or 0.0), 2)
        max_abs_diff = max(
            max_abs_diff,
            abs(diff_pim_mart),
            abs(diff_dev_mart),
            abs(diff_pim_gl),
            abs(diff_dev_gl),
        )

        raw_vs_clean.append(
            {
                "anio": yr,
                "raw_pim_pp0030": raw_row[1],
                "mart_pim_pp0030": mart_row[1],
                "diff_pim_pp0030": diff_pim_mart,
                "raw_dev_pp0030": raw_row[2],
                "mart_dev_pp0030": mart_row[2],
                "diff_dev_pp0030": diff_dev_mart,
                "raw_pim_gl": raw_row[3],
                "mart_pim_gl": mart_row[3],
                "diff_pim_gl": diff_pim_gl,
                "raw_dev_gl": raw_row[4],
                "mart_dev_gl": mart_row[4],
                "diff_dev_gl": diff_dev_gl,
                "mef_tbl_matches_mart": (mef_tbl_row == mart_row),
            }
        )

    # Cuadre exacto de estacionalidad_mensual_dpto vs mart_monitor_extorsion (SIDPOL denuncias y MEF devengado PP 0030)
    monthly_rows = con.sql(
        """
        WITH m AS (
            SELECT
                anio,
                COALESCE(SUM(denuncias_extorsion), 0) AS den_monthly,
                ROUND(COALESCE(SUM(devengado_pp0030), 0.0), 2) AS dev_monthly
            FROM estacionalidad_mensual_dpto
            GROUP BY anio
        ),
        mt AS (
            SELECT
                anio,
                COALESCE(SUM(denuncias_extorsion), 0) AS den_mart,
                ROUND(COALESCE(SUM(devengado_pp0030), 0.0), 2) AS dev_mart
            FROM mart_monitor_extorsion
            GROUP BY anio
        )
        SELECT
            mt.anio,
            m.den_monthly,
            mt.den_mart,
            (m.den_monthly - mt.den_mart) AS diff_den,
            m.dev_monthly,
            mt.dev_mart,
            ROUND(m.dev_monthly - mt.dev_mart, 2) AS diff_dev
        FROM mt
        LEFT JOIN m ON mt.anio = m.anio
        ORDER BY mt.anio
        """
    ).fetchall()
    monthly_reconcil = [
        {
            "anio": int(r[0]),
            "den_monthly": int(r[1]),
            "den_mart": int(r[2]),
            "diff_den": int(r[3]),
            "dev_monthly": float(r[4]),
            "dev_mart": float(r[5]),
            "diff_dev": float(r[6]),
        }
        for r in monthly_rows
    ]
    monthly_den_diff_max = max((abs(r["diff_den"]) for r in monthly_reconcil), default=0)
    monthly_dev_diff_max = max((abs(r["diff_dev"]) for r in monthly_reconcil), default=0.0)

    # Códigos huérfanos en tablas limpias vs dim_ubigeo
    orphans = {}
    for tbl in [
        "poblacion_distrital",
        "mef_gasto_distrital",
        "sidpol_extorsion_distrital",
        "sunat_contribuyentes_distrital",
        "renamu_seguridad_distrital",
    ]:
        orphans[tbl] = con.sql(
            f"SELECT COUNT(*) FROM {tbl} t LEFT JOIN dim_ubigeo d ON t.ubigeo = d.ubigeo WHERE d.ubigeo IS NULL"
        ).fetchall()[0][0]

    return {
        "yearly_reconciliation": raw_vs_clean,
        "monthly_reconciliation": monthly_reconcil,
        "monthly_max_abs_diff_den": monthly_den_diff_max,
        "monthly_max_abs_diff_dev": monthly_dev_diff_max,
        "max_abs_diff_soles": max_abs_diff,
        "orphan_ubigeos_in_clean_tables": orphans,
        "status": (
            "PASS"
            if (
                max_abs_diff <= 0.05
                and monthly_den_diff_max == 0
                and monthly_dev_diff_max <= 0.05
                and all(v == 0 for v in orphans.values())
            )
            else "FAIL"
        ),
    }


def check_business_rules_and_coverage(con) -> dict[str, Any]:
    """4. Verifica reglas de negocio, cobertura distrital y paridad DuckDB-Parquet."""
    rules = [
        ("devengado_pp0030 >= 0", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE devengado_pp0030 < 0"),
        ("pim_pp0030 >= 0", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE pim_pp0030 < 0"),
        ("pia_pp0030 >= 0", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE pia_pp0030 < 0"),
        ("devengado_total_gl >= 0", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE devengado_total_gl < 0"),
        ("pim_total_gl >= 0", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE pim_total_gl < 0"),
        ("poblacion > 0 (cuando no es NULL por creación distrital)", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE poblacion IS NOT NULL AND poblacion <= 0"),
        ("denuncias_extorsion >= 0", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE denuncias_extorsion < 0"),
        ("denuncias_extorsion <= denuncias_totales_temp5_2", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE denuncias_extorsion > denuncias_totales_temp5_2"),
        ("serenos_total >= 0 (cuando existe RENAMU)", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE serenos_total IS NOT NULL AND serenos_total < 0"),
        ("camaras_operativas >= 0 (cuando existe RENAMU)", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE camaras_operativas IS NOT NULL AND camaras_operativas < 0"),
        ("patrullas_operativas >= 0 (cuando existe RENAMU)", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE patrullas_operativas IS NOT NULL AND patrullas_operativas < 0"),
        ("autos_camionetas_operativos >= 0 (cuando existe RENAMU)", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE autos_camionetas_operativos IS NOT NULL AND autos_camionetas_operativos < 0"),
        ("motos_operativas >= 0 (cuando existe RENAMU)", "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE motos_operativas IS NOT NULL AND motos_operativas < 0"),
    ]

    rule_results = []
    all_rules_ok = True
    for name, sql in rules:
        violations = con.sql(sql).fetchall()[0][0]
        if violations > 0:
            all_rules_ok = False
        rule_results.append({"rule": name, "violations": violations, "status": "PASS" if violations == 0 else "FAIL"})

    # Checks informativos (advertencias de dominio posibles en datos reales SIAF/RENAMU)
    dev_gt_pim = con.sql(
        "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE devengado_pp0030 > pim_pp0030"
    ).fetchall()[0][0]
    cam_inconsistent = con.sql(
        "SELECT COUNT(*) FROM mart_monitor_extorsion WHERE camaras_operativas IS NOT NULL AND camaras_operativas > camaras_total"
    ).fetchall()[0][0]
    autos_inconsistent = con.sql(
        "SELECT COUNT(*) FROM renamu_seguridad_distrital WHERE autos_camionetas_operativos IS NOT NULL AND autos_camionetas_operativos > autos_camionetas_total"
    ).fetchall()[0][0]
    motos_inconsistent = con.sql(
        "SELECT COUNT(*) FROM renamu_seguridad_distrital WHERE motos_operativas IS NOT NULL AND motos_operativas > motos_total"
    ).fetchall()[0][0]
    pop_nulls = con.sql(
        "SELECT ubigeo, distrito_nombre, anio, nota_creacion_inei FROM mart_monitor_extorsion WHERE poblacion IS NULL ORDER BY ubigeo, anio"
    ).fetchall()

    # Cobertura distrital por año
    coverage = con.sql(
        """
        SELECT
            anio,
            COUNT(*) AS total_distritos,
            SUM(CASE WHEN poblacion IS NOT NULL THEN 1 ELSE 0 END) AS con_poblacion,
            SUM(CASE WHEN tiene_registro_mef_gl THEN 1 ELSE 0 END) AS con_mef_gl,
            SUM(CASE WHEN tiene_pp0030_mef THEN 1 ELSE 0 END) AS con_mef_pp0030,
            SUM(CASE WHEN tiene_registro_sidpol THEN 1 ELSE 0 END) AS con_sidpol,
            SUM(CASE WHEN denuncias_extorsion > 0 THEN 1 ELSE 0 END) AS con_extorsion_positiva,
            SUM(CASE WHEN tiene_registro_renamu THEN 1 ELSE 0 END) AS con_renamu,
            SUM(CASE WHEN sunat_ruc_activos_habidos_ubigeo > 0 THEN 1 ELSE 0 END) AS con_sunat
        FROM mart_monitor_extorsion
        GROUP BY anio
        ORDER BY anio
        """
    ).fetchall()

    # Paridad DuckDB vs Parquet
    parquet_parity = []
    parity_ok = True
    for tbl in [
        "dim_ubigeo",
        "poblacion_distrital",
        "mef_gasto_distrital",
        "sidpol_extorsion_distrital",
        "sunat_contribuyentes_distrital",
        "renamu_seguridad_distrital",
        "mart_monitor_extorsion",
        "estacionalidad_mensual_dpto",
    ]:
        pq = sql_path(CLEAN_DIR / f"{tbl}.parquet")
        db_cnt = con.sql(f"SELECT COUNT(*) FROM {tbl}").fetchall()[0][0]
        pq_cnt = con.sql(f"SELECT COUNT(*) FROM read_parquet('{pq}')").fetchall()[0][0]
        match = db_cnt == pq_cnt
        if not match:
            parity_ok = False
        parquet_parity.append({"table": tbl, "duckdb_rows": db_cnt, "parquet_rows": pq_cnt, "match": match})

    return {
        "hard_rules": rule_results,
        "warnings": {
            "devengado_gt_pim_pp0030_cases": dev_gt_pim,
            "renamu_camaras_operativas_gt_total_cases": cam_inconsistent,
            "renamu_autos_operativos_gt_total_cases": autos_inconsistent,
            "renamu_motos_operativas_gt_total_cases": motos_inconsistent,
            "population_null_new_districts": [
                {"ubigeo": r[0], "distrito": r[1], "anio": r[2], "nota": r[3]} for r in pop_nulls
            ],
        },
        "coverage_by_year": [
            {
                "anio": r[0],
                "total_distritos": r[1],
                "con_poblacion": r[2],
                "con_mef_gl": r[3],
                "con_mef_pp0030": r[4],
                "con_sidpol": r[5],
                "con_extorsion_positiva": r[6],
                "con_renamu": r[7],
                "con_sunat": r[8],
            }
            for r in coverage
        ],
        "duckdb_parquet_parity": parquet_parity,
        "status": "PASS" if (all_rules_ok and parity_ok) else "FAIL",
    }


def write_validation_report_md(report: dict[str, Any], out_path: Path) -> None:
    """Genera docs/03_reporte_validacion.md con el detalle completo de pruebas."""
    lines: list[str] = []
    add = lines.append

    u = report["uniqueness"]
    t = report["temporal_consistency"]
    m = report["monetary_reconciliation"]
    b = report["business_rules"]

    add("# Reporte de Validación de Confiabilidad de Datos (Fase 3)")
    add("")
    add("- **Proyecto:** Monitor Cívico de Riesgo Extorsivo")
    add(f"- **Fecha de validación:** {report['generated_at']}")
    add(f"- **Estado global de la suite:** **{report['overall_status']}** (tiempo de ejecución: {report['elapsed_sec']} s)")
    add("")

    add("## 1. Resumen Ejecutivo de Pruebas")
    add("")
    add(md_table(
        ["Suite de Validación", "Estado", "Criterio principal"],
        [
            ["1. Unicidad de llaves y duplicados lógicos", u["status"], "0 duplicados, 0 nulos en PK, UBIGEO CHAR(6) válido"],
            ["2. Consistencia temporal", t["status"], "Rango 2022–2026; 2026 marcado `es_anio_parcial=TRUE`; RENAMU NULL en 2026"],
            ["3. Cuadre monetario exacto (MEF crudo vs. Mart)", m["status"], f"Diferencia máxima absoluta: S/ {fmt_num(m['max_abs_diff_soles'])}; 0 huérfanos"],
            ["4. Reglas de negocio, cobertura y paridad Parquet", b["status"], "0 violaciones en reglas críticas; paridad exacta DuckDB–Parquet"],
        ],
    ))
    add("")

    add("## 2. Unicidad de Llaves y Duplicados Lógicos")
    add("")
    add(md_table(
        ["Tabla", "Llave primaria", "Filas", "Llaves distintas", "Duplicados", "Nulos en PK", "Estado"],
        [
            [r["table"], ", ".join(r["key_columns"]), fmt_num(r["rows"]), fmt_num(r["distinct_keys"]), r["duplicates"], r["null_keys"], r["status"]]
            for r in u["primary_keys"]
        ],
    ))
    add("")
    add(f"- **UBIGEOs con formato distinto a 6 dígitos numéricos:** `{u['invalid_ubigeo_format_count']}`")
    add(f"- **Duplicados lógicos `(departamento, provincia, distrito)`:** `{u['logical_duplicate_dept_prov_dist']}`")
    add(f"- **Homónimos distritales legítimos entre distintas provincias:** `{u['homonym_district_names_across_provinces']}` (desambiguados por `ubigeo CHAR(6)`).")
    add("")

    add("## 3. Consistencia Temporal y Etiquetado de Año Parcial (2026)")
    add("")
    add(f"- **Registros fuera de rango temporal:** `{t['out_of_range_counts']}`")
    add(f"- **Errores en bandera `es_anio_parcial`:** `{t['bad_partial_flag_count']}`")
    add(f"- **Registros RENAMU no nulos en 2026:** `{t['renamu_non_null_in_2026']}`")
    add("")
    add(md_table(
        ["Año", "Filas en Mart", "es_anio_parcial=TRUE", "Mes corte MEF", "Mes corte SIDPOL", "Filas con RENAMU"],
        [
            [r["anio"], fmt_num(r["filas"]), fmt_num(r["filas_parcial_true"]), r["max_mes_mef"], r["max_mes_sidpol"], fmt_num(r["filas_con_renamu"])]
            for r in t["by_year"]
        ],
    ))
    add("")

    add("## 4. Cuadre Monetario Exacto: CSVs Crudos MEF vs. Tabla Final Integrada")
    add("")
    add("Comparación directa entre la suma de los 5 archivos CSV crudos del MEF (`2022-Gasto.csv` a `2026-Gasto-Mensual.csv`, filtrados en `NIVEL_GOBIERNO='M'`) y la tabla analítica integrada `mart_monitor_extorsion` (verificando también `mef_gasto_distrital`):")
    add("")
    add(md_table(
        [
            "Año", "PIM PP0030 Crudo (S/)", "PIM PP0030 Mart (S/)", "Diff PIM (S/)",
            "Devengado PP0030 Crudo (S/)", "Devengado PP0030 Mart (S/)", "Diff Dev (S/)",
            "Diff PIM GL Total (S/)", "Diff Dev GL Total (S/)",
        ],
        [
            [
                r["anio"], fmt_num(r["raw_pim_pp0030"]), fmt_num(r["mart_pim_pp0030"]), fmt_num(r["diff_pim_pp0030"]),
                fmt_num(r["raw_dev_pp0030"]), fmt_num(r["mart_dev_pp0030"]), fmt_num(r["diff_dev_pp0030"]),
                fmt_num(r["diff_pim_gl"]), fmt_num(r["diff_dev_gl"]),
            ]
            for r in m["yearly_reconciliation"]
        ],
    ))
    add("")
    add(f"- **Códigos UBIGEO huérfanos en tablas limpias frente a `dim_ubigeo`:** `{m['orphan_ubigeos_in_clean_tables']}`")
    add("- *Nota de trazabilidad (Fase 2):* Únicamente SUNAT presentó 5 códigos UBIGEO históricos/obsoletos (`160109`, `160111`, `160114`, `160203`, `160204`) que sumaban 42 RUC sobre 884,673 (0.0047%), los cuales fueron excluidos y documentados antes de cargar `sunat_contribuyentes_distrital`.")
    add("")
    add("### 4.1 Cuadre exacto de `estacionalidad_mensual_dpto` vs. `mart_monitor_extorsion`")
    add("")
    add(md_table(
        [
            "Año", "Denuncias Mensual", "Denuncias Mart", "Diff Denuncias",
            "Devengado Mensual (S/)", "Devengado Mart (S/)", "Diff Devengado (S/)",
        ],
        [
            [
                r["anio"], fmt_num(r["den_monthly"]), fmt_num(r["den_mart"]), fmt_num(r["diff_den"]),
                fmt_num(r["dev_monthly"]), fmt_num(r["dev_mart"]), fmt_num(r["diff_dev"]),
            ]
            for r in m.get("monthly_reconciliation", [])
        ],
    ))
    add("")

    add("## 5. Reglas de Negocio, Cobertura Territorial y Paridad DuckDB–Parquet")
    add("")
    add("### 5.1 Reglas de negocio verificadas")
    add("")
    add(md_table(
        ["Regla", "Violaciones", "Estado"],
        [[r["rule"], fmt_num(r["violations"]), r["status"]] for r in b["hard_rules"]],
    ))
    add("")
    add("### 5.2 Alertas informativas del dominio (sin fallo crítico)")
    add("")
    add(f"- Casos con `devengado_pp0030 > pim_pp0030`: **{b['warnings']['devengado_gt_pim_pp0030_cases']}**")
    add(f"- Casos RENAMU con `camaras_operativas > camaras_total`: **{b['warnings']['renamu_camaras_operativas_gt_total_cases']}**")
    add(f"- Casos RENAMU con `autos_camionetas_operativos > autos_camionetas_total`: **{b['warnings']['renamu_autos_operativos_gt_total_cases']}**")
    add(f"- Casos RENAMU con `motos_operativas > motos_total`: **{b['warnings']['renamu_motos_operativas_gt_total_cases']}**")
    add(f"- Celdas con `poblacion IS NULL` (distritos creados después del año de referencia, 0 errores): **{len(b['warnings']['population_null_new_districts'])}**")
    for p in b["warnings"]["population_null_new_districts"]:
        add(f"  - `{p['ubigeo']}` ({p['distrito']}, {p['anio']}): `{p['nota']}`")
    add("")

    add("### 5.3 Cobertura de los 1,892 distritos del Perú por fuente y año")
    add("")
    add(md_table(
        ["Año", "Universo", "Con Población", "Con MEF GL", "Con MEF PP0030", "Con SIDPOL", "Con Extorsión > 0", "Con RENAMU", "Con SUNAT"],
        [
            [
                r["anio"], fmt_num(r["total_distritos"]), fmt_num(r["con_poblacion"]),
                fmt_num(r["con_mef_gl"]), fmt_num(r["con_mef_pp0030"]), fmt_num(r["con_sidpol"]),
                fmt_num(r["con_extorsion_positiva"]), fmt_num(r["con_renamu"]), fmt_num(r["con_sunat"]),
            ]
            for r in b["coverage_by_year"]
        ],
    ))
    add("")
    add("### 5.4 Paridad de registros DuckDB vs. Parquet")
    add("")
    add(md_table(
        ["Tabla", "Filas DuckDB", "Filas Parquet", "Coincide"],
        [[r["table"], fmt_num(r["duckdb_rows"]), fmt_num(r["parquet_rows"]), "Sí" if r["match"] else "No"] for r in b["duckdb_parquet_parity"]],
    ))
    add("")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    t0 = time.time()
    con = make_duckdb_conn(DB_PATH, read_only=True)

    print("[1/4] Validando unicidad de llaves y duplicados lógicos...")
    uniqueness = check_uniqueness(con)
    print(f"   -> {uniqueness['status']}")

    print("[2/4] Validando consistencia temporal y año parcial 2026...")
    temporal = check_temporal_consistency(con)
    print(f"   -> {temporal['status']}")

    print("[3/4] Ejecutando cuadre monetario exacto MEF crudo vs. mart (out-of-core)...")
    monetary = check_monetary_reconciliation(con)
    print(f"   -> {monetary['status']} (diff máx = S/ {monetary['max_abs_diff_soles']})")

    print("[4/4] Validando reglas de negocio, cobertura distrital y paridad Parquet...")
    business = check_business_rules_and_coverage(con)
    print(f"   -> {business['status']}")

    con.close()

    overall = (
        "PASS"
        if all(x["status"] == "PASS" for x in (uniqueness, temporal, monetary, business))
        else "FAIL"
    )
    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "elapsed_sec": round(time.time() - t0, 2),
        "overall_status": overall,
        "uniqueness": uniqueness,
        "temporal_consistency": temporal,
        "monetary_reconciliation": monetary,
        "business_rules": business,
    }

    write_json(AUDIT_DIR / "03_validation_report.json", report)
    write_validation_report_md(report, DOCS_DIR / "03_reporte_validacion.md")

    print(f"\nFase 3 completada en {report['elapsed_sec']}s | Estado global: {overall}")
    print(f"Reporte MD: {DOCS_DIR / '03_reporte_validacion.md'}")
    if overall != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
