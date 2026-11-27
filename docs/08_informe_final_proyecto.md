# Informe Final del Proyecto — Monitor Cívico de Riesgo Extorsivo (Perú, 2022–2026*)

**Programa de Estudios:** Ciencia de Datos e Inteligencia Artificial  
**Unidad Didáctica:** Proyecto Productivo IB · Módulo I: Procesamiento de Datos (EFSRT)  
**Equipo:** Equipo 07 — Crysthian  
**Repositorio técnico:** Pipeline reproducible (`src/` + `docs/` + `web/`) sobre registros públicos oficiales del Perú

---

## 1. Descripción del proyecto

### 1.1 Problema específico
Entre 2022 y 2025, las denuncias policiales por extorsión registradas en el país crecieron **+63.72%** (pasando de `16,350` casos en `528` distritos a `26,769` casos en `660` distritos), afectando directamente a pequeños comerciantes, bodegas, transportistas de servicio urbano y zonas comerciales. Esta problemática presenta dos agravantes documentados desde la formulación inicial del proyecto:
1. **Subregistro y desfase territorial:** Las denuncias formales no capturan la totalidad de la victimización efectiva (cifra negra estimada sobre el 80% según referencia INEI recogida en la ficha de trabajo de Semana 4), mientras la concentración por volumen absoluto oculta focos críticos de intensidad por habitante en provincias costeras y corredores económicos del norte y sur.
2. **Desbalance entre riesgo extorsivo e inversión y capacidad operativa municipal en seguridad:** En el Programa Presupuestal `0030` (*Reducción de delitos y faltas que afectan la seguridad ciudadana*), coexisten jurisdicciones urbanas densamente expuestas con baja ejecución o escaso gasto devengado por habitante, personal de serenazgo insuficiente, limitada flota de patrullaje operativo y cobertura desigual de cámaras activas.

### 1.2 Justificación y decisión pública a mejorar
Las decisiones municipales de programación, modificación presupuestal y despliegue operativo en seguridad ciudadana suelen tomarse de manera fragmentada, sin cruzar sistemáticamente las denuncias policiales por modalidad específica, el parque comercial formal, la disponibilidad municipal de serenos, patrullas operativas y cámaras activas por 100,000 habitantes, y el gasto efectivamente devengado.

El producto desarrollado responde directamente a una necesidad concreta de decisión: **priorizar distritos y orientar la reasignación de recursos del PP 0030 (patrullaje municipal de serenazgo, flota operativa, videovigilancia y articulación con la PNP)** identificando objetivamente qué jurisdicciones combinan alta exposición extorsiva y baja capacidad de respuesta municipal.

### 1.3 Beneficiarios
- **Beneficiarios directos (tomadores de decisión):** Alcaldes distritales, gerencias municipales de Seguridad Ciudadana, Comités Distritales de Seguridad Ciudadana (**CODISEC**) y equipos de planeamiento y presupuesto vinculados al PP 0030.
- **Beneficiarios indirectos:** Pequeños comerciantes, MYPEs, transportistas urbanos y vecinos de distritos priorizados, así como analistas, periodistas de datos y ciudadanía mediante el acceso abierto a los 8 conjuntos de datos limpios.

### 1.4 Objetivo general y objetivos específicos
De acuerdo con el plan de trabajo afinado en Semana 4 (`Plantilla_Plan_de_Trabajo_PP_IB_Semana_4_AFINAMIENTOconIA.xlsx`), los objetivos establecidos y ejecutados son:

- **Objetivo general:** Elaborar y validar, hasta la semana 15 del curso, un monitor analítico interactivo de riesgo extorsivo que integre denuncias policiales (SIDPOL), población y **capacidad operativa estrictamente municipal** (INEI Población y RENAMU: serenos, patrullas operativas —autos/camionetas más motos— y cámaras activas por 100,000 habitantes —acotado a municipalidades dado que ENAPRES solo tiene representatividad departamental/urbana y el Censo Nacional de Comisarías PNP público solo llega a 2017—), gasto municipal en seguridad (MEF - PP 0030) y densidad de comercios formales (SUNAT), para identificar distritos con desbalance crítico entre exposición delictiva e inversión/capacidad municipal y orientar la asignación presupuestal y operativa.
- **Objetivos específicos:**
  - **OE1:** Recopilar, verificar accesibilidad y documentar las fuentes públicas distritales (SIDPOL, MEF, INEI Población/RENAMU y SUNAT) hasta la semana 5, registrando su cobertura y restricciones de origen (incluida la restricción de capacidad policial PNP pública posterior a 2017).
  - **OE2:** Limpiar, transformar y validar los conjuntos de datos a nivel distrital en Python (`ubigeo CHAR(6)` + `anio`), homologando serenos, flota vehicular operativa y cámaras activas municipales, documentando las reglas en bitácora y resolviendo inconsistencias hasta la semana 7.
  - **OE3:** Organizar y almacenar las tablas depuradas en una base de datos analítica relacional con modelo dimensional distrital, diccionario de datos y manifiesto de respaldo hasta la semana 8 (*planificada inicialmente sobre SQLite y adaptada técnicamente a **DuckDB** para procesar `59.55 GB` de entrada sin desbordar memoria*).
  - **OE4:** Integrar y verificar el Producto Mínimo Viable (PMV) analítico e interactivo con indicadores normalizados de riesgo frente a gasto per cápita y capacidad operativa municipal (`×100k hab.`: serenos, patrullas operativas y cámaras activas) alineado a las decisiones del CODISEC hasta la semana 15.

---

## 2. Datos utilizados

### 2.1 Naturaleza de los datos: 100% registros reales
Todos los datos procesados, validados, modelados y publicados en el monitor corresponden a **registros administrativos y estadísticos reales** descargados de portales oficiales del Estado peruano. **No se generó ni utilizó data sintética** en ninguna fase del pipeline. Como equivalente reproducible y reutilizable para terceros, la plataforma publica directamente los **8 datasets limpios en formato CSV (`UTF-8-SIG`)** obtenidos tras depurar los archivos crudos.

### 2.2 Procedencia, periodo, volumen crudo y registros limpios
El acervo crudo reunido en `fuente_datos/` asciende a **`55.46 GiB` (`59.55 GB` decimales / `59,545,237,505` bytes)**. En la siguiente tabla se detalla cada fuente integrada:

| Fuente oficial | Archivo(s) de entrada en `fuente_datos/` | Periodo cubierto | Volumen crudo | Registros crudos | Registros limpios integrados |
| --- | --- | --- | --- | --- | --- |
| **MEF Consulta Amigable** (Presupuesto y Ejecución de Gasto, PP `0030`, Gobierno Local `'M'`) | `2022-Gasto.csv`, `2023-Gasto.csv`, `2024-Gasto.csv`, `2025-Gasto-Mensual.csv`, `2026-Gasto-Mensual.csv` *(se evaluó y excluyó `comparativo_gastos_2022_2026.csv` de `8,749.77 MB`)* | `2022–2025` completo (meses `0..12`) y `2026*` parcial (hasta mes `10`) | `46,450.34 MB` (5 CSV individuales) + `8,749.77 MB` (comparativo descartado) | `53,319,936` filas en los 5 CSV individuales (`28,738,325` de nivel `'M'`; `1,130,624` en PP `0030`) | `9,042` filas válidas `(ubigeo, anio)` con PP `0030` (`1,751` a `1,841` distritos/año) |
| **SIDPOL — PNP** (Denuncias por modalidad `Extorsión`, hoja `Temp5.2`) | `SIDPOL_Peru_2018_2026.xlsx` | `2022–2025` completo (meses `1..12`) y `2026*` parcial (hasta mes `3`, marzo) | `27.77 MB` | `774,285` filas en 7 hojas; `251,447` en `Temp5.2`; `13,162` filas mensuales de `Extorsión` en `2022–2026` | `8,090` pares `(ubigeo, anio)` reportados en Temp5.2 (`2,809` con extorsión > 0) |
| **INEI — Población Proyectada** (al 30 de junio por departamento, provincia y distrito) | `6894980-...xlsx` (2018–2026) | `2022–2026` | `0.20 MB` | `2,145` filas Excel (incluye macro nacional, 25 departamentos, 196 provincias y notas) | `9,460` registros (`1,892` distritos × `5` años) |
| **INEI — RENAMU** (Registro Nacional de Municipalidades) | `4` CSV anuales (`2022–2025`, separador `;`, `utf-8-sig`) + `4` diccionarios PDF | `2022–2025` (`2026` sin censo publicado → `NULL`) | Integrado en `fuente_datos/` | `7,547` filas municipales (`1,874` en 2022; `1,891`/año en 2023–2025; `1,368`–`1,388` cols/año) | `7,547` filas homologadas en `20` variables operativas |
| **SUNAT — Padrón Reducido RUC** | `padron_reducido_ruc.txt` (corte `23/11/2026`, `cp1252`, `\|`) | Corte estructural único (`23/11/2026`) | `1,510.22 MB` | `18,544,701` filas de contribuyentes | `884,631` RUC `ACTIVO` + `HABIDO` con UBIGEO válido agregados en `1,891` distritos (`877,991` `RUC 20*`) |

> **Nota sobre corte temporal `2026*`:** El año `2026` es **parcial de origen** en SIDPOL (hasta marzo) y MEF (hasta octubre), y carece de encuesta RENAMU publicada. Por rigor metodológico, el comparativo histórico de evolución cerrada y la clasificación estructural de brecha usan el último año completo cerrado (**2025**), incorporando `2026*` únicamente como **alerta temprana** diferenciada.

### 2.3 Unidad de análisis y modelo dimensional
- **Tabla maestra analítica (`mart_monitor_extorsion`):** Unidad de análisis **`(ubigeo CHAR(6), anio SMALLINT)`**, conformando un panel balanceado de **`9,460` filas** (`1,892` distritos × `5` años) y **`56` columnas** (incluye `es_capital_provincial`, `vfi_renamu`, `patrullas_operativas`, `serenos_x100k_hab`, `patrullas_op_x100k_hab` y `camaras_op_x100k_hab`).
- **Tabla de priorización estratégica (`distritos_priorizados_riesgo`):** Unidad de análisis **`ubigeo CHAR(6)`** sobre **`1,892` distritos** (corte `2025` + variación `2022–2025` + alerta `2026*`, **`30` columnas** incluyendo serenos, patrullas operativas y cámaras activas por 100,000 hab.).

### 2.4 Variables principales y diccionario resumido
El esquema completo por columna se encuentra auditado en [`01_diccionario_preliminar.md`](01_diccionario_preliminar.md) y [`04_diccionario_final_y_respaldo.md`](04_diccionario_final_y_respaldo.md). Las `9` tablas resultantes en DuckDB (todas exportadas en `.parquet` ZSTD) y sus variables principales son:

1. `dim_ubigeo` (`1,892` × `9`): `ubigeo` (`CHAR(6)`), `departamento_ubigeo`, `provincia_ubigeo`, `distrito_ubigeo`, `es_capital_provincial` (`BOOLEAN`, `distrito_ubigeo = '01'`), `departamento_nombre`, `provincia_nombre`, `distrito_nombre`, `distrito_nombre_raw`.
2. `poblacion_distrital` (`9,460` × `4`): `ubigeo`, `anio`, `poblacion` (al 30 de junio, `NULL` antes de creación legal), `nota_creacion_inei`.
3. `sidpol_extorsion_distrital` (`8,090` × `9`): `ubigeo`, `anio`, `denuncias_extorsion`, `meses_con_denuncia_extorsion`, `denuncias_totales_temp5_2`, `mes_corte_sidpol`, `dist_emergencia_sidpol`.
4. `mef_gasto_distrital` (`9,456` × `17`): `ubigeo`, `anio`, presupuesto total del Gobierno Local (`pia_total_gl`, `pim_total_gl`, `devengado_total_gl`) y partidas PP `0030` (`pia_pp0030`, `pim_pp0030`, `certificado_pp0030`, `devengado_pp0030`, `girado_pp0030`, `pct_ejecucion_pp0030`, `mes_corte_mef`; `9,042` pares distrito–año con PP `0030` activo).
5. `renamu_seguridad_distrital` (`7,547` × `20`): `ubigeo`, `anio`, `tipo_municipalidad`, `vfi_renamu`, `serenos_total`, `camaras_total`, `camaras_operativas`, `camaras_inoperativas`, `patrullaje_integrado_pnp`, `tiene_codisec`, `tiene_plan_seguridad`, autos y motos operativas (homologados interanualmente).
6. `sunat_contribuyentes_distrital` (`1,891` × `5`): `ubigeo`, `sunat_ruc_activos_habidos_ubigeo`, `sunat_empresas_juridicas_20` (`RUC 20*`), personas naturales ubicables (`RUC 10*`).
7. `mart_monitor_extorsion` (`9,460` × `56`): consolida todas las fuentes en un panel balanceado `1,892 × 5` años, incorpora `es_anio_parcial`, `es_capital_provincial`, `vfi_renamu`, `patrullas_operativas` (`autos_camionetas_operativos + motos_operativas`), peso presupuestal (`pct_pim_pp0030_sobre_total`), tasas normalizadas (`tasa_extorsion_x100k`, `pim_pp0030_per_capita`, `devengado_pp0030_per_capita`, `empresas_juridicas_x1k_hab` calculada sobre población fija `2025`, `serenos_x100k_hab`, `patrullas_op_x100k_hab`, `camaras_op_x100k_hab`, además de `serenos_x10k_hab` y `camaras_op_x10k_hab` por retrocompatibilidad) y banderas de cobertura (`tiene_registro_renamu`, etc.).
8. `estacionalidad_mensual_dpto` (`1,450` × `7` = `25` departamentos × `58` meses efectivos en `2022–2026*`): serie mensual departamental producida en `src/02_etl_duckdb.py` uniendo denuncias mensuales `SIDPOL` y ejecución mensual `MEF` (`MES_EJE 1..12` de PP `0030`, preservando `NULL` más allá de marzo SIDPOL y octubre MEF en `2026*`).
9. `distritos_priorizados_riesgo` (`1,892` × `30`): salidas del componente analítico de Fase 6 (`indice_exposicion_riesgo`, `indice_capacidad_respuesta`, `indice_brecha_prioridad`, `categoria_prioridad`) junto con `delta_denuncias_2022_2025`, los indicadores operativos municipales `x100k hab.` (`serenos_x100k_hab`, `patrullas_op_x100k_hab`, `camaras_op_x100k_hab`, `patrullas_operativas`) y los campos `*_2026_m3` / `*_2026_m10`.

---

## 3. Preparación y gestión de datos

### 3.1 Herramientas de procesamiento y almacenamiento
Para procesar `59.55 GB` de texto y hojas de cálculo en equipo de cómputo estándar sin desbordar memoria RAM, el pipeline (`src/00_fetch_sources.py` a `src/07_export_web_data.py`, orquestado por `src/run_pipeline.py` en el orden `fetch → etl → validate → eda → model → package → web`) utilizó:
- **DuckDB (`src/02_etl_duckdb.py`):** Ejecución SQL *out-of-core* con volcado temporal en disco directamente sobre los CSV gigantes de MEF y SUNAT.
- **Python (`pandas` + `openpyxl`):** Normalización de encabezados, ingesta de libros Excel de INEI/SIDPOL, pruebas automatizadas y análisis exploratorio.
- **Almacenamiento estructurado:** Base relacional `data/clean/monitor_extorsion.duckdb`, tablas columnares `.parquet`, respaldo comprimido `.zip` y exportaciones `.csv` (`UTF-8-SIG` con BOM verificado `\xef\xbb\xbf` para compatibilidad directa en Excel Windows y consumo web).

### 3.2 Limpieza, duplicados, nulos, inconsistencias y transformaciones (evidencias)
Las decisiones de depuración registradas en [`02_log_limpieza.md`](02_log_limpieza.md) resolvieron seis aspectos reales críticos detectados entre la Fase 1 y la auditoría metodológica final:

1. **Error de origen en `comparativo_gastos_2022_2026.csv` (MEF):** La auditoría de reconciliación demostró que este consolidado (`8.75 GB`, `8,652,461` filas) coincidía al centavo (`S/ 0.00` de diferencia) en `2022–2025`, pero **duplicaba las cifras de 2025 en las columnas `*_2026`** (`PIM = S/ 2,191,637,681.00`, `Devengado = S/ 2,013,206,522.09`). *Decisión aplicada:* Se descartó el comparativo y se procesaron los **5 CSV anuales individuales**, reduciendo `53,319,936` filas al filtrar `NIVEL_GOBIERNO = 'M'` (`-24,581,611` filas `E`/`R`) y `PROGRAMA_PPTO = 30` (`1,130,624` filas).
2. **Tipado estricto, reversiones SIAF y sesgo de capital provincial (MEF):** En `2024-Gasto.csv`, `TIPO_RECURSO` contenía códigos alfanuméricos (`"H"`) que rompían la inferencia numérica; se forzó su lectura como texto (`VARCHAR`). Además, entre `570` y `1,763` filas/año registraban montos negativos propios de reversiones contables SIAF: se conservaron antes de sumar por `(ubigeo, anio)` para preservar el cuadre oficial, obteniendo **`0` distritos con saldo agregado negativo**. Adicionalmente, se incorporó la bandera **`es_capital_provincial`** (`distrito_ubigeo = '01'` o `tipo_municipalidad = 1`) para advertir que las municipalidades provinciales ejecutan presupuesto de alcance provincial/metropolitano bajo el UBIGEO `XXYY01` (como Lima Cercado `150101`), elevando su gasto per cápita aparente.
3. **Pérdida de ceros iniciales en UBIGEO y superíndices nominales (SIDPOL & INEI):** En SIDPOL (`Temp5.2`), **`92,704` filas** llegaban con `UBIGEO_HECHO` de 5 dígitos al haberse perdido el cero inicial en Excel (p. ej. Amazonas `01*`, Áncash `02*`, Arequipa `04*`). Se normalizó a `CHAR(6)` con relleno por la izquierda (`LPAD`/`zfill(6)`), filtrando `-106,654` filas de `2018–2021` y `-131,631` filas de delitos distintos a `Extorsión`. En INEI Población, el código `160405` (entero) fue formateado a `CHAR(6)`, se descartaron `31` filas de notas/cabeceras y `222` agregados (`000000`, 25 departamentos, 196 provincias), y se limpiaron **`41` nombres distritales** que traían superíndices adheridos (`18/`, `20/` en `EL PORVENIR`, `SAN MIGUEL`, `KIMBIRI`, `PADRE ABAD`). Se respetaron **`99` nombres homónimos legítimos** en el país porque la clave primaria utiliza `ubigeo` y no el texto del distrito.
4. **SUNAT como corte estructural constante y enmascaramiento en `RUC 10*`:** Al leer `padron_reducido_ruc.txt` (`cp1252`, delimitador `|`, corte `23/11/2026`), se filtraron `-5,294,522` contribuyentes no `ACTIVO+HABIDO`, `-12,365,506` filas sin UBIGEO válido y `-42` RUC asignados a `5` códigos obsoletos (`160109, 160111, 160114, 160203, 160204`). Se evidenció que **el `99.96%` de personas naturales (`RUC 10*`) tiene el UBIGEO enmascarado con `'-'`** (solo `4,860` ubicables), mientras que `99.997%` de personas jurídicas (`RUC 20*`, `877,991` empresas) reporta UBIGEO completo. Dado que SUNAT es una **fotografía transversal única (sin histórico anual)**, `empresas_juridicas_x1k_hab` se normaliza contra la **población fija de referencia `2025` (`p25.poblacion`)** para mantener constante la densidad empresarial entre `2022` y `2026` sin cambios artificiales por variación del denominador poblacional.
5. **Homologación interanual RENAMU, control `vfi_renamu` y distinción `NULL` vs. `0`:** Entre `2022–2023` (`1,368`–`1,383` cols) y `2024–2025` (`1,388` cols) cambió la estructura de preguntas de seguridad (`P72B` frente a `P72B_1 > 0`), homologada explícitamente en SQL para `20` variables. Se validó explícitamente `vfi_renamu = 1` (informante efectivo) en las `7,547` filas (`0` registros con `VFI != 1` o `NULL` en los 4 años), imputando `0` en preguntas condicionales vacías **únicamente** cuando `vfi_renamu = 1` y preservando `NULL` si no fuera informante. Los `4` nulos históricos de población corresponden a distritos de reciente creación (`130112` Alto Trujillo en 2022 y `160405` Santa Rosa de Loreto en 2022–2024). Para `2026`, la ausencia de RENAMU se preservó como **`NULL`** (sin imputar cero artificial).
6. **Codificación real UTF-8-SIG en exportaciones CSV:** `src/04_package_and_backup.py` y `src/07_export_web_data.py` garantizan la presencia real de BOM UTF-8 (`\xef\xbb\xbf`) en `monitor_extorsion_analitico_v1.csv` (`2,487.53 KB`, verificado programáticamente) y en los `8` CSV públicos para evitar corrupción de tildes al abrir en Excel en Windows.

### 3.3 Evidencias de validación y reducción de almacenamiento
La ejecución de `src/03_validate_data.py` (documentada en [`03_reporte_validacion.md`](03_reporte_validacion.md)) obtuvo estado **`PASS`** en las 4 verificaciones automáticas:
- **Unicidad de claves primarias:** `0` duplicados y `0` nulos en PK en las `8` tablas verificadas: `dim_ubigeo`, `poblacion_distrital`, `mef_gasto_distrital`, `sidpol_extorsion_distrital`, `sunat_contribuyentes_distrital`, `renamu_seguridad_distrital`, `mart_monitor_extorsion` y `estacionalidad_mensual_dpto` (`(departamento_ubigeo, anio, mes)`).
- **Integridad referencial UBIGEO:** `0` UBIGEOs huérfanos frente a los `1,892` distritos oficiales INEI en todas las tablas limpias.
- **Cuadre financiero exacto MEF (`2022–2026`) y reconciliación mensual:** Comparación directa entre los 5 CSV crudos (`NIVEL_GOBIERNO = 'M'`, `PROGRAMA_PPTO = 30`) y `mef_gasto_distrital` / `mart_monitor_extorsion`, más cuadre anual de `estacionalidad_mensual_dpto` vs. `mart_monitor_extorsion`: **diferencia máxima = `S/ 0.00`** en PIM/Devengado y **`0` denuncias de diferencia** en los 5 años.
- **Paridad DuckDB ↔ Parquet:** Coincidencia exacta de conteos y sumas en todas las tablas exportadas (incluyendo `estacionalidad_mensual_dpto` de `1,450` filas).

En términos de gestión de almacenamiento (`src/04_package_and_backup.py`), el acervo crudo de **`55.46 GiB` (`59.55 GB`)** se condensó en `data/clean/monitor_extorsion.duckdb` (`4.01 MiB / 4.21 MB / 4,108.00 KB`, acompañado de `9` archivos Parquet ZSTD que suman `1.56 MiB`, siendo `mart_monitor_extorsion.parquet` de `695.33 KB`) y en el paquete comprimido `data/clean/backups/monitor_extorsion_respaldo_v1.zip` (`3.77 MB`, `18` archivos incluyendo BD, 9 Parquets, `monitor_extorsion_analitico_v1.csv`, `distritos_priorizados_riesgo.csv` y `docs/01..06`), cuya **prueba automatizada de extracción y verificación en las `9` tablas resultó `VERIFICADA`**.

---

## 4. Análisis de datos y resultados

### 4.1 Indicadores principales y cálculo del modelo de brecha
Sobre `mart_monitor_extorsion` se derivaron indicadores normalizados para hacer comparables distritos de distinta escala demográfica:
- **Tasa de extorsión por 100,000 hab.:** `tasa_extorsion_x100k = (denuncias_extorsion / poblacion) * 100,000`
- **Gasto devengado PP 0030 per cápita:** `devengado_pp0030_per_capita = devengado_pp0030 / poblacion`
- **Porcentaje de ejecución presupuestal:** `pct_ejecucion_pp0030 = (devengado_pp0030 / pim_pp0030) * 100`
- **Capacidades operativas municipales y tejido empresarial:** `serenos_x100k_hab`, `patrullas_op_x100k_hab` (`(autos_camionetas_operativos + motos_operativas) / poblacion * 100,000`), `camaras_op_x100k_hab` (sobre datos estrictamente municipales RENAMU) y `empresas_juridicas_x1k_hab` (sobre población fija `2025`). *(Nota metodológica: el Censo Nacional de Comisarías PNP público solo llega a 2017 y actualmente se levanta de forma interna en el Mininter, por lo que la capacidad operativa se acota explícitamente al componente municipal).*

En la Fase 6 (`src/06_risk_gap_model.py`), sobre el último año cerrado (`2025`), cada métrica se transformó en rango porcentual (`0` a `100`) mediante `pct_rank_series()`, **rankeando estrictamente sobre el subconjunto positivo (`s > 0`) y asignando `0.0` a `s <= 0`** para eliminar el sesgo causado por ~65% de ceros en denuncias (antes, 1 denuncia saltaba artificialmente sobre el percentil 70). Además, en el índice de capacidad se redujo el peso de `% ejecución` a `0.15`, se mantuvo `0.40` en `devengado per cápita` para no sobrepremiar ejecuciones del `100%` sobre presupuestos mínimos, y se incorporó la tríada operativa municipal `×100k hab.` (`0.20` serenos, `0.10` patrullas operativas y `0.15` cámaras activas):

$$\text{indice\_exposicion\_riesgo} = 0.50 \cdot P(\text{tasa}_{100k}) + 0.25 \cdot P(\text{denuncias}) + 0.15 \cdot P(\Delta^+_{22-25}) + 0.10 \cdot P(\text{empresas}_{1k})$$

$$\text{indice\_capacidad\_respuesta} = 0.40 \cdot P(\text{devengado/hab}) + 0.15 \cdot P(\%\text{ejec}) + 0.20 \cdot P(\text{serenos}_{100k}) + 0.10 \cdot P(\text{patrullas}_{100k}) + 0.15 \cdot P(\text{cámaras}_{100k})$$

$$\text{indice\_brecha\_prioridad} = \text{indice\_exposicion\_riesgo} - 0.65 \cdot \text{indice\_capacidad\_respuesta}$$

La función `classify_district_gap()` clasifica cada distrito en cinco categorías según umbrales auditables (`high_risk = 75.0`, `moderate_risk = 50.0`, `low_capacity = 50.0`): **`Critico - Alta Brecha`** (`exposicion >= 75` y `capacidad < 50`), **`Riesgo Alto con Capacidad Activa`** (`exposicion >= 75` y `capacidad >= 50`), **`Seguimiento Focalizado`** (`50 <= exposicion < 75`), **`Bajo Riesgo Relativo`** (`exposicion < 50`), y **`Requiere Revision`** (si falta población o registro RENAMU).

### 4.2 Evolución nacional y estadísticas descriptivas (2022–2026*)
Los valores consolidados del periodo analizado ([`05_analisis_descriptivo.md`](05_analisis_descriptivo.md)) muestran un incremento sostenido de denuncias junto con una expansión presupuestal que, sin embargo, no cierra brechas en jurisdicciones críticas:

| Año | Denuncias | Distritos afectados | Tasa nac. x100k | PIM PP 0030 (S/) | Devengado PP 0030 (S/) | % Ejecución | Serenos | Patrullas op. | Cámaras op. |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **2022** | `16,350` | `528` | `48.96` | `1,525,851,696.00` | `1,263,379,589.74` | `82.80%` | `34,548` | `6,306` | `12,182` |
| **2023** | `22,681` | `651` | `67.25` | `1,741,530,408.00` | `1,467,282,203.21` | `84.25%` | `37,006` | `6,173` | `14,722` |
| **2024** | `22,370` | `609` | `65.72` | `2,051,842,116.00` | `1,820,948,382.04` | `88.75%` | `39,591` | `6,852` | `16,491` |
| **2025** | `26,769` | `660` | `77.89` | `2,191,637,681.00` | `2,013,206,522.09` | `91.86%` | `42,333` | `7,940` | `19,737` |
| **2026\*** | `3,891` *(m3)* | `361` | `11.21` | `2,389,131,152.00` | `1,716,812,791.77` *(m10)* | `71.86%` | `NULL` | `NULL` | `NULL` |

En el corte anual cerrado **2025 (`N = 1,892` distritos, bloque `descriptive_2025` en `05_eda_summary.json`)**, los indicadores exhiben fuerte asimetría positiva (colas derechas con múltiples atípicos IQR):
- `denuncias_extorsion`: mediana `0.00`, media `14.15`, Q3 `2.00`, IQR `2.00` (límite sup. `5.00`), máximo `1,589.00` (Lima Cercado, UBIGEO `150101`; seguido de San Juan de Lurigancho con `1,464`), **atípicos IQR: `289` distritos**.
- `tasa_extorsion_x100k`: mediana `0.00`, media `22.00`, Q3 `19.16`, IQR `19.16` (límite sup. `47.89`), máximo `598.49`, **atípicos IQR: `257` distritos**.
- `devengado_pp0030_per_capita`: mediana `S/ 19.05`, media `S/ 44.18`, Q3 `S/ 45.18`, IQR `S/ 39.89` (límite sup. `S/ 105.02`), máximo `S/ 1,627.50`, **atípicos IQR: `168` distritos**.
- `empresas_juridicas_x1k_hab` (`corte único SUNAT / población 2025`): mediana `8.44`, media `12.35`, Q3 `14.14`, máximo `321.53`, **atípicos IQR: `139` distritos**.

*(En la serie multianual cerrada `2022–2025`, `N = 7,568` filas, la tasa promedio fue `18.98`, el devengado per cápita mediano `S/ 16.61` y la densidad empresarial SUNAT se reporta únicamente en `descriptive_2025` para no duplicar cuatro veces un corte único).*

![Evolución temporal 2022-2026](figures/fig01_evolucion_temporal_2022_2026.png)

![Distribuciones y detección de atípicos IQR 2025](figures/fig02_distribuciones_e_iqr_2025.png)

### 4.3 Principales hallazgos e interpretación
1. **Contraste entre volumen absoluto y riesgo relativo departamental:** En 2025, **LIMA** concentró `12,618` denuncias (`47.14%` del total nacional, tasa `110.09`, devengado per cápita `S/ 75.55`, ejecución `93.17%`). Sin embargo, la mayor intensidad por habitante se registró en **TUMBES** (`221.37 x100k`, `598` denuncias, devengado/hab `S/ 119.40`), **LA LIBERTAD** (`205.29 x100k`, `4,426` denuncias, apenas **`S/ 38.76` devengados/hab** y `86.64%` de ejecución) y **PIURA** (`131.54 x100k`, `2,858` denuncias, `S/ 51.59`/hab).
2. **Desbalance urbano crítico:** De `295` distritos urbanos con `>= 20,000` habitantes en 2025, **`55` distritos presentan tasa de extorsión sobre la mediana (`44.03 x100k`) y devengado PP 0030 por habitante por debajo de la mediana (`S/ 38.19/hab.`)**.
3. **Priorización territorial del modelo (Fase 6, tras corregir `pct_rank_series` sobre `s > 0` e integrar patrullas operativas y tasas `×100k hab.`):** Sobre los `1,892` distritos del país en 2025:
   - **`61` distritos (`3.22%`) — `Riesgo Alto con Capacidad Activa`:** concentran **`9,940` denuncias** (`37.13%` del total en 2025, `7,389,879` hab., brecha media `46.09`); tienen presupuesto y dotación municipal activos, por lo que requieren eficacia operativa e inteligencia conjunta con la PNP más que solo mayor asignación (destacan `LIMA` con `1,589` denuncias, brecha `51.87`, `372.50` serenos/100k y `66.67` patrullas/100k; y `SAN JUAN DE LURIGANCHO` con `1,464` denuncias, brecha `56.88` y `98.90%` de ejecución).
   - **`56` distritos (`2.96%`) — `Critico - Alta Brecha`:** concentran **`11,782` denuncias** (`44.01%` del total) y **`7,842,448` habitantes** (`7.84M`) con menor capacidad municipal relativa (brecha media `60.16`). En el Top 10 urbano (`>= 20,000` hab.) lideran focos masivos reales: **`LA ESPERANZA`** (índice `72.84`, `507` den., tasa `203.36`, `32.49` serenos/100k, `8.82` patrullas/100k, `83.41%` ejec.), **`PAIJAN`** (`72.27`, `93` den., tasa `300.39`, `0.00` cámaras/100k), **`FLORENCIA DE MORA`** (`71.50`, `137` den., `9.19` serenos/100k, `3.06` patrullas/100k), **`TUMBES`** (`70.76`, `383` den.), **`EL PORVENIR`** (`70.26`, `413` den.), **`CHICLAYO`** (`69.43`, `460` den., `82.46%` ejec.), **`TRUJILLO`** (`68.90`, `1,277` den., `76.35%` ejec.), **`HUARAL`** (`68.10`, `229` den., `S/ 16.65/hab.`), **`TUPAC AMARU INCA`** (`67.94`, `59` den., `57.80%` ejec.) y **`SULLANA`** (`67.61`, `1,033` den.). Ningún distrito de 1–5 casos distorsiona ya el ranking superior.
   - **`202` distritos (`10.68%`) — `Seguimiento Focalizado` (`4,140` denuncias)** y **`1,572` distritos (`83.09%`) — `Bajo Riesgo Relativo` (`907` denuncias)**.
   - **`1` distrito (`0.05%`) — `Requiere Revision` (`160405` Santa Rosa de Loreto):** sin población 2022–2024 y sin registro RENAMU.
4. **Asociación con tejido empresarial formal (`SUNAT RUC 20*`, `2025`):** En volúmenes absolutos (`sunat_empresas_juridicas_20` vs. `denuncias_extorsion`, `N = 1,892`) existe correlación positiva alta (`Spearman rho = 0.7048`, `Pearson r = 0.7155`; `rho = 0.6427` en `295` urbanos). Al controlar el efecto de escala poblacional comparando tasas per cápita (`empresas_juridicas_x1k_hab` vs. `tasa_extorsion_x100k`), la asociación disminuye pero se mantiene positiva (**`Spearman rho = 0.3206`**, `Pearson r = 0.2769` a nivel nacional; **`Spearman rho = 0.2265`** en urbanos `>= 20,000` hab., donde la mediana de tasa extorsiva sube de `31.67` en Q1 a `57.98` x100k en Q4).
5. **Patrón de capacidad operativa municipal (RENAMU `2025` por 100,000 hab.):** A nivel nacional (`1,891` municipalidades informantes), se registraron **`42,333` serenos**, **`7,940` patrullas operativas** (`3,301` autos/camionetas y `4,639` motos) y **`19,737` cámaras activas** (con mediana nacional de `71.00` serenos, `17.19` patrullas y `0.00` cámaras activas por 100k hab.). En las **`295` ciudades urbanas (`>= 20,000` hab.)**, **`73` distritos tienen `0` cámaras activas**, `7` declaran `0` serenos y `8` declaran `0` patrullas; además, la capacidad instalada se concentra en distritos con mayor densidad fiscal y urbana (medianas en ciudades sobre la mediana de extorsión vs. bajo la mediana: **`102.14` vs. `80.34`** serenos, **`17.16` vs. `14.07`** patrullas y **`41.72` vs. `27.68`** cámaras por 100k hab., con Spearman positivo frente a tasa extorsiva: `rho = 0.2427`, `0.1679` y `0.1142`), confirmando que los recursos municipales existen en las metrópolis consolidadas, mientras las periferias urbanas y ciudades intermedias operan desabastecidas y sin efecto disuasivo suficiente sin inteligencia PNP.

![Ranking departamental 2025](figures/fig03_ranking_departamental_2025.png)

![Riesgo vs gasto en distritos urbanos 2025](figures/fig04_riesgo_vs_gasto_distritos_2025.png)

![Mapa y priorización de brecha 2025](figures/fig05_priorizacion_brecha_2025.png)

---

## 5. Desarrollo y validación del PMV

### 5.1 Herramientas y arquitectura del PMV
La arquitectura elegida desacopla el procesamiento pesado de la capa visual (fundamentado en [`07_arquitectura_webapp.md`](07_arquitectura_webapp.md)):
- **Capa analítica *offline* (Python + DuckDB):** Ejecuta la ingesta y modelado sobre los `59.55 GB` crudos y, mediante `src/07_export_web_data.py`, exporta exclusivamente archivos ligeros hacia `web/public/data/`: los **8 CSV limpios** (`4,989.70 KB` combinados, UTF-8-SIG con BOM), el mapa departamental `peru_departamentos.geojson` (`136.81 KB`, `25/25` regiones enlazadas), **25 GeoJSON distritales** (`dptos/01..25.geojson`, `2,263.25 KB` combinados) y el resumen precalculado `resumen_monitor.json` (`223.85 KB`), el cual incluye las series mensuales **`monthly_national` (`58` filas)** y **`monthly_by_dpto` (`25` departamentos)** más los bloques estadísticos auditados (`descriptive_2025`, `sunat_correlation_2025`, `macroregion_2025`, `pp0030_share_2025`, `urban_gap_2025` y `operational_capacity_2025`).
- **Capa de visualización estática (`web/`):** Construida con **Astro `^5.7.0`** (`astro v5.18.2`), **Apache ECharts `^5.6.0`** (mapa coroplético departamental/distrital y gráficos interactivos), **PapaParse `^5.5.2`** (lectura CSV en cliente), **marked `^18.3.0`** (compilación de informes Markdown en compilación estática) y flujo de publicación automática en **GitHub Pages** (`.github/workflows/deploy.yml`). Al ser 100% estática, opera en la nube sin base de datos activa ni costo de servidor backend.

### 5.2 Funcionamiento de la aplicación web desarrollada
El PMV compila tres páginas navegables en `web/dist/`:

1. **Monitor interactivo principal (`/`, `web/src/pages/index.astro` + `web/src/scripts/monitor.ts`):**
   - **Indicadores ejecutivos y alerta `2026*`:** Tarjetas iniciales dinámicas alimentadas desde `resumen_monitor.json` con crecimiento `2022–2025` (`+63.72%`), distritos urbanos en brecha (`55 / 295`), ejecución PP 0030 (`91.86%`) y distritos en `Critico - Alta Brecha` (`56`, `11,782` denuncias), acompañadas de la nota explícita de corte parcial `2026*`.
   - **Diagnóstico territorial, mapa multianual y estacionalidad mensual (`#diagnostico`):** Mapa coroplético del Perú con **drill-down poligonal distrital (`dptos/01..25.geojson`)** seleccionable por año (`2022–2026*`), ranking sincronizado (`Por Departamento / Top 15 Distritos`), alternancia entre *Tasa x100k*, *Volumen*, *S/ / hab* y *% Ejecución*; tendencia histórica (`2022–2026*`) filtrable por `Todo el Perú`, `Departamento` o `Top 60 Distritos`; y una gráfica dedicada de **Estacionalidad Mensual (`#chart-monthly`)** que compara mes a mes las denuncias `SIDPOL` frente al devengado mensual `MEF PP 0030` (`MES_EJE 1..12`) entre `2022` y `2026*`.
   - **Explorador gerencial multianual (`#explorador`):** Permite filtrar los `1,892` distritos por año (`2022–2026*`), departamento, provincia, categoría de prioridad, `Diagnóstico gerencial`, ámbito poblacional (`Urbanos >= 20,000 hab.`, `Pequeños < 20,000 hab.`, o `Todos`) y búsqueda por nombre o UBIGEO. Incluye **5 pestañas visuales** (*Ranking Gerencial*, *Mejora vs. Empeora*, *Cuadrante Brecha*, *SUNAT vs. Extorsión* y *Capacidad vs. PP 0030*), *tooltips* enriquecidos con dotación operativa municipal, columnas presupuestales detalladas (`PIM Total Distrito`, `PIM PP 0030`, `% PP 0030` y `S/ PP 0030/hab.`), ordenamiento interactivo tipo Excel por encabezado, ficha cuantitativa lateral con diagnóstico automático, **barras de capacidad operativa contra la mediana urbana (`×100k hab.`)** y **tabla interactiva de evolución anual `2022–2026*`** (con referencia departamental, columna `Ser·Patr·Cám` y salto directo de corte anual).
   - **Datos abiertos y descarga directa:** Tabla inferior (`#datos-abiertos`) con descarga directa de los **8 CSV limpios** en `UTF-8-SIG` con BOM (`distritos_priorizados_riesgo.csv`, `monitor_extorsion_analitico_v1.csv` y las 6 tablas normalizadas por fuente).
2. **Informe técnico integrado (`/informe/`, `web/src/pages/informe.astro`):** Renderiza las bitácoras, reportes técnicos y este informe final compilados desde `docs/` (`docs/01` a `docs/08`) junto con las figuras `fig01`–`fig05`.
3. **Presentación ejecutiva (`/presentacion/`, `web/src/pages/presentacion.astro`):** Presentación web en 10 secciones equipada con modo pantalla completa estilo presentación tradicional, vista continua, impresión/PDF y un banco de **21 preguntas frecuentes** para consulta pública.

### 5.3 Evidencia visual y capturas de funcionalidades del PMV
> **Nota operativa:** Durante el cierre de la sesión, el servidor temporal de previsualización se detuvo y no hubo sesión de depuración remota de Chrome activa para capturar pantallazos automatizados de las vistas web renderizadas. Antes de entregar el informe final en PDF/Word, generar las capturas locales ejecutando `cd web && npm run preview` (puerto `4321`) y reemplazar los espacios reservados siguientes:

| Vista del PMV a evidenciar | Ruta / Sección en la web | Espacio para captura de pantalla |
| --- | --- | --- |
| **1. Hero, KPIs y Mapa coroplético del Perú** | `/` → `#diagnostico` | *[Insertar captura del Hero + Mapa del Perú y drill-down distrital con selector `Tasa x100k / Volumen / S/ / hab`]* |
| **2. Explorador de cuadrantes y Ficha anual distrital** | `/` → `#explorador` | *[Insertar captura del gráfico de cuadrantes + ficha lateral mostrando evolución anual 2022–2026* de un distrito crítico (ej. `LA ESPERANZA` o `PAIJAN`)]* |
| **3. Descarga directa de 8 datasets limpios** | `/` → `#datos-abiertos` | *[Insertar captura de la tabla de descarga directa de los 8 CSV limpios en UTF-8-SIG]* |
| **4. Informe técnico integrado y Presentación 15 min** | `/informe/` y `/presentacion/` | *[Insertar captura de la vista de fases integradas `/informe/` y la portada con modo Pantalla completa `/presentacion/`]* |

### 5.4 Pruebas realizadas y mejoras implementadas
**Pruebas ejecutadas y verificadas después de los cambios finales:**
1. **Validación integral de datos (`python -u src/run_pipeline.py --steps fetch etl validate eda model package web`):** Salida exitosa (`exit code 0`), confirmando **`PASS`** en las 4 suites de `03_validate_data.py` (unicidad PK en las 8 tablas incluyendo `estacionalidad_mensual_dpto`, integridad referencial UBIGEO, cuadre MEF `S/ 0.00` tanto anual como mensual, paridad Parquet) y recuperación **`VERIFICADA`** del archivo ZIP de respaldo (`3.77 MB`, `18` archivos) en `04_package_and_backup.py`.
2. **Pruebas unitarias deterministas del clasificador y anti-sesgo (`run_unit_tests()` en `src/06_risk_gap_model.py`):** **`8/8` casos `PASS`** cubriendo las cuatro categorías de prioridad, tres casos frontera de calidad de datos (`Sin RENAMU -> revision`, `Poblacion nula -> revision`, `NaN -> revision`) y la prueba explícita de `pct_rank_series()` con 70% de ceros (`positivo mín < p20`, resultado `3.33`).
3. **Exportación web y compilación estática (`npm run build` en `web/`):** Exportación exitosa de los 8 CSV (`4,989.70 KB`), GeoJSON departamental y 25 GeoJSON distritales (`2,263.25 KB`), y `resumen_monitor.json` (`223.85 KB`, JSON estricto sin `NaN`); compilación Astro exitosa (**`3 page(s) built`**) generando `/index.html`, `/informe/index.html` y `/presentacion/index.html` dentro de `web/dist/`.

**Mejoras implementadas durante el desarrollo (Semana 4 → Semana 15):**
- **Sustitución de SQLite por DuckDB:** Evitó cuellos de botella de lectura/RAM al procesar `59.55 GB` crudos de MEF y SUNAT.
- **Filtro de calidad contra dato oficial defectuoso:** Exclusión del archivo comparativo del MEF al descubrir la duplicación del año `2025` sobre `2026`.
- **Corrección anti-sesgo por ceros y ponderación operativa `×100k hab.` en Fase 6:** `pct_rank_series()` sobre `s > 0` y pesos de capacidad `0.40 / 0.15 / 0.20 / 0.10 / 0.15` incorporando `patrullas_operativas` y normalización `×100k hab.` para serenos, patrullas y cámaras activas municipales, evitando falsos positivos de 1–5 casos o presupuestos mínimos al 100%.
- **SUNAT constante y control `vfi_renamu` + `es_capital_provincial`:** Densidad empresarial fija sobre población `2025`, preservación estricta de `NULL` para no informantes RENAMU y bandera explícita para sesgo de municipalidades provinciales en MEF.
- **Granularidad mensual integrada (`estacionalidad_mensual_dpto`) y mapas distritales:** Extracción paralela de `1,450` registros mes–departamento (`2022–2026*`) y polígonos distritales por departamento (`dptos/01..25.geojson`).
- **Transparencia abierta (descargables + JSON estricto + cero cifras fijas):** `8` CSV con BOM UTF-8-SIG real, sanitización RFC 8259 (`allow_nan=False`) e interpolación dinámica de todas las cifras web desde `resumen_monitor.json`.

---

## 6. Conclusiones y recomendaciones

### 6.1 Conclusiones vinculadas a los objetivos y resultados
1. **Cumplimiento integral de recopilación y trazabilidad (OE1):** Se integraron cinco fuentes reales oficiales del Estado peruano (`59.55 GB` crudos, periodo `2022–2026*`), documentando esquemas, separadores, codificaciones y sesgos de origen antes de cualquier transformación.
2. **Saneamiento y confiabilidad estadística verificada (OE2):** El pipeline en Python/DuckDB resolvió problemas críticos de calidad (pérdida de cero inicial en `92,704` filas SIDPOL, duplicación 2025→2026 en el comparativo MEF, enmascaramiento del `99.96%` de `RUC 10*` y corte único en SUNAT, control `vfi_renamu` e imputación segura en RENAMU), logrando **`0` UBIGEOs huérfanos** y **cuadre financiero exacto (`S/ 0.00`)** en los cinco años fiscales y en la tabla mensual.
3. **Arquitectura analítica compacta y reproducible (OE3):** Se consolidó un modelo dimensional de `1,892` distritos × `5` años (`9,460` registros × `56` cols en `mart_monitor_extorsion`), la capa mensual `estacionalidad_mensual_dpto` (`1,450` filas) y priorización (`1,892` × `30` cols) en `4.01 MiB` (`4.21 MB`) con respaldo ZIP de `3.77 MB` verificado (`18` archivos), demostrando una reducción física superior al 99.99% respecto a los archivos crudos sin perder trazabilidad financiera.
4. **Capacidad diagnóstica del PMV para orientar decisiones (OE4):** El análisis confirma un alza nacional del **`+63.72%`** en denuncias por extorsión (`2022–2025`) y permite pasar de la intuición por volumen absoluto a una priorización accionable por brecha: **`56` distritos (`7.84M` hab., `11,782` denuncias) en `Critico - Alta Brecha`**, **`55` de `295` distritos urbanos** con tasa superior a la mediana y gasto per cápita inferior a la mediana (`73` ciudades sin cámaras activas en 2025), además de **`61` distritos con capacidad activa** que reúnen `9,940` denuncias (`37.13%` del total nacional).

### 6.2 Utilidad práctica para la toma de decisiones (CODISEC / MEF)
- **Para distritos en `Critico - Alta Brecha` con baja ejecución presupuestal (ej. Trujillo con `1,277` denuncias y `76.35%` de ejecución, Túpac Amaru Inca con `57.80%` o Chiclayo con `82.46%`):** El monitor justifica destrabar y acelerar el gasto ya asignado en el PP 0030 antes de solicitar ampliaciones, enfocándolo en patrullaje y puntos de videovigilancia.
- **Para distritos urbanos críticos con déficit operativo (ej. La Esperanza con `32.49` serenos y `8.82` patrullas `×100k hab.` y `507` denuncias, Florencia de Mora con `9.19` serenos y `3.06` patrullas `×100k hab.`, o Paiján con tasa `300.39` y `0` cámaras activas):** Sustenta ante el MEF y el CODISEC la brecha objetiva de personal de serenazgo, flota vehicular y equipamiento respecto a distritos pares.
- **Para los `61` distritos de `Riesgo Alto con Capacidad Activa` (ej. Lima Cercado con `1,589` denuncias o San Juan de Lurigancho con `1,464` denuncias y `98.90%` de ejecución):** Orienta a concentrar esfuerzos en eficacia operativa, articulación de inteligencia policial-municipal y optimización del despliegue, dado que su inversión y dotación municipal superan el umbral mínimo de capacidad.

### 6.3 Limitaciones del proyecto y actividades pendientes de validación
- **Subregistro delictivo (cifra negra) y cobertura de victimización INEI:** SIDPOL mide únicamente denuncias formalizadas; distritos con baja denuncia pueden ocultar victimización no reportada por temor o lejanía de comisarías. Se precisa expresamente que la encuesta de victimización **ENAPRES (INEI)** solo tiene representatividad departamental/urbana y **no se integra a nivel distrital**, empleándose en el ámbito distrital **Población + RENAMU (INEI)**.
- **Enmascaramiento SUNAT en `RUC 10*` y corte transversal único:** Al llegar oculto el UBIGEO del `99.96%` de personas naturales y al publicarse solo el padrón vigente, la densidad comercial formal corresponde a personas jurídicas (`RUC 20*`) sobre población fija `2025`, sin capturar bodegas informales/RUS ni variación anual de empresas.
- **Sesgo de capitales provinciales en MEF (`es_capital_provincial`):** Las municipalidades provinciales (`XXYY01`) ejecutan partidas de alcance provincial/metropolitano, elevando el gasto per cápita aparente de distritos capitales.
- **Capacidad operativa acotada a municipalidades (ausencia de comisarías PNP post-2017):** RENAMU mide exclusivamente personal, patrullas operativas y cámaras municipales. El **Censo Nacional de Comisarías (PNP / INEI)** público solo se publicó hasta **2017** y actualmente el relevamiento es interno del **Mininter**, por lo que no se dispone de dotación policial actualizada por distrito.
- **Cortes asimétricos de `2026*` y ausencia de RENAMU `2026`:** Las cifras de `2026` son preliminares y no comparables en términos anuales cerrados con `2022–2025`.
- **Sensibilidad de tasas en microdistritos (`< 20,000` hab.):** Pocos eventos policiales elevan abruptamente las tasas por 100,000 habitantes, por lo que cualquier priorización rural debe leer simultáneamente el volumen absoluto.
- **Actividades pendientes de validación y mejoras futuras:**
  1. Incorporar **ENAPRES** (INEI) únicamente como **capa de contexto departamental/urbano** de cifra negra (sin cruzar ni imputar valores a los `1,892` distritos).
  2. Gestionar acceso interinstitucional con el **Mininter** a los registros internos actualizados de comisarías PNP (dado que la serie censal pública cerró en 2017) para complementar el serenazgo municipal con fuerza policial distrital.
  3. Completar la captura de pantallas de verificación sobre `npm run preview` y validar la lectura de fichas con al menos un integrante de área técnica municipal o CODISEC, además de publicar el sitio estático en GitHub Pages (`Settings → Pages → GitHub Actions`).

---

### 6.4 Organización de evidencias técnicas en el portafolio EFSRT
Las evidencias producidas en el repositorio se corresponden directamente con la estructura exigida para el portafolio de Experiencias Formativas en Situaciones Reales de Trabajo (EFSRT):

| Carpeta del portafolio EFSRT | Artefactos del repositorio a incluir |
| --- | --- |
| **`01_Documentacion/`** | Ficha inicial (`semana_1_2_...docx`), plan de trabajo (`semana_4_...xlsx`), registro de incidencias (`semana5_...xlsx`), diccionario preliminar [`01_diccionario_preliminar.md`](01_diccionario_preliminar.md) y este informe [`08_informe_final_proyecto.md`](08_informe_final_proyecto.md) |
| **`02_Gestion_Datos/`** | Scripts `src/00_fetch_sources.py` a `src/04_package_and_backup.py`, `sources_manifest.json`, bitácora [`02_log_limpieza.md`](02_log_limpieza.md), reporte [`03_reporte_validacion.md`](03_reporte_validacion.md), diccionario/respaldo [`04_diccionario_final_y_respaldo.md`](04_diccionario_final_y_respaldo.md) y `data/clean/backups/monitor_extorsion_respaldo_v1.zip` (`18` archivos) |
| **`03_Analisis_y_Modelado/`** | Scripts `src/05_descriptive_eda.py` y `src/06_risk_gap_model.py`, reportes [`05_analisis_descriptivo.md`](05_analisis_descriptivo.md) y [`06_componente_analitico.md`](06_componente_analitico.md), y las 5 figuras en `docs/figures/fig01..05.png` |
| **`04_Desarrollo_PMV/`** | Script `src/07_export_web_data.py`, arquitectura [`07_arquitectura_webapp.md`](07_arquitectura_webapp.md), aplicación Astro en `web/` (`index.astro`, `informe.astro`, `presentacion.astro`, `monitor.ts`), los 8 CSV limpios y los GeoJSON en `web/public/data/` |
| **`05_Pruebas_y_Calidad/`** | Reporte `PASS` de `03_validate_data.py`, registros de auditoría en `data/audit/` (`06_model_audit.json`, etc.), salida `8/8 PASS` de `run_unit_tests()`, verificación `VERIFICADA` del respaldo ZIP y capturas del PMV sobre `npm run preview` |
| **`06_Sustentacion/`** | Presentación web interactiva `/presentacion/` (10 secciones, modo pantalla completa) y guía de exposición (`exposicion.pdf`) |

---

### 6.5 Referencias bibliográficas y fuentes oficiales
1. **Ministerio de Economía y Finanzas (MEF).** *Portal de Datos Abiertos — Presupuesto y Ejecución de Gasto (Consulta Amigable 2022–2026)*. Disponible en: https://datosabiertos.mef.gob.pe/dataset/presupuesto-y-ejecucion-de-gasto/resource/1904862a-a8c8-4b0f-ae2e-49e577996588
2. **Ministerio de Economía y Finanzas (MEF).** *Portal de Datos Abiertos — Comparación de Presupuesto y Ejecución de Gasto (referencia auditada y descartada por inconsistencia en 2026)*. Disponible en: https://datosabiertos.mef.gob.pe/dataset/comparacion-de-presupuesto-ejecucion-gasto
3. **Instituto Nacional de Estadística e Informática (INEI).** *Perú: Población total proyectada al 30 de junio de cada año, según departamento, provincia y distrito, 2018–2026*. Disponible en: https://www.gob.pe/institucion/inei/informes-publicaciones/6894980-peru-poblacion-total-proyectada-al-30-de-junio-de-cada-ano-segun-departamento-provincia-y-distrito-2018-2026
4. **Instituto Nacional de Estadística e Informática (INEI).** *Sistema de Microdatos — Registro Nacional de Municipalidades (RENAMU 2022–2025)*. Disponible en: https://proyectos.inei.gob.pe/microdatos/
5. **Superintendencia Nacional de Aduanas y de Administración Tributaria (SUNAT).** *Padrón Reducido de Contribuyentes (corte 23/11/2026)*. Disponible en: https://www.sunat.gob.pe/descargaPRR/mrc137_padron_reducido.html
6. **Policía Nacional del Perú (PNP) — MININTER.** *Sistema de Denuncias Policiales (SIDPOL): consolidado distrital mensual `SIDPOL_Peru_2018_2026.xlsx`, hoja `Temp5.2` (modalidad Extorsión)*. Conjunto recopilado en `fuente_datos/`.
7. **Documentación interna reproducible del proyecto (`docs/`):** [`01_diccionario_preliminar.md`](01_diccionario_preliminar.md), [`02_log_limpieza.md`](02_log_limpieza.md), [`03_reporte_validacion.md`](03_reporte_validacion.md), [`04_diccionario_final_y_respaldo.md`](04_diccionario_final_y_respaldo.md), [`05_analisis_descriptivo.md`](05_analisis_descriptivo.md), [`06_componente_analitico.md`](06_componente_analitico.md) y [`07_arquitectura_webapp.md`](07_arquitectura_webapp.md).

---

## 7. Preguntas frecuentes (guía rápida de consulta pública y metodología)

Esta sección resume, en lenguaje directo y basado en evidencia del proyecto, las dudas técnicas y metodológicas más frecuentes para cualquier persona interesada en explorar los datos, periodistas, investigadores o gestores municipales.

### Preguntas sobre datos, limpieza y base de datos

#### 1. ¿Se excluyeron valores atípicos (*outliers*) en alguna parte del proceso? ¿Por qué?
**No se eliminó ningún valor atípico estadístico** en el ETL, en el modelo ni en el tablero web. En [`05_analisis_descriptivo.md`](05_analisis_descriptivo.md), los atípicos se **identifican y documentan** mediante la regla `Q3 + 1.5 * IQR` sobre el corte anual cerrado `2025` (`N = 1,892` distritos: **`289`** distritos atípicos en denuncias hasta **`1,589`** casos en Lima Cercado, **`257`** en tasa hasta **`598.49`** x100k y **`168`** en gasto devengado per cápita hasta **`S/ 1,627.50/hab`**), pero se conservan íntegros porque en seguridad ciudadana y presupuesto público los extremos **no son errores de captura, sino el núcleo del problema** (distritos urbanos críticos como Lima Cercado, San Juan de Lurigancho, Trujillo o La Esperanza, y distritos con canon o población reducida). Para evitar que deformen el análisis sin borrar registros, se aplicaron tres medidas no destructivas:
- Recorte visual al percentil 98 (`<= P98`) únicamente en los histogramas de `fig02` (mientras los *boxplots* contiguos muestran todos los atípicos).
- Transformación a **percentiles (0 a 100) estrictamente sobre valores positivos (`s > 0`)** en el modelo de la Fase 6 (`src/06_risk_gap_model.py`), robusta frente a valores extremos y sin sesgo por ceros.
- Filtro inicial `Urbanos (>= 20,000 hab.)` en la web para leer prioridades urbanas sin distorsión de microdistritos, manteniendo los `1,892` distritos disponibles al seleccionar `Todos`.

#### 2. ¿Por qué hay archivos `.duckdb`, `.parquet` y `.csv` dentro de `data/clean/`?
Cada formato responde a una necesidad técnica diferente dentro del flujo:
- **`monitor_extorsion.duckdb`:** Es la **base de datos analítica relacional** (`4.01 MiB / 4.21 MB / 4,108.00 KB`). Ejecuta consultas SQL *out-of-core* (sin desbordar memoria), almacena todas las tablas normalizadas y realiza los `JOIN` y validaciones de integridad y cuadre financiero.
- **Archivos `.parquet` (`9` tablas, `1.56 MiB` en total):** Son el **formato estándar de análisis y portabilidad en Ciencia de Datos**. Guardan la información por columnas comprimida con ZSTD y preservan exactamente los tipos (`CHAR(6)` para no perder ceros iniciales en `ubigeo`, enteros, decimales y `NULL`), pesando mucho menos que el CSV (`695.33 KB` en `mart_monitor_extorsion.parquet` frente a `2,487.53 KB` / `2.43 MB` en CSV). Python los lee en milisegundos para EDA y modelado.
- **Archivos `.csv` (`monitor_extorsion_analitico_v1.csv` y `distritos_priorizados_riesgo.csv`):** Son el **formato universal para el usuario final y el navegador web**. Una página estática en Astro + PapaParse no lee `.duckdb` ni `.parquet` directamente sin motores binarios pesados, y cualquier usuario externo o analista puede abrir los CSV de inmediato en Excel (`UTF-8-SIG` con BOM `\xef\xbb\xbf` verificado para respetar tildes y eñes) o Power BI.

#### 3. Si el proyecto trabaja con base de datos relacional y relaciones (`JOIN`), ¿por qué en la web solo aparecen 8 CSV?
Porque **todas las relaciones del modelo dimensional sí ocurren en DuckDB (`src/02_etl_duckdb.py`)**, y los **8 CSV** publicados en `web/public/data/` (`4,989.70 KB` combinados) son la **exportación completa de esa base de datos** para funcionar sin servidor backend en GitHub Pages:
- **6 CSV normalizados (`web/public/data/clean/`):** Representan la tabla dimensión maestra (`dim_ubigeo.csv`, `1,892` distritos con llave primaria `ubigeo`) y las 5 tablas de hechos limpias (`poblacion_distrital`, `mef_gasto_distrital`, `sidpol_extorsion_distrital`, `sunat_contribuyentes_distrital`, `renamu_seguridad_distrital`), listas para volver a relacionarse por `ubigeo` y `anio` en cualquier motor SQL o Power BI.
- **2 CSV integrados (`web/public/data/`):** `monitor_extorsion_analitico_v1.csv` (`2,487.53 KB`, tabla maestra resultante de cruzar con `INNER JOIN` y `LEFT JOIN` la grilla `ubigeo × anio` contra las 5 fuentes) y `distritos_priorizados_riesgo.csv` (`360.42 KB`, salida final del modelo de Fase 6 que alimenta en vivo el mapa y los cuadrantes del navegador), acompañados por las series mensuales embebidas en `resumen_monitor.json` (`223.85 KB`).

#### 4. ¿Por qué `MES_EJE` en el MEF muestra 13 valores (`0` al `12`) y por qué la variable de año se llama `ANIO` / `anio`?
- **Sobre `MES_EJE = 0`:** No es un mes 13 ni un error del diccionario. En el SIAF / Datos Abiertos del MEF, **`MES_EJE = 0`** almacena exclusivamente el presupuesto institucional (**`MONTO_PIA`** y **`MONTO_PIM`**), con `0.00` de ejecución; mientras que **`MES_EJE = 1` a `12`** registran los 12 meses calendario de ejecución (**`MONTO_CERTIFICADO`**, **`MONTO_DEVENGADO`**, **`MONTO_GIRADO`**), con `0.00` en `PIA`/`PIM`. El ETL suma `MES_EJE` `0..12` por `(ubigeo, anio)` para no perder el `PIM` y toma `MAX(MES_EJE)` (`12` en `2022–2025` y `10` en `2026`).
- **Sobre `ANIO` / `anio`:** El nombre `ANIO` (sin `Ñ`) ya viene literalmente así en las hojas de **SIDPOL** (y en MEF como `ANO_EJE`; solo RENAMU trae `Año`). Para unificar todas las tablas en una llave `(ubigeo, anio)` dentro de SQL, Parquet y JavaScript sin problemas de codificación con la letra `ñ`, se estandarizó todo en `anio` ASCII.

#### 5. ¿Por qué usaron DuckDB en lugar de SQLite o cargar todo directamente en `pandas`?
Los archivos crudos suman **`59.55 GB`** (`53.3` millones de filas en MEF y `18.5` millones en SUNAT). Cargar esos CSV en memoria con `pandas` colapsaría la RAM de una PC convencional, y SQLite exige importar todo antes de consultar y carece de ejecución columnar *out-of-core*. DuckDB lee los CSV directamente desde disco mediante SQL columnar con volcado temporal controlado (`4 GB` de límite), reduciendo `55.46 GiB` crudos a `4.01 MiB` (`4.21 MB`) en minutos y en una PC estándar.

#### 6. ¿Por qué descartaron `comparativo_gastos_2022_2026.csv` del MEF si ya venía resumido?
Durante la auditoría de reconciliación de Fase 1 ([`01_diccionario_preliminar.md`](01_diccionario_preliminar.md)) se detectó que `comparativo_gastos_2022_2026.csv` (`8.75 GB`) coincidía al centavo (`S/ 0.00`) con los individuales entre `2022` y `2025`, pero **duplicaba las cifras de 2025 dentro de las columnas `*_2026`** (`PIM = S/ 2,191,637,681.00`, `Devengado = S/ 2,013,206,522.09`). Usar ese archivo habría contaminado todo el análisis de 2026. Al procesar los **5 CSV anuales individuales**, se mantuvo el cuadre exacto `S/ 0.00` en `2022–2025` y se rescató la ejecución real parcial de `2026*` (`71.86%` al mes `10`).

#### 7. ¿Por qué no incluyeron las bodegas con `RUC 10*` de SUNAT en el indicador comercial y solo usaron `RUC 20*`?
En `padron_reducido_ruc.txt`, SUNAT enmascara con `'-'` el campo `UBIGEO` del **`99.96%` de personas naturales (`RUC 10*`)** por protección de domicilio personal (solo `4,860` ubicables de casi 12 millones activos). En cambio, **`99.997%` de personas jurídicas (`RUC 20*`, `877,991` empresas)** sí registra UBIGEO válido. Además, al tratarse de un corte transversal único (`23/11/2026`), `empresas_juridicas_x1k_hab` se normaliza sobre la población fija `2025` para no introducir variaciones ficticias entre años.

---

### Preguntas sobre metodología, análisis y producto web

#### 8. ¿Cómo evitaron que el año `2026` (incompleto) distorsione los promedios, el crecimiento o la priorización?
En los archivos originales disponibles al corte, `2026` solo cubre hasta **marzo (`m3`)** en SIDPOL (`3,891` denuncias), **octubre (`m10`)** en MEF y **carece de RENAMU 2026**. Comparar 3 meses de denuncias contra 12 meses de años previos produciría caídas falsas. Por ello, todo el bloque descriptivo (`05_analisis_descriptivo.md`) y la clasificación estructural de brecha (`06_risk_gap_model.py`) usan el último año completo cerrado (**2025**) y su crecimiento real desde `2022` (`+63.72%`), mientras `2026*` se etiqueta explícitamente con `es_anio_parcial = TRUE` y aparece únicamente como **alerta temprana** diferenciada.

#### 9. ¿El índice de brecha de la Fase 6 utiliza Machine Learning o Inteligencia Artificial? ¿Por qué eligieron percentiles ponderados?
**No es un modelo de IA ni caja negra predictiva** (y el curso tampoco lo exige para el Módulo I). Es un **índice compuesto determinista, auditable y configurable** basado en percentiles (`0` a `100`) calculados **estrictamente sobre valores positivos (`s > 0`)** y una regla de brecha (`exposicion - 0.65 * capacidad`). Se eligió este método porque no existe una etiqueta oficial histórica que diga qué capacidad municipal es "óptima", y porque un alcalde o integrante del CODISEC necesita saber exactamente qué peso tiene cada indicador (`50%` tasa, `25%` volumen, `15%` crecimiento, `10%` empresas en exposición; `40%` gasto/hab, `15%` ejecución, `20%` serenos `×100k`, `10%` patrullas operativas `×100k`, `15%` cámaras activas `×100k` en capacidad) y auditar los resultados con `8/8` pruebas unitarias deterministas (incluyendo control anti-sesgo por ceros).

#### 10. ¿Por qué Lima lidera en denuncias totales pero Tumbes, La Libertad y Piura lideran por tasa? ¿A cuál hay que hacer caso?
Ambos indicadores responden preguntas distintas y se complementan:
- **Volumen absoluto:** **LIMA** reúne `12,618` denuncias (`47.14%` del país en 2025) porque concentra cerca de un tercio de la población nacional; requiere atención de gran escala por masa de casos (la mayoría de sus distritos centrales entra en `Riesgo Alto con Capacidad Activa`).
- **Tasa por 100,000 habitantes:** **TUMBES** (`221.37`), **LA LIBERTAD** (`205.29`) y **PIURA** (`131.54`) superan ampliamente la tasa de Lima (`110.09`), revelando mayor presión extorsiva proporcional por habitante. En La Libertad, esa alta tasa coincide además con bajo devengado per cápita (`S/ 38.76/hab` frente a `S/ 75.55/hab` en Lima), generando brechas críticas como **La Esperanza**, **Paiján**, **Florencia de Mora**, **El Porvenir** o **Trujillo**.

#### 11. ¿Por qué no se usaron ENAPRES ni ENAHO en el modelo distrital, y qué ocurre con la "cifra negra"?
Las encuestas **ENAPRES y ENAHO no se integraron en la tabla maestra distrital** porque su diseño muestral **solo tiene representatividad estadística a nivel departamental y ámbito urbano, no a nivel de los ~1,892 distritos del país**. Asignar o imputar tasas de una encuesta departamental a cada distrito individual provocaría una falacia ecológica y perdería validez en distritos pequeños o rurales; por eso, el análisis distrital se limitó estrictamente a registros con cobertura censal/administrativa distrital real (SIDPOL, MEF, INEI Población, RENAMU y SUNAT).

Respecto a la **cifra negra** (extorsiones que no se denuncian formalmente en SIDPOL): no invalida el monitor, pero exige interpretar un `0` en denuncias como *ausencia de registro policial* y no necesariamente ausencia de delito. Si se incorpora información de ENAPRES sobre subregistro o victimización, debe mostrarse **únicamente como un dato de contexto departamental**, nunca para modificar los cálculos distritales; asimismo, la capacidad operativa queda acotada a municipalidades porque el **Censo Nacional de Comisarías (PNP / INEI)** público solo llega a **2017** y hoy se administra internamente en el **Mininter**.

#### 12. ¿Por qué desarrollaron la web en Astro + GitHub Pages en vez de Django, Streamlit o Power BI, y cómo se actualiza?
Porque separar el ETL pesado (Python + DuckDB en local) de la visualización estática (Astro + ECharts + PapaParse) permite publicar un observatorio **100% en la nube con costo S/ 0, sin servidor backend ni base de datos activa**, accesible desde cualquier navegador sin licencias ni hibernación de contenedores. Cuando salen nuevos archivos del MEF, SIDPOL o RENAMU, basta colocarlos en `fuente_datos/`, ejecutar `python src/run_pipeline.py` en local y hacer `git push` para que GitHub Actions recompile y publique automáticamente la versión actualizada.

#### 13. ¿Qué relación real existe entre empresas SUNAT y extorsión, por qué no se usó PBI o pobreza distrital, y por qué el Sur tiene menos extorsión que el Norte?
- **Relación verificada con SUNAT (`RUC 20*`, `2025`):** En los `1,892` distritos con población oficial existe una **correlación fuerte positiva en volúmenes absolutos (`Spearman rho = 0.70` / `0.7048`, `Pearson r = 0.72` / `0.7155`)** entre cantidad de empresas jurídicas formales (`RUC 20*`) y número de denuncias. Como los volúmenes absolutos comparten el efecto de escala demográfica, al ajustar por población en tasas (`empresas_juridicas_x1k_hab` vs. `tasa_extorsion_x100k`) la asociación baja pero sigue siendo positiva (**`Spearman rho = 0.3206`**, `Pearson r = 0.2769` a nivel nacional; **`Spearman rho = 0.2265`** dentro de las `295` ciudades urbanas `>= 20,000` hab., donde la mediana de denuncias sube de `8.5` casos en Q1 [`6.63` emp./1k, tasa `31.67`] a `51.0` casos en Q4 [`40.60` emp./1k, tasa `57.98`]).
- **Por qué no se incluyó PBI distrital ni Pobreza distrital:** El **INEI no calcula ni publica PBI oficial por distrito** (solo llega a nivel departamental y sectorial), por lo que la densidad empresarial `SUNAT RUC 20*` actúa como el *proxy* de actividad económica distrital disponible. Asimismo, el último **Mapa de Pobreza Monetaria Distrital** del INEI data de **2018** (basado en el Censo 2017), anterior al periodo `2022–2026`, mientras la pobreza anual de ENAHO solo es representativa a nivel departamental.
- **Contraste Norte vs. Sur y segmento víctima (evidencia e hipótesis):** Los datos muestran que el **Sur** (`Arequipa, Cusco, Puno, Tacna, Moquegua, Apurímac, Madre de Dios`: `480` distritos) tiene **más empresas formales por habitante (`24.97/1k`) que el Norte (`16.84/1k`)** y ejecuta **66.22% más presupuesto en seguridad por vecino (`S/ 73.17/hab.` con `93.44%` de ejecución frente a `S/ 44.02/hab.` y `89.10%` en el Norte)**, registrando una tasa extorsiva **`5.74 veces` menor (`20.11` vs. `115.39` por 100k hab.)**. Esto evidencia que el tejido empresarial por sí solo no determina la extorsión: como hipótesis para validar en futuras iteraciones, el Sur combina mayor gasto municipal por habitante y organización vecinal/comunal, junto con menor presencia histórica de economías criminales ligadas a corredores portuarios del norte.

#### 14. ¿Por qué las tablas interactivas y filtros de la web extraen los datos desde archivos CSV y no consultan directamente la base de datos DuckDB?
La web lee los **CSV ligeros en el navegador** (`distritos_priorizados_riesgo.csv` de `360.42 KB` y `monitor_extorsion_analitico_v1.csv` de `2,487.53 KB` / `2.43 MB`) y no consulta directamente a `monitor_extorsion.duckdb` por tres motivos técnicos:
1. **Arquitectura estática sin servidor:** GitHub Pages (o Cloudflare Pages estático) solo entrega archivos HTML, CSS, JavaScript y CSV; no mantiene un servidor backend ni un motor SQL activo escuchando peticiones en la nube.
2. **Rendimiento y peso en el cliente:** Un navegador web no abre archivos binarios `.duckdb` de forma nativa sin descargar motores WebAssembly pesados (`duckdb-wasm`), mientras que **`PapaParse`** (`papaparse`) descarga y convierte los CSV ya depurados en milisegundos.
3. **Ordenamiento instantáneo en memoria:** Toda la ingeniería relacional (`JOIN`s, llaves `ubigeo` y validaciones sobre `59.55 GB`) ya fue resuelta *offline* en DuckDB. Como la salida limpia tiene solo `1,892` distritos (`9,460` registros distrito–año), mantenerla en memoria del navegador permite filtrar, recalcular diagnósticos y ordenar cualquier columna estilo Excel mediante **`Array.prototype.sort()` nativo de JavaScript/TypeScript** en `< 1 ms`, sin latencia de red ni costo de base de datos en la nube.

---

### Preguntas sobre alcance, limitaciones y cumplimiento de objetivos

#### 15. ¿Cuáles son las principales limitaciones del proyecto?
1. **Cifra negra (subregistro en SIDPOL):** Solo mide denuncias formalizadas ante la PNP; un distrito con `0` denuncias puede esconder victimización no reportada por temor o falta de comisarías cercanas.
2. **Enmascaramiento en SUNAT (`RUC 10*`) y corte único:** En el Padrón Reducido público, el `99.96%` de personas naturales (bodegas, pequeños negocios unipersonales) trae el UBIGEO oculto (`'-'`), por lo que la densidad comercial se mide con personas jurídicas `RUC 20*` (`877,991` empresas) sobre población fija `2025`.
3. **Cortes parciales en `2026*` y ausencia de RENAMU `2026`:** SIDPOL llega hasta marzo (`m3`), MEF hasta octubre (`m10`) y no hay censo RENAMU `2026`, impidiendo usar `2026` como cierre anual comparable con `2022–2025`.
4. **Cobertura de encuestas y fuentes macro:** **ENAPRES** y **ENAHO** no tienen representatividad estadística en los `1,892` distritos (solo departamental/urbano); no existe **PBI distrital** oficial en INEI; y el último **Mapa de Pobreza Distrital** es de **2018** (Censo 2017).
5. **Falta de capacidad policial pública (PNP post-2017) y sesgo provincial en MEF:** RENAMU mide capacidad estrictamente *municipal* (serenos, patrullas operativas y cámaras activas), ya que el **Censo Nacional de Comisarías PNP** solo cuenta con edición pública hasta **2017** y hoy se releva internamente en el **Mininter**; además, las municipalidades provinciales (`es_capital_provincial`, `XXYY01`) concentran gasto metropolitano en un solo UBIGEO.
6. **Sensibilidad en distritos pequeños y caso `160405`:** En distritos `< 20,000` hab., pocos casos elevan bruscamente la tasa x100k; además, `Santa Rosa de Loreto` (`160405`) queda en `Requiere Revision` por población `NULL` 2022–2024 y sin RENAMU.
7. **Alcance descriptivo–diagnóstico (no causal):** Las asociaciones halladas (ej. `rho = 0.7048` en volúmenes y `rho = 0.3206` en tasas per cápita con SUNAT, o el contraste Sur vs. Norte) describen brechas y patrones reales, sin demostrar causalidad econométrica.

#### 16. ¿Los datos recopilados son suficientes para cumplir el objetivo planteado?
- **Sí son suficientes para el objetivo del Módulo I (diagnóstico territorial, presupuestal y operativo municipal):** Cubren el **100% del universo oficial (`1,892` distritos)** en ventana completa `2022–2025` (+ alerta `2026*`) con datos reales oficiales: denuncias específicas por `Extorsión` (SIDPOL), ejecución real PP `0030` (MEF con cuadre `S/ 0.00`), serenos, patrullas operativas y cámaras activas municipales (RENAMU), población (INEI) y tejido empresarial `RUC 20*` (SUNAT). Eso basta para identificar con precisión qué distritos tienen alta exposición y distinguir si su problema es **subejecución**, **bajo presupuesto por habitante**, **déficit operativo municipal** o **gestión**.
- **Dónde requieren complemento en etapas posteriores:** No alcanzan por sí solos para medir la victimización no denunciada por distrito (cifra negra) ni la dotación actual de comisarías PNP (cuyo censo público solo llega a 2017 al haberse vuelto interno en Mininter).

#### 17. ¿Cuál es el objetivo del proyecto, se cumplió o qué faltaría?
- **Objetivo general:** Elaborar y validar, hasta la semana 15 del curso, un monitor analítico interactivo de riesgo extorsivo que integre denuncias policiales (SIDPOL), población y **capacidad operativa estrictamente municipal** (INEI Población y RENAMU: serenos, patrullas operativas y cámaras activas `×100k hab.`), gasto municipal en seguridad (MEF - PP 0030) y densidad de comercios (SUNAT), para identificar distritos con desbalance crítico entre exposición delictiva e inversión/capacidad municipal y orientar la asignación presupuestal y operativa.
- **Estado de cumplimiento:** **Sí se cumplió en sus cuatro objetivos específicos (`OE1`–`OE4`)**: se auditaron `59.55 GB` crudos reales (`OE1`), se limpiaron y validaron `0` UBIGEOs huérfanos y cuadre MEF `S/ 0.00` (`OE2`), se construyó la base relacional `monitor_extorsion.duckdb` con `56` columnas en el mart y respaldo ZIP verificado `VERIFICADA` (`OE3`), y se desarrolló el PMV web interactivo compilado en Astro con mapa poligonal distrital en los 25 departamentos, métricas operativas municipales `×100k hab.`, diagnóstico gerencial, evolución anual interactiva, informe, presentación y 8 CSV descargables (`OE4`).
- **Qué faltaría para el cierre completo:**
  - *Cierre académico inmediato (Semanas 14–16):* insertar las capturas visuales de `npm run preview` en la Sección 5.3 de este informe, publicar el repositorio en **GitHub Pages** y recoger validación de usabilidad con un perfil municipal / CODISEC.
  - *Proyección técnica (Fase II):* gestionar acceso interinstitucional con el Mininter a sus registros internos de comisarías PNP (actualizados post-2017) y añadir ENAPRES solo como contexto departamental de cifra negra.

#### 18. ¿Por qué no usaron `pandas` para todo el procesamiento de datos, como suele hacerse en Ciencia de Datos?
En realidad **sí usamos `pandas`, pero en una arquitectura híbrida** donde cada herramienta trabaja en lo que mejor resuelve:
- **Por qué NO usamos `pandas` en la limpieza cruda (`59.55 GB`):** `pandas` opera **100% en memoria RAM**. Solo `2025-Gasto-Mensual.csv` pesa `~10 GB` (`11.44M` filas × `63` cols), y al convertir textos a objetos Python un `DataFrame` puede requerir 2×–4× su tamaño en RAM (`20–40 GB`), provocando `MemoryError` en una PC de `8–16 GB`. Además, `pd.read_csv()` suele perder ceros iniciales en UBIGEO (`010101` → `10101`) o fallar con códigos mixtos como `TIPO_RECURSO = "H"`. Por eso **DuckDB** (`src/02_etl_duckdb.py`) procesó esas fuentes *out-of-core* con límite de `4 GB` de RAM, leyendo todo como texto (`all_varchar=true`), aplicando `LPAD(..., 6, '0')` y reduciendo `59.55 GB` a `4.01 MiB` (`4.21 MB`).
- **Dónde SÍ usamos `pandas`:** Para los Excel pequeños en `01_inspect_sources.py` / `02_etl_duckdb.py` (`SIDPOL` de `27.77 MB` y Población INEI de `0.20 MB`), y sobre todo para todo el **EDA, estadísticos IQR, gráficos (`matplotlib`/`seaborn`) y modelo de percentiles** en `05_descriptive_eda.py` y `06_risk_gap_model.py`, leyendo el archivo limpio `mart_monitor_extorsion.parquet` (`9,460` filas, `695.33 KB`).

#### 19. ¿Cómo asigna la web cada categoría de “Diagnóstico gerencial” (*Baja ejecución*, *Falta presupuesto*, *Operativo / políticas*, etc.)?
La columna **Diagnóstico gerencial** (`getManagerialDiagnosis()` en `web/src/scripts/monitor.ts`) aplica cinco reglas excluyentes en orden estricto sobre los datos reales de cada distrito y año:
1. **`Control preventivo`:** Distritos con baja exposición formal (`< 10` denuncias y, en 2025, `indice_exposicion_riesgo < 50`, o en otros años tasa debajo de la mediana urbana).
2. **`Sin presupuesto PP 0030 (S/ 0)`:** Registra exposición delictiva pero no asignó partida al PP 0030 (`pim_pp0030 <= 0`).
3. **`Problema de ejecución (<85% PIM)`** *(umbral `<65%` en corte parcial octubre `2026*`)*: Sí tuvo presupuesto asignado (`PIM > 0`), pero dejó sin gastar más del `15%` (ej. Trujillo `76.35%`, La Esperanza `83.41%`, Túpac Amaru Inca `57.80%`). El cuello de botella es gestión administrativa/licitaciones, no falta de fondos.
4. **`Falta presupuesto (bajo S/ / hab.)`:** Cumple con ejecutar (`>= 85%`), pero su gasto devengado por vecino queda debajo de la **mediana urbana del año** (`S/ 38.19 / hab.` en `2025`; ej. Comas `S/ 34.81`, Tumbes distrito `S/ 37.22`, Huaral `S/ 16.65`, Paiján `S/ 20.08`).
5. **`Problema operativo / políticas`:** Supera ambos filtros financieros (`>= 85%` ejecutado y `devengado/hab >= mediana urbana`), pero mantiene alta extorsión (ej. Cercado de Lima `S/ 258.68/hab.`, Sullana `S/ 46.17/hab.`). Señala que más presupuesto municipal de serenazgo no basta por sí solo: exige **inteligencia policial PNP, Fiscalía y coordinación operativa**.

#### 20. ¿Por qué importa el `% del PIM destinado a PP 0030` y quién define cuánto presupuesto tiene un distrito en PP 0030 (Gobierno Central o el propio distrito)?
- **Quién define la cantidad cada año (esquema mixto con autonomía municipal):**
  - El **Gobierno Central (MININTER + MEF)** diseña la estructura técnica del Programa Presupuestal `0030` (qué productos están permitidos: patrullaje municipal, videovigilancia, juntas vecinales), fiscaliza su cumplimiento bajo Presupuesto por Resultados y puede transferir **recursos o incentivos condicionados** por metas o emergencias.
  - La **propia Municipalidad (Alcaldía y Concejo Municipal)** tiene autonomía para decidir cuánto destina de sus **recursos propios (tributos/RDR), FONCOMUN o Canon** al PP `0030`, tanto al aprobar su **PIA** inicial antes del 1 de enero como durante el año mediante modificaciones presupuestales (**PIM**). El MEF no impone un porcentaje fijo sobre los ingresos propios de cada municipalidad.
- **Por qué medir `% PP 0030 sobre el PIM Total` revela decisiones políticas clave:** En los `295` distritos urbanos en `2025`, la mediana destinada a Seguridad Ciudadana es **`4.39%` del PIM municipal total** (`6.03%` en el agregado urbano; `0.80%` en la mediana de todos los `1,892` distritos, `4.09%` ponderado nacional). Este ratio permite detectar municipios con amplio presupuesto general que asignan muy poco a seguridad: por ejemplo, **Huaral** (`229` denuncias, `PIM total = S/ 125.99M`) solo asigna **`1.56%`** al PP 0030 (`S/ 16.65/hab.`), **Huacho** (`192` denuncias) asigna **`2.73%`** de `S/ 104.12M`, y **Tumbes distrito** (`383` denuncias) asigna **`3.87%`** de `S/ 121.90M`. Esto sustenta ante el CODISEC la posibilidad real de reasignar recursos internos dentro del presupuesto municipal.

#### 21. ¿Se puede visualizar la estacionalidad mensual de las denuncias y del gasto PP 0030 entre años?
- **Sí:** `src/02_etl_duckdb.py` genera la tabla `estacionalidad_mensual_dpto` (`1,450` filas = `25` departamentos × `58` meses efectivos en `2022–2026*`) —validada en Fase 3 con `0` diferencia frente al mart anual— y `src/07_export_web_data.py` la exporta en `resumen_monitor.json` (`monthly_national` y `monthly_by_dpto`) para alimentar el gráfico interactivo `#chart-monthly`.
- **Cómo se trata cada fuente mensualmente:** En **SIDPOL** se consolidan denuncias mes a mes (`MES 1..12`, con corte en marzo para `2026*`), mientras que en **MEF** la ejecución mensual (**Devengado PP 0030**) se obtiene directamente de `MES_EJE 1..12` (con corte en octubre para `2026*`), manteniendo PIA/PIM a nivel anual (`MES_EJE = 0`) y preservando `NULL` en los meses posteriores al corte de `2026*` para no graficar caídas artificiales en cero.






