# Monitor Cívico de Riesgo Extorsivo — Pipeline de Ciencia de Datos

Pipeline modular, reproducible y **out-of-core** (DuckDB + Python) para inspeccionar, limpiar, validar, empaquetar, explorar y modelar ~59.55 GB de datos públicos peruanos (MEF, SIDPOL, INEI Población, INEI RENAMU y SUNAT) a nivel distrital (`1,892` distritos × `2022–2026`).

## Arquitectura por Fases (`src/` ↔ `docs/`)

| Fase | Script | Documentación generada | Propósito |
| --- | --- | --- | --- |
| **0. Verificación / Descarga** | `src/00_fetch_sources.py` | — | Verifica fuentes locales y descarga faltantes desde `sources_manifest.json` |
| **1. Inspección y Diccionario** | `src/01_inspect_sources.py` | `docs/01_diccionario_preliminar.md` | Esquemas reales, muestreo, reconciliación MEF comparativo vs individuales |
| **2. Limpieza y ETL DuckDB** | `src/02_etl_duckdb.py` | `docs/02_log_limpieza.md` | Limpieza out-of-core, control `vfi_renamu`, SUNAT constante sobre pob. 2025, `es_capital_provincial`, `mart_monitor_extorsion` y `estacionalidad_mensual_dpto` |
| **3. Validación de Confiabilidad** | `src/03_validate_data.py` | `docs/03_reporte_validacion.md` | Unicidad PK (8 tablas incl. mensual), año parcial 2026, cuadre exacto MEF (S/ 0.00) y mensual, reglas y paridad Parquet |
| **4. Análisis Descriptivo (EDA)** | `src/05_descriptive_eda.py` | `docs/05_analisis_descriptivo.md` | Estadísticos (`2022–2025` y corte `2025`), correlación SUNAT, macrorregiones, IQR y figuras en `docs/figures/` |
| **5. Componente Analítico** | `src/06_risk_gap_model.py` | `docs/06_componente_analitico.md` | Índice de brecha por percentiles sobre `s > 0` (`0.45/0.15` cap.), pruebas unitarias (`8/8 PASS`) y priorización distrital |
| **6. Empaquetado y Respaldo** | `src/04_package_and_backup.py` | `docs/04_diccionario_final_y_respaldo.md` | Diccionario desde BD (9 tablas), CSV `analitico_v1` (UTF-8-SIG con BOM), ZIP (`18` archivos) y recuperación verificada |
| **7. Exportación Web Estática** | `src/07_export_web_data.py` | `docs/07_arquitectura_webapp.md` | Exporta 8 CSVs (UTF-8-SIG), series mensuales, estadísticas auditadas y `resumen_monitor.json` en `web/public/data/` |
| **Orquestador Pipeline** | `src/run_pipeline.py` | — | Ejecuta cualquier subconjunto o todo el pipeline (`--all` / `--steps`) |

## Aplicación Web Estática (`web/` — Astro + GitHub Pages / Cloudflare Pages)

El frontend en **Astro** consume directamente los archivos ligeros de `web/public/data/` (~7.4 MB en total: 8 CSV limpios `4.68 MB`, GeoJSON departamental + 25 GeoJSON distritales `dptos/01..25.geojson` y `resumen_monitor.json`, sin servidor backend):

```bash
cd web
npm install
npm run dev       # Servidor local en http://localhost:4321
npm run build     # Genera sitio estático en web/dist/
```

Para publicar en **GitHub Pages**, el workflow `.github/workflows/deploy.yml` compila `web/` automáticamente en cada `git push` a `main`/`master` (activar *Settings → Pages → Source: GitHub Actions* en GitHub).

## Instalación y Replicación en Otra PC (vía GitHub)

Los archivos crudos (`fuente_datos/`, ~59.55 GB) y binarios generados están excluidos de Git en `.gitignore`.

1. Clonar repositorio e instalar dependencias:
   ```bash
   git clone <URL_DEL_REPO>
   cd proyecto
   pip install -r requirements.txt
   ```
2. Proveer las fuentes crudas:
   - **Opción A (Carpeta local / disco externo):** Colocar en `fuente_datos/` o definir `RAW_DATA_DIR`:
     ```powershell
     $env:RAW_DATA_DIR="D:\datos\monitor_extorsion_raw"
     ```
   - **Opción B (Descarga automática por enlaces):** Completar `"download_url"` en `sources_manifest.json` y ejecutar con `--download-missing`.

## Ejecución

```bash
# Ejecutar todas las fases (0 a 7, incluyendo inspección inicial y exportación web)
python src/run_pipeline.py --all

# Ejecutar pipeline operativo completo sin re-inspeccionar los 59.55 GB iniciales
python src/run_pipeline.py --steps fetch etl validate eda model package web

# Ejecutar únicamente fases analíticas, empaquetado y exportación web sobre la base limpia ya construida
python src/run_pipeline.py --steps eda model package web
```
