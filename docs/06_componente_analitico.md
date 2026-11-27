# Componente Analítico — Índice de Brecha de Riesgo Extorsivo (Fase 6)

- **Proyecto:** Monitor Cívico de Riesgo Extorsivo
- **Fecha de ejecución:** 2026-11-26T21:21:28
- **Base de evaluación:** Año cerrado más reciente con cobertura completa (**2025**) + tendencia `2022–2025` + monitoreo temprano `2026` parcial
- **Salidas generadas:** Tabla `distritos_priorizados_riesgo` en `monitor_extorsion.duckdb`, `distritos_priorizados_riesgo.parquet` y `.csv` (`1,892` distritos)

## 1. Ficha de Justificación Técnica del Modelo

| Componente | Diseño implementado y justificación |
| --- | --- |
| Enfoque metodológico | Modelo compuesto multicriterio por rangos porcentuales (0–100) calculados **estrictamente sobre valores positivos (`s > 0`)**, evitando el sesgo por ~65% de ceros y manteniendo robustez frente a valores extremos (`outliers` IQR). |
| Índice de Exposición (`0–100`) | `50%` tasa extorsión x100k (2025) + `25%` volumen absoluto de denuncias (2025) + `15%` crecimiento 2022→2025 + `10%` densidad de empresas jurídicas RUC20 x1k hab. |
| Índice de Capacidad (`0–100`) | `45%` devengado PP 0030 per cápita + `15%` % ejecución PP 0030 (peso acotado para no sobrepremiar ejecuciones de presupuestos ínfimos) + `25%` serenos x10k hab + `15%` cámaras operativas x10k hab (RENAMU 2025). |
| Índice de Brecha | `indice_exposicion_riesgo - 0.65 * indice_capacidad_respuesta` (positivo elevado indica alta exposición sin respaldo presupuestal/operativo equivalente). |
| Regla de clasificación | `Critico - Alta Brecha` (exposición >=75 y capacidad <50); `Riesgo Alto con Capacidad Activa` (exposición >=75 y capacidad >=50); `Seguimiento Focalizado` (50–75); `Bajo Riesgo Relativo` (<50); `Requiere Revision` (falta población o RENAMU). |

## 2. Distribución de Distritos por Categoría de Prioridad (2025)

| Categoría de prioridad | N.° Distritos | % del total | Denuncias Extorsión 2025 | Población 2025 | Brecha media |
| --- | --- | --- | --- | --- | --- |
| Riesgo Alto con Capacidad Activa | 75 | 3.96% | 14,799 | 9,878,361 | 46.12 |
| Critico - Alta Brecha | 42 | 2.22% | 6,923 | 5,353,966 | 59.08 |
| Seguimiento Focalizado | 202 | 10.68% | 4,140 | 8,635,800 | 30.82 |
| Bajo Riesgo Relativo | 1,572 | 83.09% | 907 | 10,478,915 | -13.55 |
| Requiere Revision | 1 | 0.05% | 0 | 3,202 | N/A |

![Mapa de cuadrantes de brecha 2025](figures/fig05_priorizacion_brecha_2025.png)

## 3. Rankings de Priorización para Gestión CODISEC / MEF (2025)

### 3.1 Top 20 Distritos Urbanos (`población >= 20,000`) con Mayor Brecha Riesgo–Capacidad

Prioriza los distritos urbanos de mayor masa crítica donde el riesgo extorsivo supera ampliamente su respaldo presupuestal y operativo:

| UBIGEO | Distrito | Departamento | Categoría | Población 2025 | Denuncias 2025 | Tasa x100k | Dev/hab (S/) | % Ejec. PP0030 | Serenos x10k | Exposición | Capacidad | Brecha | 2026 m3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 130205 | PAIJAN | LA LIBERTAD | Critico - Alta Brecha | 30,960 | 93 | 300.39 | 20.08 | 90.49% | 5.17 | 90.98 | 29.84 | 71.58 | 20 |
| 130105 | LA ESPERANZA | LA LIBERTAD | Critico - Alta Brecha | 249,310 | 507 | 203.36 | 33.82 | 83.41% | 3.25 | 93.39 | 34.31 | 71.09 | 99 |
| 130103 | FLORENCIA DE MORA | LA LIBERTAD | Critico - Alta Brecha | 65,310 | 137 | 209.77 | 23.42 | 97.88% | 0.92 | 91.89 | 33.91 | 69.85 | 10 |
| 240101 | TUMBES | TUMBES | Critico - Alta Brecha | 121,016 | 383 | 316.49 | 37.22 | 95.47% | 5.29 | 95.70 | 41.85 | 68.50 | 24 |
| 130102 | EL PORVENIR | LA LIBERTAD | Critico - Alta Brecha | 134,258 | 413 | 307.62 | 36.17 | 89.97% | 5.06 | 95.15 | 41.83 | 67.96 | 45 |
| 110508 | TUPAC AMARU INCA | ICA | Critico - Alta Brecha | 20,797 | 59 | 283.69 | 32.99 | 57.80% | 6.73 | 89.90 | 34.92 | 67.20 | 6 |
| 140101 | CHICLAYO | LAMBAYEQUE | Critico - Alta Brecha | 298,094 | 460 | 154.31 | 33.81 | 82.46% | 9.76 | 94.66 | 42.32 | 67.15 | 76 |
| 130101 | TRUJILLO | LA LIBERTAD | Riesgo Alto con Capacidad Activa | 359,982 | 1,277 | 354.74 | 33.55 | 76.35% | 20.56 | 98.77 | 50.20 | 66.14 | 277 |
| 150601 | HUARAL | LIMA | Critico - Alta Brecha | 114,661 | 229 | 199.72 | 16.65 | 97.40% | 10.73 | 92.79 | 41.09 | 66.08 | 0 |
| 130702 | GUADALUPE | LA LIBERTAD | Critico - Alta Brecha | 46,402 | 166 | 357.74 | 25.25 | 99.45% | 8.62 | 94.17 | 44.30 | 65.38 | 25 |
| 200101 | PIURA | PIURA | Riesgo Alto con Capacidad Activa | 194,198 | 558 | 287.34 | 81.50 | 89.61% | 6.80 | 97.56 | 50.58 | 64.68 | 91 |
| 200601 | SULLANA | PIURA | Riesgo Alto con Capacidad Activa | 198,198 | 1,033 | 521.20 | 46.17 | 87.60% | 10.65 | 96.98 | 50.13 | 64.40 | 115 |
| 130401 | CHEPEN | LA LIBERTAD | Critico - Alta Brecha | 50,115 | 215 | 429.01 | 45.18 | 78.21% | 7.98 | 95.51 | 48.21 | 64.17 | 58 |
| 150103 | ATE | LIMA | Critico - Alta Brecha | 743,517 | 818 | 110.02 | 37.63 | 83.94% | 8.07 | 92.24 | 44.33 | 63.43 | 128 |
| 140102 | CHONGOYAPE | LAMBAYEQUE | Seguimiento Focalizado | 20,252 | 17 | 83.94 | 0.52 | 100.00% | 0.00 | 72.85 | 14.88 | 63.18 | 4 |
| 150106 | CARABAYLLO | LIMA | Critico - Alta Brecha | 458,341 | 454 | 99.05 | 29.54 | 97.34% | 5.80 | 89.58 | 40.93 | 62.98 | 29 |
| 150201 | BARRANCA | LIMA | Critico - Alta Brecha | 78,605 | 191 | 242.99 | 43.51 | 92.53% | 4.58 | 92.82 | 47.16 | 62.17 | 2 |
| 130402 | PACANGA | LA LIBERTAD | Critico - Alta Brecha | 26,986 | 80 | 296.45 | 24.18 | 95.76% | 8.89 | 88.65 | 40.84 | 62.10 | 12 |
| 150801 | HUACHO | LIMA | Riesgo Alto con Capacidad Activa | 78,039 | 192 | 246.03 | 25.67 | 70.35% | 15.76 | 94.64 | 50.74 | 61.66 | 5 |
| 130704 | PACASMAYO | LA LIBERTAD | Critico - Alta Brecha | 34,340 | 104 | 302.85 | 30.76 | 92.60% | 9.61 | 92.80 | 48.08 | 61.55 | 23 |

### 3.2 Top 10 Distritos Pequeños (`población < 20,000`) en `Critico - Alta Brecha`

*(Nota metodológica: En los 5 distritos pequeños (< 20,000 hab.) que clasificaron en `Critico - Alta Brecha`, el volumen observado en 2025 oscila entre **14 y 34 denuncias**; en distritos de baja población pocas denuncias elevan la tasa por efecto de denominador pequeño, combinándose aquí con brechas de presupuesto PP 0030 o de serenazgo).*

| UBIGEO | Distrito | Departamento | Población 2025 | Denuncias 2025 | Tasa x100k | Dev/hab (S/) | % Ejec. PP0030 | Serenos x10k | Brecha |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 060508 | YONAN | CAJAMARCA | 6,489 | 14 | 215.75 | 11.74 | 75.69% | 4.62 | 68.38 |
| 150205 | SUPE PUERTO | LIMA | 14,488 | 15 | 103.53 | 13.37 | 52.54% | 2.76 | 60.47 |
| 130705 | SAN JOSE | LA LIBERTAD | 13,047 | 34 | 260.60 | 21.34 | 97.10% | 5.37 | 58.92 |
| 130703 | JEQUETEPEQUE | LA LIBERTAD | 5,064 | 24 | 473.93 | 27.91 | 94.92% | 7.90 | 56.51 |
| 200207 | PAIMAS | PIURA | 10,768 | 23 | 213.60 | 33.02 | 97.81% | 7.43 | 50.27 |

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
