# Componente Analítico — Índice de Brecha de Riesgo Extorsivo (Fase 6)

- **Proyecto:** Monitor Cívico de Riesgo Extorsivo
- **Fecha de ejecución:** 2026-11-27T12:49:22
- **Base de evaluación:** Año cerrado más reciente con cobertura completa (**2025**) + tendencia `2022–2025` + monitoreo temprano `2026` parcial
- **Salidas generadas:** Tabla `distritos_priorizados_riesgo` en `monitor_extorsion.duckdb`, `distritos_priorizados_riesgo.parquet` y `.csv` (`1,892` distritos)

## 1. Ficha de Justificación Técnica del Modelo

| Componente | Diseño implementado y justificación |
| --- | --- |
| Enfoque metodológico | Modelo compuesto multicriterio por rangos porcentuales (0–100) calculados **estrictamente sobre valores positivos (`s > 0`)**, evitando el sesgo por ~65% de ceros y manteniendo robustez frente a valores extremos (`outliers` IQR). |
| Índice de Exposición (`0–100`) | `50%` tasa extorsión x100k (2025) + `25%` volumen absoluto de denuncias (2025) + `15%` crecimiento 2022→2025 + `10%` densidad de empresas jurídicas RUC20 x1k hab. |
| Índice de Capacidad (`0–100`) | `40%` devengado PP 0030 per cápita + `15%` % ejecución PP 0030 + `20%` serenos x100k hab + `10%` patrullas op. (autos+motos) x100k hab + `15%` cámaras activas x100k hab (RENAMU 2025; sin datos PNP posteriores a 2017). |
| Índice de Brecha | `indice_exposicion_riesgo - 0.65 * indice_capacidad_respuesta` (positivo elevado indica alta exposición sin respaldo presupuestal/operativo equivalente). |
| Regla de clasificación | `Critico - Alta Brecha` (exposición >=75 y capacidad <50); `Riesgo Alto con Capacidad Activa` (exposición >=75 y capacidad >=50); `Seguimiento Focalizado` (50–75); `Bajo Riesgo Relativo` (<50); `Requiere Revision` (falta población o RENAMU). |

## 2. Distribución de Distritos por Categoría de Prioridad (2025)

| Categoría de prioridad | N.° Distritos | % del total | Denuncias Extorsión 2025 | Población 2025 | Brecha media |
| --- | --- | --- | --- | --- | --- |
| Critico - Alta Brecha | 56 | 2.96% | 11,782 | 7,842,448 | 60.16 |
| Riesgo Alto con Capacidad Activa | 61 | 3.22% | 9,940 | 7,389,879 | 46.09 |
| Seguimiento Focalizado | 202 | 10.68% | 4,140 | 8,635,800 | 32.03 |
| Bajo Riesgo Relativo | 1,572 | 83.09% | 907 | 10,478,915 | -13.26 |
| Requiere Revision | 1 | 0.05% | 0 | 3,202 | N/A |

![Mapa de cuadrantes de brecha 2025](figures/fig05_priorizacion_brecha_2025.png)

## 3. Rankings de Priorización para Gestión CODISEC / MEF (2025)

### 3.1 Top 20 Distritos Urbanos (`población >= 20,000`) con Mayor Brecha Riesgo–Capacidad

Prioriza los distritos urbanos de mayor masa crítica donde el riesgo extorsivo supera ampliamente su respaldo presupuestal y operativo:

| UBIGEO | Distrito | Departamento | Categoría | Población 2025 | Denuncias 2025 | Tasa x100k | Dev/hab (S/) | % Ejec. PP0030 | Serenos x100k | Patrullas x100k | Cám. x100k | Exposición | Capacidad | Brecha | 2026 m3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 130105 | LA ESPERANZA | LA LIBERTAD | Critico - Alta Brecha | 249,310 | 507 | 203.36 | 33.82 | 83.41% | 32.49 | 8.82 | 22.86 | 93.39 | 31.61 | 72.84 | 99 |
| 130205 | PAIJAN | LA LIBERTAD | Critico - Alta Brecha | 30,960 | 93 | 300.39 | 20.08 | 90.49% | 51.68 | 16.15 | 0.00 | 90.98 | 28.79 | 72.27 | 20 |
| 130103 | FLORENCIA DE MORA | LA LIBERTAD | Critico - Alta Brecha | 65,310 | 137 | 209.77 | 23.42 | 97.88% | 9.19 | 3.06 | 18.37 | 91.89 | 31.37 | 71.50 | 10 |
| 240101 | TUMBES | TUMBES | Critico - Alta Brecha | 121,016 | 383 | 316.49 | 37.22 | 95.47% | 52.89 | 8.26 | 8.26 | 95.70 | 38.37 | 70.76 | 24 |
| 130102 | EL PORVENIR | LA LIBERTAD | Critico - Alta Brecha | 134,258 | 413 | 307.62 | 36.17 | 89.97% | 50.65 | 7.45 | 48.41 | 95.15 | 38.29 | 70.26 | 45 |
| 140101 | CHICLAYO | LAMBAYEQUE | Critico - Alta Brecha | 298,094 | 460 | 154.31 | 33.81 | 82.46% | 97.62 | 14.43 | 10.06 | 94.66 | 38.82 | 69.43 | 76 |
| 130101 | TRUJILLO | LA LIBERTAD | Critico - Alta Brecha | 359,982 | 1,277 | 354.74 | 33.55 | 76.35% | 205.57 | 20.28 | 12.78 | 98.77 | 45.96 | 68.90 | 277 |
| 150601 | HUARAL | LIMA | Critico - Alta Brecha | 114,661 | 229 | 199.72 | 16.65 | 97.40% | 107.27 | 12.21 | 20.93 | 92.79 | 37.99 | 68.10 | 0 |
| 110508 | TUPAC AMARU INCA | ICA | Critico - Alta Brecha | 20,797 | 59 | 283.69 | 32.99 | 57.80% | 67.32 | 24.04 | 0.00 | 89.90 | 33.79 | 67.94 | 6 |
| 200601 | SULLANA | PIURA | Critico - Alta Brecha | 198,198 | 1,033 | 521.20 | 46.17 | 87.60% | 106.46 | 10.60 | 18.67 | 96.98 | 45.18 | 67.61 | 115 |
| 130702 | GUADALUPE | LA LIBERTAD | Critico - Alta Brecha | 46,402 | 166 | 357.74 | 25.25 | 99.45% | 86.20 | 10.78 | 0.00 | 94.17 | 41.02 | 67.51 | 25 |
| 200101 | PIURA | PIURA | Critico - Alta Brecha | 194,198 | 558 | 287.34 | 81.50 | 89.61% | 67.97 | 19.57 | 15.45 | 97.56 | 47.61 | 66.61 | 91 |
| 130401 | CHEPEN | LA LIBERTAD | Critico - Alta Brecha | 50,115 | 215 | 429.01 | 45.18 | 78.21% | 79.82 | 17.96 | 67.84 | 95.51 | 45.34 | 66.04 | 58 |
| 150103 | ATE | LIMA | Critico - Alta Brecha | 743,517 | 818 | 110.02 | 37.63 | 83.94% | 80.70 | 16.81 | 39.14 | 92.24 | 41.51 | 65.26 | 128 |
| 150801 | HUACHO | LIMA | Critico - Alta Brecha | 78,039 | 192 | 246.03 | 25.67 | 70.35% | 157.61 | 19.22 | 117.89 | 94.64 | 47.26 | 63.92 | 5 |
| 150106 | CARABAYLLO | LIMA | Critico - Alta Brecha | 458,341 | 454 | 99.05 | 29.54 | 97.34% | 58.04 | 19.20 | 12.44 | 89.58 | 39.56 | 63.87 | 29 |
| 130104 | HUANCHACO | LA LIBERTAD | Critico - Alta Brecha | 103,075 | 157 | 152.32 | 39.03 | 91.94% | 102.84 | 6.79 | 21.34 | 92.18 | 43.70 | 63.78 | 5 |
| 130402 | PACANGA | LA LIBERTAD | Critico - Alta Brecha | 26,986 | 80 | 296.45 | 24.18 | 95.76% | 88.94 | 18.53 | 0.00 | 88.65 | 38.76 | 63.46 | 12 |
| 140102 | CHONGOYAPE | LAMBAYEQUE | Seguimiento Focalizado | 20,252 | 17 | 83.94 | 0.52 | 100.00% | 0.00 | 0.00 | 0.00 | 72.85 | 14.80 | 63.23 | 4 |
| 150810 | SANTA MARIA | LIMA | Critico - Alta Brecha | 42,130 | 62 | 147.16 | 23.92 | 93.55% | 54.59 | 7.12 | 80.70 | 87.56 | 37.55 | 63.15 | 2 |

### 3.2 Top 10 Distritos Pequeños (`población < 20,000`) en `Critico - Alta Brecha`

*(Nota metodológica: En los 7 distritos pequeños (< 20,000 hab.) que clasificaron en `Critico - Alta Brecha`, el volumen observado en 2025 oscila entre **9 y 34 denuncias**; en distritos de baja población pocas denuncias elevan la tasa por efecto de denominador pequeño, combinándose aquí con brechas de presupuesto PP 0030 o de serenazgo).*

| UBIGEO | Distrito | Departamento | Población 2025 | Denuncias 2025 | Tasa x100k | Dev/hab (S/) | % Ejec. PP0030 | Serenos x100k | Patrullas x100k | Cám. x100k | Brecha |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 060508 | YONAN | CAJAMARCA | 6,489 | 14 | 215.75 | 11.74 | 75.69% | 46.23 | 0.00 | 0.00 | 69.81 |
| 130705 | SAN JOSE | LA LIBERTAD | 13,047 | 34 | 260.60 | 21.34 | 97.10% | 53.65 | 7.66 | 76.65 | 60.70 |
| 150205 | SUPE PUERTO | LIMA | 14,488 | 15 | 103.53 | 13.37 | 52.54% | 27.61 | 27.61 | 69.02 | 59.32 |
| 130703 | JEQUETEPEQUE | LA LIBERTAD | 5,064 | 24 | 473.93 | 27.91 | 94.92% | 78.99 | 19.75 | 59.24 | 57.62 |
| 200207 | PAIMAS | PIURA | 10,768 | 23 | 213.60 | 33.02 | 97.81% | 74.29 | 27.86 | 37.15 | 50.75 |
| 170104 | LABERINTO | MADRE DE DIOS | 7,020 | 9 | 128.21 | 40.15 | 83.42% | 156.70 | 42.73 | 0.00 | 47.91 |
| 130206 | RAZURI | LA LIBERTAD | 9,745 | 12 | 123.14 | 32.73 | 85.02% | 123.14 | 20.52 | 102.62 | 45.00 |

## 4. Distritos Clasificados en `Requiere Revision`

| UBIGEO | Distrito | Departamento | Población 2025 | Tiene RENAMU 2025 | Denuncias 2025 | Motivo |
| --- | --- | --- | --- | --- | --- | --- |
| 160405 | SANTA ROSA DE LORETO | LORETO | 3,202 | No | 0 | Distrito creado en 2025 (sin encuesta RENAMU marzo 2025) |

## 5. Verificación Unitaria y de Flujo del Clasificador

- **Pruebas unitarias ejecutadas:** 8/8 aprobadas (`PASS`).

| Caso de prueba | Resultado esperado | Resultado obtenido | Brecha calculada | Estado |
| --- | --- | --- | --- | --- |
| Critico alta brecha | Critico - Alta Brecha | Critico - Alta Brecha | 71.75 | PASS |
| Riesgo alto con capacidad | Riesgo Alto con Capacidad Activa | Riesgo Alto con Capacidad Activa | 38.20 | PASS |
| Seguimiento focalizado | Seguimiento Focalizado | Seguimiento Focalizado | 36.00 | PASS |
| Bajo riesgo relativo | Bajo Riesgo Relativo | Bajo Riesgo Relativo | -19.00 | PASS |
| Sin RENAMU -> revision | Requiere Revision | Requiere Revision | NULL | PASS |
| Poblacion nula -> revision | Requiere Revision | Requiere Revision | NULL | PASS |
| NaN -> revision | Requiere Revision | Requiere Revision | NULL | PASS |
| pct_rank_series con 70% de ceros (positivo min < p20) | < 20.0 (ceros = 0.0) | 3.33 (ceros=0.0, max=100.0) | 3.33 | PASS |
