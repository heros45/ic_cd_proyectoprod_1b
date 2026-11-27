"""
Fase 7: Exportación de datos ligeros para la aplicación web estática (Astro).

Copia los CSV limpios finales y genera `resumen_monitor.json` en `web/public/data/`
para su consumo directo desde GitHub Pages o Cloudflare Pages sin servidor backend.
"""

from __future__ import annotations

import json
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import AUDIT_DIR, BASE_DIR, CLEAN_DIR, DB_PATH, DOCS_DIR
from io_utils import make_duckdb_conn, write_json


WEB_DATA_DIR = BASE_DIR / "web" / "public" / "data"
WEB_CLEAN_DIR = WEB_DATA_DIR / "clean"
WEB_FIG_DIR = BASE_DIR / "web" / "public" / "figures"

CLEAN_SOURCE_TABLES = [
    ("dim_ubigeo", "Catálogo maestro oficial de 1,892 distritos (UBIGEO CHAR(6))", "INEI Población"),
    ("poblacion_distrital", "Población proyectada distrital 2022–2026 (NULL previo a creación)", "INEI Población"),
    ("mef_gasto_distrital", "Presupuesto y gasto devengado municipal GL total y PP 0030 (2022–2026)", "MEF Consulta Amigable"),
    ("sidpol_extorsion_distrital", "Denuncias policiales por Extorsión agregadas por distrito y año (2022–2026)", "SIDPOL Temp5.2"),
    ("sunat_contribuyentes_distrital", "Contribuyentes ACTIVO + HABIDO y empresas RUC 20* por UBIGEO", "SUNAT Padrón RUC"),
    ("renamu_seguridad_distrital", "Capacidad municipal homologada: serenazgo, vehículos, cámaras, CODISEC (2022–2025)", "INEI RENAMU"),
]


def main() -> None:
    t0 = time.time()
    WEB_DATA_DIR.mkdir(parents=True, exist_ok=True)
    WEB_CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    WEB_FIG_DIR.mkdir(parents=True, exist_ok=True)

    figs_copied = []
    for fig in sorted((DOCS_DIR / "figures").glob("*.png")):
        shutil.copy2(fig, WEB_FIG_DIR / fig.name)
        figs_copied.append(fig.name)

    csv_sources = [
        (CLEAN_DIR / "distritos_priorizados_riesgo.csv", "Priorización distrital 2025, índices de brecha y alerta temprana 2026", "Modelo Fase 6"),
        (CLEAN_DIR / "monitor_extorsion_analitico_v1.csv", "Panel analítico integrado completo (1,892 distritos × 5 años)", "Mart Fase 2/4"),
    ]
    clean_datasets = []
    for src, desc, origin in csv_sources:
        if not src.exists():
            raise FileNotFoundError(f"Falta archivo limpio requerido para la web: {src}")
        dst = WEB_DATA_DIR / src.name
        shutil.copy2(src, dst)
        row_cnt = sum(1 for _ in dst.open("r", encoding="utf-8-sig")) - 1
        col_cnt = len(dst.open("r", encoding="utf-8-sig").readline().split(","))
        clean_datasets.append({
            "name": src.stem,
            "file": dst.name,
            "rel_url": f"data/{dst.name}",
            "rows": row_cnt,
            "cols": col_cnt,
            "size_kb": round(dst.stat().st_size / 1024, 2),
            "origin": origin,
            "description": desc,
        })

    # Exportar también las 6 tablas limpias normalizadas por fuente (UTF-8-SIG para Excel)
    con = make_duckdb_conn(DB_PATH, read_only=True)
    for tbl, desc, origin in CLEAN_SOURCE_TABLES:
        df_tbl = con.sql(f"SELECT * FROM {tbl}").df()
        dst = WEB_CLEAN_DIR / f"{tbl}.csv"
        df_tbl.to_csv(dst, index=False, encoding="utf-8-sig")
        clean_datasets.append({
            "name": tbl,
            "file": f"{tbl}.csv",
            "rel_url": f"data/clean/{tbl}.csv",
            "rows": int(len(df_tbl)),
            "cols": int(len(df_tbl.columns)),
            "size_kb": round(dst.stat().st_size / 1024, 2),
            "origin": origin,
            "description": desc,
        })
    # Serie mensual nacional y departamental (SIDPOL + MEF PP 0030)
    has_monthly = (
        con.sql(
            "SELECT COUNT(*) FROM information_schema.tables WHERE table_name = 'estacionalidad_mensual_dpto'"
        ).fetchall()[0][0]
        > 0
    )
    monthly_national: list[dict[str, Any]] = []
    monthly_by_dpto: dict[str, list[dict[str, Any]]] = {}
    if has_monthly:
        nat_rows = con.sql(
            """
            SELECT
                anio,
                mes,
                SUM(denuncias_extorsion) AS denuncias,
                ROUND(SUM(devengado_pp0030), 2) AS devengado_pp0030,
                ROUND(SUM(certificado_pp0030), 2) AS certificado_pp0030
            FROM estacionalidad_mensual_dpto
            GROUP BY anio, mes
            ORDER BY anio, mes
            """
        ).fetchall()
        monthly_national = [
            {
                "anio": int(r[0]),
                "mes": int(r[1]),
                "denuncias": int(r[2]) if r[2] is not None else None,
                "devengado_pp0030": float(r[3]) if r[3] is not None else None,
                "certificado_pp0030": float(r[4]) if r[4] is not None else None,
            }
            for r in nat_rows
        ]
        dpto_rows = con.sql(
            """
            SELECT departamento_nombre, anio, mes, denuncias_extorsion, devengado_pp0030
            FROM estacionalidad_mensual_dpto
            ORDER BY departamento_nombre, anio, mes
            """
        ).fetchall()
        for dp, yr, m, den, dev in dpto_rows:
            monthly_by_dpto.setdefault(str(dp), []).append(
                {
                    "anio": int(yr),
                    "mes": int(m),
                    "denuncias": int(den) if den is not None else None,
                    "devengado_pp0030": float(dev) if dev is not None else None,
                }
            )

    con.close()
    copied = [{"file": d["file"], "size_kb": d["size_kb"]} for d in clean_datasets]

    # Construir resumen JSON compacto a partir de las auditorías verificadas (Fases 2-6)
    etl_audit = json.loads((AUDIT_DIR / "02_etl_audit.json").read_text(encoding="utf-8"))
    val_audit = json.loads((AUDIT_DIR / "03_validation_report.json").read_text(encoding="utf-8"))
    bak_path = AUDIT_DIR / "04_backup_audit.json"
    bak_audit = json.loads(bak_path.read_text(encoding="utf-8")) if bak_path.exists() else {}
    eda_audit = json.loads((AUDIT_DIR / "05_eda_summary.json").read_text(encoding="utf-8"))
    mod_audit = json.loads((AUDIT_DIR / "06_model_audit.json").read_text(encoding="utf-8"))

    y22 = next(r for r in eda_audit["yearly_evolution"] if r["anio"] == 2022)
    y25 = next(r for r in eda_audit["yearly_evolution"] if r["anio"] == 2025)
    y26 = next(r for r in eda_audit["yearly_evolution"] if r["anio"] == 2026)
    growth_pct = round(100.0 * (y25["denuncias"] - y22["denuncias"]) / y22["denuncias"], 2) if y22["denuncias"] else 0.0
    urban_gap = eda_audit["urban_gap_2025"]
    op_cap = eda_audit["operational_capacity_2025"]
    sun_corr = eda_audit["sunat_correlation_2025"]
    sun_audit = etl_audit["sunat"]
    cat_crit = next(c for c in mod_audit["category_summary"] if c["categoria_prioridad"] == "Critico - Alta Brecha")
    cat_alto = next(c for c in mod_audit["category_summary"] if c["categoria_prioridad"] == "Riesgo Alto con Capacidad Activa")
    top_urb_crit = [
        r["distrito_nombre"]
        for r in mod_audit["top20_urbano_mayor_brecha"]
        if r.get("categoria_prioridad") == "Critico - Alta Brecha"
    ][:6]
    top_urb_names = ", ".join(top_urb_crit)
    low_exec_examples = [
        f"{r['distrito_nombre']} {r['pct_ejecucion_pp0030_2025']:.2f}%"
        for r in mod_audit["top20_urbano_mayor_brecha"]
        if r.get("pct_ejecucion_pp0030_2025") is not None and r["pct_ejecucion_pp0030_2025"] < 85.0
    ][:3]
    low_exec_txt = f" (ej. {', '.join(low_exec_examples)})" if low_exec_examples else ""

    resumen: dict[str, Any] = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "validation_status": val_audit["overall_status"],
        "max_abs_diff_soles": val_audit["monetary_reconciliation"]["max_abs_diff_soles"],
        "storage": bak_audit.get("storage") or etl_audit.get("storage", {}),
        "sunat_audit": {
            "clean_districts": sun_audit["clean_districts"],
            "clean_ruc_total": sun_audit["clean_ruc_total"],
            "clean_ruc_pj20": sun_audit["clean_ruc_pj20"],
            "clean_ruc_pn10": sun_audit["clean_ruc_pn10"],
        },
        "yearly_evolution": eda_audit["yearly_evolution"],
        "monthly_national": monthly_national,
        "monthly_by_dpto": monthly_by_dpto,
        "descriptive_2025": eda_audit["descriptive_2025"],
        "sunat_correlation_2025": sun_corr,
        "macroregion_2025": eda_audit["macroregion_2025"],
        "pp0030_share_2025": eda_audit["pp0030_share_2025"],
        "urban_gap_2025": urban_gap,
        "operational_capacity_2025": eda_audit["operational_capacity_2025"],
        "department_2025": eda_audit["department_2025"],
        "findings_matrix": eda_audit["findings_matrix"],
        "category_summary": mod_audit["category_summary"],
        "top5_urbano_mayor_brecha": mod_audit["top20_urbano_mayor_brecha"][:5],
        "clean_datasets": clean_datasets,
        "weights": mod_audit["weights"],
        "coverage_2025": next(
            (c for c in val_audit["business_rules"]["coverage_by_year"] if c["anio"] == 2025),
            {},
        ),
        "conclusions": [
            {
                "id": "C1",
                "title": "Expansión territorial y volumen de extorsión (2022–2025)",
                "detail": (
                    f"Las denuncias registradas en SIDPOL subieron +{growth_pct:.2f}% "
                    f"(de {y22['denuncias']:,} en 2022 a {y25['denuncias']:,} en 2025), "
                    f"pasando de {y22['distritos_con_extorsion']:,} a {y25['distritos_con_extorsion']:,} distritos afectados. "
                    f"El corte parcial de 2026 (ene–mar) acumula {y26['denuncias']:,} denuncias en {y26['distritos_con_extorsion']:,} distritos."
                ),
            },
            {
                "id": "C2",
                "title": "Desbalance entre riesgo extorsivo y gasto PP 0030 por habitante",
                "detail": (
                    f"Aunque la ejecución nacional del PP 0030 mejoró de {y22['pct_ejecucion_global']:.2f}% (2022) "
                    f"a {y25['pct_ejecucion_global']:.2f}% (2025), {urban_gap['high_risk_low_spend']:,} de "
                    f"{urban_gap['total_urban']:,} distritos urbanos (>=20,000 hab.) combinan tasa extorsiva sobre la mediana "
                    f"({urban_gap['median_tasa_x100k']:.1f} x100k) con gasto devengado por habitante bajo la mediana (S/ {urban_gap['median_devengado_per_capita']:.1f})."
                ),
            },
            {
                "id": "C3",
                "title": "Doble brecha: subejecución y déficit operativo municipal",
                "detail": (
                    f"El modelo identifica {cat_crit['n_distritos']:,} distritos en 'Critico - Alta Brecha' "
                    f"({cat_crit['denuncias_2025']:,} denuncias en 2025, {cat_crit['poblacion_2025']/1e6:.2f}M hab.) "
                    f"y {cat_alto['n_distritos']:,} en 'Riesgo Alto con Capacidad Activa' ({cat_alto['denuncias_2025']:,} denuncias). "
                    f"Con infraestructura exclusivamente municipal (RENAMU 2025: {op_cap['national_totals']['serenos_total']:,} serenos, "
                    f"{op_cap['national_totals']['patrullas_operativas']:,} patrullas operativas y {op_cap['national_totals']['camaras_operativas']:,} cámaras activas), "
                    f"{op_cap['urban_zero_deficits']['camaras_zero']} de {op_cap['urban_n']} ciudades (>=20k hab.) carecen de cámaras activas "
                    f"y varias zonas críticas arrastran baja ejecución del PIM{low_exec_txt}."
                ),
            },
            {
                "id": "C4",
                "title": "Cifra negra y límites de cobertura en fuentes públicas",
                "detail": (
                    f"SIDPOL captura únicamente denuncias formales (existe subregistro por temor a represalias); SUNAT enmascara "
                    f"el UBIGEO del 99.96% de personas naturales (RUC 10*, usándose RUC 20*: {sun_audit['clean_ruc_pj20']:,} empresas en "
                    f"{sun_audit['clean_districts']:,} distritos); y el Censo Nacional de Comisarías PNP público solo existe hasta 2017 "
                    f"(hoy es registro interno del Mininter), acotando el análisis operativo a capacidades municipales RENAMU."
                ),
            },
        ],
        "recommendations": [
            {
                "target": "MEF y Gobiernos Locales en Critico - Alta Brecha",
                "action": (
                    f"Priorizar reasignación presupuestal del PP 0030 y asistencia técnica en los distritos urbanos de mayor "
                    f"brecha riesgo–capacidad ({top_urb_names})."
                ),
            },
            {
                "target": "Municipalidades con alta exposición y ejecución < 85%",
                "action": "Destrabar procesos de contratación y ejecución del PIM ya asignado antes de solicitar ampliaciones, focalizando patrullaje integrado con la PNP en zonas comerciales.",
            },
            {
                "target": "CODISEC, Observatorio y Acceso a Datos PNP",
                "action": "Usar ENAPRES solo como contexto departamental/urbano de cifra negra (no distrital), focalizar cierre de brechas municipales (serenos, patrullas operativas y cámaras activas x100k hab.) y gestionar acceso interinstitucional al registro interno de comisarías PNP del Mininter (dado que el censo público solo llegó hasta 2017).",
            },
        ],
    }

    resumen_path = WEB_DATA_DIR / "resumen_monitor.json"
    write_json(resumen_path, resumen)

    print(
        f"Fase 7 completada en {round(time.time() - t0, 2)}s -> {WEB_DATA_DIR} "
        f"(CSVs: {copied}, JSON: {resumen_path.name})"
    )


if __name__ == "__main__":
    main()
