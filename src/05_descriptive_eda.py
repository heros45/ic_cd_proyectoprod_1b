"""
Fase 5: Análisis Descriptivo Inicial (EDA) e Identificación de Patrones.

Lee `data/clean/mart_monitor_extorsion.parquet` y genera:
- Estadísticos descriptivos (años cerrados 2022-2025 vs. año parcial 2026).
- Detección de valores atípicos mediante regla IQR (preservándolos sin eliminar).
- Evolución temporal, comparativa departamental y ranking de distritos críticos.
- Gráficos PNG en `docs/figures/`.
- docs/05_analisis_descriptivo.md y data/audit/05_eda_summary.json.
"""

from __future__ import annotations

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

from config import AUDIT_DIR, CLEAN_DIR, DOCS_DIR
from io_utils import fmt_num, md_table, write_json


FIG_DIR = DOCS_DIR / "figures"
MART_PARQUET = CLEAN_DIR / "mart_monitor_extorsion.parquet"


def descriptive_stats_table(df: pd.DataFrame, cols: list[tuple[str, str]]) -> list[dict[str, Any]]:
    """Calcula medidas descriptivas completas (mean, median, Q1, Q3, IQR, std)."""
    rows = []
    for col, label in cols:
        ser = pd.to_numeric(df[col], errors="coerce").dropna()
        q1 = float(ser.quantile(0.25))
        q3 = float(ser.quantile(0.75))
        iqr = q3 - q1
        upper_lim = q3 + 1.5 * iqr
        n_outliers = int((ser > upper_lim).sum())
        rows.append(
            {
                "variable": col,
                "label": label,
                "count": int(len(ser)),
                "mean": round(float(ser.mean()), 2),
                "median": round(float(ser.median()), 2),
                "min": round(float(ser.min()), 2),
                "max": round(float(ser.max()), 2),
                "std": round(float(ser.std()), 2),
                "q1": round(q1, 2),
                "q3": round(q3, 2),
                "iqr": round(iqr, 2),
                "iqr_upper_fence": round(upper_lim, 2),
                "n_outliers_upper": n_outliers,
            }
        )
    return rows


def generate_figures(df: pd.DataFrame, dpto_2025: pd.DataFrame) -> list[str]:
    """Genera 4 gráficos analíticos reproducibles en docs/figures/."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    generated: list[str] = []

    # 1. Evolución temporal 2022-2026 (denuncias y presupuesto PP 0030)
    yearly = (
        df.groupby("anio", as_index=False)
        .agg(
            denuncias=("denuncias_extorsion", "sum"),
            pim_m=("pim_pp0030", lambda s: s.sum() / 1e6),
            dev_m=("devengado_pp0030", lambda s: s.sum() / 1e6),
        )
        .sort_values("anio")
    )

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    colors_ext = ["#1f4e78" if y < 2026 else "#d95f02" for y in yearly["anio"]]
    bars = axes[0].bar(yearly["anio"].astype(str), yearly["denuncias"], color=colors_ext, width=0.58)
    axes[0].set_title("Denuncias de Extorsión (SIDPOL, 2022–2026)", fontweight="bold")
    axes[0].set_ylabel("N.° de denuncias")
    axes[0].set_xlabel("Año (*2026 parcial: ene–mar)")
    for b, y in zip(bars, yearly["anio"]):
        h = b.get_height()
        lbl = f"{int(h):,}" + ("\n(ene–mar)" if y == 2026 else "")
        axes[0].text(b.get_x() + b.get_width() / 2, h + 400, lbl, ha="center", va="bottom", fontsize=9)
    axes[0].set_ylim(0, yearly["denuncias"].max() * 1.18)

    x = np.arange(len(yearly))
    w = 0.36
    axes[1].bar(x - w / 2, yearly["pim_m"], width=w, label="PIM PP 0030 (S/ M)", color="#4c72b0")
    axes[1].bar(x + w / 2, yearly["dev_m"], width=w, label="Devengado PP 0030 (S/ M)", color="#55a868")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels([f"{y}" if y < 2026 else "2026*" for y in yearly["anio"]])
    axes[1].set_title("Presupuesto y Ejecución PP 0030 (Gobiernos Locales)", fontweight="bold")
    axes[1].set_ylabel("Millones de Soles (S/)")
    axes[1].set_xlabel("Año (*2026 parcial: ene–oct)")
    axes[1].legend(frameon=True)
    fig.tight_layout()
    f1 = FIG_DIR / "fig01_evolucion_temporal_2022_2026.png"
    fig.savefig(f1, dpi=150)
    plt.close(fig)
    generated.append(f1.name)

    # 2. Distribuciones y Boxplots 2025 (tasa extorsión vs gasto devengado per cápita)
    df25 = df[df["anio"] == 2025].copy()
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 7.5))
    tasa = df25["tasa_extorsion_x100k"].dropna()
    gasto = df25["devengado_pp0030_per_capita"].dropna()

    sns.histplot(tasa[tasa <= tasa.quantile(0.98)], bins=35, ax=axes[0, 0], color="#c44e52", kde=True)
    axes[0, 0].set_title("Distribución Tasa de Extorsión x100k hab (2025, ≤P98)", fontweight="bold")
    axes[0, 0].set_xlabel("Denuncias por 100,000 hab.")

    sns.boxplot(x=tasa, ax=axes[0, 1], color="#c44e52")
    axes[0, 1].set_title("Boxplot Tasa de Extorsión x100k hab (2025 — con atípicos)", fontweight="bold")
    axes[0, 1].set_xlabel("Denuncias por 100,000 hab.")

    sns.histplot(gasto[gasto <= gasto.quantile(0.98)], bins=35, ax=axes[1, 0], color="#2a788e", kde=True)
    axes[1, 0].set_title("Distribución Gasto Devengado PP 0030 per cápita (2025, ≤P98)", fontweight="bold")
    axes[1, 0].set_xlabel("Soles por habitante (S/)")

    sns.boxplot(x=gasto, ax=axes[1, 1], color="#2a788e")
    axes[1, 1].set_title("Boxplot Gasto Devengado PP 0030 per cápita (2025 — con atípicos)", fontweight="bold")
    axes[1, 1].set_xlabel("Soles por habitante (S/)")

    fig.tight_layout()
    f2 = FIG_DIR / "fig02_distribuciones_e_iqr_2025.png"
    fig.savefig(f2, dpi=150)
    plt.close(fig)
    generated.append(f2.name)

    # 3. Ranking departamental 2025 (Top 15 departamentos por tasa de extorsión)
    top_dptos = dpto_2025.sort_values("tasa_extorsion_x100k", ascending=True).tail(15)
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.2), sharey=True)
    axes[0].barh(top_dptos["departamento_nombre"], top_dptos["tasa_extorsion_x100k"], color="#b22222")
    axes[0].set_title("Tasa de Extorsión x100k hab (2025)", fontweight="bold")
    axes[0].set_xlabel("Denuncias por 100,000 hab.")

    axes[1].barh(top_dptos["departamento_nombre"], top_dptos["devengado_pp0030_per_capita"], color="#2e6f95")
    axes[1].set_title("Devengado PP 0030 per cápita (S/ — 2025)", fontweight="bold")
    axes[1].set_xlabel("Soles por habitante (S/)")
    fig.suptitle("Comparativa Departamental: Riesgo Extorsivo vs. Inversión Municipal en Seguridad (2025)", fontweight="bold", y=1.01)
    fig.tight_layout()
    f3 = FIG_DIR / "fig03_ranking_departamental_2025.png"
    fig.savefig(f3, dpi=150, bbox_inches="tight")
    plt.close(fig)
    generated.append(f3.name)

    # 4. Dispersión distritos urbanos (>= 20,000 hab): Tasa vs Devengado per cápita 2025
    urb = df25[df25["poblacion"] >= 20000].copy()
    med_tasa = float(urb["tasa_extorsion_x100k"].median())
    med_gasto = float(urb["devengado_pp0030_per_capita"].median())

    fig, ax = plt.subplots(figsize=(10.5, 6.2))
    sns.scatterplot(
        data=urb,
        x="devengado_pp0030_per_capita",
        y="tasa_extorsion_x100k",
        size="poblacion",
        sizes=(25, 350),
        alpha=0.65,
        color="#3b528b",
        ax=ax,
        legend=False,
    )
    ax.axvline(med_gasto, color="#555555", linestyle="--", linewidth=1, label=f"Mediana gasto: S/ {med_gasto:.1f}/hab")
    ax.axhline(med_tasa, color="#b22222", linestyle="--", linewidth=1, label=f"Mediana tasa: {med_tasa:.1f}/100k")

    # Etiquetar 8 distritos más extremos en tasa o volumen
    highlight = pd.concat([
        urb.nlargest(5, "tasa_extorsion_x100k"),
        urb.nlargest(4, "denuncias_extorsion"),
    ]).drop_duplicates("ubigeo")
    for _, row in highlight.iterrows():
        ax.annotate(
            f"{row['distrito_nombre']} ({row['departamento_nombre'][:4]})",
            xy=(row["devengado_pp0030_per_capita"], row["tasa_extorsion_x100k"]),
            xytext=(4, 4),
            textcoords="offset points",
            fontsize=8,
        )

    ax.set_xlim(-5, min(float(urb["devengado_pp0030_per_capita"].quantile(0.99)) * 1.15, float(urb["devengado_pp0030_per_capita"].max()) * 1.05))
    ax.set_title("Distritos Urbanos (>=20 mil hab., 2025): Riesgo Extorsivo vs. Gasto PP 0030 per cápita", fontweight="bold")
    ax.set_xlabel("Gasto Devengado PP 0030 por habitante (S/)")
    ax.set_ylabel("Tasa de denuncias de extorsión por 100,000 hab.")
    ax.legend(loc="upper right")
    fig.tight_layout()
    f4 = FIG_DIR / "fig04_riesgo_vs_gasto_distritos_2025.png"
    fig.savefig(f4, dpi=150)
    plt.close(fig)
    generated.append(f4.name)

    return generated


def write_eda_markdown(summary: dict[str, Any], out_path: Path) -> None:
    """Genera docs/05_analisis_descriptivo.md con hallazgos verificables y enlaces a figuras."""
    lines: list[str] = []
    add = lines.append

    add("# Análisis Descriptivo Inicial — Patrones y Brechas Territoriales (Fase 5)")
    add("")
    add("- **Proyecto:** Monitor Cívico de Riesgo Extorsivo")
    add(f"- **Fecha de ejecución:** {summary['generated_at']}")
    add("- **Fuente analizada:** `data/clean/mart_monitor_extorsion.parquet` (`9,460` registros distrito–año)")
    add("- **Regla metodológica temporal:** Las medidas estadísticas agregadas de sección 2 se calculan sobre los **4 años cerrados (2022–2025, `7,568` filas)** para no distorsionar los promedios con `2026` (año parcial: SIDPOL ene–mar, MEF ene–oct).")
    add("")

    add("## 1. Evolución Temporal Nacional (2022–2026)")
    add("")
    add(md_table(
        [
            "Año", "Estado corte", "Denuncias Extorsión", "Distritos afectados (>0)",
            "PIM PP 0030 (S/)", "Devengado PP 0030 (S/)", "% Ejecución", "Serenos (RENAMU)", "Patrullas op.", "Cámaras op.",
        ],
        [
            [
                r["anio"],
                "Parcial (MEF m10 / SIDPOL m3)" if r["es_anio_parcial"] else "Año cerrado",
                fmt_num(r["denuncias"]),
                fmt_num(r["distritos_con_extorsion"]),
                fmt_num(r["pim_pp0030"]),
                fmt_num(r["devengado_pp0030"]),
                f"{r['pct_ejecucion_global']:.2f}%",
                fmt_num(r["serenos_total"]) if r["serenos_total"] is not None else "N/D (2026)",
                fmt_num(r["patrullas_operativas"]) if r["patrullas_operativas"] is not None else "N/D (2026)",
                fmt_num(r["camaras_operativas"]) if r["camaras_operativas"] is not None else "N/D (2026)",
            ]
            for r in summary["yearly_evolution"]
        ],
    ))
    add("")
    add("![Evolución temporal 2022-2026](figures/fig01_evolucion_temporal_2022_2026.png)")
    add("")

    add("## 2. Medidas Descriptivas y Detección de Atípicos IQR")
    add("")
    add("### 2.1 Serie cerrada multianual (2022–2025, `N = 7,568` filas distrito–año)")
    add("")
    add(md_table(
        ["Variable", "N", "Media", "Mediana", "Mín", "Máx", "Desv. Est.", "Q1", "Q3", "IQR", "Límite sup. IQR", "Atípicos sup."],
        [
            [
                r["label"], fmt_num(r["count"]), fmt_num(r["mean"]), fmt_num(r["median"]),
                fmt_num(r["min"]), fmt_num(r["max"]), fmt_num(r["std"]),
                fmt_num(r["q1"]), fmt_num(r["q3"]), fmt_num(r["iqr"]),
                fmt_num(r["iqr_upper_fence"]), fmt_num(r["n_outliers_upper"]),
            ]
            for r in summary["descriptive_2022_2025"]
        ],
    ))
    add("")
    add("### 2.2 Corte anual cerrado 2025 (`N = 1,892` distritos — incluye SUNAT corte único)")
    add("")
    add(md_table(
        ["Variable", "N", "Media", "Mediana", "Mín", "Máx", "Desv. Est.", "Q1", "Q3", "IQR", "Límite sup. IQR", "Atípicos sup."],
        [
            [
                r["label"], fmt_num(r["count"]), fmt_num(r["mean"]), fmt_num(r["median"]),
                fmt_num(r["min"]), fmt_num(r["max"]), fmt_num(r["std"]),
                fmt_num(r["q1"]), fmt_num(r["q3"]), fmt_num(r["iqr"]),
                fmt_num(r["iqr_upper_fence"]), fmt_num(r["n_outliers_upper"]),
            ]
            for r in summary["descriptive_2025"]
        ],
    ))
    add("")
    add("*(Nota: Los atípicos detectados vía `Q3 + 1.5*IQR` se documentan sin eliminarse porque corresponden a fenómenos reales concentrados en distritos urbanos críticos y jurisdicciones de alto presupuesto por canon. `empresas_juridicas_x1k_hab` se reporta únicamente en el corte 2025 para no repetir 4 veces la fotografía única de SUNAT).*")
    add("")
    add("![Distribuciones e IQR 2025](figures/fig02_distribuciones_e_iqr_2025.png)")
    add("")

    add("## 3. Comparativa Departamental y Macrorregional (Corte Anual Cerrado 2025)")
    add("")
    add(md_table(
        [
            "Departamento", "Distritos", "Población 2025", "Denuncias Extorsión",
            "Tasa x100k hab", "PIM PP 0030 (S/)", "Devengado PP 0030 (S/)", "% Ejec.", "Devengado/hab (S/)",
        ],
        [
            [
                r["departamento_nombre"], r["n_distritos"], fmt_num(int(r["poblacion"])),
                fmt_num(int(r["denuncias_extorsion"])), fmt_num(r["tasa_extorsion_x100k"]),
                fmt_num(r["pim_pp0030"]), fmt_num(r["devengado_pp0030"]),
                f"{r['pct_ejecucion']:.2f}%", fmt_num(r["devengado_pp0030_per_capita"]),
            ]
            for r in summary["department_2025"]
        ],
    ))
    add("")
    add("### 3.1 Agregado por Macrorregión (2025)")
    add("")
    add(md_table(
        ["Macrorregión", "Distritos", "Población 2025", "Denuncias", "Tasa x100k", "Empresas RUC20 / 1k", "Devengado/hab (S/)", "% Ejec. PP 0030"],
        [
            [
                m["macroregion"], fmt_num(m["n_distritos"]), fmt_num(m["poblacion"]),
                fmt_num(m["denuncias_extorsion"]), fmt_num(m["tasa_extorsion_x100k"]),
                fmt_num(m["empresas_juridicas_x1k_hab"]), fmt_num(m["devengado_pp0030_per_capita"]),
                f"{m['pct_ejecucion']:.2f}%",
            ]
            for m in summary["macroregion_2025"]["regions"]
        ],
    ))
    add("")
    sc = summary["sunat_correlation_2025"]
    pp = summary["pp0030_share_2025"]
    add(
        f"- **Correlación SUNAT RUC 20* vs. denuncias (2025, `N = {fmt_num(sc['n_districts'])}`):** "
        f"en volúmenes absolutos `Spearman rho = {sc['spearman_rho']:.4f}`, `Pearson r = {sc['pearson_r']:.4f}`; "
        f"al ajustar por población (tasas `empresas_juridicas_x1k_hab` vs. `tasa_extorsion_x100k`), "
        f"`Spearman rho = {sc['spearman_rho_rates']:.4f}`, `Pearson r = {sc['pearson_r_rates']:.4f}`."
    )
    add(
        f"- **Correlación SUNAT en distritos urbanos (`>= 20,000` hab., `N = {fmt_num(sc['n_urban'])}`):** "
        f"volúmenes `Spearman rho = {sc['urban_spearman_rho']:.4f}` (`Pearson r = {sc['urban_pearson_r']:.4f}`); "
        f"tasas per cápita `Spearman rho = {sc['urban_spearman_rho_rates']:.4f}` (`Pearson r = {sc['urban_pearson_r_rates']:.4f}`)."
    )
    add(
        f"- **Peso del PP 0030 sobre el PIM total municipal (2025):** mediana nacional **{pp['national_median_pct']:.2f}%** "
        f"(ponderado nacional **{pp['national_weighted_pct']:.2f}%**); en urbanos >=20k hab.: mediana **{pp['urban_median_pct']:.2f}%** "
        f"(ponderado **{pp['urban_weighted_pct']:.2f}%**)."
    )
    op = summary["operational_capacity_2025"]
    add("")
    add("### 3.2 Capacidad Operativa Municipal por 100,000 hab. (RENAMU 2025 — sin datos PNP posteriores a 2017)")
    add("")
    add(
        f"Al no existir datos públicos recientes del Censo Nacional de Comisarías PNP (publicado solo hasta 2017 y hoy interno del Mininter), "
        f"la capacidad operativa se mide exclusivamente con infraestructura municipal RENAMU 2025: **{fmt_num(op['national_totals']['serenos_total'])} serenos**, "
        f"**{fmt_num(op['national_totals']['patrullas_operativas'])} patrullas operativas** (`{fmt_num(op['national_totals']['autos_camionetas_operativos'])}` autos/camionetas + `{fmt_num(op['national_totals']['motos_operativas'])}` motos), "
        f"**{fmt_num(op['national_totals']['camaras_operativas'])} cámaras activas** y **{fmt_num(op['national_totals']['centrales_video_operativas'])} centrales de videovigilancia operativas** "
        f"(con `{fmt_num(op['urban_zero_deficits']['centrales_video_zero'])}` de `{op['urban_n']}` ciudades con `0` centrales operativas)."
    )
    add("")
    add(md_table(
        ["Indicador municipal x100k hab. (Urbanos >=20k, N=295)", "Mediana alta tasa (>=med)", "Mediana baja tasa (<med)", "Spearman vs. tasa extorsión", "Ciudades con 0 unidades"],
        [
            ["Serenos x100k hab.", fmt_num(op["urban_high_rate_medians"]["serenos_x100k_hab"]), fmt_num(op["urban_low_rate_medians"]["serenos_x100k_hab"]), f"{op['urban_spearman_vs_tasa']['serenos_x100k_hab']:.4f}", fmt_num(op["urban_zero_deficits"]["serenos_zero"])],
            ["Patrullas op. (autos+motos) x100k hab.", fmt_num(op["urban_high_rate_medians"]["patrullas_op_x100k_hab"]), fmt_num(op["urban_low_rate_medians"]["patrullas_op_x100k_hab"]), f"{op['urban_spearman_vs_tasa']['patrullas_op_x100k_hab']:.4f}", fmt_num(op["urban_zero_deficits"]["patrullas_zero"])],
            ["Cámaras activas x100k hab.", fmt_num(op["urban_high_rate_medians"]["camaras_op_x100k_hab"]), fmt_num(op["urban_low_rate_medians"]["camaras_op_x100k_hab"]), f"{op['urban_spearman_vs_tasa']['camaras_op_x100k_hab']:.4f}", fmt_num(op["urban_zero_deficits"]["camaras_zero"])],
        ],
    ))
    add("")
    add("![Ranking departamental 2025](figures/fig03_ranking_departamental_2025.png)")
    add("")

    add("## 4. Top 15 Distritos Críticos en 2025 (Volumen y Tasa en >=20,000 hab.)")
    add("")
    add("### 4.1 Por volumen absoluto de denuncias de extorsión (2025)")
    add("")
    add(md_table(
        ["UBIGEO", "Distrito", "Departamento", "Población", "Denuncias", "Tasa x100k", "Devengado PP0030 (S/)", "Devengado/hab (S/)", "% Ejec."],
        [
            [
                r["ubigeo"], r["distrito_nombre"], r["departamento_nombre"], fmt_num(int(r["poblacion"])),
                fmt_num(int(r["denuncias_extorsion"])), fmt_num(r["tasa_extorsion_x100k"]),
                fmt_num(r["devengado_pp0030"]), fmt_num(r["devengado_pp0030_per_capita"]),
                fmt_num(r["pct_ejecucion_pp0030"]) + "%" if pd.notna(r["pct_ejecucion_pp0030"]) else "Sin PIM",
            ]
            for r in summary["top15_volume_2025"]
        ],
    ))
    add("")
    add("### 4.2 Por tasa por 100,000 hab. (distritos urbanos >=20,000 hab., 2025)")
    add("")
    add(md_table(
        ["UBIGEO", "Distrito", "Departamento", "Población", "Denuncias", "Tasa x100k", "Dev/hab (S/)", "Serenos x100k", "Patrullas x100k", "Cámaras x100k"],
        [
            [
                r["ubigeo"], r["distrito_nombre"], r["departamento_nombre"], fmt_num(int(r["poblacion"])),
                fmt_num(int(r["denuncias_extorsion"])), fmt_num(r["tasa_extorsion_x100k"]),
                fmt_num(r["devengado_pp0030_per_capita"]), fmt_num(r["serenos_x100k_hab"]),
                fmt_num(r["patrullas_op_x100k_hab"]), fmt_num(r["camaras_op_x100k_hab"]),
            ]
            for r in summary["top15_rate_2025"]
        ],
    ))
    add("")
    add("![Dispersión riesgo vs gasto 2025](figures/fig04_riesgo_vs_gasto_distritos_2025.png)")
    add("")

    add("## 5. Matriz de Hallazgos Verificables")
    add("")
    add(md_table(
        ["Pregunta analítica", "Resultado verificable (2022–2025 / 2025)"],
        [[h["question"], h["finding"]] for h in summary["findings_matrix"]],
    ))
    add("")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    t0 = time.time()
    df = pd.read_parquet(MART_PARQUET)

    # 1. Evolución temporal 2022-2026
    yearly_rows = []
    for yr, grp in df.groupby("anio"):
        pim = float(grp["pim_pp0030"].sum())
        dev = float(grp["devengado_pp0030"].sum())
        has_ren = bool(grp["tiene_registro_renamu"].any())
        yearly_rows.append(
            {
                "anio": int(yr),
                "es_anio_parcial": bool(grp["es_anio_parcial"].iloc[0]),
                "denuncias": int(grp["denuncias_extorsion"].sum()),
                "distritos_con_extorsion": int((grp["denuncias_extorsion"] > 0).sum()),
                "pim_pp0030": round(pim, 2),
                "devengado_pp0030": round(dev, 2),
                "pct_ejecucion_global": round(100.0 * dev / pim, 2) if pim > 0 else 0.0,
                "serenos_total": int(grp["serenos_total"].sum()) if has_ren else None,
                "patrullas_operativas": int(grp["patrullas_operativas"].sum()) if has_ren else None,
                "camaras_operativas": int(grp["camaras_operativas"].sum()) if has_ren else None,
            }
        )
    yearly_rows.sort(key=lambda r: r["anio"])

    # 2. Medidas descriptivas años cerrados 2022-2025 (sin repetir SUNAT 4 veces)
    closed_df = df[df["anio"] <= 2025].copy()
    desc_cols_multi = [
        ("denuncias_extorsion", "Denuncias extorsión (n)"),
        ("tasa_extorsion_x100k", "Tasa extorsión x100k hab"),
        ("pim_pp0030", "PIM PP 0030 (S/)"),
        ("devengado_pp0030", "Devengado PP 0030 (S/)"),
        ("pct_ejecucion_pp0030", "% Ejecución PP 0030"),
        ("devengado_pp0030_per_capita", "Devengado PP 0030 per cápita (S/)"),
        ("serenos_x100k_hab", "Serenos x100k hab (RENAMU)"),
        ("patrullas_op_x100k_hab", "Patrullas op. x100k hab (RENAMU)"),
        ("camaras_op_x100k_hab", "Cámaras activas x100k hab (RENAMU)"),
    ]
    desc_table = descriptive_stats_table(closed_df, desc_cols_multi)

    # 2b. Medidas descriptivas corte cerrado 2025 (N = 1,892 distritos, incluye SUNAT corte único)
    df25 = df[df["anio"] == 2025].copy()
    desc_cols_2025 = desc_cols_multi + [
        ("empresas_juridicas_x1k_hab", "Empresas jurídicas RUC20 x1k hab"),
    ]
    desc_table_2025 = descriptive_stats_table(df25, desc_cols_2025)

    # 3. Comparativa departamental 2025
    dpto_2025 = (
        df25.groupby("departamento_nombre", as_index=False)
        .agg(
            n_distritos=("ubigeo", "count"),
            poblacion=("poblacion", "sum"),
            denuncias_extorsion=("denuncias_extorsion", "sum"),
            pim_pp0030=("pim_pp0030", "sum"),
            devengado_pp0030=("devengado_pp0030", "sum"),
        )
    )
    dpto_2025["tasa_extorsion_x100k"] = (100000.0 * dpto_2025["denuncias_extorsion"] / dpto_2025["poblacion"]).round(2)
    dpto_2025["pct_ejecucion"] = (100.0 * dpto_2025["devengado_pp0030"] / dpto_2025["pim_pp0030"]).round(2)
    dpto_2025["devengado_pp0030_per_capita"] = (dpto_2025["devengado_pp0030"] / dpto_2025["poblacion"]).round(2)
    dpto_2025 = dpto_2025.sort_values("denuncias_extorsion", ascending=False)

    # 3b. Correlación SUNAT RUC 20* vs denuncias 2025 (volúmenes y tasas per cápita) + cuartiles urbanos
    df25_pop = df25[df25["poblacion"].fillna(0) > 0].copy()
    spearman_rho = round(float(df25_pop["sunat_empresas_juridicas_20"].corr(df25_pop["denuncias_extorsion"], method="spearman")), 4)
    pearson_r = round(float(df25_pop["sunat_empresas_juridicas_20"].corr(df25_pop["denuncias_extorsion"], method="pearson")), 4)
    spearman_rho_rates = round(float(df25_pop["empresas_juridicas_x1k_hab"].corr(df25_pop["tasa_extorsion_x100k"], method="spearman")), 4)
    pearson_r_rates = round(float(df25_pop["empresas_juridicas_x1k_hab"].corr(df25_pop["tasa_extorsion_x100k"], method="pearson")), 4)
    urb25 = df25_pop[df25_pop["poblacion"] >= 20000].copy()
    urb_spearman_rho = round(float(urb25["sunat_empresas_juridicas_20"].corr(urb25["denuncias_extorsion"], method="spearman")), 4)
    urb_pearson_r = round(float(urb25["sunat_empresas_juridicas_20"].corr(urb25["denuncias_extorsion"], method="pearson")), 4)
    urb_spearman_rho_rates = round(float(urb25["empresas_juridicas_x1k_hab"].corr(urb25["tasa_extorsion_x100k"], method="spearman")), 4)
    urb_pearson_r_rates = round(float(urb25["empresas_juridicas_x1k_hab"].corr(urb25["tasa_extorsion_x100k"], method="pearson")), 4)
    urb25["emp_quartile"] = pd.qcut(urb25["empresas_juridicas_x1k_hab"], 4, labels=["Q1", "Q2", "Q3", "Q4"])
    quartile_rows = []
    for ql, grp in urb25.groupby("emp_quartile", observed=True):
        quartile_rows.append(
            {
                "quartile": str(ql),
                "n": int(len(grp)),
                "median_denuncias": round(float(grp["denuncias_extorsion"].median()), 2),
                "median_emp_x1k": round(float(grp["empresas_juridicas_x1k_hab"].median()), 2),
                "median_tasa_x100k": round(float(grp["tasa_extorsion_x100k"].median()), 2),
            }
        )
    sunat_correlation_2025 = {
        "n_districts": int(len(df25_pop)),
        "spearman_rho": spearman_rho,
        "pearson_r": pearson_r,
        "spearman_rho_rates": spearman_rho_rates,
        "pearson_r_rates": pearson_r_rates,
        "n_urban": int(len(urb25)),
        "urban_spearman_rho": urb_spearman_rho,
        "urban_pearson_r": urb_pearson_r,
        "urban_spearman_rho_rates": urb_spearman_rho_rates,
        "urban_pearson_r_rates": urb_pearson_r_rates,
        "urban_quartiles": quartile_rows,
    }

    # 3c. Agregado macrorregional 2025 (misma taxonomía que monitor.ts)
    sur_set = {"AREQUIPA", "CUSCO", "PUNO", "TACNA", "MOQUEGUA", "APURÍMAC", "APURIMAC", "MADRE DE DIOS"}
    norte_set = {"TUMBES", "PIURA", "LAMBAYEQUE", "LA LIBERTAD", "CAJAMARCA", "ÁNCASH", "ANCASH"}

    def _macro_region(dpto: str) -> str:
        if dpto in ("LIMA", "CALLAO"):
            return "Lima+Callao"
        if dpto in sur_set:
            return "Sur"
        if dpto in norte_set:
            return "Norte"
        return "Centro/Oriente"

    df25_macro = df25.copy()
    df25_macro["macroregion"] = df25_macro["departamento_nombre"].map(_macro_region)
    macro_agg = (
        df25_macro.groupby("macroregion", as_index=False)
        .agg(
            n_distritos=("ubigeo", "count"),
            poblacion=("poblacion", "sum"),
            denuncias_extorsion=("denuncias_extorsion", "sum"),
            sunat_empresas_juridicas_20=("sunat_empresas_juridicas_20", "sum"),
            pim_pp0030=("pim_pp0030", "sum"),
            devengado_pp0030=("devengado_pp0030", "sum"),
        )
    )
    macro_agg["tasa_extorsion_x100k"] = (100000.0 * macro_agg["denuncias_extorsion"] / macro_agg["poblacion"]).round(2)
    macro_agg["empresas_juridicas_x1k_hab"] = (1000.0 * macro_agg["sunat_empresas_juridicas_20"] / macro_agg["poblacion"]).round(2)
    macro_agg["pct_ejecucion"] = (100.0 * macro_agg["devengado_pp0030"] / macro_agg["pim_pp0030"]).round(2)
    macro_agg["devengado_pp0030_per_capita"] = (macro_agg["devengado_pp0030"] / macro_agg["poblacion"]).round(2)
    macro_agg = macro_agg.sort_values("tasa_extorsion_x100k", ascending=False)
    macro_list = macro_agg.to_dict(orient="records")
    norte_row = next((m for m in macro_list if m["macroregion"] == "Norte"), None)
    sur_row = next((m for m in macro_list if m["macroregion"] == "Sur"), None)
    macroregion_2025 = {
        "regions": macro_list,
        "ratio_tasa_norte_sur": round(float(norte_row["tasa_extorsion_x100k"] / sur_row["tasa_extorsion_x100k"]), 2)
        if norte_row and sur_row and sur_row["tasa_extorsion_x100k"] > 0
        else None,
        "pct_gasto_sur_sobre_norte": round(
            100.0 * (sur_row["devengado_pp0030_per_capita"] - norte_row["devengado_pp0030_per_capita"]) / norte_row["devengado_pp0030_per_capita"],
            2,
        )
        if norte_row and sur_row and norte_row["devengado_pp0030_per_capita"] > 0
        else None,
    }

    # 3d. Peso del PP 0030 sobre el PIM Total GL (2025)
    gl_valid = df25[df25["pim_total_gl"] > 0].copy()
    urb_gl = gl_valid[gl_valid["poblacion"] >= 20000]
    example_ubigeos = ["150601", "150801", "240101", "150101", "150132"]
    ex_rows = df25[df25["ubigeo"].isin(example_ubigeos)][
        ["ubigeo", "distrito_nombre", "departamento_nombre", "pim_total_gl", "pim_pp0030", "pct_pim_pp0030_sobre_total"]
    ].to_dict(orient="records")
    pp0030_share_2025 = {
        "national_median_pct": round(float(gl_valid["pct_pim_pp0030_sobre_total"].median()), 2),
        "national_weighted_pct": round(float(100.0 * gl_valid["pim_pp0030"].sum() / gl_valid["pim_total_gl"].sum()), 2),
        "urban_median_pct": round(float(urb_gl["pct_pim_pp0030_sobre_total"].median()), 2),
        "urban_weighted_pct": round(float(100.0 * urb_gl["pim_pp0030"].sum() / urb_gl["pim_total_gl"].sum()), 2),
        "examples": ex_rows,
    }

    # 4. Rankings distritales 2025 (estandarizado a umbral urbano >= 20,000 hab.)
    top15_vol = (
        df25.nlargest(15, "denuncias_extorsion")[
            ["ubigeo", "distrito_nombre", "departamento_nombre", "poblacion", "denuncias_extorsion", "tasa_extorsion_x100k", "devengado_pp0030", "devengado_pp0030_per_capita", "pct_ejecucion_pp0030"]
        ]
        .to_dict(orient="records")
    )
    top15_rate = (
        df25[df25["poblacion"] >= 20000]
        .nlargest(15, "tasa_extorsion_x100k")[
            ["ubigeo", "distrito_nombre", "departamento_nombre", "poblacion", "denuncias_extorsion", "tasa_extorsion_x100k", "devengado_pp0030_per_capita", "serenos_x100k_hab", "patrullas_op_x100k_hab", "camaras_op_x100k_hab"]
        ]
        .to_dict(orient="records")
    )

    # 5. Gráficos
    print("[1/2] Generando gráficos PNG en docs/figures/...")
    figs = generate_figures(df, dpto_2025)

    # 6. Matriz de hallazgos verificables
    y22 = next(r for r in yearly_rows if r["anio"] == 2022)
    y25 = next(r for r in yearly_rows if r["anio"] == 2025)
    growth_ext = round(100.0 * (y25["denuncias"] - y22["denuncias"]) / y22["denuncias"], 2)
    top_dpto_vol = dpto_2025.iloc[0]
    top_dpto_rate = dpto_2025.sort_values("tasa_extorsion_x100k", ascending=False).iloc[0]
    med_tasa_urb = round(float(urb25["tasa_extorsion_x100k"].median()), 2)
    med_dev_urb = round(float(urb25["devengado_pp0030_per_capita"].median()), 2)
    high_risk_low_spend = int(
        (
            (urb25["tasa_extorsion_x100k"] >= urb25["tasa_extorsion_x100k"].median())
            & (urb25["devengado_pp0030_per_capita"] < urb25["devengado_pp0030_per_capita"].median())
        ).sum()
    )
    urban_gap_2025 = {
        "total_urban": int(len(urb25)),
        "high_risk_low_spend": high_risk_low_spend,
        "median_tasa_x100k": med_tasa_urb,
        "median_devengado_per_capita": med_dev_urb,
    }

    # 6b. Capacidad operativa municipal RENAMU 2025 por 100,000 hab. (serenos, patrullas y cámaras activas)
    urb_hi = urb25[urb25["tasa_extorsion_x100k"] >= urb25["tasa_extorsion_x100k"].median()]
    urb_lo = urb25[urb25["tasa_extorsion_x100k"] < urb25["tasa_extorsion_x100k"].median()]
    operational_capacity_2025 = {
        "national_totals": {
            "serenos_total": int(df25["serenos_total"].fillna(0).sum()),
            "autos_camionetas_operativos": int(df25["autos_camionetas_operativos"].fillna(0).sum()),
            "motos_operativas": int(df25["motos_operativas"].fillna(0).sum()),
            "patrullas_operativas": int(df25["patrullas_operativas"].fillna(0).sum()),
            "camaras_operativas": int(df25["camaras_operativas"].fillna(0).sum()),
            "centrales_video_operativas": int(df25["centrales_video_operativas"].fillna(0).sum()),
        },
        "urban_n": int(len(urb25)),
        "urban_zero_deficits": {
            "serenos_zero": int((urb25["serenos_total"] == 0).sum()),
            "patrullas_zero": int((urb25["patrullas_operativas"] == 0).sum()),
            "camaras_zero": int((urb25["camaras_operativas"] == 0).sum()),
            "centrales_video_zero": int((urb25["centrales_video_operativas"] == 0).sum()),
        },
        "urban_high_rate_medians": {
            "serenos_x100k_hab": round(float(urb_hi["serenos_x100k_hab"].median()), 2),
            "patrullas_op_x100k_hab": round(float(urb_hi["patrullas_op_x100k_hab"].median()), 2),
            "camaras_op_x100k_hab": round(float(urb_hi["camaras_op_x100k_hab"].median()), 2),
        },
        "urban_low_rate_medians": {
            "serenos_x100k_hab": round(float(urb_lo["serenos_x100k_hab"].median()), 2),
            "patrullas_op_x100k_hab": round(float(urb_lo["patrullas_op_x100k_hab"].median()), 2),
            "camaras_op_x100k_hab": round(float(urb_lo["camaras_op_x100k_hab"].median()), 2),
        },
        "urban_spearman_vs_tasa": {
            "serenos_x100k_hab": round(float(urb25["serenos_x100k_hab"].corr(urb25["tasa_extorsion_x100k"], method="spearman")), 4),
            "patrullas_op_x100k_hab": round(float(urb25["patrullas_op_x100k_hab"].corr(urb25["tasa_extorsion_x100k"], method="spearman")), 4),
            "camaras_op_x100k_hab": round(float(urb25["camaras_op_x100k_hab"].corr(urb25["tasa_extorsion_x100k"], method="spearman")), 4),
        },
    }

    findings = [
        {
            "question": "¿Cómo evolucionaron las denuncias de extorsión entre 2022 y 2025?",
            "finding": f"Pasaron de {fmt_num(y22['denuncias'])} (2022) a {fmt_num(y25['denuncias'])} (2025), un incremento de +{growth_ext}% en años cerrados (y {fmt_num(y25['distritos_con_extorsion'])} distritos afectados en 2025).",
        },
        {
            "question": "¿El presupuesto municipal PP 0030 creció al mismo ritmo y se ejecutó por completo?",
            "finding": f"El PIM PP 0030 subió de S/ {fmt_num(y22['pim_pp0030'])} (2022) a S/ {fmt_num(y25['pim_pp0030'])} (2025), mejorando su ejecución nacional de {y22['pct_ejecucion_global']:.2f}% a {y25['pct_ejecucion_global']:.2f}%.",
        },
        {
            "question": "¿Qué departamentos concentran mayor volumen y mayor tasa per cápita en 2025?",
            "finding": f"Mayor volumen: {top_dpto_vol['departamento_nombre']} ({fmt_num(int(top_dpto_vol['denuncias_extorsion']))} denuncias). Mayor tasa: {top_dpto_rate['departamento_nombre']} ({fmt_num(top_dpto_rate['tasa_extorsion_x100k'])} por 100k hab.).",
        },
        {
            "question": "¿Existe desbalance entre riesgo extorsivo y gasto en distritos urbanos (>=20k hab.)?",
            "finding": f"Sí: {high_risk_low_spend} distritos urbanos de {len(urb25)} presentan simultáneamente tasa de extorsión sobre la mediana y gasto devengado PP 0030 per cápita bajo la mediana.",
        },
    ]

    summary = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "elapsed_sec": round(time.time() - t0, 2),
        "figures": figs,
        "yearly_evolution": yearly_rows,
        "descriptive_2022_2025": desc_table,
        "descriptive_2025": desc_table_2025,
        "sunat_correlation_2025": sunat_correlation_2025,
        "macroregion_2025": macroregion_2025,
        "pp0030_share_2025": pp0030_share_2025,
        "urban_gap_2025": urban_gap_2025,
        "operational_capacity_2025": operational_capacity_2025,
        "department_2025": dpto_2025.to_dict(orient="records"),
        "top15_volume_2025": top15_vol,
        "top15_rate_2025": top15_rate,
        "findings_matrix": findings,
    }

    write_json(AUDIT_DIR / "05_eda_summary.json", summary)
    print("[2/2] Generando docs/05_analisis_descriptivo.md...")
    write_eda_markdown(summary, DOCS_DIR / "05_analisis_descriptivo.md")
    print(f"Fase 5 completada en {round(time.time() - t0, 2)}s. Figuras: {figs}")


if __name__ == "__main__":
    main()
