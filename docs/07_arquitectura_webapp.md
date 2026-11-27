# Arquitectura y Justificación de Decisiones del Web App (Fase 7)

- **Proyecto:** Monitor Cívico de Riesgo Extorsivo (`Proyecto Productivo IB · Módulo I`)
- **Stack Web:** **Astro (SSG estático)** + **CSS editorial personalizado** + **Apache ECharts** + **PapaParse**
- **Alojamiento y CI/CD:** **GitHub + GitHub Pages** (con compatibilidad directa para Cloudflare Pages)

---

## 1. Justificación de Decisiones Tecnológicas

### 1.1 ¿Por qué Astro (arquitectura estática) en lugar de Django o un backend activo?
1. **Dominio técnico del desarrollador y mantenibilidad:** El equipo domina **Astro** y **GitHub**, lo que permite construir una interfaz clara, rápida y sin fricción de mantenimiento para la demostración de Semana 13 y la sustentación de Semana 16.
2. **Separación limpia entre procesamiento pesado (Python/DuckDB) y visualización web (Astro):**
   - El procesamiento de **59.55 GB** de fuentes crudas se resuelve offline en Python mediante **DuckDB out-of-core** (`src/01` a `07`), generando salidas analíticas ligeras en `web/public/data/`: **8 CSV limpios** (`4,989.70 KB` combinados, incluyendo `distritos_priorizados_riesgo.csv` de `360.42 KB` y `monitor_extorsion_analitico_v1.csv` de `2,487.53 KB`), `peru_departamentos.geojson` (`136.81 KB`, `25/25` regiones), **25 GeoJSON distritales** en `dptos/01..25.geojson` (`2,263.25 KB` combinados para *drill-down* poligonal por departamento) y `resumen_monitor.json` (`223.85 KB`).
   - Como mejora derivada de `src/02_etl_duckdb.py` (`estacionalidad_mensual_dpto`, `1,450` filas) y `src/07_export_web_data.py`, `resumen_monitor.json` embebe las series mensuales precalculadas **`monthly_national` (`58` filas)** y **`monthly_by_dpto` (`25` departamentos)** para `2022–2026*` (denuncias SIDPOL vs. ejecución mensual MEF PP 0030 `MES_EJE 1..12`), junto con los bloques estadísticos auditados (`descriptive_2025`, `sunat_correlation_2025`, `macroregion_2025`, `pp0030_share_2025`, `urban_gap_2025` y `operational_capacity_2025`).
   - Dado que el conjunto analítico web ocupa ~`7.6 MB` en archivos estáticos (con datos y geometrías distritales completas), un backend en Django con base de datos transaccional en servidor agregaría complejidad operativa (VPS, contenedores, costos mensuales) sin aportar valor analítico adicional.
3. **Interactividad en el navegador sin latencia de servidor:** Con **PapaParse** y **Apache ECharts**, el navegador consulta los `1,892` distritos, `9,460` registros distrito-año y las series mensuales `2022–2026*` en milisegundos, ejecutando el cálculo dinámico del modelo riesgo–capacidad en `buildExplorerDataset()` (con `pctRankSeries()` estrictamente sobre valores positivos `s > 0`, ponderaciones de capacidad `0.40 / 0.15 / 0.20 / 0.10 / 0.15` para presupuesto/hab., ejecución PP 0030, serenos, patrullas operativas y cámaras activas `×100k hab.`, y tendencia cerrada `delta_22_25` + capacidad RENAMU `2025` en `2026*`), alternando entre polígonos departamentales y distritales, y ordenando tablas por columna sin recargar la página.

### 1.2 ¿Por qué GitHub + GitHub Pages (en lugar de subir los 59.55 GB o pagar un VPS)?
1. **Disponibilidad continua en la nube a costo cero:** GitHub Pages mantiene el Monitor Cívico siempre en línea desde el mismo repositorio exigido por el curso (*Diapositiva 12: Git / repositorio*), sin depender de servidores locales encendidos.
2. **Despliegue automático por `git push`:** El flujo `.github/workflows/deploy.yml` instala dependencias de `web/`, compila el sitio estático con `ASTRO_BASE` dinámico y lo publica automáticamente.
3. **Repositorio liviano (`.gitignore` estricto):** Se excluyen `fuente_datos/` (59.55 GB), `data/clean/*.duckdb`, `.parquet`, respaldos `.zip`, temporales de DuckDB y `web/node_modules/` / `web/dist/`. Al repositorio únicamente suben el código fuente (`src/`, `web/src/`), la documentación (`docs/`), auditorías JSON y los archivos ligeros de `web/public/data/`.

### 1.3 ¿Por qué DuckDB + Parquet/CSV en el pipeline en lugar de SQLite?
- La guía general del curso sugiere SQLite para datasets académicos pequeños (decenas de KB). En nuestro caso real manejamos **53.3 millones de filas** del MEF y **18.5 millones** de SUNAT (**59.55 GB**), donde **DuckDB** permite consultas SQL columnares out-of-core sin cargar los CSV en memoria y con cuadre exacto de **S/ 0.00**.

---

## 2. Cumplimiento de la Rúbrica Académica (Propuesta Semana 13)

| Requisito de las diapositivas (`Monitor Cívico` y pautas generales) | Cómo se implementa en el Web App (`web/`) |
| --- | --- |
| **Diap. 11:** *Integrar y clasificar registros territoriales* | Carga directa de `distritos_priorizados_riesgo.csv`, `monitor_extorsion_analitico_v1.csv` y `resumen_monitor.json` (`monthly_national` y `monthly_by_dpto`) con las 5 categorías del índice de brecha (`Critico - Alta Brecha`, `Riesgo Alto con Capacidad Activa`, `Seguimiento Focalizado`, `Bajo Riesgo Relativo`, `Requiere Revision`). |
| **Diap. 11:** *Consultar indicadores por zona y período* | Selector multianual (`2022–2026*`) en mapa y explorador; tendencia histórica filtrable por `Todo el Perú / Departamento / Top 60 Distritos`; gráfica de **Estacionalidad Mensual (`#chart-monthly`)** con denuncias SIDPOL y devengado mensual MEF `MES_EJE 1..12`; y filtros por ámbito urbano (`>=20,000` hab.), categoría, diagnóstico gerencial y búsqueda por distrito/UBIGEO. |
| **Diap. 11:** *Construir mapas y visualizaciones* | **Mapa coroplético interactivo del Perú** (`peru_departamentos.geojson`) con **drill-down poligonal por distrito** (`dptos/01..25.geojson`) en ECharts sincronizado con ranking dinámico (`Por Departamento / Top 15 Distritos` y `% Ejecución`), serie de estacionalidad mensual, **5 vistas analíticas en el Explorador** (`Ranking Gerencial`, `Mejora vs. Empeora`, `Cuadrante Brecha`, `SUNAT vs. Extorsión` y `Capacidad vs. PP 0030`), ficha lateral con barras de capacidad municipal contra mediana urbana y tabla ordenable por columnas estilo Excel. |
| **Diap. 11 (Demostración final):** *Consultar una zona y comparar sus incidencias históricas con otros períodos* | Ficha distrital con `PIM Total Distrito`, `PIM PP 0030`, `% PP 0030` del PIM, `S/ PP 0030/hab.` (Devengado y PIM), variación interanual explícita (`2022 → 2025` en absoluto y `%`) y **tabla interactiva de evolución anual `2022–2026*`** del distrito con referencia departamental y salto directo de año al hacer clic. |
| **Diap. 11 y 14:** *Documentar fuentes, límites de interpretación e identificar qué falta mejorar* | Glosario ejecutivo en `/`, sección dedicada `04 · Fuentes, Límites y Hoja de Ruta` visible en la web (cifra negra SIDPOL, enmascaramiento `RUC 10*` SUNAT, año parcial 2026, efecto denominador pequeño `<20k` hab., capacidad operativa acotada a municipios porque el Censo Nacional de Comisarías PNP público solo llega a 2017 y hoy es interno del Mininter, e integración futura ENAPRES departamental) y vista `/informe/` (`docs/01`–`08`). |
| **Diap. 03 y 17:** *Apoyar decisiones con conclusiones y recomendaciones* | Motor automático de `Diagnóstico gerencial` (`Control preventivo`, `Sin presupuesto PP 0030`, `Problema de ejecución`, `Falta presupuesto`, `Problema operativo / políticas`), sección `03 · Conclusiones y Hoja de Ruta CODISEC / MEF` y ruta `/presentacion/` (`10` secciones con cronómetro y `21` preguntas frecuentes). |

---

## 3. Equivalencia para el Portafolio de Semana 16 (`Diapositiva 16`)

Para la entrega del portafolio EFSRT en Semana 15–16, el repositorio se mapea directamente a la estructura solicitada:

- `01_Documentacion/` → `docs/01_diccionario_preliminar.md`, `02_log_limpieza.md`, `04_diccionario_final_y_respaldo.md`, `07_arquitectura_webapp.md`, `08_informe_final_proyecto.md` y `README.md`
- `02_Datos/` → `sources_manifest.json` + `web/public/data/*.csv|json|geojson` (sin subir los 59.55 GB crudos)
- `03_Procesamiento/` → `src/00` a `07`, `src/config.py`, `src/io_utils.py`, `src/run_pipeline.py` (orden: `fetch → etl → validate → eda → model → package → web`)
- `04_Producto_Final/` → `web/` (rutas `/`, `/informe/` y `/presentacion/` en Astro desplegado en GitHub Pages) + `docs/05_analisis_descriptivo.md` + `docs/06_componente_analitico.md`
- `05_Pruebas_Validacion/` → `src/03_validate_data.py`, `docs/03_reporte_validacion.md` (`PASS`, S/ 0.00 diff incl. `estacionalidad_mensual_dpto`) y pruebas unitarias en `06_risk_gap_model.py` (`8/8 PASS`)
- `06_Sustentacion/` → Gráficos en `docs/figures/`, presentación web `/presentacion/` y demostración en vivo desde GitHub Pages
