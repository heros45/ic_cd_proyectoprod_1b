# Análisis Descriptivo Inicial — Patrones y Brechas Territoriales (Fase 5)

- **Proyecto:** Monitor Cívico de Riesgo Extorsivo
- **Fecha de ejecución:** 2026-11-27T12:49:22
- **Fuente analizada:** `data/clean/mart_monitor_extorsion.parquet` (`9,460` registros distrito–año)
- **Regla metodológica temporal:** Las medidas estadísticas agregadas de sección 2 se calculan sobre los **4 años cerrados (2022–2025, `7,568` filas)** para no distorsionar los promedios con `2026` (año parcial: SIDPOL ene–mar, MEF ene–oct).

## 1. Evolución Temporal Nacional (2022–2026)

| Año | Estado corte | Denuncias Extorsión | Distritos afectados (>0) | PIM PP 0030 (S/) | Devengado PP 0030 (S/) | % Ejecución | Serenos (RENAMU) | Patrullas op. | Cámaras op. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | Año cerrado | 16,350 | 528 | 1,525,851,696.00 | 1,263,379,589.74 | 82.80% | 34,548 | 6,306 | 12,182 |
| 2023 | Año cerrado | 22,681 | 651 | 1,741,530,408.00 | 1,467,282,203.21 | 84.25% | 37,006 | 6,173 | 14,722 |
| 2024 | Año cerrado | 22,370 | 609 | 2,051,842,116.00 | 1,820,948,382.04 | 88.75% | 39,591 | 6,852 | 16,491 |
| 2025 | Año cerrado | 26,769 | 660 | 2,191,637,681.00 | 2,013,206,522.09 | 91.86% | 42,333 | 7,940 | 19,737 |
| 2026 | Parcial (MEF m10 / SIDPOL m3) | 3,891 | 361 | 2,389,131,152.00 | 1,716,812,791.77 | 71.86% | N/D (2026) | N/D (2026) | N/D (2026) |

![Evolución temporal 2022-2026](figures/fig01_evolucion_temporal_2022_2026.png)

## 2. Medidas Descriptivas y Detección de Atípicos IQR

### 2.1 Serie cerrada multianual (2022–2025, `N = 7,568` filas distrito–año)

| Variable | N | Media | Mediana | Mín | Máx | Desv. Est. | Q1 | Q3 | IQR | Límite sup. IQR | Atípicos sup. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Denuncias extorsión (n) | 7,568 | 11.65 | 0.00 | 0.00 | 1,589.00 | 66.22 | 0.00 | 1.00 | 1.00 | 2.50 | 1,486 |
| Tasa extorsión x100k hab | 7,564 | 18.98 | 0.00 | 0.00 | 757.83 | 50.26 | 0.00 | 15.59 | 15.59 | 38.97 | 1,104 |
| PIM PP 0030 (S/) | 7,568 | 992,450.04 | 67,108.00 | 0.00 | 88,922,896.00 | 4,190,044.50 | 11,000.00 | 379,437.00 | 368,437.00 | 932,092.50 | 1,105 |
| Devengado PP 0030 (S/) | 7,568 | 867,444.07 | 57,918.74 | 0.00 | 86,128,814.18 | 3,755,451.02 | 8,499.14 | 329,758.52 | 321,259.38 | 811,647.60 | 1,102 |
| % Ejecución PP 0030 | 6,915 | 85.82 | 94.67 | 0.00 | 100.00 | 22.32 | 83.73 | 99.43 | 15.70 | 122.97 | 0 |
| Devengado PP 0030 per cápita (S/) | 7,564 | 38.60 | 16.61 | 0.00 | 1,687.12 | 82.53 | 4.19 | 39.33 | 35.14 | 92.04 | 681 |
| Serenos x100k hab (RENAMU) | 7,547 | 118.86 | 66.50 | 0.00 | 5,921.05 | 233.50 | 0.00 | 143.72 | 143.72 | 359.31 | 520 |
| Patrullas op. x100k hab (RENAMU) | 7,547 | 43.61 | 11.24 | 0.00 | 1,913.88 | 100.85 | 0.00 | 42.94 | 42.94 | 107.34 | 812 |
| Cámaras activas x100k hab (RENAMU) | 7,547 | 44.69 | 0.00 | 0.00 | 4,893.62 | 168.25 | 0.00 | 15.43 | 15.43 | 38.58 | 1,545 |

### 2.2 Corte anual cerrado 2025 (`N = 1,892` distritos — incluye SUNAT corte único)

| Variable | N | Media | Mediana | Mín | Máx | Desv. Est. | Q1 | Q3 | IQR | Límite sup. IQR | Atípicos sup. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Denuncias extorsión (n) | 1,892 | 14.15 | 0.00 | 0.00 | 1,589.00 | 82.52 | 0.00 | 2.00 | 2.00 | 5.00 | 289 |
| Tasa extorsión x100k hab | 1,892 | 22.00 | 0.00 | 0.00 | 598.49 | 57.51 | 0.00 | 19.16 | 19.16 | 47.89 | 257 |
| PIM PP 0030 (S/) | 1,892 | 1,158,370.87 | 73,715.50 | 0.00 | 88,922,896.00 | 4,812,352.67 | 13,634.75 | 415,593.50 | 401,958.75 | 1,018,531.62 | 279 |
| Devengado PP 0030 (S/) | 1,892 | 1,064,062.64 | 65,519.80 | 0.00 | 86,128,814.18 | 4,481,281.95 | 10,493.75 | 373,880.75 | 363,387.00 | 918,961.24 | 273 |
| % Ejecución PP 0030 | 1,776 | 86.68 | 94.67 | 0.00 | 100.00 | 21.28 | 85.62 | 99.14 | 13.52 | 119.43 | 0 |
| Devengado PP 0030 per cápita (S/) | 1,892 | 44.18 | 19.05 | 0.00 | 1,627.50 | 94.68 | 5.29 | 45.18 | 39.89 | 105.02 | 168 |
| Serenos x100k hab (RENAMU) | 1,891 | 119.96 | 71.00 | 0.00 | 4,185.69 | 212.80 | 0.00 | 150.64 | 150.64 | 376.60 | 120 |
| Patrullas op. x100k hab (RENAMU) | 1,891 | 55.10 | 17.19 | 0.00 | 1,526.72 | 119.33 | 0.00 | 54.32 | 54.32 | 135.80 | 195 |
| Cámaras activas x100k hab (RENAMU) | 1,891 | 65.29 | 0.00 | 0.00 | 4,893.62 | 231.45 | 0.00 | 44.64 | 44.64 | 111.60 | 279 |
| Empresas jurídicas RUC20 x1k hab | 1,892 | 12.35 | 8.44 | 0.00 | 321.53 | 15.99 | 5.12 | 14.14 | 9.02 | 27.66 | 139 |

*(Nota: Los atípicos detectados vía `Q3 + 1.5*IQR` se documentan sin eliminarse porque corresponden a fenómenos reales concentrados en distritos urbanos críticos y jurisdicciones de alto presupuesto por canon. `empresas_juridicas_x1k_hab` se reporta únicamente en el corte 2025 para no repetir 4 veces la fotografía única de SUNAT).*

![Distribuciones e IQR 2025](figures/fig02_distribuciones_e_iqr_2025.png)

## 3. Comparativa Departamental y Macrorregional (Corte Anual Cerrado 2025)

| Departamento | Distritos | Población 2025 | Denuncias Extorsión | Tasa x100k hab | PIM PP 0030 (S/) | Devengado PP 0030 (S/) | % Ejec. | Devengado/hab (S/) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LIMA | 171 | 11,461,995 | 12,618 | 110.09 | 929,426,557.00 | 865,935,429.55 | 93.17% | 75.55 |
| LA LIBERTAD | 84 | 2,155,943 | 4,426 | 205.29 | 96,454,603.00 | 83,567,382.72 | 86.64% | 38.76 |
| PIURA | 65 | 2,172,710 | 2,858 | 131.54 | 122,045,917.00 | 112,092,201.25 | 91.84% | 51.59 |
| LAMBAYEQUE | 38 | 1,372,301 | 983 | 71.63 | 55,909,077.00 | 50,921,250.50 | 91.08% | 37.11 |
| CALLAO | 7 | 1,228,411 | 942 | 76.68 | 108,417,045.00 | 96,720,361.64 | 89.21% | 78.74 |
| ÁNCASH | 166 | 1,205,639 | 764 | 63.37 | 80,688,926.00 | 71,629,461.52 | 88.77% | 59.41 |
| ICA | 43 | 1,083,566 | 757 | 69.86 | 54,906,534.00 | 47,816,729.13 | 87.09% | 44.13 |
| TUMBES | 13 | 270,134 | 598 | 221.37 | 35,026,817.00 | 32,252,815.57 | 92.08% | 119.40 |
| AREQUIPA | 109 | 1,631,136 | 499 | 30.59 | 145,862,539.00 | 137,411,699.69 | 94.21% | 84.24 |
| CAJAMARCA | 127 | 1,443,839 | 318 | 22.02 | 35,775,556.00 | 29,011,779.24 | 81.09% | 20.09 |
| HUÁNUCO | 84 | 741,887 | 267 | 35.99 | 26,524,995.00 | 25,078,051.83 | 94.54% | 33.80 |
| SAN MARTÍN | 78 | 955,789 | 219 | 22.91 | 26,868,098.00 | 22,207,919.28 | 82.66% | 23.24 |
| JUNÍN | 124 | 1,383,107 | 211 | 15.26 | 55,546,342.00 | 49,393,305.20 | 88.92% | 35.71 |
| LORETO | 54 | 1,063,495 | 205 | 19.28 | 35,038,338.00 | 33,713,834.97 | 96.22% | 31.70 |
| CUSCO | 116 | 1,406,165 | 198 | 14.08 | 112,153,483.00 | 105,401,833.58 | 93.98% | 74.96 |
| UCAYALI | 19 | 651,416 | 172 | 26.40 | 36,379,096.00 | 33,765,174.12 | 92.81% | 51.83 |
| AYACUCHO | 124 | 669,020 | 145 | 21.67 | 28,771,760.00 | 27,111,563.26 | 94.23% | 40.52 |
| MADRE DE DIOS | 11 | 203,069 | 113 | 55.65 | 10,436,808.00 | 8,255,535.48 | 79.10% | 40.65 |
| PUNO | 110 | 1,199,636 | 110 | 9.17 | 54,595,725.00 | 50,299,034.38 | 92.13% | 41.93 |
| AMAZONAS | 84 | 430,251 | 99 | 23.01 | 9,688,567.00 | 8,810,305.63 | 90.94% | 20.48 |
| TACNA | 28 | 402,089 | 85 | 21.14 | 71,388,645.00 | 68,945,547.09 | 96.58% | 171.47 |
| PASCO | 29 | 263,354 | 65 | 24.68 | 12,313,636.00 | 11,041,144.54 | 89.67% | 41.93 |
| APURÍMAC | 85 | 424,906 | 50 | 11.77 | 16,943,406.00 | 15,546,636.60 | 91.76% | 36.59 |
| MOQUEGUA | 21 | 202,946 | 45 | 22.17 | 16,962,580.00 | 14,364,574.60 | 84.68% | 70.78 |
| HUANCAVELICA | 102 | 327,440 | 22 | 6.72 | 13,512,631.00 | 11,912,950.72 | 88.16% | 36.38 |

### 3.1 Agregado por Macrorregión (2025)

| Macrorregión | Distritos | Población 2025 | Denuncias | Tasa x100k | Empresas RUC20 / 1k | Devengado/hab (S/) | % Ejec. PP 0030 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Norte | 493 | 8,620,566.00 | 9,947 | 115.39 | 16.84 | 44.02 | 89.10% |
| Lima+Callao | 178 | 12,690,406.00 | 13,560 | 106.85 | 36.63 | 75.86 | 92.76% |
| Centro/Oriente | 741 | 7,569,325.00 | 2,162 | 28.56 | 17.37 | 35.78 | 90.42% |
| Sur | 480 | 5,469,947.00 | 1,100 | 20.11 | 24.97 | 73.17 | 93.44% |

- **Correlación SUNAT RUC 20* vs. denuncias (2025, `N = 1,892`):** en volúmenes absolutos `Spearman rho = 0.7048`, `Pearson r = 0.7155`; al ajustar por población (tasas `empresas_juridicas_x1k_hab` vs. `tasa_extorsion_x100k`), `Spearman rho = 0.3206`, `Pearson r = 0.2769`.
- **Correlación SUNAT en distritos urbanos (`>= 20,000` hab., `N = 295`):** volúmenes `Spearman rho = 0.6427` (`Pearson r = 0.6622`); tasas per cápita `Spearman rho = 0.2265` (`Pearson r = 0.1009`).
- **Peso del PP 0030 sobre el PIM total municipal (2025):** mediana nacional **0.80%** (ponderado nacional **4.09%**); en urbanos >=20k hab.: mediana **4.39%** (ponderado **6.03%**).

### 3.2 Capacidad Operativa Municipal por 100,000 hab. (RENAMU 2025 — sin datos PNP posteriores a 2017)

Al no existir datos públicos recientes del Censo Nacional de Comisarías PNP (publicado solo hasta 2017 y hoy interno del Mininter), la capacidad operativa se mide exclusivamente con infraestructura municipal RENAMU 2025: **42,333 serenos**, **7,940 patrullas operativas** (`3,301` autos/camionetas + `4,639` motos), **19,737 cámaras activas** y **602 centrales de videovigilancia operativas** (con `86` de `295` ciudades con `0` centrales operativas).

| Indicador municipal x100k hab. (Urbanos >=20k, N=295) | Mediana alta tasa (>=med) | Mediana baja tasa (<med) | Spearman vs. tasa extorsión | Ciudades con 0 unidades |
| --- | --- | --- | --- | --- |
| Serenos x100k hab. | 102.14 | 80.34 | 0.2427 | 7 |
| Patrullas op. (autos+motos) x100k hab. | 17.16 | 14.07 | 0.1679 | 8 |
| Cámaras activas x100k hab. | 41.72 | 27.68 | 0.1142 | 73 |

![Ranking departamental 2025](figures/fig03_ranking_departamental_2025.png)

## 4. Top 15 Distritos Críticos en 2025 (Volumen y Tasa en >=20,000 hab.)

### 4.1 Por volumen absoluto de denuncias de extorsión (2025)

| UBIGEO | Distrito | Departamento | Población | Denuncias | Tasa x100k | Devengado PP0030 (S/) | Devengado/hab (S/) | % Ejec. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 150101 | LIMA | LIMA | 265,503 | 1,589 | 598.49 | 68,679,176.72 | 258.68 | 90.36% |
| 150132 | SAN JUAN DE LURIGANCHO | LIMA | 1,282,635 | 1,464 | 114.14 | 51,920,068.54 | 40.48 | 98.90% |
| 130101 | TRUJILLO | LA LIBERTAD | 359,982 | 1,277 | 354.74 | 12,076,149.95 | 33.55 | 76.35% |
| 200601 | SULLANA | PIURA | 198,198 | 1,033 | 521.20 | 9,150,144.85 | 46.17 | 87.60% |
| 150103 | ATE | LIMA | 743,517 | 818 | 110.02 | 27,975,646.82 | 37.63 | 83.94% |
| 150110 | COMAS | LIMA | 600,307 | 725 | 120.77 | 20,896,598.63 | 34.81 | 92.60% |
| 150125 | PUENTE PIEDRA | LIMA | 435,888 | 636 | 145.91 | 31,120,135.15 | 71.39 | 98.83% |
| 150142 | VILLA EL SALVADOR | LIMA | 442,292 | 578 | 130.68 | 30,180,915.81 | 68.24 | 92.46% |
| 070101 | CALLAO | CALLAO | 549,626 | 577 | 104.98 | 47,763,724.55 | 86.90 | 84.43% |
| 200101 | PIURA | PIURA | 194,198 | 558 | 287.34 | 15,826,350.36 | 81.50 | 89.61% |
| 130105 | LA ESPERANZA | LA LIBERTAD | 249,310 | 507 | 203.36 | 8,431,223.54 | 33.82 | 83.41% |
| 150135 | SAN MARTIN DE PORRES | LIMA | 802,774 | 476 | 59.29 | 29,463,187.43 | 36.70 | 90.62% |
| 150108 | CHORRILLOS | LIMA | 380,313 | 467 | 122.79 | 16,140,253.51 | 42.44 | 89.58% |
| 150117 | LOS OLIVOS | LIMA | 368,511 | 463 | 125.64 | 16,480,889.34 | 44.72 | 99.46% |
| 140101 | CHICLAYO | LAMBAYEQUE | 298,094 | 460 | 154.31 | 10,077,632.80 | 33.81 | 82.46% |

### 4.2 Por tasa por 100,000 hab. (distritos urbanos >=20,000 hab., 2025)

| UBIGEO | Distrito | Departamento | Población | Denuncias | Tasa x100k | Dev/hab (S/) | Serenos x100k | Patrullas x100k | Cámaras x100k |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 150101 | LIMA | LIMA | 265,503 | 1,589 | 598.49 | 258.68 | 372.50 | 66.67 | 65.54 |
| 200601 | SULLANA | PIURA | 198,198 | 1,033 | 521.20 | 46.17 | 106.46 | 10.60 | 18.67 |
| 130208 | CASA GRANDE | LA LIBERTAD | 29,984 | 139 | 463.58 | 255.19 | 60.03 | 13.34 | 80.04 |
| 021808 | SANTA | ÁNCASH | 24,031 | 104 | 432.77 | 99.89 | 183.10 | 12.48 | 0.00 |
| 130401 | CHEPEN | LA LIBERTAD | 50,115 | 215 | 429.01 | 45.18 | 79.82 | 17.96 | 67.84 |
| 240301 | ZARUMILLA | TUMBES | 28,414 | 108 | 380.09 | 326.58 | 130.22 | 42.23 | 0.00 |
| 131201 | VIRU | LA LIBERTAD | 61,934 | 223 | 360.06 | 114.26 | 104.95 | 6.46 | 0.00 |
| 130702 | GUADALUPE | LA LIBERTAD | 46,402 | 166 | 357.74 | 25.25 | 86.20 | 10.78 | 0.00 |
| 130101 | TRUJILLO | LA LIBERTAD | 359,982 | 1,277 | 354.74 | 33.55 | 205.57 | 20.28 | 12.78 |
| 240101 | TUMBES | TUMBES | 121,016 | 383 | 316.49 | 37.22 | 52.89 | 8.26 | 8.26 |
| 131202 | CHAO | LA LIBERTAD | 44,915 | 140 | 311.70 | 55.08 | 135.81 | 46.76 | 13.36 |
| 130102 | EL PORVENIR | LA LIBERTAD | 134,258 | 413 | 307.62 | 36.17 | 50.65 | 7.45 | 48.41 |
| 130704 | PACASMAYO | LA LIBERTAD | 34,340 | 104 | 302.85 | 30.76 | 96.10 | 26.21 | 64.07 |
| 130205 | PAIJAN | LA LIBERTAD | 30,960 | 93 | 300.39 | 20.08 | 51.68 | 16.15 | 0.00 |
| 130402 | PACANGA | LA LIBERTAD | 26,986 | 80 | 296.45 | 24.18 | 88.94 | 18.53 | 0.00 |

![Dispersión riesgo vs gasto 2025](figures/fig04_riesgo_vs_gasto_distritos_2025.png)

## 5. Matriz de Hallazgos Verificables

| Pregunta analítica | Resultado verificable (2022–2025 / 2025) |
| --- | --- |
| ¿Cómo evolucionaron las denuncias de extorsión entre 2022 y 2025? | Pasaron de 16,350 (2022) a 26,769 (2025), un incremento de +63.72% en años cerrados (y 660 distritos afectados en 2025). |
| ¿El presupuesto municipal PP 0030 creció al mismo ritmo y se ejecutó por completo? | El PIM PP 0030 subió de S/ 1,525,851,696.00 (2022) a S/ 2,191,637,681.00 (2025), mejorando su ejecución nacional de 82.80% a 91.86%. |
| ¿Qué departamentos concentran mayor volumen y mayor tasa per cápita en 2025? | Mayor volumen: LIMA (12,618 denuncias). Mayor tasa: TUMBES (221.37 por 100k hab.). |
| ¿Existe desbalance entre riesgo extorsivo y gasto en distritos urbanos (>=20k hab.)? | Sí: 55 distritos urbanos de 295 presentan simultáneamente tasa de extorsión sobre la mediana y gasto devengado PP 0030 per cápita bajo la mediana. |
