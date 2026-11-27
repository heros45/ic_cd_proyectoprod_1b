# Reporte de Validación de Confiabilidad de Datos (Fase 3)

- **Proyecto:** Monitor Cívico de Riesgo Extorsivo
- **Fecha de validación:** 2026-11-27T12:49:15
- **Estado global de la suite:** **PASS** (tiempo de ejecución: 28.4 s)

## 1. Resumen Ejecutivo de Pruebas

| Suite de Validación | Estado | Criterio principal |
| --- | --- | --- |
| 1. Unicidad de llaves y duplicados lógicos | PASS | 0 duplicados, 0 nulos en PK, UBIGEO CHAR(6) válido |
| 2. Consistencia temporal | PASS | Rango 2022–2026; 2026 marcado `es_anio_parcial=TRUE`; RENAMU NULL en 2026 |
| 3. Cuadre monetario exacto (MEF crudo vs. Mart) | PASS | Diferencia máxima absoluta: S/ 0.00; 0 huérfanos |
| 4. Reglas de negocio, cobertura y paridad Parquet | PASS | 0 violaciones en reglas críticas; paridad exacta DuckDB–Parquet |

## 2. Unicidad de Llaves y Duplicados Lógicos

| Tabla | Llave primaria | Filas | Llaves distintas | Duplicados | Nulos en PK | Estado |
| --- | --- | --- | --- | --- | --- | --- |
| dim_ubigeo | ubigeo | 1,892 | 1,892 | 0 | 0 | PASS |
| poblacion_distrital | ubigeo, anio | 9,460 | 9,460 | 0 | 0 | PASS |
| mef_gasto_distrital | ubigeo, anio | 9,456 | 9,456 | 0 | 0 | PASS |
| sidpol_extorsion_distrital | ubigeo, anio | 8,090 | 8,090 | 0 | 0 | PASS |
| sunat_contribuyentes_distrital | ubigeo | 1,891 | 1,891 | 0 | 0 | PASS |
| renamu_seguridad_distrital | ubigeo, anio | 7,547 | 7,547 | 0 | 0 | PASS |
| mart_monitor_extorsion | ubigeo, anio | 9,460 | 9,460 | 0 | 0 | PASS |
| estacionalidad_mensual_dpto | departamento_ubigeo, anio, mes | 1,450 | 1,450 | 0 | 0 | PASS |

- **UBIGEOs con formato distinto a 6 dígitos numéricos:** `0`
- **Duplicados lógicos `(departamento, provincia, distrito)`:** `0`
- **Homónimos distritales legítimos entre distintas provincias:** `99` (desambiguados por `ubigeo CHAR(6)`).

## 3. Consistencia Temporal y Etiquetado de Año Parcial (2026)

- **Registros fuera de rango temporal:** `{'poblacion_distrital': 0, 'mef_gasto_distrital': 0, 'sidpol_extorsion_distrital': 0, 'renamu_seguridad_distrital': 0, 'mart_monitor_extorsion': 0, 'estacionalidad_mensual_dpto': 0}`
- **Errores en bandera `es_anio_parcial`:** `0`
- **Registros RENAMU no nulos en 2026:** `0`

| Año | Filas en Mart | es_anio_parcial=TRUE | Mes corte MEF | Mes corte SIDPOL | Filas con RENAMU |
| --- | --- | --- | --- | --- | --- |
| 2022 | 1,892 | 0 | 12 | 12 | 1,874 |
| 2023 | 1,892 | 0 | 12 | 12 | 1,891 |
| 2024 | 1,892 | 0 | 12 | 12 | 1,891 |
| 2025 | 1,892 | 0 | 12 | 12 | 1,891 |
| 2026 | 1,892 | 1,892 | 10 | 3 | 0 |

## 4. Cuadre Monetario Exacto: CSVs Crudos MEF vs. Tabla Final Integrada

Comparación directa entre la suma de los 5 archivos CSV crudos del MEF (`2022-Gasto.csv` a `2026-Gasto-Mensual.csv`, filtrados en `NIVEL_GOBIERNO='M'`) y la tabla analítica integrada `mart_monitor_extorsion` (verificando también `mef_gasto_distrital`):

| Año | PIM PP0030 Crudo (S/) | PIM PP0030 Mart (S/) | Diff PIM (S/) | Devengado PP0030 Crudo (S/) | Devengado PP0030 Mart (S/) | Diff Dev (S/) | Diff PIM GL Total (S/) | Diff Dev GL Total (S/) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | 1,525,851,696.00 | 1,525,851,696.00 | 0.00 | 1,263,379,589.74 | 1,263,379,589.74 | 0.00 | 0.00 | 0.00 |
| 2023 | 1,741,530,408.00 | 1,741,530,408.00 | 0.00 | 1,467,282,203.21 | 1,467,282,203.21 | 0.00 | 0.00 | 0.00 |
| 2024 | 2,051,842,116.00 | 2,051,842,116.00 | 0.00 | 1,820,948,382.04 | 1,820,948,382.04 | 0.00 | 0.00 | 0.00 |
| 2025 | 2,191,637,681.00 | 2,191,637,681.00 | 0.00 | 2,013,206,522.09 | 2,013,206,522.09 | 0.00 | 0.00 | 0.00 |
| 2026 | 2,389,131,152.00 | 2,389,131,152.00 | 0.00 | 1,716,812,791.77 | 1,716,812,791.77 | 0.00 | 0.00 | 0.00 |

- **Códigos UBIGEO huérfanos en tablas limpias frente a `dim_ubigeo`:** `{'poblacion_distrital': 0, 'mef_gasto_distrital': 0, 'sidpol_extorsion_distrital': 0, 'sunat_contribuyentes_distrital': 0, 'renamu_seguridad_distrital': 0}`
- *Nota de trazabilidad (Fase 2):* Únicamente SUNAT presentó 5 códigos UBIGEO históricos/obsoletos (`160109`, `160111`, `160114`, `160203`, `160204`) que sumaban 42 RUC sobre 884,673 (0.0047%), los cuales fueron excluidos y documentados antes de cargar `sunat_contribuyentes_distrital`.

### 4.1 Cuadre exacto de `estacionalidad_mensual_dpto` vs. `mart_monitor_extorsion`

| Año | Denuncias Mensual | Denuncias Mart | Diff Denuncias | Devengado Mensual (S/) | Devengado Mart (S/) | Diff Devengado (S/) |
| --- | --- | --- | --- | --- | --- | --- |
| 2022 | 16,350 | 16,350 | 0 | 1,263,379,589.74 | 1,263,379,589.74 | 0.00 |
| 2023 | 22,681 | 22,681 | 0 | 1,467,282,203.21 | 1,467,282,203.21 | 0.00 |
| 2024 | 22,370 | 22,370 | 0 | 1,820,948,382.04 | 1,820,948,382.04 | 0.00 |
| 2025 | 26,769 | 26,769 | 0 | 2,013,206,522.09 | 2,013,206,522.09 | 0.00 |
| 2026 | 3,891 | 3,891 | 0 | 1,716,812,791.77 | 1,716,812,791.77 | 0.00 |

## 5. Reglas de Negocio, Cobertura Territorial y Paridad DuckDB–Parquet

### 5.1 Reglas de negocio verificadas

| Regla | Violaciones | Estado |
| --- | --- | --- |
| devengado_pp0030 >= 0 | 0 | PASS |
| pim_pp0030 >= 0 | 0 | PASS |
| pia_pp0030 >= 0 | 0 | PASS |
| devengado_total_gl >= 0 | 0 | PASS |
| pim_total_gl >= 0 | 0 | PASS |
| poblacion > 0 (cuando no es NULL por creación distrital) | 0 | PASS |
| denuncias_extorsion >= 0 | 0 | PASS |
| denuncias_extorsion <= denuncias_totales_temp5_2 | 0 | PASS |
| serenos_total >= 0 (cuando existe RENAMU) | 0 | PASS |
| camaras_operativas >= 0 (cuando existe RENAMU) | 0 | PASS |
| patrullas_operativas >= 0 (cuando existe RENAMU) | 0 | PASS |
| autos_camionetas_operativos >= 0 (cuando existe RENAMU) | 0 | PASS |
| motos_operativas >= 0 (cuando existe RENAMU) | 0 | PASS |

### 5.2 Alertas informativas del dominio (sin fallo crítico)

- Casos con `devengado_pp0030 > pim_pp0030`: **0**
- Casos RENAMU con `camaras_operativas > camaras_total`: **0**
- Casos RENAMU con `autos_camionetas_operativos > autos_camionetas_total`: **0**
- Casos RENAMU con `motos_operativas > motos_total`: **0**
- Celdas con `poblacion IS NULL` (distritos creados después del año de referencia, 0 errores): **4**
  - `130112` (ALTO TRUJILLO, 2022): `Distrito creado en 2022`
  - `160405` (SANTA ROSA DE LORETO, 2022): `Distrito creado en 2025`
  - `160405` (SANTA ROSA DE LORETO, 2023): `Distrito creado en 2025`
  - `160405` (SANTA ROSA DE LORETO, 2024): `Distrito creado en 2025`

### 5.3 Cobertura de los 1,892 distritos del Perú por fuente y año

| Año | Universo | Con Población | Con MEF GL | Con MEF PP0030 | Con SIDPOL | Con Extorsión > 0 | Con RENAMU | Con SUNAT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | 1,892 | 1,890 | 1,890 | 1,751 | 1,686 | 528 | 1,874 | 1,891 |
| 2023 | 1,892 | 1,891 | 1,891 | 1,788 | 1,707 | 651 | 1,891 | 1,891 |
| 2024 | 1,892 | 1,891 | 1,891 | 1,828 | 1,703 | 609 | 1,891 | 1,891 |
| 2025 | 1,892 | 1,892 | 1,892 | 1,834 | 1,684 | 660 | 1,891 | 1,891 |
| 2026 | 1,892 | 1,892 | 1,892 | 1,841 | 1,310 | 361 | 0 | 1,891 |

### 5.4 Paridad de registros DuckDB vs. Parquet

| Tabla | Filas DuckDB | Filas Parquet | Coincide |
| --- | --- | --- | --- |
| dim_ubigeo | 1,892 | 1,892 | Sí |
| poblacion_distrital | 9,460 | 9,460 | Sí |
| mef_gasto_distrital | 9,456 | 9,456 | Sí |
| sidpol_extorsion_distrital | 8,090 | 8,090 | Sí |
| sunat_contribuyentes_distrital | 1,891 | 1,891 | Sí |
| renamu_seguridad_distrital | 7,547 | 7,547 | Sí |
| mart_monitor_extorsion | 9,460 | 9,460 | Sí |
| estacionalidad_mensual_dpto | 1,450 | 1,450 | Sí |
