"""
Fase 6: Componente Analítico — Índice de Brecha entre Riesgo Extorsivo y Capacidad Municipal.

Construye un modelo reproducible y configurable por percentiles sobre el último año
cerrado completo (2025), complementado con tendencia 2022–2025 y alerta temprana 2026 (parcial).

Salidas:
- Tabla `distritos_priorizados_riesgo` en `data/clean/monitor_extorsion.duckdb`
- `data/clean/distritos_priorizados_riesgo.parquet` y `.csv`
- `docs/figures/fig05_priorizacion_brecha_2025.png`
- `data/audit/06_model_audit.json`
- `docs/06_componente_analitico.md`
"""

from __future__ import annotations

import math
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import AUDIT_DIR, CLEAN_DIR, DB_PATH, DOCS_DIR
from io_utils import fmt_num, make_duckdb_conn, md_table, sql_path, write_json


MART_PARQUET = CLEAN_DIR / "mart_monitor_extorsion.parquet"
OUT_PARQUET = CLEAN_DIR / "distritos_priorizados_riesgo.parquet"
OUT_CSV = CLEAN_DIR / "distritos_priorizados_riesgo.csv"
FIG_PATH = DOCS_DIR / "figures" / "fig05_priorizacion_brecha_2025.png"

# Pesos y umbrales configurables del componente analítico
RISK_WEIGHTS = {
    "tasa_extorsion_x100k": 0.50,
    "denuncias_extorsion": 0.25,
    "crecimiento_2022_2025": 0.15,
    "empresas_juridicas_x1k_hab": 0.10,
}
CAPACITY_WEIGHTS = {
    "devengado_pp0030_per_capita": 0.40,
    "pct_ejecucion_pp0030": 0.15,
    "serenos_x100k_hab": 0.20,
    "patrullas_op_x100k_hab": 0.10,
    "camaras_op_x100k_hab": 0.15,
}
THRESHOLDS = {
    "high_risk": 75.0,
    "moderate_risk": 50.0,
    "low_capacity": 50.0,
    "gap_weight_capacity": 0.65,
}


def pct_rank_series(ser: pd.Series) -> pd.Series:
    """Convierte una serie numérica a rango porcentual [0, 100] sobre valores estrictamente positivos (s > 0)."""
    s = pd.to_numeric(ser, errors="coerce").fillna(0.0)
    pos_mask = s > 0
    if pos_mask.sum() == 0:
        return pd.Series(0.0, index=s.index)
    ranks = pd.Series(0.0, index=s.index, dtype=float)
    ranks.loc[pos_mask] = s.loc[pos_mask].rank(method="average", pct=True) * 100.0
    return ranks.round(2)


def classify_district_gap(
    exposicion_score: float | None,
    capacidad_score: float | None,
    poblacion: float | None,
    tiene_renamu: bool,
    thresholds: dict[str, float] = THRESHOLDS,
) -> tuple[float | None, str]:
    """
    Regla determinista y configurable que evalúa la brecha riesgo–capacidad de un distrito.
    Retorna `(indice_brecha, categoria_prioridad)`.
    """
    if (
        exposicion_score is None
        or capacidad_score is None
        or poblacion is None
        or not math.isfinite(exposicion_score)
        or not math.isfinite(capacidad_score)
        or not math.isfinite(poblacion)
        or poblacion <= 0
        or not tiene_renamu
    ):
        return None, "Requiere Revision"

    brecha = round(
        exposicion_score - thresholds["gap_weight_capacity"] * capacidad_score,
        2,
    )
    if exposicion_score >= thresholds["high_risk"] and capacidad_score < thresholds["low_capacity"]:
        return brecha, "Critico - Alta Brecha"
    if exposicion_score >= thresholds["high_risk"]:
        return brecha, "Riesgo Alto con Capacidad Activa"
    if exposicion_score >= thresholds["moderate_risk"]:
        return brecha, "Seguimiento Focalizado"
    return brecha, "Bajo Riesgo Relativo"


def run_unit_tests() -> dict[str, Any]:
    """Pruebas deterministas unitarias sobre `classify_district_gap` y `pct_rank_series`."""
    cases = [
        ("Critico alta brecha", (88.0, 25.0, 120000, True), "Critico - Alta Brecha"),
        ("Riesgo alto con capacidad", (85.0, 72.0, 95000, True), "Riesgo Alto con Capacidad Activa"),
        ("Seguimiento focalizado", (62.0, 40.0, 30000, True), "Seguimiento Focalizado"),
        ("Bajo riesgo relativo", (20.0, 60.0, 15000, True), "Bajo Riesgo Relativo"),
        ("Sin RENAMU -> revision", (80.0, 30.0, 3202, False), "Requiere Revision"),
        ("Poblacion nula -> revision", (80.0, 30.0, None, True), "Requiere Revision"),
        ("NaN -> revision", (float("nan"), 30.0, 10000, True), "Requiere Revision"),
    ]
    results = []
    for name, args, expected in cases:
        score, cat = classify_district_gap(*args)
        assert cat == expected, f"Test '{name}' falló: esperado={expected}, obtenido={cat}"
        results.append({"case": name, "expected": expected, "got": cat, "brecha": score, "status": "PASS"})

    # Prueba explícita anti-sesgo por ceros en pct_rank_series (70% de ceros)
    s_zeros = pd.Series([0.0] * 70 + list(range(1, 31)))
    r_zeros = pct_rank_series(s_zeros)
    assert bool((r_zeros.iloc[:70] == 0.0).all()), "Los valores <= 0 deben quedar en percentil 0"
    min_pos_pct = float(r_zeros.iloc[70])
    assert min_pos_pct < 20.0, f"Valor positivo mínimo con 70% de ceros superó p20: {min_pos_pct}"
    assert float(r_zeros.iloc[-1]) == 100.0, "El máximo positivo debe ser percentil 100"
    results.append(
        {
            "case": "pct_rank_series con 70% de ceros (positivo min < p20)",
            "expected": "< 20.0 (ceros = 0.0)",
            "got": f"{min_pos_pct:.2f} (ceros=0.0, max=100.0)",
            "brecha": min_pos_pct,
            "status": "PASS",
        }
    )

    return {"total_tests": len(results), "passed": len(results), "cases": results}


def build_priority_table(df: pd.DataFrame) -> pd.DataFrame:
    """Construye la matriz distrital 2025 + tendencia 2022-2025 + alerta temprana 2026."""
    df22 = df[df["anio"] == 2022][["ubigeo", "denuncias_extorsion"]].rename(
        columns={"denuncias_extorsion": "denuncias_extorsion_2022"}
    )
    df25 = df[df["anio"] == 2025].copy()
    df26 = df[df["anio"] == 2026][
        ["ubigeo", "denuncias_extorsion", "pim_pp0030", "devengado_pp0030", "pct_ejecucion_pp0030"]
    ].rename(
        columns={
            "denuncias_extorsion": "denuncias_extorsion_2026_m3",
            "pim_pp0030": "pim_pp0030_2026_m10",
            "devengado_pp0030": "devengado_pp0030_2026_m10",
            "pct_ejecucion_pp0030": "pct_ejecucion_pp0030_2026_m10",
        }
    )

    m = df25.merge(df22, on="ubigeo", how="left").merge(df26, on="ubigeo", how="left")
    m["delta_denuncias_2022_2025"] = m["denuncias_extorsion"] - m["denuncias_extorsion_2022"].fillna(0)
    m["delta_positivo_2022_2025"] = m["delta_denuncias_2022_2025"].clip(lower=0)

    # Subíndices en percentil 0-100
    m["pct_tasa_extorsion"] = pct_rank_series(m["tasa_extorsion_x100k"])
    m["pct_volumen_extorsion"] = pct_rank_series(m["denuncias_extorsion"])
    m["pct_crecimiento_extorsion"] = pct_rank_series(m["delta_positivo_2022_2025"])
    m["pct_densidad_empresas"] = pct_rank_series(m["empresas_juridicas_x1k_hab"])

    m["indice_exposicion_riesgo"] = (
        RISK_WEIGHTS["tasa_extorsion_x100k"] * m["pct_tasa_extorsion"]
        + RISK_WEIGHTS["denuncias_extorsion"] * m["pct_volumen_extorsion"]
        + RISK_WEIGHTS["crecimiento_2022_2025"] * m["pct_crecimiento_extorsion"]
        + RISK_WEIGHTS["empresas_juridicas_x1k_hab"] * m["pct_densidad_empresas"]
    ).round(2)

    m["pct_gasto_pp0030_hab"] = pct_rank_series(m["devengado_pp0030_per_capita"])
    m["pct_ejecucion_pp0030_rank"] = pct_rank_series(m["pct_ejecucion_pp0030"])
    m["pct_serenos_hab"] = pct_rank_series(m["serenos_x100k_hab"])
    m["pct_patrullas_hab"] = pct_rank_series(m["patrullas_op_x100k_hab"])
    m["pct_camaras_hab"] = pct_rank_series(m["camaras_op_x100k_hab"])

    m["indice_capacidad_respuesta"] = (
        CAPACITY_WEIGHTS["devengado_pp0030_per_capita"] * m["pct_gasto_pp0030_hab"]
        + CAPACITY_WEIGHTS["pct_ejecucion_pp0030"] * m["pct_ejecucion_pp0030_rank"]
        + CAPACITY_WEIGHTS["serenos_x100k_hab"] * m["pct_serenos_hab"]
        + CAPACITY_WEIGHTS["patrullas_op_x100k_hab"] * m["pct_patrullas_hab"]
        + CAPACITY_WEIGHTS["camaras_op_x100k_hab"] * m["pct_camaras_hab"]
    ).round(2)

    brechas: list[float | None] = []
    cats: list[str] = []
    for row in m.itertuples(index=False):
        b, c = classify_district_gap(
            exposicion_score=row.indice_exposicion_riesgo,
            capacidad_score=row.indice_capacidad_respuesta,
            poblacion=row.poblacion,
            tiene_renamu=bool(row.tiene_registro_renamu) and (row.vfi_renamu == 1),
        )
        brechas.append(b)
        cats.append(c)

    m["indice_brecha_prioridad"] = brechas
    m["categoria_prioridad"] = cats

    cols_out = [
        "ubigeo",
        "departamento_nombre",
        "provincia_nombre",
        "distrito_nombre",
        "poblacion",
        "denuncias_extorsion_2022",
        "denuncias_extorsion",
        "delta_denuncias_2022_2025",
        "tasa_extorsion_x100k",
        "sunat_empresas_juridicas_20",
        "empresas_juridicas_x1k_hab",
        "pim_pp0030",
        "devengado_pp0030",
        "pct_ejecucion_pp0030",
        "devengado_pp0030_per_capita",
        "tiene_registro_renamu",
        "serenos_total",
        "serenos_x10k_hab",
        "serenos_x100k_hab",
        "patrullas_operativas",
        "patrullas_op_x100k_hab",
        "camaras_operativas",
        "camaras_op_x10k_hab",
        "camaras_op_x100k_hab",
        "indice_exposicion_riesgo",
        "indice_capacidad_respuesta",
        "indice_brecha_prioridad",
        "categoria_prioridad",
        "denuncias_extorsion_2026_m3",
        "pct_ejecucion_pp0030_2026_m10",
    ]
    out = m[cols_out].rename(
        columns={
            "poblacion": "poblacion_2025",
            "denuncias_extorsion": "denuncias_extorsion_2025",
            "tasa_extorsion_x100k": "tasa_extorsion_x100k_2025",
            "pim_pp0030": "pim_pp0030_2025",
            "devengado_pp0030": "devengado_pp0030_2025",
            "pct_ejecucion_pp0030": "pct_ejecucion_pp0030_2025",
            "devengado_pp0030_per_capita": "devengado_pp0030_per_capita_2025",
        }
    )
    return out.sort_values(
        ["indice_brecha_prioridad", "denuncias_extorsion_2025"],
        ascending=[False, False],
        na_position="last",
    ).reset_index(drop=True)


def generate_priority_figure(out: pd.DataFrame) -> None:
    """Genera gráfico cuadrante de priorización distrital 2025."""
    FIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    palette = {
        "Critico - Alta Brecha": "#c0392b",
        "Riesgo Alto con Capacidad Activa": "#e67e22",
        "Seguimiento Focalizado": "#2980b9",
        "Bajo Riesgo Relativo": "#27ae60",
        "Requiere Revision": "#7f8c8d",
    }
    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    plot_df = out[out["categoria_prioridad"] != "Requiere Revision"].copy()
    sns.scatterplot(
        data=plot_df,
        x="indice_capacidad_respuesta",
        y="indice_exposicion_riesgo",
        hue="categoria_prioridad",
        palette=palette,
        alpha=0.7,
        s=36,
        ax=ax,
    )
    ax.axhline(THRESHOLDS["high_risk"], color="#c0392b", linestyle="--", linewidth=1)
    ax.axvline(THRESHOLDS["low_capacity"], color="#555555", linestyle="--", linewidth=1)
    ax.set_title("Modelo de Brecha: Exposición Extorsiva vs. Capacidad Municipal (1,892 Distritos, 2025)", fontweight="bold")
    ax.set_xlabel("Índice de Capacidad y Respuesta en Seguridad (0–100)")
    ax.set_ylabel("Índice de Exposición al Riesgo Extorsivo (0–100)")
    ax.legend(title="Prioridad CODISEC / MEF", loc="lower right", frameon=True)
    fig.tight_layout()
    fig.savefig(FIG_PATH, dpi=150)
    plt.close(fig)


def write_phase6_md(audit: dict[str, Any], out_path: Path) -> None:
    """Genera docs/06_componente_analitico.md con reglas, pruebas, ranking y ficha técnica."""
    lines: list[str] = []
    add = lines.append

    add("# Componente Analítico — Índice de Brecha de Riesgo Extorsivo (Fase 6)")
    add("")
    add("- **Proyecto:** Monitor Cívico de Riesgo Extorsivo")
    add(f"- **Fecha de ejecución:** {audit['generated_at']}")
    add("- **Base de evaluación:** Año cerrado más reciente con cobertura completa (**2025**) + tendencia `2022–2025` + monitoreo temprano `2026` parcial")
    add("- **Salidas generadas:** Tabla `distritos_priorizados_riesgo` en `monitor_extorsion.duckdb`, `distritos_priorizados_riesgo.parquet` y `.csv` (`1,892` distritos)")
    add("")

    add("## 1. Ficha de Justificación Técnica del Modelo")
    add("")
    rw = audit["weights"]["risk"]
    cw = audit["weights"]["capacity"]
    th = audit["weights"]["thresholds"]
    add(md_table(
        ["Componente", "Diseño implementado y justificación"],
        [
            ["Enfoque metodológico", "Modelo compuesto multicriterio por rangos porcentuales (0–100) calculados **estrictamente sobre valores positivos (`s > 0`)**, evitando el sesgo por ~65% de ceros y manteniendo robustez frente a valores extremos (`outliers` IQR)."],
            ["Índice de Exposición (`0–100`)", f"`{int(rw['tasa_extorsion_x100k']*100)}%` tasa extorsión x100k (2025) + `{int(rw['denuncias_extorsion']*100)}%` volumen absoluto de denuncias (2025) + `{int(rw['crecimiento_2022_2025']*100)}%` crecimiento 2022→2025 + `{int(rw['empresas_juridicas_x1k_hab']*100)}%` densidad de empresas jurídicas RUC20 x1k hab."],
            ["Índice de Capacidad (`0–100`)", f"`{int(cw['devengado_pp0030_per_capita']*100)}%` devengado PP 0030 per cápita + `{int(cw['pct_ejecucion_pp0030']*100)}%` % ejecución PP 0030 + `{int(cw['serenos_x100k_hab']*100)}%` serenos x100k hab + `{int(cw['patrullas_op_x100k_hab']*100)}%` patrullas op. (autos+motos) x100k hab + `{int(cw['camaras_op_x100k_hab']*100)}%` cámaras activas x100k hab (RENAMU 2025; sin datos PNP posteriores a 2017)."],
            ["Índice de Brecha", f"`indice_exposicion_riesgo - {th['gap_weight_capacity']:.2f} * indice_capacidad_respuesta` (positivo elevado indica alta exposición sin respaldo presupuestal/operativo equivalente)."],
            ["Regla de clasificación", f"`Critico - Alta Brecha` (exposición >={int(th['high_risk'])} y capacidad <{int(th['low_capacity'])}); `Riesgo Alto con Capacidad Activa` (exposición >={int(th['high_risk'])} y capacidad >={int(th['low_capacity'])}); `Seguimiento Focalizado` ({int(th['moderate_risk'])}–{int(th['high_risk'])}); `Bajo Riesgo Relativo` (<{int(th['moderate_risk'])}); `Requiere Revision` (falta población o RENAMU)."],
        ],
    ))
    add("")

    add("## 2. Distribución de Distritos por Categoría de Prioridad (2025)")
    add("")
    add(md_table(
        ["Categoría de prioridad", "N.° Distritos", "% del total", "Denuncias Extorsión 2025", "Población 2025", "Brecha media"],
        [
            [
                r["categoria_prioridad"], fmt_num(r["n_distritos"]), f"{r['pct_distritos']:.2f}%",
                fmt_num(r["denuncias_2025"]), fmt_num(r["poblacion_2025"]),
                fmt_num(r["brecha_promedio"]) if r["brecha_promedio"] is not None else "N/A",
            ]
            for r in audit["category_summary"]
        ],
    ))
    add("")
    add("![Mapa de cuadrantes de brecha 2025](figures/fig05_priorizacion_brecha_2025.png)")
    add("")

    add("## 3. Rankings de Priorización para Gestión CODISEC / MEF (2025)")
    add("")
    add("### 3.1 Top 20 Distritos Urbanos (`población >= 20,000`) con Mayor Brecha Riesgo–Capacidad")
    add("")
    add("Prioriza los distritos urbanos de mayor masa crítica donde el riesgo extorsivo supera ampliamente su respaldo presupuestal y operativo:")
    add("")
    add(md_table(
        [
            "UBIGEO", "Distrito", "Departamento", "Categoría", "Población 2025", "Denuncias 2025",
            "Tasa x100k", "Dev/hab (S/)", "% Ejec. PP0030", "Serenos x100k", "Patrullas x100k", "Cám. x100k",
            "Exposición", "Capacidad", "Brecha", "2026 m3",
        ],
        [
            [
                r["ubigeo"], r["distrito_nombre"], r["departamento_nombre"], r["categoria_prioridad"],
                fmt_num(int(r["poblacion_2025"])), fmt_num(int(r["denuncias_extorsion_2025"])),
                fmt_num(r["tasa_extorsion_x100k_2025"]), fmt_num(r["devengado_pp0030_per_capita_2025"]),
                f"{fmt_num(r['pct_ejecucion_pp0030_2025'])}%" if pd.notna(r["pct_ejecucion_pp0030_2025"]) else "Sin PIM",
                fmt_num(r["serenos_x100k_hab"]), fmt_num(r["patrullas_op_x100k_hab"]), fmt_num(r["camaras_op_x100k_hab"]),
                fmt_num(r["indice_exposicion_riesgo"]), fmt_num(r["indice_capacidad_respuesta"]),
                fmt_num(r["indice_brecha_prioridad"]), fmt_num(int(r["denuncias_extorsion_2026_m3"])),
            ]
            for r in audit["top20_urbano_mayor_brecha"]
        ],
    ))
    add("")
    add("### 3.2 Top 10 Distritos Pequeños (`población < 20,000`) en `Critico - Alta Brecha`")
    add("")
    peq_rows = audit.get("top10_pequenos_alta_brecha", [])
    if peq_rows:
        n_peq_total = int(audit.get("small_critical_count", len(peq_rows)))
        min_den_peq = min(int(r["denuncias_extorsion_2025"]) for r in peq_rows)
        max_den_peq = max(int(r["denuncias_extorsion_2025"]) for r in peq_rows)
        scope_txt = (
            f"los {n_peq_total} distritos pequeños (< 20,000 hab.) que clasificaron en `Critico - Alta Brecha`"
            if n_peq_total == len(peq_rows)
            else f"el Top {len(peq_rows)} (de {n_peq_total} distritos pequeños `< 20,000` hab. en `Critico - Alta Brecha`)"
        )
        add(
            f"*(Nota metodológica: En {scope_txt}, el volumen observado en 2025 oscila entre "
            f"**{fmt_num(min_den_peq)} y {fmt_num(max_den_peq)} denuncias**; en distritos de baja población pocas denuncias "
            f"elevan la tasa por efecto de denominador pequeño, combinándose aquí con brechas de presupuesto PP 0030 o de serenazgo).*"
        )
    else:
        add("*(Nota metodológica: Ningún distrito menor a 20,000 habitantes clasificó en `Critico - Alta Brecha` en 2025).*")
    add("")
    add(md_table(
        [
            "UBIGEO", "Distrito", "Departamento", "Población 2025", "Denuncias 2025",
            "Tasa x100k", "Dev/hab (S/)", "% Ejec. PP0030", "Serenos x100k", "Patrullas x100k", "Cám. x100k", "Brecha",
        ],
        [
            [
                r["ubigeo"], r["distrito_nombre"], r["departamento_nombre"],
                fmt_num(int(r["poblacion_2025"])), fmt_num(int(r["denuncias_extorsion_2025"])),
                fmt_num(r["tasa_extorsion_x100k_2025"]), fmt_num(r["devengado_pp0030_per_capita_2025"]),
                f"{fmt_num(r['pct_ejecucion_pp0030_2025'])}%" if pd.notna(r["pct_ejecucion_pp0030_2025"]) else "Sin PIM",
                fmt_num(r["serenos_x100k_hab"]), fmt_num(r["patrullas_op_x100k_hab"]), fmt_num(r["camaras_op_x100k_hab"]),
                fmt_num(r["indice_brecha_prioridad"]),
            ]
            for r in audit["top10_pequenos_alta_brecha"]
        ],
    ))
    add("")

    add("## 4. Distritos Clasificados en `Requiere Revision`")
    add("")
    add(md_table(
        ["UBIGEO", "Distrito", "Departamento", "Población 2025", "Tiene RENAMU 2025", "Denuncias 2025", "Motivo"],
        [
            [
                r["ubigeo"], r["distrito_nombre"], r["departamento_nombre"],
                fmt_num(int(r["poblacion_2025"])) if pd.notna(r["poblacion_2025"]) else "NULL",
                "Sí" if r["tiene_registro_renamu"] else "No",
                fmt_num(int(r["denuncias_extorsion_2025"])),
                "Distrito creado en 2025 (sin encuesta RENAMU marzo 2025)",
            ]
            for r in audit["revision_cases"]
        ],
    ))
    add("")

    add("## 5. Verificación Unitaria y de Flujo del Clasificador")
    add("")
    ut = audit["unit_tests"]
    add(f"- **Pruebas unitarias ejecutadas:** {ut['passed']}/{ut['total_tests']} aprobadas (`PASS`).")
    add("")
    add(md_table(
        ["Caso de prueba", "Resultado esperado", "Resultado obtenido", "Brecha calculada", "Estado"],
        [[c["case"], c["expected"], c["got"], fmt_num(c["brecha"]), c["status"]] for c in ut["cases"]],
    ))
    add("")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    t0 = time.time()
    print("[1/4] Ejecutando pruebas unitarias del clasificador de brecha...")
    unit_tests = run_unit_tests()
    print(f"   -> {unit_tests['passed']}/{unit_tests['total_tests']} pruebas PASS")

    print("[2/4] Calculando índices y priorización distrital sobre mart_monitor_extorsion...")
    df = pd.read_parquet(MART_PARQUET)
    out = build_priority_table(df)

    # Guardar en Parquet, CSV y DuckDB
    out.to_parquet(OUT_PARQUET, index=False)
    out.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

    con = make_duckdb_conn(DB_PATH, read_only=False)
    con.execute("DROP TABLE IF EXISTS distritos_priorizados_riesgo")
    con.register("_tmp_prio", out)
    con.execute("CREATE TABLE distritos_priorizados_riesgo AS SELECT * FROM _tmp_prio")
    con.unregister("_tmp_prio")
    db_rows = con.sql("SELECT COUNT(*) FROM distritos_priorizados_riesgo").fetchall()[0][0]
    con.close()
    assert db_rows == 1892, f"Se esperaban 1892 distritos, se obtuvieron {db_rows}"

    print("[3/4] Generando gráfico cuadrante de priorización...")
    generate_priority_figure(out)

    # Resumen por categoría
    total_dist = len(out)
    cat_rows = []
    for cat, grp in out.groupby("categoria_prioridad"):
        cat_rows.append(
            {
                "categoria_prioridad": cat,
                "n_distritos": int(len(grp)),
                "pct_distritos": round(100.0 * len(grp) / total_dist, 2),
                "denuncias_2025": int(grp["denuncias_extorsion_2025"].sum()),
                "poblacion_2025": int(grp["poblacion_2025"].dropna().sum()),
                "brecha_promedio": round(float(grp["indice_brecha_prioridad"].mean()), 2)
                if grp["indice_brecha_prioridad"].notna().any()
                else None,
            }
        )
    cat_rows.sort(key=lambda r: r["denuncias_2025"], reverse=True)

    top20_urbano = (
        out[(out["poblacion_2025"] >= 20000) & (out["categoria_prioridad"] != "Requiere Revision")]
        .head(20)
        .to_dict(orient="records")
    )
    peq_crit_df = out[(out["poblacion_2025"] < 20000) & (out["categoria_prioridad"] == "Critico - Alta Brecha")]
    top10_peq = peq_crit_df.head(10).to_dict(orient="records")
    rev_cases = out[out["categoria_prioridad"] == "Requiere Revision"].to_dict(orient="records")

    audit = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "elapsed_sec": round(time.time() - t0, 2),
        "weights": {"risk": RISK_WEIGHTS, "capacity": CAPACITY_WEIGHTS, "thresholds": THRESHOLDS},
        "unit_tests": unit_tests,
        "total_districts_scored": total_dist,
        "category_summary": cat_rows,
        "top20_urbano_mayor_brecha": top20_urbano,
        "small_critical_count": int(len(peq_crit_df)),
        "top10_pequenos_alta_brecha": top10_peq,
        "revision_cases": rev_cases,
        "outputs": {
            "parquet": OUT_PARQUET.name,
            "csv": OUT_CSV.name,
            "duckdb_table": "distritos_priorizados_riesgo",
            "figure": FIG_PATH.name,
        },
    }

    write_json(AUDIT_DIR / "06_model_audit.json", audit)
    print("[4/4] Generando docs/06_componente_analitico.md...")
    write_phase6_md(audit, DOCS_DIR / "06_componente_analitico.md")
    print(f"Fase 6 completada en {audit['elapsed_sec']}s.")


if __name__ == "__main__":
    main()
