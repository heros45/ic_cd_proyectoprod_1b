"""
Fase 4: Diccionario Final desde DuckDB, Dataset Analítico v1 y Respaldo Recuperable.

Genera:
- data/clean/monitor_extorsion_analitico_v1.csv
- data/clean/backups/monitor_extorsion_respaldo_v1.zip
- data/audit/04_backup_audit.json
- docs/04_diccionario_final_y_respaldo.md
"""

from __future__ import annotations

import shutil
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import AUDIT_DIR, CLEAN_DIR, DB_PATH, DOCS_DIR
from io_utils import compute_storage_summary, fmt_num, make_duckdb_conn, md_table, sql_path, write_json


BACKUP_DIR = CLEAN_DIR / "backups"
ANALITICO_CSV = CLEAN_DIR / "monitor_extorsion_analitico_v1.csv"
BACKUP_ZIP = BACKUP_DIR / "monitor_extorsion_respaldo_v1.zip"

CORE_TABLES = [
    "dim_ubigeo",
    "poblacion_distrital",
    "mef_gasto_distrital",
    "sidpol_extorsion_distrital",
    "sunat_contribuyentes_distrital",
    "renamu_seguridad_distrital",
    "mart_monitor_extorsion",
    "estacionalidad_mensual_dpto",
    "distritos_priorizados_riesgo",
]

COLUMN_DESCRIPTIONS: dict[str, str] = {
    "ubigeo": "Código geográfico distrital INEI de 6 dígitos con ceros a la izquierda (CHAR(6))",
    "anio": "Año calendario de referencia (2022–2026; 2026 es año parcial)",
    "es_anio_parcial": "Bandera booleana TRUE cuando el año está incompleto (2026)",
    "departamento_ubigeo": "Código de departamento de 2 dígitos (primeros 2 caracteres de ubigeo)",
    "provincia_ubigeo": "Código de provincia de 2 dígitos (posiciones 3–4 de ubigeo)",
    "distrito_ubigeo": "Código de distrito de 2 dígitos (posiciones 5–6 de ubigeo)",
    "es_capital_provincial": "Bandera booleana TRUE cuando el distrito es sede de municipalidad provincial (distrito_ubigeo = '01' o tipo_municipalidad = 1)",
    "mes": "Mes calendario (1–12)",
    "departamento_nombre": "Nombre oficial del departamento según INEI",
    "provincia_nombre": "Nombre oficial de la provincia según INEI",
    "distrito_nombre": "Nombre oficial del distrito limpio (sin marcadores de notas al pie)",
    "distrito_nombre_raw": "Nombre original recibido en el Excel INEI antes de limpieza",
    "poblacion": "Población total proyectada al 30 de junio por el INEI (NULL antes de creación legal)",
    "nota_creacion_inei": "Nota oficial del INEI cuando el distrito fue creado posteriormente",
    "denuncias_extorsion": "Número de denuncias policiales por modalidad Extorsión (SIDPOL Temp5.2)",
    "meses_con_denuncia_extorsion": "Cantidad de meses con al menos una denuncia de extorsión en el año",
    "denuncias_totales_temp5_2": "Total de denuncias del distrito en SIDPOL Temp5.2 (todas las modalidades)",
    "pct_extorsion_en_temp5_2": "Porcentaje de extorsión sobre el total de modalidades en Temp5.2",
    "mes_corte_sidpol": "Último mes reportado en SIDPOL para ese año (12 en 2022–2025; 3 en 2026)",
    "dist_emergencia_sidpol": "Indicador distrital de estado de emergencia registrado en SIDPOL (0/1)",
    "tiene_registro_sidpol": "TRUE si el distrito registró al menos una fila en SIDPOL Temp5.2 ese año",
    "tiene_registro_mef_gl": "TRUE si el distrito tiene ejecución presupuestal como Gobierno Local en MEF",
    "tiene_pp0030_mef": "TRUE si el distrito registró partidas en el Programa Presupuestal 0030",
    "mes_corte_mef": "Último mes de ejecución reportado en MEF (12 en 2022–2025; 10 en 2026)",
    "filas_gl_total": "Cantidad de registros SIAF/MEF del Gobierno Local en el año",
    "filas_gl_pp0030": "Cantidad de registros SIAF/MEF del Gobierno Local en el PP 0030",
    "pia_total_gl": "Presupuesto Institucional de Apertura total del Gobierno Local (S/)",
    "pim_total_gl": "Presupuesto Institucional Modificado total del Gobierno Local (S/)",
    "devengado_total_gl": "Gasto devengado total del Gobierno Local (S/)",
    "pia_pp0030": "Presupuesto Institucional de Apertura en PP 0030 Seguridad Ciudadana (S/)",
    "pim_pp0030": "Presupuesto Institucional Modificado en PP 0030 Seguridad Ciudadana (S/)",
    "certificado_pp0030": "Monto certificado en PP 0030 (S/)",
    "comprometido_anual_pp0030": "Monto comprometido anual en PP 0030 (S/)",
    "devengado_pp0030": "Gasto devengado en PP 0030 Seguridad Ciudadana (S/)",
    "girado_pp0030": "Monto girado en PP 0030 (S/)",
    "pct_ejecucion_pp0030": "Avance de ejecución presupuestal PP 0030 = 100 * devengado_pp0030 / pim_pp0030",
    "pct_pim_pp0030_sobre_total": "Peso del PP 0030 sobre el presupuesto total del distrito (%)",
    "tiene_registro_renamu": "TRUE si existe encuesta RENAMU (disponible 2022–2025; FALSE en 2026)",
    "tipo_municipalidad": "Tipo de municipalidad RENAMU (1=Provincial, 2=Distrital)",
    "vfi_renamu": "Indicador de municipalidad informante en RENAMU",
    "tiene_serenazgo": "Indicador de servicio de serenazgo activo al 31 de marzo (1=Sí, 0=No)",
    "serenos_total": "Total de efectivos de serenazgo municipales (RENAMU)",
    "serenos_hombres": "Efectivos de serenazgo hombres",
    "serenos_mujeres": "Efectivos de serenazgo mujeres",
    "autos_camionetas_total": "Total de autos/camionetas de serenazgo",
    "autos_camionetas_operativos": "Autos y camionetas de serenazgo operativos",
    "motos_total": "Total de motocicletas de serenazgo",
    "motos_operativas": "Motocicletas de serenazgo operativas",
    "camaras_total": "Total de cámaras de videovigilancia municipales",
    "camaras_operativas": "Cámaras de videovigilancia operativas",
    "camaras_inoperativas": "Cámaras de videovigilancia inoperativas",
    "centrales_video_operativas": "Centrales de control de videovigilancia operativas",
    "patrullas_operativas": "Total de patrullas operativas municipales (autos/camionetas + motos operativas, RENAMU)",
    "patrullaje_integrado_pnp": "Indicador homologado de patrullaje integrado Serenazgo–PNP (1=Sí, 0=No)",
    "sectores_patrullaje_pnp": "Número de sectores con patrullaje integrado con la PNP",
    "tiene_codisec": "Indicador de Comité Distrital/Provincial de Seguridad Ciudadana conformado",
    "tiene_plan_seguridad": "Indicador de Plan de Seguridad Ciudadana formulado",
    "ruc_activos_habidos_total": "Total de contribuyentes ACTIVO+HABIDO con UBIGEO válido en el distrito",
    "ruc_personas_juridicas_20": "Empresas jurídicas (RUC 20*) activas y habidas en el distrito",
    "ruc_personas_naturales_10": "Personas naturales (RUC 10*) con UBIGEO público (parcial por enmascaramiento SUNAT)",
    "ruc_otros_prefijos": "Contribuyentes activos+habidos con otros prefijos de RUC (15*, 17*, etc.)",
    "sunat_ruc_activos_habidos_ubigeo": "Contribuyentes SUNAT ACTIVO+HABIDO con UBIGEO válido (corte 23/11/2026)",
    "sunat_empresas_juridicas_20": "Empresas jurídicas SUNAT (RUC 20*) activas y habidas (corte 23/11/2026)",
    "tasa_extorsion_x100k": "Denuncias de extorsión por cada 100,000 habitantes",
    "pim_pp0030_per_capita": "Presupuesto modificado PP 0030 por habitante (S/ / hab)",
    "devengado_pp0030_per_capita": "Gasto devengado PP 0030 por habitante (S/ / hab)",
    "serenos_x10k_hab": "Efectivos de serenazgo por cada 10,000 habitantes (2022–2025)",
    "camaras_op_x10k_hab": "Cámaras de videovigilancia operativas por cada 10,000 habitantes (2022–2025)",
    "serenos_x100k_hab": "Efectivos de serenazgo municipales por cada 100,000 habitantes (2022–2025)",
    "patrullas_op_x100k_hab": "Patrullas municipales operativas (autos + motos) por cada 100,000 habitantes (2022–2025)",
    "camaras_op_x100k_hab": "Cámaras de videovigilancia activas por cada 100,000 habitantes (2022–2025)",
    "empresas_juridicas_x1k_hab": "Empresas jurídicas (RUC 20*) por cada 1,000 habitantes",
}


def inspect_schema_and_export_csv(con) -> dict[str, Any]:
    """Extrae esquema real desde DuckDB y exporta monitor_extorsion_analitico_v1.csv."""
    tables_meta = []
    for tbl in CORE_TABLES:
        cnt = con.sql(f"SELECT COUNT(*) FROM {tbl}").fetchall()[0][0]
        cols = con.sql(f"DESCRIBE SELECT * FROM {tbl}").fetchall()
        tables_meta.append(
            {
                "table": tbl,
                "rows": cnt,
                "num_columns": len(cols),
                "columns": [
                    {
                        "name": c[0],
                        "type": c[1],
                        "nullable": c[2],
                        "description": COLUMN_DESCRIPTIONS.get(c[0], "Variable analítica del modelo"),
                    }
                    for c in cols
                ],
            }
        )

    # Control de JOIN y exportación CSV analítico v1 con BOM UTF-8-SIG real para Excel Windows
    mart_rows = con.sql("SELECT COUNT(*) FROM mart_monitor_extorsion").fetchall()[0][0]
    distinct_pk = con.sql(
        "SELECT COUNT(*) FROM (SELECT DISTINCT ubigeo, anio FROM mart_monitor_extorsion)"
    ).fetchall()[0][0]
    assert mart_rows == 9460 and distinct_pk == 9460, "Control de JOIN fallido en mart_monitor_extorsion"

    tmp_csv = CLEAN_DIR / "_tmp_mart_utf8.csv"
    con.execute(
        f"COPY mart_monitor_extorsion TO '{sql_path(tmp_csv)}' (HEADER, DELIMITER ',', QUOTE '\"')"
    )
    raw_bytes = tmp_csv.read_bytes()
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        ANALITICO_CSV.write_bytes(raw_bytes)
    else:
        ANALITICO_CSV.write_bytes(b"\xef\xbb\xbf" + raw_bytes)
    tmp_csv.unlink(missing_ok=True)
    has_bom = ANALITICO_CSV.read_bytes().startswith(b"\xef\xbb\xbf")
    assert has_bom, "El CSV analítico v1 debe incluir BOM UTF-8-SIG"

    return {
        "tables": tables_meta,
        "analitico_csv": {
            "path": ANALITICO_CSV.name,
            "rows": mart_rows,
            "size_kb": round(ANALITICO_CSV.stat().st_size / 1024, 2),
            "encoding": "UTF-8-SIG",
            "has_utf8_bom": has_bom,
        },
    }


def create_and_verify_backup(original_counts: dict[str, int], original_sums: tuple[float, float]) -> dict[str, Any]:
    """Crea respaldo ZIP de BD + Parquets + CSV + docs y verifica recuperación en limpio."""
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    files_to_pack = [DB_PATH, ANALITICO_CSV, CLEAN_DIR / "distritos_priorizados_riesgo.csv"]
    files_to_pack.extend(sorted(CLEAN_DIR.glob("*.parquet")))
    files_to_pack.extend(sorted(DOCS_DIR.glob("0[1-6]_*.md")))

    with zipfile.ZipFile(BACKUP_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fp in files_to_pack:
            if fp.exists():
                arc = fp.relative_to(CLEAN_DIR.parent.parent)
                zf.write(fp, arcname=str(arc))

    # Prueba de recuperación en directorio temporal aislado
    rec_dir = AUDIT_DIR / "recovery_test_tmp"
    if rec_dir.exists():
        shutil.rmtree(rec_dir)
    rec_dir.mkdir(parents=True, exist_ok=True)

    try:
        with zipfile.ZipFile(BACKUP_ZIP, "r") as zf:
            zf.extractall(rec_dir)

        rec_db = rec_dir / "data" / "clean" / DB_PATH.name
        rec_con = make_duckdb_conn(rec_db, read_only=True)
        rec_counts = {
            tbl: rec_con.sql(f"SELECT COUNT(*) FROM {tbl}").fetchall()[0][0]
            for tbl in CORE_TABLES
        }
        rec_sums = rec_con.sql(
            "SELECT ROUND(SUM(pim_pp0030), 2), ROUND(SUM(devengado_pp0030), 2) FROM mart_monitor_extorsion"
        ).fetchall()[0]
        orphans = rec_con.sql(
            "SELECT COUNT(*) FROM mart_monitor_extorsion m LEFT JOIN dim_ubigeo d ON m.ubigeo = d.ubigeo WHERE d.ubigeo IS NULL"
        ).fetchall()[0][0]
        rec_con.close()
    finally:
        shutil.rmtree(rec_dir, ignore_errors=True)

    counts_match = rec_counts == original_counts
    sums_match = rec_sums == original_sums
    status = "VERIFICADA" if (counts_match and sums_match and orphans == 0) else "REVISAR"

    return {
        "backup_zip": BACKUP_ZIP.name,
        "backup_size_mb": round(BACKUP_ZIP.stat().st_size / (1024 * 1024), 2),
        "packed_files": len([fp for fp in files_to_pack if fp.exists()]),
        "counts_match": counts_match,
        "sums_match": sums_match,
        "orphan_fk_count": orphans,
        "recovery_status": status,
    }


def write_phase4_md(audit: dict[str, Any], out_path: Path) -> None:
    """Genera docs/04_diccionario_final_y_respaldo.md."""
    lines: list[str] = []
    add = lines.append
    pkg = audit["packaging"]
    bak = audit["backup"]

    add("# Diccionario Final desde Base de Datos, Dataset Analítico v1 y Respaldo (Fase 4)")
    add("")
    add("- **Proyecto:** Monitor Cívico de Riesgo Extorsivo")
    add(f"- **Fecha de generación:** {audit['generated_at']}")
    add("- **Motor de almacenamiento:** DuckDB (`data/clean/monitor_extorsion.duckdb`) + Parquet ZSTD + CSV analítico (`v1`)")
    add("")

    add("## 1. Inventario de Tablas en `monitor_extorsion.duckdb`")
    add("")
    role_map = {
        "dim_ubigeo": "Dimensión maestra territorial",
        "mart_monitor_extorsion": "Tabla analítica integrada (panel 1,892 × 5 años)",
        "estacionalidad_mensual_dpto": "Serie mensual departamental (25 dptos. × meses 2022–2026*)",
        "distritos_priorizados_riesgo": "Modelo de priorización y brecha riesgo–capacidad (2025)",
    }
    add(md_table(
        ["Tabla", "Filas", "Columnas", "Rol en el modelo relacional"],
        [
            [
                t["table"],
                fmt_num(t["rows"]),
                t["num_columns"],
                role_map.get(t["table"], "Tabla normalizada por fuente"),
            ]
            for t in pkg["tables"]
        ],
    ))
    add("")

    add("## 2. Diccionario de Datos Final — `mart_monitor_extorsion` (y `monitor_extorsion_analitico_v1.csv`)")
    add("")
    mart_meta = next(t for t in pkg["tables"] if t["table"] == "mart_monitor_extorsion")
    add(md_table(
        ["#", "Columna", "Tipo DuckDB", "Descripción funcional"],
        [
            [i + 1, c["name"], c["type"], c["description"]]
            for i, c in enumerate(mart_meta["columns"])
        ],
    ))
    add("")

    add("## 3. Ficha de Preparación del Dataset Analítico v1")
    add("")
    add(md_table(
        ["Elemento", "Especificación verificada"],
        [
            ["Archivo exportado", f"`data/clean/{pkg['analitico_csv']['path']}` ({fmt_num(pkg['analitico_csv']['size_kb'])} KB, UTF-8-SIG con BOM verificado)"],
            ["Unidad de análisis", "Distrito del Perú (`ubigeo CHAR(6)`) por año calendario (`anio`)"],
            ["Granularidad y cardinalidad", "9,460 filas = 1,892 distritos × 5 años (`2022–2026`), 0 duplicados"],
            ["Control de `JOIN`", "Left joins desde grilla maestra `dim_ubigeo × anios`; conteo validado (= 9,460)"],
            ["Tratamiento de año parcial", "`2026` marcado con `es_anio_parcial = TRUE` (MEF mes 10, SIDPOL mes 3, RENAMU `NULL`)"],
        ],
    ))
    add("")

    add("## 4. Respaldo Versionado y Prueba de Recuperación")
    add("")
    add(md_table(
        ["Parámetro de respaldo", "Resultado"],
        [
            ["Archivo ZIP de respaldo", f"`data/clean/backups/{bak['backup_zip']}` ({bak['backup_size_mb']} MB, {bak['packed_files']} archivos)"],
            ["Integridad de conteos post-recuperación", f"Idéntica en las {len(pkg['tables'])} tablas" if bak["counts_match"] else "Con diferencias"],
            ["Integridad monetaria post-recuperación", "Idéntica en PIM y Devengado PP 0030" if bak["sums_match"] else "Con diferencias"],
            ["Llaves huérfanas (`mart` vs `dim_ubigeo`)", bak["orphan_fk_count"]],
            ["Estado final de recuperación", f"**{bak['recovery_status']}**"],
        ],
    ))
    add("")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    t0 = time.time()
    con = make_duckdb_conn(DB_PATH, read_only=True)
    print("[1/3] Extrayendo diccionario final desde DuckDB y exportando CSV analítico v1...")
    pkg = inspect_schema_and_export_csv(con)
    original_counts = {t["table"]: t["rows"] for t in pkg["tables"]}
    original_sums = con.sql(
        "SELECT ROUND(SUM(pim_pp0030), 2), ROUND(SUM(devengado_pp0030), 2) FROM mart_monitor_extorsion"
    ).fetchall()[0]
    con.close()

    print("[2/3] Creando respaldo ZIP y ejecutando prueba de recuperación...")
    bak = create_and_verify_backup(original_counts, original_sums)
    print(f"   -> Respaldo: {bak['backup_zip']} ({bak['backup_size_mb']} MB) | Recuperación: {bak['recovery_status']}")

    audit = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "elapsed_sec": round(time.time() - t0, 2),
        "packaging": pkg,
        "backup": bak,
        "storage": compute_storage_summary(),
    }
    write_json(AUDIT_DIR / "04_backup_audit.json", audit)

    print("[3/3] Generando docs/04_diccionario_final_y_respaldo.md...")
    write_phase4_md(audit, DOCS_DIR / "04_diccionario_final_y_respaldo.md")
    print(f"Fase 4 completada en {audit['elapsed_sec']}s.")
    if bak["recovery_status"] != "VERIFICADA":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
