# Registro Paso a Paso y Justificación de Limpieza de Datos (Fase 2)

- **Proyecto:** Monitor Cívico de Riesgo Extorsivo
- **Fecha de ejecución ETL:** 2026-11-27T11:54:40
- **Motor y arquitectura:** DuckDB 2.0.1 (procesamiento out-of-core con límite de 4 GB RAM) + Python / pandas / openpyxl
- **Base de datos limpia:** `data/clean/monitor_extorsion.duckdb` y archivos `.parquet` (compresión ZSTD)

## 1. Decisiones Metodológicas Globales y Su Justificación

1. **Llave territorial canónica (`ubigeo CHAR(6)`):** Todas las fuentes se estandarizaron al código UBIGEO distrital oficial del INEI de 6 dígitos conservando los ceros a la izquierda (`CHAR(6)`). Esto evita que departamentos con códigos `01`–`09` (Amazonas a Huancavelica) pierdan el cero inicial al convertirse a entero, lo que rompería los cruces entre fuentes.
2. **Ventana temporal `2022–2026` con etiqueta explícita de año parcial para `2026`:** Se retuvo el rango completo 2022–2026 porque permite analizar la tendencia pre-ola extorsiva (2022–2023), la escalada (2024–2025) y el avance más reciente (`2026`). Dado que `2026` está incompleto en corte de captura (MEF hasta mes 10, SIDPOL hasta mes 3 y sin encuesta RENAMU 2026), se incorpora la columna booleana `es_anio_parcial` y los meses de corte (`mes_corte_mef`, `mes_corte_sidpol`) para impedir comparaciones sesgadas de acumulados anuales contra años cerrados.
3. **Tratamiento de `NULL` vs. `0`:** Cuando una municipalidad no reportó gasto en el Programa Presupuestal `0030` o un distrito no registró denuncias de extorsión en SIDPOL durante un año existente, el valor se imputa como `0` (ausencia de ejecución o cero denuncias registradas, acompañado de banderas `tiene_pp0030_mef` / `tiene_registro_sidpol`). En contraste, cuando un distrito aún no había sido creado legalmente (sin población oficial INEI) o cuando una encuesta anual aún no existe (RENAMU 2026), los valores permanecen como `NULL` para no distorsionar tasas per cápita ni confundir "dato no disponible" con "cero capacidad operativa".

## 2. Paso 1 — Catálogo Maestro de UBIGEO y Población Proyectada (INEI)

- **Fuente:** `6894980-peru-poblacion-total-proyectada-al-30-de-junio-de-cada-ano-segun-departamento-provincia-y-distrito-2018-2026.xlsx` (2,145 filas totales en hoja Excel).
- **Reglas aplicadas:**
  1. Eliminación de 31 filas no tabulares (títulos institucionales filas 1–6 y notas legales al pie sobre leyes de creación distrital).
  2. Separación de 222 filas agregadas (`000000` nacional, 25 departamentos `XX0000` y 196 provincias `XXYY00`), rescatando los nombres oficiales de departamento y provincia antes de descartarlas para evitar doble conteo poblacional.
  3. Conversión explícita de `UBIGEO` a `CHAR(6)` (corrigiendo el caso de `160405` Santa Rosa de Loreto, que venía almacenado como entero en Excel).
  4. Limpieza mediante expresión regular de 41 nombres de distrito que incluían marcadores de nota al pie (ej. `AHUAYRO 15/` -> `AHUAYRO`, `ALTO TRUJILLO 18/` -> `ALTO TRUJILLO`).
  5. Conversión de población `2022–2026` a formato largo `(ubigeo, anio)`: se conservaron **1,892 distritos** (9,460 filas distrito-año). En celdas con texto explicativo de creación reciente se asignó `NULL` en `poblacion` y se preservó el motivo en `nota_creacion_inei`:
     - `130112` (ALTO TRUJILLO, 2022): `Distrito creado en 2022`
     - `160405` (SANTA ROSA DE LORETO, 2022): `Distrito creado en 2025`
     - `160405` (SANTA ROSA DE LORETO, 2023): `Distrito creado en 2025`
     - `160405` (SANTA ROSA DE LORETO, 2024): `Distrito creado en 2025`
- **Justificación:** Usar el padrón de población del INEI como `dim_ubigeo` garantiza un universo oficial único de 1,892 distritos y evita sesgos al calcular tasas por cada 100,000 habitantes o gasto per cápita (evitando divisiones por cero en distritos recién creados).

## 3. Paso 2 — Presupuesto y Ejecución de Gasto Público (MEF)

- **Fuentes:** Los 5 archivos CSV individuales (`2022-Gasto.csv` a `2026-Gasto-Mensual.csv`), procesados out-of-core con DuckDB (`all_varchar=true` + `TRY_CAST` para tolerar códigos alfanuméricos como `TIPO_RECURSO='H'`).
- **Decisión crítica sobre fuente canónica:** En la Fase 1 se comprobó que `comparativo_gastos_2022_2026.csv` coincide al céntimo con los individuales entre 2022 y 2025, pero **repite erróneamente los montos de 2025 en las columnas `*_2026`**. Por ello se descartó el comparativo como fuente ETL y se procesaron los 5 archivos individuales.
- **Reglas aplicadas:**
  1. Filtro `NIVEL_GOBIERNO = 'M'` (Gobiernos Locales), descartando Gobierno Nacional (`E`) y Gobiernos Regionales (`R`) porque el objeto del estudio son municipalidades distritales/provinciales.
  2. Construcción de `ubigeo = LPAD(DEPARTAMENTO_EJECUTORA,2,'0') || LPAD(PROVINCIA_EJECUTORA,2,'0') || LPAD(DISTRITO_EJECUTORA,2,'0')`.
  3. Agregación por `(ubigeo, anio)` calculando tanto el presupuesto total municipal (`*_total_gl`) como el del **Programa Presupuestal `0030` (Reducción de delitos y faltas que afectan la seguridad ciudadana)** (`*_pp0030`).
  4. Manejo de filas mensuales negativas: los registros individuales con `MONTO_PIM < 0` o `MONTO_DEVENGADO < 0` (entre 570 y 1,763 filas por año) corresponden a rebajas presupuestales y extornos contables propios del SIAF, por lo que **no se eliminan** antes de sumar; se integran en la suma anual donde deben netearse para cuadrar con la ejecución oficial.
  5. **Bandera de capital provincial (`es_capital_provincial`):** En el clasificador MEF (`NIVEL_GOBIERNO = 'M'`), las municipalidades provinciales concentran presupuestos de alcance provincial o metropolitano bajo el código distrital `XXYY01` (respaldado además con `tipo_municipalidad = 1` de RENAMU), lo que eleva el gasto per cápita aparente de distritos capitales (ej. Lima Cercado `150101`). Se expone esta bandera booleana en `dim_ubigeo` y `mart_monitor_extorsion` para análisis diferenciado.

| Año | Filas crudas | Descartadas (E/R) | Retenidas GL ('M') | Filas GL+PP0030 | Distritos PP0030 | PIM crudo PP0030 (S/) | PIM limpio PP0030 (S/) | Dev crudo PP0030 (S/) | Dev limpio PP0030 (S/) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | 10,541,598 | 4,826,801 | 5,714,797 | 207,867 | 1,751 | 1,525,851,696.00 | 1,525,851,696.00 | 1,263,379,589.74 | 1,263,379,589.74 |
| 2023 | 10,741,794 | 4,899,891 | 5,841,903 | 217,243 | 1,788 | 1,741,530,408.00 | 1,741,530,408.00 | 1,467,282,203.21 | 1,467,282,203.21 |
| 2024 | 11,191,966 | 5,123,612 | 6,068,354 | 247,514 | 1,828 | 2,051,842,116.00 | 2,051,842,116.00 | 1,820,948,382.04 | 1,820,948,382.04 |
| 2025 | 11,440,287 | 5,334,164 | 6,106,123 | 255,475 | 1,834 | 2,191,637,681.00 | 2,191,637,681.00 | 2,013,206,522.09 | 2,013,206,522.09 |
| 2026 | 9,404,291 | 4,397,143 | 5,007,148 | 202,525 | 1,841 | 2,389,131,152.00 | 2,389,131,152.00 | 1,716,812,791.77 | 1,716,812,791.77 |

- **Huérfanos UBIGEO frente a `dim_ubigeo`:** `0` (cobertura territorial 100% compatible).

## 4. Paso 3 — Denuncias Policiales por Extorsión (SIDPOL)

- **Fuente:** `SIDPOL_Peru_2018_2026.xlsx [Temp5.2]` (251,447 filas agregadas por mes, distrito y modalidad).
- **Justificación de selección de hoja:** Se eligió `Temp5.2` porque es la única hoja con desagregación **distrital (`UBIGEO_HECHO`)** y serie uniforme **2022–2026** que aísla la modalidad `Extorsión` (`Temp2`–`Temp4` son departamentales; `Temp6`/`Temp7` solo cubren 2025 y ene–mar 2026).
- **Reglas aplicadas:**
  1. Estandarización de `UBIGEO_HECHO` a 6 dígitos con ceros a la izquierda: se corrigieron **92,704 registros** de 5 dígitos (departamentos 01–09).
  2. Filtro temporal `ANIO BETWEEN 2022 AND 2026`: se descartaron **106,654 filas** de 2018–2021, reteniendo 144,793 filas.
  3. Cálculo auxiliar del total de delitos reportados en `Temp5.2` por distrito-año y posterior filtro `P_MODALIDADES = 'Extorsión'`, descartando **131,631 filas** de otras modalidades (Hurto, Robo, Estafa, Otros) y reteniendo **13,162 filas mensuales de extorsión**, consolidadas en **8,090 pares `(ubigeo, anio)`**.
  4. Huérfanos frente a `dim_ubigeo`: **0**.

| Año | Distritos con reporte en Temp5.2 | Total denuncias Extorsión | Mes de corte |
| --- | --- | --- | --- |
| 2022 | 1,686 | 16,350 | 12 |
| 2023 | 1,707 | 22,681 | 12 |
| 2024 | 1,703 | 22,370 | 12 |
| 2025 | 1,684 | 26,769 | 12 |
| 2026 | 1,310 | 3,891 | 3 |

## 5. Paso 4 — Tejido Empresarial Formal (SUNAT Padrón Reducido RUC)

- **Fuente:** `padron_reducido_ruc.txt` (18,544,701 registros, `CP1252`, separador `|`, corte único 23/11/2026).
- **Naturaleza temporal (corte transversal único):** El Padrón Reducido de SUNAT **no es una serie histórica anual** (solo publica la fotografía vigente más reciente). Por ello, `sunat_empresas_juridicas_20` se replica como atributo estructural por UBIGEO y `empresas_juridicas_x1k_hab` se calcula contra la **población fija de referencia 2025** (`p25.poblacion`) en `mart_monitor_extorsion`, evitando fluctuaciones ficticias año a año derivadas únicamente de cambios en el denominador poblacional.
- **Reglas aplicadas:**
  1. Lectura out-of-core con `quote=''`, `escape=''` y `null_padding=true` para absorber el `|` final de cada línea y evitar fallos por comillas dentro de razones sociales.
  2. Filtro de actividad económica vigente (`ESTADO = 'ACTIVO'` y `CONDICIÓN = 'HABIDO'`): se descartaron **5,294,522 registros** inactivos/baja/no habidos, reteniendo 13,250,179.
  3. Filtro de `UBIGEO` válido de 6 dígitos numéricos: se descartaron **12,365,506 registros** (principalmente `UBIGEO = '-'`), reteniendo **884,673 contribuyentes**.
  4. Validación contra `dim_ubigeo`: se excluyeron **5 códigos UBIGEO obsoletos/no vigentes** que sumaban **42 RUC**, resultando en **884,631 contribuyentes** distribuidos en **1,891 distritos**.
- **Justificación metodológica de la limitación:** El 99.96% de las Personas Naturales (`RUC 10*`) figuran con `UBIGEO = '-'` en el Padrón Reducido público de SUNAT por protección de datos personales; en cambio, el 99.997% de las **Personas Jurídicas (`RUC 20*`, 877,991 empresas limpias)** sí reportan domicilio distrital válido. Por ello, el indicador analítico principal de exposición comercial formal en el dashboard será `sunat_empresas_juridicas_20` (empresas `RUC 20*` por cada 1,000 habitantes 2025), documentando explícitamente que el sector unipersonal/informal no queda capturado por esta fuente.

## 6. Paso 5 — Capacidad Operativa Municipal en Seguridad Ciudadana (INEI RENAMU)

- **Fuentes:** 4 archivos CSV anuales (`2022–2025`), homologados mediante los diccionarios oficiales F01 en PDF de cada año.
- **Reglas aplicadas y homologación:**
  1. Extracción uniforme de las preguntas `P69_2*` (servicio y efectivos de serenazgo al 31 de marzo de cada año), `P70A_1_*` (autos/camionetas), `P70A_2_*` (motocicletas), `P70A_7_*` (cámaras de videovigilancia totales, operativas e inoperativas), `P70A_10_2` (centrales operativas), `P75` (conformación de CODISEC) y `P77_1..4` (Plan de Seguridad Ciudadana).
  2. Homologación de patrullaje integrado (`patrullaje_integrado_pnp`): en 2022 y 2023 existe la variable dicotómica directa `P72B` (`1=Sí`, `2=No`), la cual fue retirada en 2024–2025 manteniéndose `P72B_1` (número de sectores con patrullaje integrado PNP). Para garantizar continuidad temporal, en 2024–2025 se derivó `patrullaje_integrado_pnp = 1` cuando `vfi_renamu = 1` y `P72B_1 > 0`, y `0` cuando `vfi_renamu = 1` y la municipalidad tiene serenazgo (`P69_2='1'`) sin sectores integrados.
  3. **Control de informantes (`vfi_renamu`) y tratamiento de `0` vs. `NULL`:** Solo se imputa `0` en las preguntas condicionales vacías (sin serenazgo o sin equipamiento) cuando `vfi_renamu = 1` (municipalidad informante verificada); cuando `vfi_renamu <> 1` o es `NULL`, se preserva `NULL`. En **2026** (encuesta aún no levantada) todos los campos RENAMU permanecen en `NULL`.

| Año | Municipalidades | VFI ≠ 1 / NULL | Serenos NULL | Cámaras op. NULL | Huérfanos UBIGEO | Con Serenazgo | Total Serenos | Cámaras Operativas | Con CODISEC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | 1,874 | 0 | 0 | 0 | 0 | 1,198 | 34,548 | 12,182 | 1,679 |
| 2023 | 1,891 | 0 | 0 | 0 | 0 | 1,209 | 37,006 | 14,722 | 1,505 |
| 2024 | 1,891 | 0 | 0 | 0 | 0 | 1,244 | 39,591 | 16,491 | 1,758 |
| 2025 | 1,891 | 0 | 0 | 0 | 0 | 1,265 | 42,333 | 19,737 | 1,764 |

## 7. Paso 6 — Integración en Tabla Analítica (`mart_monitor_extorsion`) y Exportación

Se construyó un panel balanceado mediante producto cartesiano `dim_ubigeo (1,892) × años (2022–2026)` = **9,460 registros**, integrando mediante `LEFT JOIN` todas las fuentes limpias y derivando tasas comparables entre distritos de distinto tamaño poblacional (`tasa_extorsion_x100k`, `pim_pp0030_per_capita`, `devengado_pp0030_per_capita`, `serenos_x10k_hab`, `camaras_op_x10k_hab`, `serenos_x100k_hab`, `patrullas_op_x100k_hab`, `camaras_op_x100k_hab`, `empresas_juridicas_x1k_hab`). Adicionalmente se construyó `estacionalidad_mensual_dpto` (25 departamentos × meses `1..12` para `2022–2026*`) uniendo denuncias mensuales de SIDPOL y ejecución mensual de MEF (`MES_EJE 1..12`, preservando `NULL` fuera del mes de corte 2026).

| Tabla limpia (DuckDB & Parquet) | Filas | Archivo Parquet | Tamaño (KB) |
| --- | --- | --- | --- |
| dim_ubigeo | 1,892 | dim_ubigeo.parquet | 28.56 |
| poblacion_distrital | 9,460 | poblacion_distrital.parquet | 31.97 |
| mef_gasto_distrital | 9,456 | mef_gasto_distrital.parquet | 471.24 |
| sidpol_extorsion_distrital | 8,090 | sidpol_extorsion_distrital.parquet | 40.95 |
| sunat_contribuyentes_distrital | 1,891 | sunat_contribuyentes_distrital.parquet | 10.56 |
| renamu_seguridad_distrital | 7,547 | renamu_seguridad_distrital.parquet | 56.65 |
| mart_monitor_extorsion | 9,460 | mart_monitor_extorsion.parquet | 695.33 |
| estacionalidad_mensual_dpto | 1,450 | estacionalidad_mensual_dpto.parquet | 19.19 |

## 8. Balance de Reducción de Volumen (Datos Crudos vs. Base Limpia)

| Etapa / Artefacto | Tamaño exacto | Observación |
| --- | --- | --- |
| Fuentes crudas (`fuente_datos/`) | 55.46 GiB (59.55 GB) | Texto plano CSV/TXT sin compresión + Excel + diccionarios PDF (~53.3M filas MEF + 18.5M RUC SUNAT) |
| Base analítica `monitor_extorsion.duckdb` | 3.76 MiB (3.94 MB / 3,852.00 KB) | Base columnar DuckDB con tablas limpias indexadas y listas para SQL |
| Tabla final `mart_monitor_extorsion.parquet` | 695.33 KB (total 8 Parquet: 1.52 MiB) | 9,460 filas (1,892 distritos × 5 años) en formato binario columnar ZSTD |

**¿Por qué se pasa de 59.55 GB crudos a 3.76 MiB (`3.94 MB`) sin perder información del dominio?**

1. **Agregación de granularidad (de transacciones a panel distrito–año):** Los 5 CSV del MEF (`53.3 millones` de filas) detallan mes, ejecutora, meta, finalidad, fuente y específica de gasto; al consolidarse por `(ubigeo, anio)` para Gobiernos Locales se condensan en `9,456` filas manteniendo un cuadre monetario exacto de **S/ 0.00 de diferencia**. Igualmente, SUNAT pasa de `18.5 millones` de contribuyentes individuales a `1,891` conteos distritales.
2. **Descarte de duplicados redundantes y registros fuera del alcance:** `comparativo_gastos_2022_2026.csv` (`8.75 GB`) no se carga en la base final (solo sirvió para auditoría); se filtran `24.58 millones` de filas MEF de Gobierno Nacional (`E`) y Regional (`R`), contribuyentes SUNAT inactivos/sin UBIGEO, y registros SIDPOL de `2018–2021` o delitos distintos a extorsión.
3. **Selección de variables (proyección de columnas):** En MEF, cada una de las 53.3 millones de filas repite decenas de columnas de texto largo (nombres de programas, finalidades y clasificadores); en RENAMU se pasa de `1,388` columnas a `20` variables homologadas de Seguridad Ciudadana. Solo se conservan llaves e indicadores analíticos.
4. **Almacenamiento columnar comprimido vs. texto plano:** Los CSV/TXT originales repiten texto en UTF-8/CP1252 sin comprimir; DuckDB y Parquet (compresión ZSTD + diccionarios columnares) almacenan los datos en binario comprimido con una razón de compresión superior a **15,000:1**.
