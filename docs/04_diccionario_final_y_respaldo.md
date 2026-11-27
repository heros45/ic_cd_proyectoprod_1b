# Diccionario Final desde Base de Datos, Dataset Analítico v1 y Respaldo (Fase 4)

- **Proyecto:** Monitor Cívico de Riesgo Extorsivo
- **Fecha de generación:** 2026-11-27T12:49:23
- **Motor de almacenamiento:** DuckDB (`data/clean/monitor_extorsion.duckdb`) + Parquet ZSTD + CSV analítico (`v1`)

## 1. Inventario de Tablas en `monitor_extorsion.duckdb`

| Tabla | Filas | Columnas | Rol en el modelo relacional |
| --- | --- | --- | --- |
| dim_ubigeo | 1,892 | 9 | Dimensión maestra territorial |
| poblacion_distrital | 9,460 | 4 | Tabla normalizada por fuente |
| mef_gasto_distrital | 9,456 | 17 | Tabla normalizada por fuente |
| sidpol_extorsion_distrital | 8,090 | 9 | Tabla normalizada por fuente |
| sunat_contribuyentes_distrital | 1,891 | 5 | Tabla normalizada por fuente |
| renamu_seguridad_distrital | 7,547 | 20 | Tabla normalizada por fuente |
| mart_monitor_extorsion | 9,460 | 56 | Tabla analítica integrada (panel 1,892 × 5 años) |
| estacionalidad_mensual_dpto | 1,450 | 7 | Serie mensual departamental (25 dptos. × meses 2022–2026*) |
| distritos_priorizados_riesgo | 1,892 | 30 | Modelo de priorización y brecha riesgo–capacidad (2025) |

## 2. Diccionario de Datos Final — `mart_monitor_extorsion` (y `monitor_extorsion_analitico_v1.csv`)

| # | Columna | Tipo DuckDB | Descripción funcional |
| --- | --- | --- | --- |
| 1 | ubigeo | VARCHAR | Código geográfico distrital INEI de 6 dígitos con ceros a la izquierda (CHAR(6)) |
| 2 | anio | INTEGER | Año calendario de referencia (2022–2026; 2026 es año parcial) |
| 3 | es_anio_parcial | BOOLEAN | Bandera booleana TRUE cuando el año está incompleto (2026) |
| 4 | departamento_ubigeo | VARCHAR | Código de departamento de 2 dígitos (primeros 2 caracteres de ubigeo) |
| 5 | provincia_ubigeo | VARCHAR | Código de provincia de 2 dígitos (posiciones 3–4 de ubigeo) |
| 6 | es_capital_provincial | BOOLEAN | Bandera booleana TRUE cuando el distrito es sede de municipalidad provincial (distrito_ubigeo = '01' o tipo_municipalidad = 1) |
| 7 | departamento_nombre | VARCHAR | Nombre oficial del departamento según INEI |
| 8 | provincia_nombre | VARCHAR | Nombre oficial de la provincia según INEI |
| 9 | distrito_nombre | VARCHAR | Nombre oficial del distrito limpio (sin marcadores de notas al pie) |
| 10 | poblacion | BIGINT | Población total proyectada al 30 de junio por el INEI (NULL antes de creación legal) |
| 11 | nota_creacion_inei | VARCHAR | Nota oficial del INEI cuando el distrito fue creado posteriormente |
| 12 | denuncias_extorsion | BIGINT | Número de denuncias policiales por modalidad Extorsión (SIDPOL Temp5.2) |
| 13 | meses_con_denuncia_extorsion | INTEGER | Cantidad de meses con al menos una denuncia de extorsión en el año |
| 14 | denuncias_totales_temp5_2 | BIGINT | Total de denuncias del distrito en SIDPOL Temp5.2 (todas las modalidades) |
| 15 | mes_corte_sidpol | INTEGER | Último mes reportado en SIDPOL para ese año (12 en 2022–2025; 3 en 2026) |
| 16 | dist_emergencia_sidpol | INTEGER | Indicador distrital de estado de emergencia registrado en SIDPOL (0/1) |
| 17 | tiene_registro_sidpol | BOOLEAN | TRUE si el distrito registró al menos una fila en SIDPOL Temp5.2 ese año |
| 18 | tiene_registro_mef_gl | BOOLEAN | TRUE si el distrito tiene ejecución presupuestal como Gobierno Local en MEF |
| 19 | tiene_pp0030_mef | BOOLEAN | TRUE si el distrito registró partidas en el Programa Presupuestal 0030 |
| 20 | mes_corte_mef | INTEGER | Último mes de ejecución reportado en MEF (12 en 2022–2025; 10 en 2026) |
| 21 | pia_total_gl | DOUBLE | Presupuesto Institucional de Apertura total del Gobierno Local (S/) |
| 22 | pim_total_gl | DOUBLE | Presupuesto Institucional Modificado total del Gobierno Local (S/) |
| 23 | devengado_total_gl | DOUBLE | Gasto devengado total del Gobierno Local (S/) |
| 24 | pia_pp0030 | DOUBLE | Presupuesto Institucional de Apertura en PP 0030 Seguridad Ciudadana (S/) |
| 25 | pim_pp0030 | DOUBLE | Presupuesto Institucional Modificado en PP 0030 Seguridad Ciudadana (S/) |
| 26 | certificado_pp0030 | DOUBLE | Monto certificado en PP 0030 (S/) |
| 27 | devengado_pp0030 | DOUBLE | Gasto devengado en PP 0030 Seguridad Ciudadana (S/) |
| 28 | girado_pp0030 | DOUBLE | Monto girado en PP 0030 (S/) |
| 29 | pct_ejecucion_pp0030 | DOUBLE | Avance de ejecución presupuestal PP 0030 = 100 * devengado_pp0030 / pim_pp0030 |
| 30 | pct_pim_pp0030_sobre_total | DOUBLE | Peso del PP 0030 sobre el presupuesto total del distrito (%) |
| 31 | tiene_registro_renamu | BOOLEAN | TRUE si existe encuesta RENAMU (disponible 2022–2025; FALSE en 2026) |
| 32 | tipo_municipalidad | INTEGER | Tipo de municipalidad RENAMU (1=Provincial, 2=Distrital) |
| 33 | vfi_renamu | INTEGER | Indicador de municipalidad informante en RENAMU |
| 34 | tiene_serenazgo | INTEGER | Indicador de servicio de serenazgo activo al 31 de marzo (1=Sí, 0=No) |
| 35 | serenos_total | BIGINT | Total de efectivos de serenazgo municipales (RENAMU) |
| 36 | autos_camionetas_operativos | BIGINT | Autos y camionetas de serenazgo operativos |
| 37 | motos_operativas | BIGINT | Motocicletas de serenazgo operativas |
| 38 | camaras_total | BIGINT | Total de cámaras de videovigilancia municipales |
| 39 | camaras_operativas | BIGINT | Cámaras de videovigilancia operativas |
| 40 | camaras_inoperativas | BIGINT | Cámaras de videovigilancia inoperativas |
| 41 | centrales_video_operativas | BIGINT | Centrales de control de videovigilancia operativas |
| 42 | patrullas_operativas | BIGINT | Total de patrullas operativas municipales (autos/camionetas + motos operativas, RENAMU) |
| 43 | patrullaje_integrado_pnp | INTEGER | Indicador homologado de patrullaje integrado Serenazgo–PNP (1=Sí, 0=No) |
| 44 | tiene_codisec | INTEGER | Indicador de Comité Distrital/Provincial de Seguridad Ciudadana conformado |
| 45 | tiene_plan_seguridad | INTEGER | Indicador de Plan de Seguridad Ciudadana formulado |
| 46 | sunat_ruc_activos_habidos_ubigeo | BIGINT | Contribuyentes SUNAT ACTIVO+HABIDO con UBIGEO válido (corte 23/11/2026) |
| 47 | sunat_empresas_juridicas_20 | HUGEINT | Empresas jurídicas SUNAT (RUC 20*) activas y habidas (corte 23/11/2026) |
| 48 | tasa_extorsion_x100k | DOUBLE | Denuncias de extorsión por cada 100,000 habitantes |
| 49 | pim_pp0030_per_capita | DOUBLE | Presupuesto modificado PP 0030 por habitante (S/ / hab) |
| 50 | devengado_pp0030_per_capita | DOUBLE | Gasto devengado PP 0030 por habitante (S/ / hab) |
| 51 | serenos_x10k_hab | DOUBLE | Efectivos de serenazgo por cada 10,000 habitantes (2022–2025) |
| 52 | camaras_op_x10k_hab | DOUBLE | Cámaras de videovigilancia operativas por cada 10,000 habitantes (2022–2025) |
| 53 | serenos_x100k_hab | DOUBLE | Efectivos de serenazgo municipales por cada 100,000 habitantes (2022–2025) |
| 54 | patrullas_op_x100k_hab | DOUBLE | Patrullas municipales operativas (autos + motos) por cada 100,000 habitantes (2022–2025) |
| 55 | camaras_op_x100k_hab | DOUBLE | Cámaras de videovigilancia activas por cada 100,000 habitantes (2022–2025) |
| 56 | empresas_juridicas_x1k_hab | DOUBLE | Empresas jurídicas (RUC 20*) por cada 1,000 habitantes |

## 3. Ficha de Preparación del Dataset Analítico v1

| Elemento | Especificación verificada |
| --- | --- |
| Archivo exportado | `data/clean/monitor_extorsion_analitico_v1.csv` (2,487.53 KB, UTF-8-SIG con BOM verificado) |
| Unidad de análisis | Distrito del Perú (`ubigeo CHAR(6)`) por año calendario (`anio`) |
| Granularidad y cardinalidad | 9,460 filas = 1,892 distritos × 5 años (`2022–2026`), 0 duplicados |
| Control de `JOIN` | Left joins desde grilla maestra `dim_ubigeo × anios`; conteo validado (= 9,460) |
| Tratamiento de año parcial | `2026` marcado con `es_anio_parcial = TRUE` (MEF mes 10, SIDPOL mes 3, RENAMU `NULL`) |

## 4. Respaldo Versionado y Prueba de Recuperación

| Parámetro de respaldo | Resultado |
| --- | --- |
| Archivo ZIP de respaldo | `data/clean/backups/monitor_extorsion_respaldo_v1.zip` (3.77 MB, 18 archivos) |
| Integridad de conteos post-recuperación | Idéntica en las 9 tablas |
| Integridad monetaria post-recuperación | Idéntica en PIM y Devengado PP 0030 |
| Llaves huérfanas (`mart` vs `dim_ubigeo`) | 0 |
| Estado final de recuperación | **VERIFICADA** |
