# Diccionario Preliminar de Datos y Diagnóstico Inicial (Fase 1)

- **Proyecto:** Monitor Cívico de Riesgo Extorsivo
- **Fecha de inspección:** 2026-11-24T17:51:43
- **Motor de inspección:** DuckDB 2.0.1 (out-of-core para CSV/TXT masivos) + pandas 3.0.6 / openpyxl 3.1.5 (Excel)

## 1. Resumen Ejecutivo de Fuentes Recibidas

| Fuente / Archivo | Tamaño | Encoding | Separador | Registros | Columnas | Observación clave |
| --- | --- | --- | --- | --- | --- | --- |
| MEF Individual (`2022-Gasto.csv`) | 9,149.41 MB | utf-8 | ',' | 10,541,598 | 63 | Años: ['2022']; Meses: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] |
| MEF Individual (`2023-Gasto.csv`) | 9,306.17 MB | utf-8 | ',' | 10,741,794 | 63 | Años: ['2023']; Meses: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] |
| MEF Individual (`2024-Gasto.csv`) | 9,764.00 MB | utf-8 | ',' | 11,191,966 | 63 | Años: ['2024']; Meses: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] |
| MEF Individual (`2025-Gasto-Mensual.csv`) | 10,011.41 MB | utf-8 | ',' | 11,440,287 | 63 | Años: ['2025']; Meses: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] |
| MEF Individual (`2026-Gasto-Mensual.csv`) | 8,219.35 MB | utf-8 | ',' | 9,404,291 | 63 | Años: ['2026']; Meses: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10] |
| MEF Comparativo (`comparativo_gastos_2022_2026.csv`) | 8,749.77 MB | utf-8-sig | ',' | 8,652,461 | 88 | Columnas anuales 2022–2026 (pivoteado) |
| SUNAT Padrón RUC (`padron_reducido_ruc.txt`) | 1,510.22 MB | cp1252 | '\|' | 18,544,701 | 16 | Pipe final genera columna vacía extra |
| SIDPOL (`SIDPOL_Peru_2018_2026.xlsx`) | 27.77 MB | XLSX (openpyxl) | Excel | 774,285 (7 hojas) | 5–6 por hoja | 7 hojas (`Temp2`..`Temp7`); verificar UBIGEO |
| INEI Población (`6894980-peru-poblacion-total-proyectada-...xlsx`) | 0.20 MB | XLSX (openpyxl) | Excel | 2,114 | 11 | 1892 distritos + totales nac/dep/prov |
| INEI RENAMU (`Base-Datos_2023_f.csv`) | 11.64 MB | utf-8-sig | ';' | 1,891 | 1383 | Año(s): ['2023'] |
| INEI RENAMU (`Base-Datos_2024_f.csv`) | 11.02 MB | utf-8-sig | ';' | 1,891 | 1388 | Año(s): ['2024'] |
| INEI RENAMU (`Base-Datos_2025_f_.csv`) | 11.15 MB | utf-8-sig | ';' | 1,891 | 1388 | Año(s): ['2025'] |
| INEI RENAMU (`Base_RENAMU_2022_f.csv`) | 11.15 MB | utf-8-sig | ';' | 1,874 | 1368 | Año(s): ['2022'] |

## 2. Reconciliación MEF: `comparativo_gastos_2022_2026.csv` vs. 5 Archivos Individuales

- **Esquema entre los 5 archivos individuales (2022–2026):** Idéntico (exactamente las mismas **63 columnas** en el mismo orden).
- **Columnas comunes:** 52 columnas descriptivas/clasificadoras.
- **Columnas exclusivas de los archivos individuales (`11`):** `ANO_EJE, MES_EJE, SEC_FUNC, FINALIDAD, MONTO_PIA, MONTO_PIM, MONTO_CERTIFICADO, MONTO_COMPROMETIDO_ANUAL, MONTO_COMPROMETIDO, MONTO_DEVENGADO, MONTO_GIRADO`
- **Columnas exclusivas de `comparativo_gastos_2022_2026.csv` (`36`):** `KEY_VALUE` + 35 columnas anuales (`PIA_2022`..`GIRADO_2026`, 7 métricas × 5 años).

### 2.1 Comparación Cuantitativa (Gobiernos Locales `NIVEL_GOBIERNO='M'` + `PROGRAMA_PPTO='0030'`)

| Año | Archivo Individual | MES_EJE únicos | Filas GL+PP0030 (Indiv) | PIM Indiv (S/) | PIM Comparativo (S/) | Diff PIM (Indiv - Comp) | Devengado Indiv (S/) | Devengado Comparativo (S/) | Diff Dev (Indiv - Comp) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | 2022-Gasto.csv | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] | 207,867 | 1,525,851,696.00 | 1,525,851,696.00 | 0.00 | 1,263,379,589.74 | 1,263,379,589.74 | -0.00 |
| 2023 | 2023-Gasto.csv | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] | 217,243 | 1,741,530,408.00 | 1,741,530,408.00 | 0.00 | 1,467,282,203.21 | 1,467,282,203.21 | -0.00 |
| 2024 | 2024-Gasto.csv | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] | 247,514 | 2,051,842,116.00 | 2,051,842,116.00 | 0.00 | 1,820,948,382.04 | 1,820,948,382.04 | -0.00 |
| 2025 | 2025-Gasto-Mensual.csv | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] | 255,475 | 2,191,637,681.00 | 2,191,637,681.00 | 0.00 | 2,013,206,522.09 | 2,013,206,522.09 | -0.00 |
| 2026 | 2026-Gasto-Mensual.csv | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10] | 202,525 | 2,389,131,152.00 | 2,191,637,681.00 | 197,493,471.00 | 1,716,812,791.77 | 2,013,206,522.09 | -296,393,730.32 |

### 2.2 Verificación de `MES_EJE` en archivos individuales (GL + PP 0030)

**`2022-Gasto.csv`** (13 valor(es) de `MES_EJE` en GL+PP0030):

| MES_EJE | Filas GL+PP0030 | Suma MONTO_PIM (S/) | Suma MONTO_DEVENGADO (S/) |
| --- | --- | --- | --- |
| 0 | 33,713 | 1,525,851,696.00 | 0.00 |
| 1 | 9,477 | 0.00 | 51,651,106.88 |
| 2 | 12,883 | 0.00 | 79,843,750.29 |
| 3 | 14,845 | 0.00 | 114,460,282.24 |
| 4 | 14,021 | 0.00 | 89,948,388.14 |
| 5 | 15,637 | 0.00 | 106,966,761.18 |
| 6 | 14,656 | 0.00 | 101,419,154.22 |
| 7 | 15,958 | 0.00 | 111,956,928.31 |
| 8 | 14,988 | 0.00 | 109,541,847.54 |
| 9 | 14,123 | 0.00 | 101,022,797.81 |
| 10 | 14,417 | 0.00 | 118,542,931.56 |
| 11 | 14,639 | 0.00 | 108,905,262.27 |
| 12 | 18,510 | 0.00 | 169,120,379.30 |

**`2023-Gasto.csv`** (13 valor(es) de `MES_EJE` en GL+PP0030):

| MES_EJE | Filas GL+PP0030 | Suma MONTO_PIM (S/) | Suma MONTO_DEVENGADO (S/) |
| --- | --- | --- | --- |
| 0 | 37,995 | 1,741,530,408.00 | 0.00 |
| 1 | 6,849 | 0.00 | 38,245,376.67 |
| 2 | 11,606 | 0.00 | 97,087,893.28 |
| 3 | 14,054 | 0.00 | 116,398,463.99 |
| 4 | 13,588 | 0.00 | 100,255,819.12 |
| 5 | 15,564 | 0.00 | 124,434,049.69 |
| 6 | 15,083 | 0.00 | 131,201,307.27 |
| 7 | 16,738 | 0.00 | 135,391,472.42 |
| 8 | 16,377 | 0.00 | 116,864,023.77 |
| 9 | 15,793 | 0.00 | 115,077,564.37 |
| 10 | 16,119 | 0.00 | 126,002,167.31 |
| 11 | 16,457 | 0.00 | 105,137,847.44 |
| 12 | 21,020 | 0.00 | 261,186,217.88 |

**`2024-Gasto.csv`** (13 valor(es) de `MES_EJE` en GL+PP0030):

| MES_EJE | Filas GL+PP0030 | Suma MONTO_PIM (S/) | Suma MONTO_DEVENGADO (S/) |
| --- | --- | --- | --- |
| 0 | 43,027 | 2,051,842,116.00 | 0.00 |
| 1 | 10,773 | 0.00 | 62,601,301.74 |
| 2 | 14,451 | 0.00 | 110,498,512.02 |
| 3 | 15,663 | 0.00 | 123,203,850.56 |
| 4 | 18,022 | 0.00 | 122,460,573.89 |
| 5 | 18,932 | 0.00 | 153,757,282.93 |
| 6 | 16,651 | 0.00 | 128,392,356.14 |
| 7 | 18,888 | 0.00 | 171,173,344.13 |
| 8 | 17,361 | 0.00 | 134,668,062.02 |
| 9 | 16,878 | 0.00 | 147,360,841.55 |
| 10 | 17,468 | 0.00 | 167,248,961.90 |
| 11 | 17,128 | 0.00 | 175,022,434.75 |
| 12 | 22,272 | 0.00 | 324,560,860.41 |

**`2025-Gasto-Mensual.csv`** (13 valor(es) de `MES_EJE` en GL+PP0030):

| MES_EJE | Filas GL+PP0030 | Suma MONTO_PIM (S/) | Suma MONTO_DEVENGADO (S/) |
| --- | --- | --- | --- |
| 0 | 43,423 | 2,191,637,681.00 | 0.00 |
| 1 | 12,738 | 0.00 | 90,137,446.53 |
| 2 | 15,744 | 0.00 | 155,372,431.07 |
| 3 | 17,024 | 0.00 | 169,500,059.68 |
| 4 | 17,888 | 0.00 | 155,281,347.55 |
| 5 | 18,807 | 0.00 | 187,540,243.72 |
| 6 | 17,916 | 0.00 | 151,209,679.22 |
| 7 | 19,186 | 0.00 | 190,040,654.37 |
| 8 | 17,411 | 0.00 | 168,433,935.66 |
| 9 | 17,607 | 0.00 | 154,602,244.49 |
| 10 | 17,772 | 0.00 | 176,040,221.88 |
| 11 | 17,239 | 0.00 | 156,434,381.01 |
| 12 | 22,720 | 0.00 | 258,613,876.91 |

**`2026-Gasto-Mensual.csv`** (11 valor(es) de `MES_EJE` en GL+PP0030):

| MES_EJE | Filas GL+PP0030 | Suma MONTO_PIM (S/) | Suma MONTO_DEVENGADO (S/) |
| --- | --- | --- | --- |
| 0 | 39,049 | 2,389,131,152.00 | 0.00 |
| 1 | 11,926 | 0.00 | 93,331,321.61 |
| 2 | 15,118 | 0.00 | 155,051,037.30 |
| 3 | 17,015 | 0.00 | 175,753,982.03 |
| 4 | 16,578 | 0.00 | 198,891,761.57 |
| 5 | 17,077 | 0.00 | 167,572,433.06 |
| 6 | 16,840 | 0.00 | 174,114,023.51 |
| 7 | 18,576 | 0.00 | 214,365,442.74 |
| 8 | 17,234 | 0.00 | 181,807,393.47 |
| 9 | 16,661 | 0.00 | 169,209,658.88 |
| 10 | 16,451 | 0.00 | 186,715,737.60 |

## 3. Diccionario Preliminar de Variables por Fuente

### 3.1 MEF — Archivos Individuales de Gasto (`2022-Gasto.csv` a `2026-Gasto-Mensual.csv`)

- **Esquema:** 63 columnas idénticas en los 5 archivos (UTF-8, separador `,`, comillas dobles).
- **Distribución por archivo:**
  - `2022-Gasto.csv`: 10,541,598 filas totales | 5,714,797 filas GL (`M`) | 207,867 filas GL+PP0030 | nulos en `DISTRITO_EJECUTORA`: 0
  - `2023-Gasto.csv`: 10,741,794 filas totales | 5,841,903 filas GL (`M`) | 217,243 filas GL+PP0030 | nulos en `DISTRITO_EJECUTORA`: 0
  - `2024-Gasto.csv`: 11,191,966 filas totales | 6,068,354 filas GL (`M`) | 247,514 filas GL+PP0030 | nulos en `DISTRITO_EJECUTORA`: 0
  - `2025-Gasto-Mensual.csv`: 11,440,287 filas totales | 6,106,123 filas GL (`M`) | 255,475 filas GL+PP0030 | nulos en `DISTRITO_EJECUTORA`: 0
  - `2026-Gasto-Mensual.csv`: 9,404,291 filas totales | 5,007,148 filas GL (`M`) | 202,525 filas GL+PP0030 | nulos en `DISTRITO_EJECUTORA`: 0

| # | Columna | Tipo inferido (DuckDB) | Descripción preliminar / rol |
| --- | --- | --- | --- |
| 1 | ANO_EJE | BIGINT | Campo oficial Consulta Amigable MEF |
| 2 | MES_EJE | BIGINT | Campo oficial Consulta Amigable MEF |
| 3 | NIVEL_GOBIERNO | VARCHAR | Campo oficial Consulta Amigable MEF |
| 4 | NIVEL_GOBIERNO_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 5 | SECTOR | BIGINT | Campo oficial Consulta Amigable MEF |
| 6 | SECTOR_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 7 | PLIEGO | BIGINT | Campo oficial Consulta Amigable MEF |
| 8 | PLIEGO_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 9 | SEC_EJEC | BIGINT | Campo oficial Consulta Amigable MEF |
| 10 | EJECUTORA | VARCHAR | Campo oficial Consulta Amigable MEF |
| 11 | EJECUTORA_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 12 | DEPARTAMENTO_EJECUTORA | VARCHAR | Campo oficial Consulta Amigable MEF |
| 13 | DEPARTAMENTO_EJECUTORA_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 14 | PROVINCIA_EJECUTORA | VARCHAR | Campo oficial Consulta Amigable MEF |
| 15 | PROVINCIA_EJECUTORA_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 16 | DISTRITO_EJECUTORA | VARCHAR | Campo oficial Consulta Amigable MEF |
| 17 | DISTRITO_EJECUTORA_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 18 | SEC_FUNC | BIGINT | Campo oficial Consulta Amigable MEF |
| 19 | PROGRAMA_PPTO | VARCHAR | Campo oficial Consulta Amigable MEF |
| 20 | PROGRAMA_PPTO_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 21 | TIPO_ACT_PROY | BIGINT | Campo oficial Consulta Amigable MEF |
| 22 | TIPO_ACT_PROY_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 23 | PRODUCTO_PROYECTO | BIGINT | Campo oficial Consulta Amigable MEF |
| 24 | PRODUCTO_PROYECTO_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 25 | ACTIVIDAD_ACCION_OBRA | BIGINT | Campo oficial Consulta Amigable MEF |
| 26 | ACTIVIDAD_ACCION_OBRA_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 27 | FUNCION | VARCHAR | Campo oficial Consulta Amigable MEF |
| 28 | FUNCION_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 29 | DIVISION_FUNCIONAL | VARCHAR | Campo oficial Consulta Amigable MEF |
| 30 | DIVISION_FUNCIONAL_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 31 | GRUPO_FUNCIONAL | VARCHAR | Campo oficial Consulta Amigable MEF |
| 32 | GRUPO_FUNCIONAL_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 33 | META | VARCHAR | Campo oficial Consulta Amigable MEF |
| 34 | FINALIDAD | VARCHAR | Campo oficial Consulta Amigable MEF |
| 35 | META_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 36 | DEPARTAMENTO_META | VARCHAR | Campo oficial Consulta Amigable MEF |
| 37 | DEPARTAMENTO_META_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 38 | FUENTE_FINANCIAMIENTO | BIGINT | Campo oficial Consulta Amigable MEF |
| 39 | FUENTE_FINANCIAMIENTO_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 40 | RUBRO | VARCHAR | Campo oficial Consulta Amigable MEF |
| 41 | RUBRO_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 42 | TIPO_RECURSO | VARCHAR | Campo oficial Consulta Amigable MEF |
| 43 | TIPO_RECURSO_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 44 | CATEGORIA_GASTO | BIGINT | Campo oficial Consulta Amigable MEF |
| 45 | CATEGORIA_GASTO_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 46 | TIPO_TRANSACCION | BIGINT | Campo oficial Consulta Amigable MEF |
| 47 | GENERICA | BIGINT | Campo oficial Consulta Amigable MEF |
| 48 | GENERICA_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 49 | SUBGENERICA | BIGINT | Campo oficial Consulta Amigable MEF |
| 50 | SUBGENERICA_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 51 | SUBGENERICA_DET | BIGINT | Campo oficial Consulta Amigable MEF |
| 52 | SUBGENERICA_DET_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 53 | ESPECIFICA | BIGINT | Campo oficial Consulta Amigable MEF |
| 54 | ESPECIFICA_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 55 | ESPECIFICA_DET | BIGINT | Campo oficial Consulta Amigable MEF |
| 56 | ESPECIFICA_DET_NOMBRE | VARCHAR | Campo oficial Consulta Amigable MEF |
| 57 | MONTO_PIA | BIGINT | Campo oficial Consulta Amigable MEF |
| 58 | MONTO_PIM | BIGINT | Campo oficial Consulta Amigable MEF |
| 59 | MONTO_CERTIFICADO | DOUBLE | Campo oficial Consulta Amigable MEF |
| 60 | MONTO_COMPROMETIDO_ANUAL | DOUBLE | Campo oficial Consulta Amigable MEF |
| 61 | MONTO_COMPROMETIDO | DOUBLE | Campo oficial Consulta Amigable MEF |
| 62 | MONTO_DEVENGADO | DOUBLE | Campo oficial Consulta Amigable MEF |
| 63 | MONTO_GIRADO | DOUBLE | Campo oficial Consulta Amigable MEF |

**3 filas de muestra (`2025-Gasto-Mensual.csv`):**

```json
[
  {
    "ANO_EJE": "2025",
    "MES_EJE": "9",
    "NIVEL_GOBIERNO": "R",
    "NIVEL_GOBIERNO_NOMBRE": "GOBIERNOS REGIONALES",
    "SECTOR": "99",
    "SECTOR_NOMBRE": "GOBIERNOS REGIONALES",
    "PLIEGO": "441",
    "PLIEGO_NOMBRE": "GOBIERNO REGIONAL DEL DEPARTAMENTO DE ANCASH",
    "SEC_EJEC": "1480",
    "EJECUTORA": "315",
    "EJECUTORA_NOMBRE": "GOB.REG. DE ANCASH- EDUCACION - CARHUAZ",
    "DEPARTAMENTO_EJECUTORA": "02",
    "DEPARTAMENTO_EJECUTORA_NOMBRE": "ANCASH",
    "PROVINCIA_EJECUTORA": "06",
    "PROVINCIA_EJECUTORA_NOMBRE": "CARHUAZ",
    "DISTRITO_EJECUTORA": "01",
    "DISTRITO_EJECUTORA_NOMBRE": "CARHUAZ",
    "SEC_FUNC": "4",
    "PROGRAMA_PPTO": "0090",
    "PROGRAMA_PPTO_NOMBRE": "LOGROS DE APRENDIZAJE DE ESTUDIANTES DE LA EDUCACION BASICA REGULAR",
    "TIPO_ACT_PROY": "3",
    "TIPO_ACT_PROY_NOMBRE": "ACTIVIDAD",
    "PRODUCTO_PROYECTO": "3000385",
    "PRODUCTO_PROYECTO_NOMBRE": "INSTITUCIONES EDUCATIVAS CON CONDICIONES PARA EL CUMPLIMIENTO DE HORAS LECTIVAS NORMADAS",
    "ACTIVIDAD_ACCION_OBRA": "5005628",
    "ACTIVIDAD_ACCION_OBRA_NOMBRE": "CONTRATACION OPORTUNA Y PAGO DEL PERSONAL DOCENTE Y PROMOTORAS DE LAS INSTITUCIONES EDUCATIVAS DE EDUCACION BASICA REGULAR",
    "FUNCION": "22",
    "FUNCION_NOMBRE": "EDUCACION",
    "DIVISION_FUNCIONAL": "047",
    "DIVISION_FUNCIONAL_NOMBRE": "EDUCACION BASICA",
    "GRUPO_FUNCIONAL": "0104",
    "GRUPO_FUNCIONAL_NOMBRE": "EDUCACION PRIMARIA",
    "META": "00001",
    "FINALIDAD": "0161001",
    "META_NOMBRE": "CONTRATACION OPORTUNA Y PAGO DEL PERSONAL DOCENTE Y PROMOTORAS DE LAS INSTITUCIONES EDUCATIVAS DE EDUCACION BASICA REGULAR",
    "DEPARTAMENTO_META": "02",
    "DEPARTAMENTO_META_NOMBRE": "ANCASH",
    "FUENTE_FINANCIAMIENTO": "1",
    "FUENTE_FINANCIAMIENTO_NOMBRE": "RECURSOS ORDINARIOS",
    "RUBRO": "00",
    "RUBRO_NOMBRE": "RECURSOS ORDINARIOS",
    "TIPO_RECURSO": "0",
    "TIPO_RECURSO_NOMBRE": "RECURSOS ORDINARIOS",
    "CATEGORIA_GASTO": "5",
    "CATEGORIA_GASTO_NOMBRE": "GASTO CORRIENTE",
    "TIPO_TRANSACCION": "2",
    "GENERICA": "1",
    "GENERICA_NOMBRE": "PERSONAL Y OBLIGACIONES SOCIALES",
    "SUBGENERICA": "1",
    "SUBGENERICA_NOMBRE": "RETRIBUCIONES Y COMPLEMENTOS EN EFECTIVO",
    "SUBGENERICA_DET": "2",
    "SUBGENERICA_DET_NOMBRE": "PERSONAL DEL MAGISTERIO",
    "ESPECIFICA": "1",
    "ESPECIFICA_NOMBRE": "PERSONAL DEL MAGISTERIO",
    "ESPECIFICA_DET": "1",
    "ESPECIFICA_DET_NOMBRE": "PERSONAL NOMBRADO",
    "MONTO_PIA": "0",
    "MONTO_PIM": "0",
    "MONTO_CERTIFICADO": "1221324.93",
    "MONTO_COMPROMETIDO_ANUAL": "1211311.88",
    "MONTO_COMPROMETIDO": "1206297.55",
    "MONTO_DEVENGADO": "1206297.55",
    "MONTO_GIRADO": "1206297.55"
  },
  {
    "ANO_EJE": "2025",
    "MES_EJE": "9",
    "NIVEL_GOBIERNO": "R",
    "NIVEL_GOBIERNO_NOMBRE": "GOBIERNOS REGIONALES",
    "SECTOR": "99",
    "SECTOR_NOMBRE": "GOBIERNOS REGIONALES",
    "PLIEGO": "441",
    "PLIEGO_NOMBRE": "GOBIERNO REGIONAL DEL DEPARTAMENTO DE ANCASH",
    "SEC_EJEC": "1480",
    "EJECUTORA": "315",
    "EJECUTORA_NOMBRE": "GOB.REG. DE ANCASH- EDUCACION - CARHUAZ",
    "DEPARTAMENTO_EJECUTORA": "02",
    "DEPARTAMENTO_EJECUTORA_NOMBRE": "ANCASH",
    "PROVINCIA_EJECUTORA": "06",
    "PROVINCIA_EJECUTORA_NOMBRE": "CARHUAZ",
    "DISTRITO_EJECUTORA": "01",
    "DISTRITO_EJECUTORA_NOMBRE": "CARHUAZ",
    "SEC_FUNC": "34",
    "PROGRAMA_PPTO": "0090",
    "PROGRAMA_PPTO_NOMBRE": "LOGROS DE APRENDIZAJE DE ESTUDIANTES DE LA EDUCACION BASICA REGULAR",
    "TIPO_ACT_PROY": "3",
    "TIPO_ACT_PROY_NOMBRE": "ACTIVIDAD",
    "PRODUCTO_PROYECTO": "3000385",
    "PRODUCTO_PROYECTO_NOMBRE": "INSTITUCIONES EDUCATIVAS CON CONDICIONES PARA EL CUMPLIMIENTO DE HORAS LECTIVAS NORMADAS",
    "ACTIVIDAD_ACCION_OBRA": "5005629",
    "ACTIVIDAD_ACCION_OBRA_NOMBRE": "CONTRATACION OPORTUNA Y PAGO DEL PERSONAL ADMINISTRATIVO Y DE APOYO DE LAS INSTITUCIONES EDUCATIVAS DE EDUCACION BASICA REGULAR",
    "FUNCION": "22",
    "FUNCION_NOMBRE": "EDUCACION",
    "DIVISION_FUNCIONAL": "047",
    "DIVISION_FUNCIONAL_NOMBRE": "EDUCACION BASICA",
    "GRUPO_FUNCIONAL": "0105",
    "GRUPO_FUNCIONAL_NOMBRE": "EDUCACION SECUNDARIA",
    "META": "00002",
    "FINALIDAD": "0394356",
    "META_NOMBRE": "IMPLEMENTACION DE JORNADA ESCOLAR COMPLETA",
    "DEPARTAMENTO_META": "02",
    "DEPARTAMENTO_META_NOMBRE": "ANCASH",
    "FUENTE_FINANCIAMIENTO": "1",
    "FUENTE_FINANCIAMIENTO_NOMBRE": "RECURSOS ORDINARIOS",
    "RUBRO": "00",
    "RUBRO_NOMBRE": "RECURSOS ORDINARIOS",
    "TIPO_RECURSO": "0",
    "TIPO_RECURSO_NOMBRE": "RECURSOS ORDINARIOS",
    "CATEGORIA_GASTO": "5",
    "CATEGORIA_GASTO_NOMBRE": "GASTO CORRIENTE",
    "TIPO_TRANSACCION": "2",
    "GENERICA": "1",
    "GENERICA_NOMBRE": "PERSONAL Y OBLIGACIONES SOCIALES",
    "SUBGENERICA": "1",
    "SUBGENERICA_NOMBRE": "RETRIBUCIONES Y COMPLEMENTOS EN EFECTIVO",
    "SUBGENERICA_DET": "13",
    "SUBGENERICA_DET_NOMBRE": "CONTRATO ADMINISTRATIVO DE SERVICIOS",
    "ESPECIFICA": "1",
    "ESPECIFICA_NOMBRE": "CONTRATO ADMINISTRATIVO DE SERVICIOS",
    "ESPECIFICA_DET": "2",
    "ESPECIFICA_DET_NOMBRE": "CONTRATO ADMINISTRATIVO DE SERVICIOS - TRANSITORIO",
    "MONTO_PIA": "0",
    "MONTO_PIM": "0",
    "MONTO_CERTIFICADO": "38797.99",
    "MONTO_COMPROMETIDO_ANUAL": "38797.99",
    "MONTO_COMPROMETIDO": "38637.37",
    "MONTO_DEVENGADO": "38797.99",
    "MONTO_GIRADO": "38637.37"
  },
  {
    "ANO_EJE": "2025",
    "MES_EJE": "9",
    "NIVEL_GOBIERNO": "R",
    "NIVEL_GOBIERNO_NOMBRE": "GOBIERNOS REGIONALES",
    "SECTOR": "99",
    "SECTOR_NOMBRE": "GOBIERNOS REGIONALES",
    "PLIEGO": "441",
    "PLIEGO_NOMBRE": "GOBIERNO REGIONAL DEL DEPARTAMENTO DE ANCASH",
    "SEC_EJEC": "1480",
    "EJECUTORA": "315",
    "EJECUTORA_NOMBRE": "GOB.REG. DE ANCASH- EDUCACION - CARHUAZ",
    "DEPARTAMENTO_EJECUTORA": "02",
    "DEPARTAMENTO_EJECUTORA_NOMBRE": "ANCASH",
    "PROVINCIA_EJECUTORA": "06",
    "PROVINCIA_EJECUTORA_NOMBRE": "CARHUAZ",
    "DISTRITO_EJECUTORA": "01",
    "DISTRITO_EJECUTORA_NOMBRE": "CARHUAZ",
    "SEC_FUNC": "2",
    "PROGRAMA_PPTO": "0090",
    "PROGRAMA_PPTO_NOMBRE": "LOGROS DE APRENDIZAJE DE ESTUDIANTES DE LA EDUCACION BASICA REGULAR",
    "TIPO_ACT_PROY": "3",
    "TIPO_ACT_PROY_NOMBRE": "ACTIVIDAD",
    "PRODUCTO_PROYECTO": "3000385",
    "PRODUCTO_PROYECTO_NOMBRE": "INSTITUCIONES EDUCATIVAS CON CONDICIONES PARA EL CUMPLIMIENTO DE HORAS LECTIVAS NORMADAS",
    "ACTIVIDAD_ACCION_OBRA": "5005628",
    "ACTIVIDAD_ACCION_OBRA_NOMBRE": "CONTRATACION OPORTUNA Y PAGO DEL PERSONAL DOCENTE Y PROMOTORAS DE LAS INSTITUCIONES EDUCATIVAS DE EDUCACION BASICA REGULAR",
    "FUNCION": "22",
    "FUNCION_NOMBRE": "EDUCACION",
    "DIVISION_FUNCIONAL": "047",
    "DIVISION_FUNCIONAL_NOMBRE": "EDUCACION BASICA",
    "GRUPO_FUNCIONAL": "0103",
    "GRUPO_FUNCIONAL_NOMBRE": "EDUCACION INICIAL",
    "META": "00002",
    "FINALIDAD": "0267928",
    "META_NOMBRE": "PAGO DE LAS ASIGNACIONES POR TIPO Y UBICACION DE INSTITUCION EDUCATIVA",
    "DEPARTAMENTO_META": "02",
    "DEPARTAMENTO_META_NOMBRE": "ANCASH",
    "FUENTE_FINANCIAMIENTO": "1",
    "FUENTE_FINANCIAMIENTO_NOMBRE": "RECURSOS ORDINARIOS",
    "RUBRO": "00",
    "RUBRO_NOMBRE": "RECURSOS ORDINARIOS",
    "TIPO_RECURSO": "0",
    "TIPO_RECURSO_NOMBRE": "RECURSOS ORDINARIOS",
    "CATEGORIA_GASTO": "5",
    "CATEGORIA_GASTO_NOMBRE": "GASTO CORRIENTE",
    "TIPO_TRANSACCION": "2",
    "GENERICA": "1",
    "GENERICA_NOMBRE": "PERSONAL Y OBLIGACIONES SOCIALES",
    "SUBGENERICA": "1",
    "SUBGENERICA_NOMBRE": "RETRIBUCIONES Y COMPLEMENTOS EN EFECTIVO",
    "SUBGENERICA_DET": "2",
    "SUBGENERICA_DET_NOMBRE": "PERSONAL DEL MAGISTERIO",
    "ESPECIFICA": "2",
    "ESPECIFICA_NOMBRE": "OTRAS RETRIBUCIONES Y COMPLEMENTOS",
    "ESPECIFICA_DET": "1",
    "ESPECIFICA_DET_NOMBRE": "ASIGNACIONES Y BONIFICACIONES PARA EL PERSONAL DEL MAGISTERIO",
    "MONTO_PIA": "0",
    "MONTO_PIM": "0",
    "MONTO_CERTIFICADO": "19504.67",
    "MONTO_COMPROMETIDO_ANUAL": "19504.67",
    "MONTO_COMPROMETIDO": "19504.67",
    "MONTO_DEVENGADO": "19504.67",
    "MONTO_GIRADO": "19504.67"
  }
]
```

### 3.2 MEF — Consolidado Comparativo (`comparativo_gastos_2022_2026.csv`)

- **Registros:** 8,652,461 filas (8,486,592 `KEY_VALUE` distintos) | GL (`M`): 5,855,048 | GL + PP 0030: 188,936 | nulos en `DISTRITO_EJECUTORA`: 0

| # | Columna | Tipo inferido (DuckDB) |
| --- | --- | --- |
| 1 | KEY_VALUE | VARCHAR |
| 2 | NIVEL_GOBIERNO | VARCHAR |
| 3 | NIVEL_GOBIERNO_NOMBRE | VARCHAR |
| 4 | SECTOR | VARCHAR |
| 5 | SECTOR_NOMBRE | VARCHAR |
| 6 | PLIEGO | VARCHAR |
| 7 | PLIEGO_NOMBRE | VARCHAR |
| 8 | EJECUTORA | VARCHAR |
| 9 | EJECUTORA_NOMBRE | VARCHAR |
| 10 | SEC_EJEC | BIGINT |
| 11 | DEPARTAMENTO_EJECUTORA | VARCHAR |
| 12 | DEPARTAMENTO_EJECUTORA_NOMBRE | VARCHAR |
| 13 | PROVINCIA_EJECUTORA | VARCHAR |
| 14 | PROVINCIA_EJECUTORA_NOMBRE | VARCHAR |
| 15 | DISTRITO_EJECUTORA | VARCHAR |
| 16 | DISTRITO_EJECUTORA_NOMBRE | VARCHAR |
| 17 | PROGRAMA_PPTO | VARCHAR |
| 18 | PROGRAMA_PPTO_NOMBRE | VARCHAR |
| 19 | TIPO_ACT_PROY | BIGINT |
| 20 | TIPO_ACT_PROY_NOMBRE | VARCHAR |
| 21 | PRODUCTO_PROYECTO | BIGINT |
| 22 | PRODUCTO_PROYECTO_NOMBRE | VARCHAR |
| 23 | ACTIVIDAD_ACCION_OBRA | BIGINT |
| 24 | ACTIVIDAD_ACCION_OBRA_NOMBRE | VARCHAR |
| 25 | FUNCION | VARCHAR |
| 26 | FUNCION_NOMBRE | VARCHAR |
| 27 | DIVISION_FUNCIONAL | VARCHAR |
| 28 | DIVISION_FUNCIONAL_NOMBRE | VARCHAR |
| 29 | GRUPO_FUNCIONAL | VARCHAR |
| 30 | GRUPO_FUNCIONAL_NOMBRE | VARCHAR |
| 31 | META | VARCHAR |
| 32 | META_NOMBRE | VARCHAR |
| 33 | DEPARTAMENTO_META | VARCHAR |
| 34 | DEPARTAMENTO_META_NOMBRE | VARCHAR |
| 35 | FUENTE_FINANCIAMIENTO | VARCHAR |
| 36 | FUENTE_FINANCIAMIENTO_NOMBRE | VARCHAR |
| 37 | RUBRO | BIGINT |
| 38 | RUBRO_NOMBRE | VARCHAR |
| 39 | TIPO_RECURSO | VARCHAR |
| 40 | TIPO_RECURSO_NOMBRE | VARCHAR |
| 41 | CATEGORIA_GASTO | BIGINT |
| 42 | CATEGORIA_GASTO_NOMBRE | VARCHAR |
| 43 | TIPO_TRANSACCION | BIGINT |
| 44 | GENERICA | BIGINT |
| 45 | GENERICA_NOMBRE | VARCHAR |
| 46 | SUBGENERICA | BIGINT |
| 47 | SUBGENERICA_NOMBRE | VARCHAR |
| 48 | SUBGENERICA_DET | BIGINT |
| 49 | SUBGENERICA_DET_NOMBRE | VARCHAR |
| 50 | ESPECIFICA | BIGINT |
| 51 | ESPECIFICA_NOMBRE | VARCHAR |
| 52 | ESPECIFICA_DET | BIGINT |
| 53 | ESPECIFICA_DET_NOMBRE | VARCHAR |
| 54 | PIA_2022 | BIGINT |
| 55 | PIM_2022 | BIGINT |
| 56 | CERTIFICADO_2022 | DOUBLE |
| 57 | COMPROMETIDO_ANUAL_2022 | DOUBLE |
| 58 | COMPROMETIDO_2022 | DOUBLE |
| 59 | DEVENGADO_2022 | DOUBLE |
| 60 | GIRADO_2022 | DOUBLE |
| 61 | PIA_2023 | BIGINT |
| 62 | PIM_2023 | BIGINT |
| 63 | CERTIFICADO_2023 | DOUBLE |
| 64 | COMPROMETIDO_ANUAL_2023 | DOUBLE |
| 65 | COMPROMETIDO_2023 | DOUBLE |
| 66 | DEVENGADO_2023 | DOUBLE |
| 67 | GIRADO_2023 | DOUBLE |
| 68 | PIA_2024 | BIGINT |
| 69 | PIM_2024 | BIGINT |
| 70 | CERTIFICADO_2024 | DOUBLE |
| 71 | COMPROMETIDO_ANUAL_2024 | DOUBLE |
| 72 | COMPROMETIDO_2024 | DOUBLE |
| 73 | DEVENGADO_2024 | DOUBLE |
| 74 | GIRADO_2024 | DOUBLE |
| 75 | PIA_2025 | BIGINT |
| 76 | PIM_2025 | BIGINT |
| 77 | CERTIFICADO_2025 | DOUBLE |
| 78 | COMPROMETIDO_ANUAL_2025 | DOUBLE |
| 79 | COMPROMETIDO_2025 | DOUBLE |
| 80 | DEVENGADO_2025 | DOUBLE |
| 81 | GIRADO_2025 | DOUBLE |
| 82 | PIA_2026 | BIGINT |
| 83 | PIM_2026 | BIGINT |
| 84 | CERTIFICADO_2026 | DOUBLE |
| 85 | COMPROMETIDO_ANUAL_2026 | DOUBLE |
| 86 | COMPROMETIDO_2026 | DOUBLE |
| 87 | DEVENGADO_2026 | DOUBLE |
| 88 | GIRADO_2026 | DOUBLE |

**3 filas de muestra (`comparativo_gastos_2022_2026.csv`):**

```json
[
  {
    "KEY_VALUE": "C15A8229544776A51900E91E1A8BBD5B",
    "NIVEL_GOBIERNO": "M",
    "NIVEL_GOBIERNO_NOMBRE": "GOBIERNOS LOCALES",
    "SECTOR": " ",
    "SECTOR_NOMBRE": " ",
    "PLIEGO": " ",
    "PLIEGO_NOMBRE": " ",
    "EJECUTORA": "250304",
    "EJECUTORA_NOMBRE": "MUNICIPALIDAD DISTRITAL DE NESHUYA",
    "SEC_EJEC": "301864",
    "DEPARTAMENTO_EJECUTORA": "25",
    "DEPARTAMENTO_EJECUTORA_NOMBRE": "UCAYALI",
    "PROVINCIA_EJECUTORA": "03",
    "PROVINCIA_EJECUTORA_NOMBRE": "PADRE ABAD",
    "DISTRITO_EJECUTORA": "04",
    "DISTRITO_EJECUTORA_NOMBRE": "NESHUYA",
    "PROGRAMA_PPTO": "9002",
    "PROGRAMA_PPTO_NOMBRE": "ASIGNACIONES PRESUPUESTARIAS QUE NO RESULTAN EN PRODUCTOS",
    "TIPO_ACT_PROY": "3",
    "TIPO_ACT_PROY_NOMBRE": "ACTIVIDAD",
    "PRODUCTO_PROYECTO": "3999999",
    "PRODUCTO_PROYECTO_NOMBRE": "SIN PRODUCTO",
    "ACTIVIDAD_ACCION_OBRA": "5000637",
    "ACTIVIDAD_ACCION_OBRA_NOMBRE": "DEPORTE FUNDAMENTAL",
    "FUNCION": "21",
    "FUNCION_NOMBRE": "CULTURA Y DEPORTE",
    "DIVISION_FUNCIONAL": "046",
    "DIVISION_FUNCIONAL_NOMBRE": "DEPORTES",
    "GRUPO_FUNCIONAL": "0101",
    "GRUPO_FUNCIONAL_NOMBRE": "PROMOCION Y DESARROLLO DEPORTIVO",
    "META": "00001",
    "META_NOMBRE": "FOMENTAR EL DEPORTE FUNDAMENTAL",
    "DEPARTAMENTO_META": "25",
    "DEPARTAMENTO_META_NOMBRE": "UCAYALI",
    "FUENTE_FINANCIAMIENTO": "07",
    "FUENTE_FINANCIAMIENTO_NOMBRE": "FONDO DE COMPENSACION MUNICIPAL",
    "RUBRO": "5",
    "RUBRO_NOMBRE": "RECURSOS DETERMINADOS",
    "TIPO_RECURSO": "0",
    "TIPO_RECURSO_NOMBRE": "NORMAL",
    "CATEGORIA_GASTO": "5",
    "CATEGORIA_GASTO_NOMBRE": "GASTO CORRIENTE",
    "TIPO_TRANSACCION": "2",
    "GENERICA": "3",
    "GENERICA_NOMBRE": "BIENES Y SERVICIOS",
    "SUBGENERICA": "2",
    "SUBGENERICA_NOMBRE": "CONTRATACION DE SERVICIOS",
    "SUBGENERICA_DET": "7",
    "SUBGENERICA_DET_NOMBRE": "SERVICIOS PROFESIONALES Y TECNICOS",
    "ESPECIFICA": "9",
    "ESPECIFICA_NOMBRE": "SERVICIOS DE ORGANIZACION DE EVENTOS",
    "ESPECIFICA_DET": "1",
    "ESPECIFICA_DET_NOMBRE": "ORGANIZACION Y CONDUCCION DE EVENTOS DEPORTIVOS",
    "PIA_2022": "200",
    "PIM_2022": "0",
    "CERTIFICADO_2022": "0",
    "COMPROMETIDO_ANUAL_2022": "0",
    "COMPROMETIDO_2022": "0",
    "DEVENGADO_2022": "0",
    "GIRADO_2022": "0",
    "PIA_2023": "1000",
    "PIM_2023": "1000",
    "CERTIFICADO_2023": "0",
    "COMPROMETIDO_ANUAL_2023": "0",
    "COMPROMETIDO_2023": "0",
    "DEVENGADO_2023": "0",
    "GIRADO_2023": "0",
    "PIA_2024": "1000",
    "PIM_2024": "0",
    "CERTIFICADO_2024": "0",
    "COMPROMETIDO_ANUAL_2024": "0",
    "COMPROMETIDO_2024": "0",
    "DEVENGADO_2024": "0",
    "GIRADO_2024": "0",
    "PIA_2025": "1000",
    "PIM_2025": "1000",
    "CERTIFICADO_2025": "0",
    "COMPROMETIDO_ANUAL_2025": "0",
    "COMPROMETIDO_2025": "0",
    "DEVENGADO_2025": "0",
    "GIRADO_2025": "0",
    "PIA_2026": "1000",
    "PIM_2026": "1000",
    "CERTIFICADO_2026": "0",
    "COMPROMETIDO_ANUAL_2026": "0",
    "COMPROMETIDO_2026": "0",
    "DEVENGADO_2026": "0",
    "GIRADO_2026": "0"
  },
  {
    "KEY_VALUE": "FA8DD41B3CFB2B5ADD94AB0B95D04306",
    "NIVEL_GOBIERNO": "M",
    "NIVEL_GOBIERNO_NOMBRE": "GOBIERNOS LOCALES",
    "SECTOR": " ",
    "SECTOR_NOMBRE": " ",
    "PLIEGO": " ",
    "PLIEGO_NOMBRE": " ",
    "EJECUTORA": "150721",
    "EJECUTORA_NOMBRE": "MUNICIPALIDAD DISTRITAL DE SAN LORENZO DE QUINTI",
    "SEC_EJEC": "301359",
    "DEPARTAMENTO_EJECUTORA": "15",
    "DEPARTAMENTO_EJECUTORA_NOMBRE": "LIMA",
    "PROVINCIA_EJECUTORA": "07",
    "PROVINCIA_EJECUTORA_NOMBRE": "HUAROCHIRI",
    "DISTRITO_EJECUTORA": "21",
    "DISTRITO_EJECUTORA_NOMBRE": "SAN LORENZO DE QUINTI",
    "PROGRAMA_PPTO": "9001",
    "PROGRAMA_PPTO_NOMBRE": "ACCIONES CENTRALES",
    "TIPO_ACT_PROY": "3",
    "TIPO_ACT_PROY_NOMBRE": "ACTIVIDAD",
    "PRODUCTO_PROYECTO": "3999999",
    "PRODUCTO_PROYECTO_NOMBRE": "SIN PRODUCTO",
    "ACTIVIDAD_ACCION_OBRA": "5000003",
    "ACTIVIDAD_ACCION_OBRA_NOMBRE": "GESTION ADMINISTRATIVA",
    "FUNCION": "03",
    "FUNCION_NOMBRE": "PLANEAMIENTO, GESTION Y RESERVA DE CONTINGENCIA",
    "DIVISION_FUNCIONAL": "006",
    "DIVISION_FUNCIONAL_NOMBRE": "GESTION",
    "GRUPO_FUNCIONAL": "0008",
    "GRUPO_FUNCIONAL_NOMBRE": "ASESORAMIENTO Y APOYO",
    "META": "00001",
    "META_NOMBRE": "GESTION ADMINISTRATIVA",
    "DEPARTAMENTO_META": "15",
    "DEPARTAMENTO_META_NOMBRE": "LIMA",
    "FUENTE_FINANCIAMIENTO": "07",
    "FUENTE_FINANCIAMIENTO_NOMBRE": "FONDO DE COMPENSACION MUNICIPAL",
    "RUBRO": "5",
    "RUBRO_NOMBRE": "RECURSOS DETERMINADOS",
    "TIPO_RECURSO": "0",
    "TIPO_RECURSO_NOMBRE": "NORMAL",
    "CATEGORIA_GASTO": "5",
    "CATEGORIA_GASTO_NOMBRE": "GASTO CORRIENTE",
    "TIPO_TRANSACCION": "2",
    "GENERICA": "3",
    "GENERICA_NOMBRE": "BIENES Y SERVICIOS",
    "SUBGENERICA": "2",
    "SUBGENERICA_NOMBRE": "CONTRATACION DE SERVICIOS",
    "SUBGENERICA_DET": "2",
    "SUBGENERICA_DET_NOMBRE": "SERVICIOS BASICOS, COMUNICACIONES, PUBLICIDAD Y DIFUSION",
    "ESPECIFICA": "2",
    "ESPECIFICA_NOMBRE": "SERVICIOS DE TELEFONIA E INTERNET",
    "ESPECIFICA_DET": "3",
    "ESPECIFICA_DET_NOMBRE": "SERVICIO DE INTERNET",
    "PIA_2022": "0",
    "PIM_2022": "500",
    "CERTIFICADO_2022": "99",
    "COMPROMETIDO_ANUAL_2022": "99",
    "COMPROMETIDO_2022": "0",
    "DEVENGADO_2022": "0",
    "GIRADO_2022": "0",
    "PIA_2023": "0",
    "PIM_2023": "1288",
    "CERTIFICADO_2023": "1287.18",
    "COMPROMETIDO_ANUAL_2023": "1287.18",
    "COMPROMETIDO_2023": "0",
    "DEVENGADO_2023": "0",
    "GIRADO_2023": "0",
    "PIA_2024": "1000",
    "PIM_2024": "1627",
    "CERTIFICADO_2024": "1626.51",
    "COMPROMETIDO_ANUAL_2024": "1626.51",
    "COMPROMETIDO_2024": "0",
    "DEVENGADO_2024": "0",
    "GIRADO_2024": "0",
    "PIA_2025": "1000",
    "PIM_2025": "2400",
    "CERTIFICADO_2025": "2400",
    "COMPROMETIDO_ANUAL_2025": "2400",
    "COMPROMETIDO_2025": "0",
    "DEVENGADO_2025": "0",
    "GIRADO_2025": "0",
    "PIA_2026": "1000",
    "PIM_2026": "2400",
    "CERTIFICADO_2026": "2400",
    "COMPROMETIDO_ANUAL_2026": "2400",
    "COMPROMETIDO_2026": "0",
    "DEVENGADO_2026": "0",
    "GIRADO_2026": "0"
  },
  {
    "KEY_VALUE": "194C122A2463C2A9253C34CA3B3A97F8",
    "NIVEL_GOBIERNO": "M",
    "NIVEL_GOBIERNO_NOMBRE": "GOBIERNOS LOCALES",
    "SECTOR": " ",
    "SECTOR_NOMBRE": " ",
    "PLIEGO": " ",
    "PLIEGO_NOMBRE": " ",
    "EJECUTORA": "030216",
    "EJECUTORA_NOMBRE": "MUNICIPALIDAD DISTRITAL DE TALAVERA",
    "SEC_EJEC": "300275",
    "DEPARTAMENTO_EJECUTORA": "03",
    "DEPARTAMENTO_EJECUTORA_NOMBRE": "APURIMAC",
    "PROVINCIA_EJECUTORA": "02",
    "PROVINCIA_EJECUTORA_NOMBRE": "ANDAHUAYLAS",
    "DISTRITO_EJECUTORA": "16",
    "DISTRITO_EJECUTORA_NOMBRE": "TALAVERA",
    "PROGRAMA_PPTO": "9002",
    "PROGRAMA_PPTO_NOMBRE": "ASIGNACIONES PRESUPUESTARIAS QUE NO RESULTAN EN PRODUCTOS",
    "TIPO_ACT_PROY": "2",
    "TIPO_ACT_PROY_NOMBRE": "PROYECTO",
    "PRODUCTO_PROYECTO": "2453838",
    "PRODUCTO_PROYECTO_NOMBRE": "MEJORAMIENTO Y AMPLIACION DE LOS SERVICIOS DEL PARQUE DE LA FAMILIA EN LA LOCALIDAD DE TALAVERA DEL DISTRITO DE TALAVERA - PROVINCIA DE ANDAHUAYLAS - DEPARTAMENTO DE APURIMAC",
    "ACTIVIDAD_ACCION_OBRA": "4000219",
    "ACTIVIDAD_ACCION_OBRA_NOMBRE": "MEJORAMIENTO DE PARQUES",
    "FUNCION": "17",
    "FUNCION_NOMBRE": "AMBIENTE",
    "DIVISION_FUNCIONAL": "055",
    "DIVISION_FUNCIONAL_NOMBRE": "GESTION INTEGRAL DE LA CALIDAD AMBIENTAL",
    "GRUPO_FUNCIONAL": "0125",
    "GRUPO_FUNCIONAL_NOMBRE": "CONSERVACION Y AMPLIACION DE LAS AREAS VERDES Y ORNATO PUBLICO",
    "META": "00001",
    "META_NOMBRE": "MEJORAMIENTO Y AMPLIACION DE LOS SERVICIOS DEL PARQUE DE LA FAMILIA EN LA LOCALIDAD DE TALAVERA DEL DISTRITO DE TALAVERA - ANDAHUAYLAS - APURIMAC",
    "DEPARTAMENTO_META": "03",
    "DEPARTAMENTO_META_NOMBRE": "APURIMAC",
    "FUENTE_FINANCIAMIENTO": "18",
    "FUENTE_FINANCIAMIENTO_NOMBRE": "CANON Y SOBRECANON, REGALIAS, RENTA DE ADUANAS Y PARTICIPACIONES",
    "RUBRO": "5",
    "RUBRO_NOMBRE": "RECURSOS DETERMINADOS",
    "TIPO_RECURSO": "22",
    "TIPO_RECURSO_NOMBRE": "SUB CUENTA - REGALIA CONTRACTUAL",
    "CATEGORIA_GASTO": "6",
    "CATEGORIA_GASTO_NOMBRE": "GASTO DE CAPITAL",
    "TIPO_TRANSACCION": "2",
    "GENERICA": "6",
    "GENERICA_NOMBRE": "ADQUISICION DE ACTIVOS NO FINANCIEROS",
    "SUBGENERICA": "2",
    "SUBGENERICA_NOMBRE": "CONSTRUCCION DE EDIFICIOS Y ESTRUCTURAS",
    "SUBGENERICA_DET": "3",
    "SUBGENERICA_DET_NOMBRE": "OTRAS ESTRUCTURAS",
    "ESPECIFICA": "6",
    "ESPECIFICA_NOMBRE": "PLAZUELAS, PARQUES Y JARDINES",
    "ESPECIFICA_DET": "5",
    "ESPECIFICA_DET_NOMBRE": "COSTO DE CONSTRUCCION POR ADMINISTRACION DIRECTA - SERVICIOS",
    "PIA_2022": "0",
    "PIM_2022": "0",
    "CERTIFICADO_2022": "0",
    "COMPROMETIDO_ANUAL_2022": "0",
    "COMPROMETIDO_2022": "180499",
    "DEVENGADO_2022": "180499",
    "GIRADO_2022": "180499",
    "PIA_2023": "0",
    "PIM_2023": "0",
    "CERTIFICADO_2023": "0",
    "COMPROMETIDO_ANUAL_2023": "0",
    "COMPROMETIDO_2023": "0",
    "DEVENGADO_2023": "0",
    "GIRADO_2023": "0",
    "PIA_2024": "0",
    "PIM_2024": "0",
    "CERTIFICADO_2024": "0",
    "COMPROMETIDO_ANUAL_2024": "0",
    "COMPROMETIDO_2024": "0",
    "DEVENGADO_2024": "0",
    "GIRADO_2024": "0",
    "PIA_2025": "0",
    "PIM_2025": "0",
    "CERTIFICADO_2025": "0",
    "COMPROMETIDO_ANUAL_2025": "0",
    "COMPROMETIDO_2025": "0",
    "DEVENGADO_2025": "0",
    "GIRADO_2025": "0",
    "PIA_2026": "0",
    "PIM_2026": "0",
    "CERTIFICADO_2026": "0",
    "COMPROMETIDO_ANUAL_2026": "0",
    "COMPROMETIDO_2026": "0",
    "DEVENGADO_2026": "0",
    "GIRADO_2026": "0"
  }
]
```

### 3.3 SIDPOL (`SIDPOL_Peru_2018_2026.xlsx`)

- **Hojas detectadas (7):** `Temp2, Temp3, Temp4, Temp5, Temp5.2, Temp6, Temp7`

#### Hoja `Temp2` (12,524 filas × 5 columnas)

| Columna | Tipo lectura | No nulos | Nulos | Valores únicos |
| --- | --- | --- | --- | --- |
| ANIO | str | 12,524 | 0 | 9 |
| MES | str | 12,524 | 0 | 12 |
| DPTO_HECHO_NEW | str | 12,524 | 0 | 26 |
| ES_DELITO_x | str | 12,524 | 0 | 5 |
| n_dist_ID_DGC | str | 12,524 | 0 | 2,159 |

**Valores únicos de años / delitos / modalidades:**

- **ANIO:** `2023` (1,542), `2024` (1,538), `2022` (1,535), `2025` (1,518), `2021` (1,514), `2019` (1,510), `2020` (1,502), `2018` (1,488), `2026` (377)
- **ES_DELITO_x:** `1.Delitos` (2,574), `2.Faltas` (2,574), `4.Violencia contra la mujer e int` (2,574), `Otros` (2,515), `3. Niños y adolescentes` (2,287)

**Cobertura de meses (`MES`) por `ANIO`:**

- `2018`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2019`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2020`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2021`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2022`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2023`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2024`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2025`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2026`: 3 mes(es) -> `['1', '2', '3']`

**Columnas geográficas / UBIGEO en esta hoja:**

- `DPTO_HECHO_NEW`: 26 únicos | longitudes={'8': 2413, '5': 2398, '6': 1421, '11': 986, '7': 985, '10': 977, '18': 495, '4': 493, '3': 492, '9': 490, '23': 489, '12': 443, '13': 442} | ejemplos=['AMAZONAS', 'ANCASH', 'APURIMAC', 'AREQUIPA', 'AYACUCHO', 'CAJAMARCA', 'CUSCO', 'HUANCAVELICA']
- `n_dist_ID_DGC`: 2159 únicos | longitudes={'3': 4971, '2': 3344, '1': 2453, '4': 1670, '5': 86} | ejemplos=['429', '45', '200', '4', '918', '256', '2', '611']

**3 filas de muestra:**

```json
[
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "ES_DELITO_x": "1.Delitos",
    "n_dist_ID_DGC": "429"
  },
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "ES_DELITO_x": "2.Faltas",
    "n_dist_ID_DGC": "45"
  },
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "ES_DELITO_x": "4.Violencia contra la mujer e int",
    "n_dist_ID_DGC": "200"
  }
]
```

#### Hoja `Temp3` (15,418 filas × 5 columnas)

| Columna | Tipo lectura | No nulos | Nulos | Valores únicos |
| --- | --- | --- | --- | --- |
| ANIO | str | 15,418 | 0 | 9 |
| MES | str | 15,418 | 0 | 12 |
| DPTO_HECHO_NEW | str | 15,418 | 0 | 26 |
| PRINCIPALES_TIPOS | str | 15,418 | 0 | 6 |
| n_dist_ID_DGC | str | 15,418 | 0 | 1,524 |

**Valores únicos de años / delitos / modalidades:**

- **ANIO:** `2021` (1,872), `2022` (1,872), `2023` (1,872), `2024` (1,872), `2025` (1,872), `2020` (1,869), `2019` (1,867), `2018` (1,854), `2026` (468)
- **PRINCIPALES_TIPOS:** `Delitos patrimoniales` (2,574), `Delitos contra la seguridad pública` (2,574), `Delitos contra la vida, el cuerpo y la salud` (2,574), `Delitos contra la libertad` (2,574), `Otros delitos` (2,564), `Delitos contra la administración pública` (2,558)

**Cobertura de meses (`MES`) por `ANIO`:**

- `2018`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2019`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2020`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2021`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2022`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2023`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2024`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2025`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2026`: 3 mes(es) -> `['1', '2', '3']`

**Columnas geográficas / UBIGEO en esta hoja:**

- `DPTO_HECHO_NEW`: 26 únicos | longitudes={'5': 2970, '8': 2969, '6': 1781, '7': 1188, '11': 1188, '10': 1188, '9': 594, '3': 594, '18': 594, '23': 594, '4': 593, '13': 589, '12': 576} | ejemplos=['AMAZONAS', 'ANCASH', 'APURIMAC', 'AREQUIPA', 'AYACUCHO', 'CAJAMARCA', 'CUSCO', 'HUANCAVELICA']
- `n_dist_ID_DGC`: 1524 únicos | longitudes={'2': 7505, '3': 6038, '1': 1067, '4': 740, '5': 68} | ejemplos=['244', '38', '99', '24', '5', '23', '493', '203']

**3 filas de muestra:**

```json
[
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PRINCIPALES_TIPOS": "Delitos patrimoniales",
    "n_dist_ID_DGC": "244"
  },
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PRINCIPALES_TIPOS": "Delitos contra la seguridad pública",
    "n_dist_ID_DGC": "38"
  },
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PRINCIPALES_TIPOS": "Delitos contra la vida, el cuerpo y la salud",
    "n_dist_ID_DGC": "99"
  }
]
```

#### Hoja `Temp4` (18,666 filas × 5 columnas)

| Columna | Tipo lectura | No nulos | Nulos | Valores únicos |
| --- | --- | --- | --- | --- |
| ANIO | str | 18,666 | 0 | 9 |
| MES | str | 18,666 | 0 | 12 |
| DPTO_HECHO_NEW | str | 18,666 | 0 | 26 |
| PMODALIDADES | str | 18,666 | 0 | 9 |
| n_dist_ID_DGC | str | 18,666 | 0 | 1,488 |

**Valores únicos de años / delitos / modalidades:**

- **ANIO:** `2024` (2,357), `2025` (2,345), `2023` (2,320), `2022` (2,298), `2021` (2,250), `2019` (2,210), `2020` (2,186), `2018` (2,134), `2026` (566)
- **PMODALIDADES:** `Hurto` (2,574), `Otros` (2,574), `Violación de la libertad sexual` (2,574), `Robo` (2,573), `Estafa` (2,567), `Extorsión` (2,334), `Secuestro` (2,189), `Corrupción` (1,077), `Sicariato` (204)

**Cobertura de meses (`MES`) por `ANIO`:**

- `2018`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2019`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2020`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2021`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2022`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2023`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2024`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2025`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2026`: 3 mes(es) -> `['1', '2', '3']`

**Columnas geográficas / UBIGEO en esta hoja:**

- `DPTO_HECHO_NEW`: 26 únicos | longitudes={'5': 3616, '8': 3486, '6': 2130, '11': 1516, '10': 1489, '7': 1430, '18': 837, '23': 747, '3': 740, '9': 733, '4': 685, '13': 641, '12': 616} | ejemplos=['AMAZONAS', 'ANCASH', 'APURIMAC', 'AREQUIPA', 'AYACUCHO', 'CAJAMARCA', 'CUSCO', 'HUANCAVELICA']
- `n_dist_ID_DGC`: 1488 únicos | longitudes={'2': 7086, '3': 6097, '1': 4851, '4': 632} | ejemplos=['8', '2', '148', '230', '27', '16', '1', '15']

**3 filas de muestra:**

```json
[
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PMODALIDADES": "Estafa",
    "n_dist_ID_DGC": "8"
  },
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PMODALIDADES": "Extorsión",
    "n_dist_ID_DGC": "2"
  },
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PMODALIDADES": "Hurto",
    "n_dist_ID_DGC": "148"
  }
]
```

#### Hoja `Temp5` (311,322 filas × 9 columnas)

| Columna | Tipo lectura | No nulos | Nulos | Valores únicos |
| --- | --- | --- | --- | --- |
| ANIO | str | 311,322 | 0 | 9 |
| MES | str | 311,322 | 0 | 12 |
| DPTO_HECHO_NEW | str | 311,322 | 0 | 26 |
| PROV_HECHO | str | 311,322 | 0 | 195 |
| DIST_HECHO | str | 311,322 | 0 | 1,683 |
| UBIGEO_HECHO | str | 311,322 | 0 | 1,834 |
| PRINCIPALES_TIPOS | str | 311,322 | 0 | 6 |
| n_dist_ID_DGC | str | 311,322 | 0 | 1,015 |
| DIST_EMERGENCIA | str | 311,322 | 0 | 2 |

**Valores únicos de años / delitos / modalidades:**

- **ANIO:** `2024` (41,747), `2023` (40,956), `2022` (40,725), `2025` (40,615), `2021` (38,810), `2020` (34,961), `2019` (34,102), `2018` (29,919), `2026` (9,487)
- **PRINCIPALES_TIPOS:** `Delitos patrimoniales` (84,888), `Delitos contra la vida, el cuerpo y la salud` (67,235), `Delitos contra la libertad` (55,739), `Delitos contra la seguridad pública` (41,785), `Otros delitos` (32,336), `Delitos contra la administración pública` (29,339)

**Cobertura de meses (`MES`) por `ANIO`:**

- `2018`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2019`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2020`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2021`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2022`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2023`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2024`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2025`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2026`: 3 mes(es) -> `['1', '2', '3']`

**Columnas geográficas / UBIGEO en esta hoja:**

- `DPTO_HECHO_NEW`: 26 únicos | longitudes={'5': 69113, '8': 56067, '11': 36384, '10': 29576, '6': 27371, '18': 23501, '9': 16152, '7': 15410, '3': 14484, '4': 10949, '12': 5991, '23': 3414, '13': 2910} | ejemplos=['AMAZONAS', 'ANCASH', 'APURIMAC', 'AREQUIPA', 'AYACUCHO', 'CAJAMARCA', 'CUSCO', 'HUANCAVELICA']
- `PROV_HECHO`: 195 únicos | longitudes={'8': 62402, '5': 48439, '6': 43516, '4': 36336, '7': 30549, '9': 23639, '10': 20446, '11': 12482, '13': 7048, '12': 6514, '3': 6243, '16': 3695, '14': 2167, '20': 1877, '21': 1872, '15': 1086, '17': 981, '22': 846, '23': 595, '18': 322, '25': 267} | ejemplos=['BAGUA', 'BONGARA', 'CHACHAPOYAS', 'CONDORCANQUI', 'LUYA', 'RODRIGUEZ DE MENDOZA', 'UTCUBAMBA', 'AIJA']
- `DIST_HECHO`: 1683 únicos | longitudes={'8': 41800, '5': 38118, '7': 38099, '6': 34997, '10': 33812, '9': 30298, '11': 22248, '12': 14721, '4': 11577, '13': 8664, '17': 6763, '14': 5113, '20': 3582, '18': 3082, '16': 2784, '21': 2405, '15': 2399, '22': 2306, '19': 2186, '3': 2028, '23': 1482, '29': 590, '36': 540, '26': 528, '25': 449, '24': 301, '27': 191, '35': 148, '28': 111} | ejemplos=['ARAMANGO', 'BAGUA', 'COPALLIN', 'IMAZA', 'LA PECA', 'CUISPES', 'FLORIDA', 'JAZAN']
- `UBIGEO_HECHO`: 1834 únicos | longitudes={'6': 193348, '5': 117974} | ejemplos=['10202', '10201', '10203', '10205', '10206', '10305', '10306', '10307']
- `n_dist_ID_DGC`: 1015 únicos | longitudes={'1': 249318, '2': 54654, '3': 7165, '4': 185} | ejemplos=['3', '45', '16', '13', '5', '1', '2', '4']
- `DIST_EMERGENCIA`: 2 únicos | longitudes={'1': 311322} | ejemplos=['0', '1']

**3 filas de muestra:**

```json
[
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "BAGUA",
    "DIST_HECHO": "ARAMANGO",
    "UBIGEO_HECHO": "10202",
    "PRINCIPALES_TIPOS": "Delitos contra la libertad",
    "n_dist_ID_DGC": "3",
    "DIST_EMERGENCIA": "0"
  },
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "BAGUA",
    "DIST_HECHO": "BAGUA",
    "UBIGEO_HECHO": "10201",
    "PRINCIPALES_TIPOS": "Delitos patrimoniales",
    "n_dist_ID_DGC": "45",
    "DIST_EMERGENCIA": "0"
  },
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "BAGUA",
    "DIST_HECHO": "BAGUA",
    "UBIGEO_HECHO": "10201",
    "PRINCIPALES_TIPOS": "Delitos contra la seguridad pública",
    "n_dist_ID_DGC": "16",
    "DIST_EMERGENCIA": "0"
  }
]
```

#### Hoja `Temp5.2` (251,447 filas × 9 columnas)

| Columna | Tipo lectura | No nulos | Nulos | Valores únicos |
| --- | --- | --- | --- | --- |
| ANIO | str | 251,447 | 0 | 9 |
| MES | str | 251,447 | 0 | 12 |
| DPTO_HECHO_NEW | str | 251,447 | 0 | 26 |
| PROV_HECHO | str | 251,447 | 0 | 195 |
| DIST_HECHO | str | 251,447 | 0 | 1,683 |
| UBIGEO_HECHO | str | 251,447 | 0 | 1,834 |
| P_MODALIDADES | str | 251,447 | 0 | 5 |
| n_dist_ID_DGC | str | 251,447 | 0 | 728 |
| DIST_EMERGENCIA | str | 251,447 | 0 | 2 |

**Valores únicos de años / delitos / modalidades:**

- **ANIO:** `2024` (35,348), `2023` (35,114), `2025` (33,567), `2022` (33,093), `2021` (30,019), `2019` (26,623), `2020` (26,180), `2018` (23,832), `2026` (7,671)
- **P_MODALIDADES:** `Otros` (96,240), `Hurto` (64,902), `Robo` (42,077), `Estafa` (29,427), `Extorsión` (18,801)

**Cobertura de meses (`MES`) por `ANIO`:**

- `2018`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2019`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2020`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2021`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2022`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2023`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2024`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2025`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`
- `2026`: 3 mes(es) -> `['1', '2', '3']`

**Columnas geográficas / UBIGEO en esta hoja:**

- `DPTO_HECHO_NEW`: 26 únicos | longitudes={'5': 54257, '8': 44459, '11': 31722, '10': 23630, '6': 22082, '18': 19529, '9': 12288, '3': 12251, '7': 12126, '4': 9041, '12': 5018, '23': 2908, '13': 2136} | ejemplos=['AMAZONAS', 'ANCASH', 'APURIMAC', 'AREQUIPA', 'AYACUCHO', 'CAJAMARCA', 'CUSCO', 'HUANCAVELICA']
- `PROV_HECHO`: 195 únicos | longitudes={'8': 50041, '5': 39056, '6': 36350, '4': 29802, '7': 24635, '9': 18760, '10': 16696, '11': 9386, '13': 5322, '3': 5235, '12': 5034, '16': 2936, '14': 1816, '20': 1492, '21': 1481, '15': 908, '17': 762, '22': 731, '23': 492, '18': 277, '25': 235} | ejemplos=['BAGUA', 'BONGARA', 'CHACHAPOYAS', 'CONDORCANQUI', 'LUYA', 'RODRIGUEZ DE MENDOZA', 'UTCUBAMBA', 'AIJA']
- `DIST_HECHO`: 1683 únicos | longitudes={'8': 33883, '7': 31017, '5': 30204, '6': 28361, '10': 26901, '9': 24399, '11': 17954, '12': 12032, '4': 9540, '13': 6946, '17': 5596, '14': 4099, '20': 2974, '18': 2427, '16': 2363, '15': 1943, '22': 1865, '21': 1829, '19': 1829, '3': 1677, '23': 1219, '26': 469, '29': 452, '36': 436, '25': 361, '24': 241, '27': 177, '35': 144, '28': 109} | ejemplos=['ARAMANGO', 'BAGUA', 'COPALLIN', 'IMAZA', 'LA PECA', 'CUISPES', 'FLORIDA', 'JAZAN']
- `UBIGEO_HECHO`: 1834 únicos | longitudes={'6': 158743, '5': 92704} | ejemplos=['10202', '10201', '10203', '10205', '10206', '10305', '10306', '10307']
- `n_dist_ID_DGC`: 728 únicos | longitudes={'1': 183341, '2': 58756, '3': 9347, '4': 3} | ejemplos=['3', '2', '25', '47', '7', '1', '11', '52']
- `DIST_EMERGENCIA`: 2 únicos | longitudes={'1': 251447} | ejemplos=['0', '1']

**3 filas de muestra:**

```json
[
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "BAGUA",
    "DIST_HECHO": "ARAMANGO",
    "UBIGEO_HECHO": "10202",
    "P_MODALIDADES": "Otros",
    "n_dist_ID_DGC": "3",
    "DIST_EMERGENCIA": "0"
  },
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "BAGUA",
    "DIST_HECHO": "BAGUA",
    "UBIGEO_HECHO": "10201",
    "P_MODALIDADES": "Estafa",
    "n_dist_ID_DGC": "2",
    "DIST_EMERGENCIA": "0"
  },
  {
    "ANIO": "2018",
    "MES": "1",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "BAGUA",
    "DIST_HECHO": "BAGUA",
    "UBIGEO_HECHO": "10201",
    "P_MODALIDADES": "Hurto",
    "n_dist_ID_DGC": "25",
    "DIST_EMERGENCIA": "0"
  }
]
```

#### Hoja `Temp6` (134,368 filas × 10 columnas)

| Columna | Tipo lectura | No nulos | Nulos | Valores únicos |
| --- | --- | --- | --- | --- |
| ANIO | str | 134,368 | 0 | 1 |
| MES | str | 134,368 | 0 | 12 |
| UBIGEO_HECHO | str | 134,368 | 0 | 1,684 |
| DPTO_HECHO_NEW | str | 134,368 | 0 | 26 |
| PROV_HECHO | str | 134,368 | 0 | 195 |
| DIST_HECHO | str | 134,368 | 0 | 1,552 |
| TIPO | str | 134,368 | 0 | 21 |
| SUB_TIPO | str | 134,368 | 0 | 67 |
| MODALIDAD | str | 134,368 | 0 | 376 |
| n_dist_ID_DGC | str | 134,368 | 0 | 266 |

**Valores únicos de años / delitos / modalidades:**

- **ANIO:** `2025` (134,368)
- **TIPO:** `PATRIMONIO (DELITO)` (63,729), `LIBERTAD (DELITO)` (22,176), `VIDA, EL CUERPO Y LA SALUD (DELITO)` (20,850), `SEGURIDAD PUBLICA (DELITO)` (11,743), `ADMINISTRACION PUBLICA (DELITO)` (6,560), `FAMILIA (DELITO)` (3,299), `FE PUBLICA (DELITO)` (2,179), `TRANQUILIDAD PUBLICA (DELITO)` (900), `AMBIENTALES(DELITO)` (644), `CONTRA LA DIGNIDAD HUMANA` (585), `HONOR (DELITO)` (569), `DERECHOS INTELECTUALES (DELITO)` (389), `ORDEN FINANCIERO Y MONETARIO (DELITO)` (379), `PATRIMONIO CULTURAL (DELITO)` (98), `TRIBUTARIOS (DELITO)` (95), `CONFIANZA Y LA BUENA FE EN LOS NEGOCIOS (DELITO)` (86), `ORDEN ECONOMICO (DELITO)` (48), `ESTADO Y LA DEFENSA NACIONAL (DELITO)` (15), `VOLUNTAD POPULAR (DELITO)` (11), `HUMANIDAD (DELITO)` (8), `PODERES DEL ESTADO Y EL ORDEN CONSTITUCIONAL (DELITO)` (5)
- **SUB_TIPO:** `HURTO` (22,110), `LESIONES` (15,320), `ROBO` (12,665), `VIOLACION DE LA LIBERTAD SEXUAL` (12,541), `PELIGRO COMUN` (8,420), `USURPACION` (6,345), `ESTAFA Y OTRAS DEFRAUDACIONES` (6,091), `DAÑOS` (6,064), `VIOLACION DE LA LIBERTAD PERSONAL` (5,674), `HOMICIDIO` (4,595), `EXTORSION` (4,543), `COMETIDOS POR PARTICULARES` (4,036), `SALUD PUBLICA` (3,031), `ATENTADOS CONTRA LA PATRIA POTESTAD` (2,773), `APROPIACION ILICITA` (2,647), `RECEPTACION` (2,267), `VIOLACION DE DOMICILIO` (2,002), `COMETIDOS POR FUNCIONARIOS PUBLICOS` (1,682), `VIOLACION DE LA INTIMIDAD` (1,323), `DISPOSICIONES COMUNES` (1,220), `ABIGEATO` (965), `FALSIFICACION DE DOCUMENTOS EN GENERAL` (878), `ADMINISTRACION DE JUSTICIA` (842), `EXPOSICION A PELIGRO O ABANDONO DE PERSONAS EN PELIGRO` (545), `PAZ PUBLICA` (536), `OMISION DE ASISTENCIA FAMILIAR` (519), `ABORTO` (390), `OFENSAS AL PUDOR PUBLICO` (378), `DIFAMACION` (375), `CONTRA LOS RECURSOS NATURALES` (375), `CONTRA LA HUMANIDAD` (372), `PROPIEDAD INDUSTRIAL` (356), `MONETARIOS (DELITOS)` (345), `EXPLOTACION` (296), `TRATA DE PERSONAS` (289), `DELITO DE CONTAMINACION` (269), `MEDIOS DE TRANSPORTE, COMUNICACIONES Y OTROS SERVICIOS PUBLICOS` (217), `PROXENETISMO` (157), `CALUMNIA` (117), `BIENES CULTURALES` (98), `FALSIFICACION DE SELLOS, TIMBRES Y MARCAS OFICIALES` (82), `INJURIA` (77), `CONTRA EL ORDEN MIGRATORIO` (75), `ELABORACION Y COMERCIO CLANDESTINO DE PRODUCTOS` (73), `VIOLACION DE LA LIBERTAD DE TRABAJO` (69), `USURA` (68), `FINANCIEROS (DELITOS)` (34), `DERECHOS DE AUTOR Y CONEXOS` (33), `FRAUDE EN LA ADMINISTRACION DE PERSONAS JURIDICAS` (32), `OTROS DELITOS ECONOMICOS` (25), `CONTRABANDO` (21), `LIBRAMIENTOS INDEBIDOS` (17), `VIOLACION DEL SECRETO DE LAS COMUNICACIONES` (16), `ABUSO DEL PODER ECONOMICO` (12), `DERECHO DE SUFRAGIO` (11), `ATENTADOS CONTRA LA SEGURIDAD NACIONAL Y TRAICION A LA PATRIA` (8), `VENTA ILICITA DE MERCADERIAS` (8), `COMPROMETEN LAS RELACIONES EXTERIORES DEL ESTADO` (7), `VIOLACION DE LA LIBERTAD DE EXPRESION` (7), `VIOLACION DEL SECRETO PROFESIONAL` (6), `DELITOS CONTRA EL ESTADO CIVIL` (5), `REBELION, SEDICION Y MOTIN` (4), `ACAPARAMIENTO, ESPECULACION Y ADULTERACION` (3), `VIOLACION DE LA LIBERTAD DE REUNION` (3), `MATRIMONIOS ILEGALES` (2), `DEFRAUDACION FISCAL` (1), `QUIEBRA` (1)
- **MODALIDAD:** `LESIONES` (6,445), `HURTO` (6,205), `CONDUCCION EN ESTADO DE EBRIEDAD O DROGADICCION` (4,990), `USURPACION` (4,849), `ESTAFA` (4,414), `HURTO AGRAVADO` (4,408), `DAÑO SIMPLE` (3,849), `HURTO DE VEHICULO` (3,347), `LESIONES LEVES` (3,274), `EXTORSION` (3,151), `ROBO AGRAVADO` (3,079), `VIOLACION SEXUAL` (2,902), `DESOBEDIENCIA O RESISTENCIA A LA AUTORIDAD` (2,761), `ROBO` (2,750), `ACTOS CONTRA EL PUDOR DE MENORES` (2,469), `RECEPTACION` (2,267), `ROBO AGRAVADO A MANO ARMADA` (2,257), `ACOSO` (2,246), `HURTO DE CELULAR` (2,172), `COACCION` (1,988), `VIOLACION DE DOMICILIO` (1,935), `VIOLACION SEXUAL DE MENOR DE 14 AÑOS` (1,894), `HURTO AGRAVADO DURANTE LA NOCHE` (1,859), `HURTO DE ACCESORIOS Y AUTOPARTES DE VEHICULOS` (1,859), `AGRESIONES EN CONTRA DE LAS MUJERES O INTEGRANTES DEL GRUPO FAMILIAR` (1,826), `SUSTRACCION DE MENOR` (1,671), `APROPIACION ILICITA COMUN` (1,651), `HURTO AGRAVADO EN CASA HABITADA` (1,646), `LESIONES CULPOSAS` (1,644), `TENTATIVA DE HOMICIDIO` (1,622), `ESTAFA AGRAVADA` (1,616), `ACTOS CONTRA EL PUDOR` (1,580), `USURPACION AGRAVADA` (1,433), `TENTATIVA DE VIOLACION SEXUAL` (1,403), `ACOSO SEXUAL` (1,365), `LESIONES GRAVES` (1,302), `DAÑO AGRAVADO` (1,277), `FALSEDAD GENERICA` (1,217), `ASALTO Y ROBO DE VEHICULOS` (1,181), `TENTATIVA DE ROBO` (1,159), `INDUCCION A LA FUGA DE MENOR` (1,078), `FABRICACION, SUMINISTRO O TENENCIA DE MATERIALES PELIGROSOS (ARMAS, EXPLOSIVOS)` (1,072), `ABUSO DE AUTORIDAD` (1,043), `ROBO DE CELULAR` (1,028), `TRAFICO ILICITO DE DROGAS` (1,011), `MICROCOMERCIALIZACION DE DROGAS` (988), `EXTORSION AGRAVADA` (977), `ABANDONO Y ACTOS DE CRUELDAD CONTRA ANIMALES DOMESTICOS Y SILVESTRES` (935), `APROPIACION IRREGULAR` (882), `HURTO DE GANADO` (842), `LESIONES GRAVES POR VIOLENCIA CONTRA LAS MUJERES E INTEGRANTES DEL GRUPO FAMILIAR` (780), `SECUESTRO` (749), `HOMICIDIO CULPOSO` (718), `VIOLACION DE LA INTIMIDAD` (711), `FABRICACION,COMERCIALIZACION,USO O PORTE DE ARMAS` (695), `FALSIFICACION DE DOCUMENTOS` (673), `HOMICIDIO POR PAF` (662), `ROBO AGRAVADO DURANTE LA NOCHE O EN LUGAR DESOLADO` (608), `VIOLENCIA CONTRA LA AUTORIDAD PARA IMPEDIR EL EJERCICIO DE SUS FUNCIONES` (578), `PELIGRO POR MEDIO DE INCENDIO O EXPLOSION` (559), `ROBO AGRAVADO EN BANDA` (531), `HOMICIDIO SIMPLE` (518), `HURTO FRUSTRADO` (517), `PROMOCION O FAVORECIMIENTO AL TRAFICO ILICITO DE DROGAS` (510), `DIFUSION DE IMAGENES ,MATERIALES AUDIOVISUALES O AUDIOS C/CONTENIDO SEXUAL` (499), `PRODUCCION DE PELIGRO EN EL SERVICIO PUBLICO DE TRANSPORTE DE PASAJEROS` (470), `TENTATIVA DE FEMINICIDIO` (458), `OMISION DE PRESTACION DE ALIMENTOS` (447), `CHANTAJE SEXUAL` (425), `CHANTAJE` (415), `EXPOSICION O ABANDONO PELIGROSO` (397), `DIFAMACION` (375), `TENTATIVA DE SECUESTRO` (339), `HOMICIDIO CALIFICADO - ASESINATO` (338), `FUGA DEL LUGAR DEL ACCIDENTE DE TRANSITO` (283), `EXHIBICIONES Y PUBLICACIONES OBSENAS` (263), `DISCRIMINACION E INCITACION  A LA DISCRIMINACION` (244), `TRATA DE PERSONAS` (223), `MARCAJE O REGLAJE` (209), `INGRESO INDEBIDO DE EQUIPOS O SISTEMAS DE COMUNICACION, FOTOGRAFIA Y/O FILMACION EN CENTROS DE DETEN` (207), `FABRICACION,SUMINISTRO O TENENCIA DE MATERIALES PELIGROSOS Y RESIDUOS PELIGROSOS` (204), `ACOSO AGRAVADO` (193), `VIOLACION A PERSONA EN ESTADO DE INCONSCIENCIA` (186), `BANDA CRIMINAL` (186), `FALSEDAD IDEOLOGICA` (182), `TRAFICO DE MONEDA FALSA` (177), `TRAFICO ILEGAL DE PRODUCTOS FORESTALES MADERABLES` (176), `AUTOABORTO` (176), `OMISION, REHUSAMIENTO O DEMORA DE ACTOS FUNCIONALES` (172), `DAÑOS DE OBRAS PARA LA DEFENSA COMUN` (147), `ENTORPECIMIENTO AL FUNCIONAMIENTO DE SERVICIOS PUBLICOS` (146), `USURPACION DE FUNCION PUBLICA` (142), `FUGA EN ACCIDENTE DE TRANSITO` (142), `ACOSO SEXUAL AGRAVADO` (141), `CONTAMINACION DEL MEDIO AMBIENTE` (126), `PENALIZACION DE LA CLONACION O ADULTERACION DE TERMINALES DE TELECOMUNICACIONES` (123), `USO DE ARMAS EN ESTADO DE EBRIEDAD O DROGADICCION` (122), `CALUMNIA` (117), `PROPOSICIONES A NIÑOS,NIÑAS Y ADOLESCENTES CON FINES SEXUALES` (115), `DELITO DE MINERIA ILEGAL` (113), `MICROCOMERCIALIZACION O MICROPRODUCCION` (111), `DENUNCIA CALUMNIOSA` (109), `DENEGACION O DEFICIENTE APOYO POLICIAL` (107), `ABORTO SIN CONSENTIMIENTO` (106), `FAVORECIMIENTO A LA PROSTITUCION` (106), `POSESION INDEBIDA DE TELEFONOS CELULARES O ARMAS,MUNICIONES O MATERIALES EXPLOSIVOS,INFLAMABLES,ASFI` (104), `FEMINICIDIO` (104), `SECUESTRO AGRAVADO` (98), `HURTO DE USO` (96), `OMISION DE SOCORRO Y EXPOSICI0N A PELIGRO` (92), `DELITOS CONTRA LOS BOSQUES O FORMACIONES BOSCOSAS` (88), `APROPIACION DE PRENDA` (85), `USO O VENTA NO AUTORIZADA DE DISEÑO O MODELO INDUSTRIAL` (85), `FABRICACION O USO NO AUTORIZADO DE PATENTE` (80), `PORNOGRAFIA INFANTIL` (80), `DISTURBIOS` (79), `INJURIA` (77), `PUBLICACION EN LOS MEDIOS DE COMUNICACION SOBRE DELITOS CONTRA LA LIBERTAD SEXUAL CONTRA NIÑAS, NIÑO` (75), `REVELAR LA INTIMIDAD PERSONAL O FAMILIAR CONFIADA` (73), `TRAFICO DE PRODUCTOS PIROTECNICOS` (73), `NEGATIVA A COLABORAR CON LA ADMINISTRACION DE JUSTICIA` (72), `ABANDONO DE MUJER GESTANTE Y EN SITUACION CRITICA` (72), `ROBO FRUSTRADO` (71), `VIOLACION A PERSONA EN INCAPACIDAD DE RESISTENCIA` (70), `USURA` (68), `ALLANAMIENTO ILEGAL DE DOMICILIO` (67), `ROBO DE GANADO` (66), `TRATA DE PERSONAS AGRAVADO` (66), `DESVIO ILEGAL DEL CURSO DE LAS AGUAS` (63), `DISCRIMINACION AGRAVADA` (62), `SECUESTRO AL PASO` (61), `DEFRAUDACION` (61), `DISCRIMINACION  POR IDENTIDAD DE GENERO U ORIENTACION SEXUAL` (58), `ALTERACION DE BILLETES Y MONEDAS` (57), `OMISION DE AUXILIO O AVISO A AUTORIDAD` (56), `COMERCIALIZACION DE PRODUCTOS FARMACEUTICOS, DISPOSITIVOS MEDICOS O PRODUCTOS SANITARIOS SIN GARANTI` (56), `TRAFICO ILICITO DE MIGRANTES` (54), `PARRICIDIO` (53), `COMERCIO CLANDESTINO` (53), `FABRICACION O FALSIFICACION DE SELLOS O TIMBRES OFICIALES` (48), `SEDUCCION` (48), `PRODUCCION,COMERCIALIZACION O TRAFICO ILICITO DE ALIMENTOS Y OTROS PRODUCTOS DESTINADOS AL USO O CON` (48), `FRAUDE PROCESAL` (46), `FABRICACION O INTRODUCCION DE INSTRUMENTOS PARA FALSIFICACION DE BILLETES O MONEDA` (45), `ENCUBRIMIENTO REAL` (43), `ABUSO DE AUTORIDAD CONDICIONANDO ILEGALMENTE LA ENTREGA DE BIENES Y SERVICIOS` (42), `ABORTO CONSENTIDO` (41), `ATENTADO SOBRE LA SEGURIDAD COMUN` (41), `COHECHO ACTIVO GENERICO` (40), `ATENTADO CONTRA LA LIBERTAD DE TRABAJO Y ASOCIACION` (40), `TRAFICO ILEGAL DE DATOS PERSONALES` (40), `INSTIGACION Y/O AYUDA AL SUICIDIO` (40), `FAVORECIMIENTO A LA FUGA` (39), `INDUCCION O INSTIGACION AL CONSUMO DE DROGA` (39), `COHECHO PASIVO PROPIO EN EL EJERCICIO DE LA FUNCION POLICIAL` (38), `PECULADO POR USO` (38), `EJERCICIO ILEGAL DE PROFESION` (37), `DESTRUIR, ALTERAR, EXTRAER BIENES CULTURALES` (37), `COHECHO PASIVO PROPIO` (37), `EXPLOTACION SEXUAL` (36), `INGRESO INDEBIDO DE MATERIALES O COMPONENTES CON FINES DE ELABORACION DE EQUIPOS DE COMUNICACION EN` (35), `OMISION DE DEBERES DE FUNCIONARIOS PUBLICOS` (35), `FABRICACION O FALSIFICACION DE MARCAS O CONTRASEÑAS OFICIALES` (34), `OBSTRUCCION DE LA JUSTICIA` (34), `FABRICACION Y FALSIFICACION DE MONEDA DE CURSO LEGAL` (33), `EMISION ILEGAL DE BILLETES Y OTROS` (32), `SICARIATO` (32), `MANIPULACION EN ESTADO DE EBRIEDAD O DROGADICCION` (32), `USO ILICITO DE MODELO O DISEÑO INDUSTRIAL` (31), `HURTO DE USO DE GANADO` (31), `ADMINISTRACION FRAUDULENTA` (31), `VIOLACION DE LAS MEDIDAS SANITARIAS` (30), `OMISION DE DENUNCIA` (30), `SUSTRACCION DE BIEN PROPIO` (29), `ATENTADO CONTRA LAS CONDICIONES DE SEGURIDAD Y SALUD EN EL TRABAJO` (29), `ABORTO PRETERINTENCIONAL` (29), `DAÑOS AL CONCEBIDO` (27), `TRAFICO ILEGAL DE ESPECIES DE FLORA Y FAUNA SILVESTRE` (27), `OFENSAS A LA MEMORIA DE LOS MUERTOS` (26), `VIOLACION DE PERSONA EN IMPOSIBILIDAD DE RESISTIR` (26), `EJERCICIO ILEGAL DE LA MEDICINA` (26), `VIOLACION SEXUAL DE PERSONA BAJO AUTORIDAD O VIGILANCIA` (26), `COACCION AL CONSUMO DE DROGA` (25), `PROXENETISMO` (24), `INSTIGACION O PARTICIPACION DE MENOR EN PANDILLAJE PERNICIOSO` (24), `VIOLENCIA CONTRA LA AUTORIDAD PARA OBLIGARLE A ALGO` (24), `PROMOCION O FAVORECIMIENTO DE LA EXPLOTACION SEXUAL` (24), `TRABAJO FORZOSO` (24), `LESIONES PRETERINTENCIONALES CON RESULTADO FORTUITO` (22), `PANICO FINANCIERO` (22), `CONTAMINACION O ADULTERACION DE BIENES O INSUMOS DESTINADOS AL USO O CONSUMO HUMANO Y ALTERACION DE` (22), `ENCUBRIMIENTO PERSONAL` (22), `EJERCICIO ARBITRARIO DE DERECHO (JUSTICIA POR PROPIA MANO` (22), `ATENTADO CONTRA LOS MEDIOS DE TRANSPORTE COLECTIVO O DE COMUNICACION` (21), `VER LEYES ESPECIALES - LEY DE DELITOS ADUANEROS (LEY 26461 DE 08/06/95)` (21), `HURTO FRUSTRADO DE GANADO` (21), `FAVORECIMIENTO A LA PROSTITUCION AGRAVADA` (20), `PERTURBACION DEL ORDEN DONDE LA AUTORIDAD EJERCE SU FUNCION` (20), `FALSIFICACION, CONTAMINACION O ADULTERACION DE PRODUCTOS FARMACEUTICOS, DISPOSITIVOS MEDICOS O PRODU` (20), `DEPREDACION DE FLORA Y FAUNA SILVESTRE` (19), `TRAFICO ILICITO DE INSUMOS QUIMICOS Y PRODUCTOS` (19), `CONTAMINACION O ADULTERACION DE ALIMENTOS O BEBIDAS Y ALTERACION DE LA FECHA DE VENCIMIENTO` (18), `FALSA DECLARACION EN PROCEDIMIENTO ADMINISTRATIVO` (18), `REINGRESO CLANDESTINO O ILEGAL` (18), `ATENTADO CONTRA MONUMENTOS ARQUEOLOGICOS` (18), `TRAFICO DE INFLUENCIAS` (18), `ABANDONO DE CARGO` (18), `PROPAGACION DE ENFERMEDAD PELIGROSA O CONTAGIOSA` (18), `COMERCIALIZACION ILEGAL DE SERVICIOS PUBLICOS MOVILES` (18), `OSTENTACION DE DISTINTIVOS DE FUNCION O CARGOS QUE NO EJERCE` (17), `LIBRAMIENTOS INDEBIDOS` (17), `TRAFICO ILICITO DE INSUMOS QUIMICOS Y MAQUINARIAS DESTINADOS A MINERIA ILEGAL` (17), `ESTRAGOS ESPECIALES` (17), `DISTURBIOS AGRAVADA` (16), `ORGANIZACION CRIMINAL` (16), `COHECHO PASIVO IMPROPIO EN EL EJERCICIO DE LA FUNCION POLICIAL` (16), `INGRESO INDEBIDO DE ARMAS, MUNICIONES O MATERIALES EXPLOSIVOS, INFLAMABLES, ASFIXIANTES O TOXICOS EN` (16), `TENTATIVA` (16), `TRAFICO ILEGAL DE ESPECIES ACUATICAS  DE LA FLORA Y FAUNA SILVESTRE` (16), `COMERCIALIZACION O TRAFICO DE PRODUCTOS NOCIVOS` (16), `POSESION NO PUNIBLE` (15), `FRAUDE EN REMATES, LICITACIONES Y CONCURSOS PUBLICOS` (15), `EXPLOTACION SEXUAL DE NIÑAS, NIÑOS Y ADOLESCENTES` (15), `COMERCIALIZACION DE EQUIPOS TERMINALES MOVILES CON IMEI LOGICO O FISICO ALTERADO, REEMPLAZADO, DUPLI` (15), `ALTERACION DEL AMBIENTE O PAISAJE` (14), `COHECHO ACTIVO ESPECIFICO` (14), `CONSPIRACION Y OFRECIMIENTO PARA EL DELITO DE SICARIATO` (14), `ABORTO CON MUERTE SUBITA` (14), `COHECHO PASIVO IMPROPIO` (14), `SUSTRACCION O ARREBATO DE ARMAS DE FUEGO EN GENERAL` (13), `EXTRACCION ILEGAL DE ESPECIES ACUATICAS` (13), `VENTA DE MEDICINAS ADULTERADAS` (13), `PECULADO DOLOSO` (13), `CLIENTE DEL ADOLESCENTE` (12), `COMERCIALIZACION Y CULTIVO DE AMAPOLA Y MARIHUANA Y SUS SIEMBRAS COMPULSIVA` (12), `CONTAMINACION DE AGUAS O SUSTANCIAS DESTINADAS AL CONSUMO` (12), `ABUSO DEL PODER ECONOMICO` (12), `USO INDEBIDO DE MARCA` (12), `SUPRESION, DESTRUCCION U OCULTAMIENTO DE DOCUMENTOS` (11), `COBRO INDEBIDO` (10), `FEMINICIDIO AGRAVADO` (10), `PROMOCION Y FAVORECIMIENTO DE LA EXPLOTACION SEXUAL DE NIÑAS, NIÑOS Y ADOLESCENTES` (10), `OMISION DE EJERCICIO DE LA ACCION PENAL` (10), `CORRUPCION ACTIVA DE FUNCIONARIO` (10), `DELITOS CONTRA LA INFORMACION SOBRE GESTION DE DERECHOS` (10), `POSESION ILEGITIMA DE UNA SIM CARD U OTRO MEDIO ACTIVADO QUE ESTE ASOCIADO A UNA LINEA DE SERVICIO M` (10), `CONCUSION` (9), `HOMICIDIO CALIFICADO POR LA CONDICION DE LA VICTIMA` (9), `INFANTICIDIO` (9), `OCULTAMIENTO DE MENOR A LAS INVESTIGACIONES` (9), `PECULADO CULPOSO` (9), `NOMBRAMIENTO O ACEPTACION ILEGAL` (8), `COPIA O REPRODUCCION  NO AUTORIZADA` (8), `PRODUCCION, DESARROLLO Y COMERCIALIZACION ILEGAL DE ARMAS QUIMICAS` (8), `BENEFICIO DE LA EXPLOTACION SEXUAL DE NIÑAS, NIÑOS Y ADOLESCENTES` (8), `TORTURA` (8), `VENTA ILEGAL DE MERCADERIAS` (8), `MANIPULACION EN ESTADO DE EBRIEDAD O DROGADICCION AGRAVADA` (8), `EVASION MEDIANTE VIOLENCIA` (8), `ATENTADO CONTRA PERSONA QUE GOZA DE PROTECCION INTERNACIONAL` (7), `PARTICIPACION EN EJERCICIO ILEGAL DE LA PROFESION` (7), `PROVOCACION PUBLICA A DESOBEDIENCIA MILITAR` (7), `VIOLACION DE LA LIBERTAD DE EXPRESION` (7), `SUSTRACCION O ARREBATO DE ARMAS DE FUEGO EN GENERAL AGRAVADO` (7), `FALSEDAD EN EL REPORTE DE LOS VOLUMENES DE PESCA CAPTURADOS` (7), `TRAFICO ILEGAL DE RECURSOS GENETICOS` (7), `USO DE PRODUCTOS TOXICOS O PELIGROSOS` (7), `NEGOCIACION INCOMPATIBLE O APROVECHAMIENTO INDEBIDO DE CARGO` (7), `PRODUCCION O COMERCIALIZACION DE BEBIDAS ALCOHOLICAS ILEGALES` (7), `NEGATIVA A ADMINISTRAR JUSTICIA` (6), `PREVARICATO` (6), `INTERFERENCIA DE COMUNICACIONES ELECTRONICAS,DE MENSAJERIA INSTANTANEA Y SIMILARES` (6), `VIOLACION DE CORRESPONDENCIA` (6), `VIOLACION SEXUAL DE MENOR DE EDAD SEGUIDA DE MUERTE O LESION GRAVE` (6), `FUNCIONAMIENTO ILEGAL DE CASINOS DE JUEGO` (6), `HOMICIDIO POR EMOCION VIOLENTA` (6), `VIOLACION DEL SECRETO PROFESIONAL` (6), `ROBO FRUSTRADO DE GANADO` (5), `VIOLENCIA CONTRA AUTORIDADES ELEGIDAS` (5), `REPRODUCCION, DIFUSION, DISTRIBUCION Y CIRCULACION DE LA OBRA SIN LA AUTORIZACION DEL AUTOR` (5), `EXCLAVITUD Y OTRAS FORMAS DE EXPLOTACION` (5), `ATENTADO CONTRA EL DERECHO DE SUFRAGIO` (5), `ABANDONO DE SERVICIO DE TRANSPORTE` (5), `UTILIZACION INDEBIDA DE TIERRAS AGRICOLAS` (5), `TRAFICO ILEGAL DE PRODUCTOS FORESTALES MADERABLES AGRAVADO` (5), `INDUCCION A LA COMISION DE ATENTADOS CONTRA YACIMIENTOS ARQUEOLOGICOS PREHISPANICOS` (5), `EXPEDICION DE CERTIFICADO MEDICO FALSO` (5), `CONTAMINACION DEL MEDIO AMBIENTE AGRAVADA` (5), `DETENCION ILEGAL` (4), `AMOTINAMIENTO DE INTERNO O DETENIDO` (4), `RUFIANISMO` (4), `ABORTO TERAPEUTICO` (4), `SUSTRACCION DE OBJETOS REQUISADOS POR LA AUTORIDAD` (4), `DELITO DE MINERIA ILEGAL AGRAVADA` (4), `COHECHO PASIVO ESPECIFICO` (4), `USO INDEBIDO DE INFORMACION PRIVILEGIADA` (4), `REPROD., DIFUSION, DISTRIB. Y CIRCULACION DE LA OBRA SIN AUTORIZACION DEL AUTOR` (4), `ATENTADO CONTRA DOCUMENTOS QUE SIRVEN DE PRUEBA EN EL PROCESO` (4), `SUSTITUCION O IMPEDIMENTO DE FUNCIONES EN MEDIO DE TRANSPORTE` (4), `SUPLANTACION DE VOTANTE` (4), `SEDUCCION, USURPACION Y RETENCION ILEGAL DE MANDO` (3), `PROXENETISMO AGRAVADO` (3), `FINGIMIENTO DE EMBARAZO O PARTO` (3), `ADULTERACION DE SUSTANCIAS O BIENES DESTINADOS A USO PUBLICO` (3), `TRAFICO ILICITO DE MIGRANTES AGRAVADO` (3), `PERTURBACION DE REUNION PUBLICA` (3), `APROVECHAR INDEBIDAMENTE REPUTACION INDUSTRIAL O COMERCIAL DE OTRO` (3), `EXTRACCION ILEGAL DE BIENES CULTURALES` (3), `OCULTAMIENTO, OMISION O FALSEDAD DE INFORMACION` (3), `PRODUCCION O VENTA DE ALIMENTOS EN MAL ESTADO PARA LOS ANIMALES` (3), `COLUSION AGRAVADA` (3), `GESTION DE LA EXPLOTACION SEXUAL` (2), `GESTION DE LA EXPLOTACION SEXUAL DE NIÑAS, NIÑOS Y ADOLESCENTES` (2), `FABRICACION O TENENCIA DE INSTRUMENTOS PARA FALSIFICAR` (2), `BIGAMIA` (2), `PATROCINIO INDEBIDO DE ABOGADO O MANDATARIO JUDICIAL` (2), `PATROCINIO ILEGAL` (2), `INSTITUCIONES FINANCIERAS ILEGALES` (2), `ADULTERACION` (2), `AVOCAMIENTO ILEGAL DE PROCESO EN TRAMITE` (2), `DELITOS CONTRA LOS BOSQUES O FORMACIONES BOSCOSAS AGRAVADOS` (2), `SUPRESION O EXTRAVIO DE CORRESPONDENCIA` (2), `ELUSION DE MEDIDA TECNOLOGICA EFECTIVA` (2), `SERVICIOS DESTINADOS A LA ELUSION DE MEDIDA TECNOLOGICAS` (2), `ATENTADO CONTRA LA CONSERVACION E IDENTIDAD DE OBJETO` (2), `INTERFERENCIA TELEFONICA` (2), `TRAFICO ILEGAL DE RESIDUOS PELIGROSOS` (2), `MALVERSACION` (2), `INCUMPLIMIENTO DE LAS NORMAS RELATIVAS AL MANEJO DE RESIDUOS SOLIDOS` (2), `SUMINISTRO INDEBIDO DE DROGA` (2), `COLUSION SIMPLE` (2), `CLIENTE DE LA EXPLOTACION SEXUAL` (2), `ENSAMBLADO, COMERCIALIZACION Y UTILIZACION, EN SERVICIO PUBLICO, DE TRANSPORTE DE OMNIBUSES SOBRE CH` (2), `PLAGIO` (2), `ABORTO EUGENESICO` (2), `ABORTO SENTIMENTAL` (2), `EJERCICIO MALICIOSO Y DESLEAL DE LA MEDICINA` (2), `RETARDO INJUSTIFICADO DE PAGO` (2), `HOMICIDIO PIADOSO` (2), `APOLOGIA` (2), `CORRUPCION PASIVA DE AUXILIARES JURISDICCIONALES` (1), `COHECHO ACTIVO TRANSNACIONAL` (1), `FALSEDAD EN JUICIO` (1), `FINANCIAMIENTO POR MEDIO DE INFORMACION FRAUDULENTA` (1), `COMERCIALIZACION ILEGAL DE ALCOHOL METILICO` (1), `ESPIONAJE` (1), `ROBO DE PASAPORTE` (1), `ALTERACION DEL VALOR DE LA MONEDA DE CURSO LEGAL` (1), `REHUSAMIENTO A ENTREGA DE BIENES DEPOSITADOS O PUESTOS EN CUSTODIA` (1), `EXPEDICION DE PRUEBA O INFORME FALSO EN PROCESO JUDICIAL` (1), `INDUCCION A NO VOTAR O HACERLO EN SENTIDO DETERMINADO` (1), `OMISION DE RESISTENCIA A REBELION, SEDICION O MOTIN` (1), `VENTA DE BIENES O PRESTACION DE SERVICIOS DIFERENTES A LOS ANUNCIADOS` (1), `SABOTAJE DE LOS EQUIPOS DE SEGURIDAD Y DE COMUNICACION EN ESTABLECIMIENTOS PENITENCIARIOS` (1), `EMPLEO, PRODUCCION Y TRANSFERENCIA DE MINAS ANTIPERSONALES` (1), `ALTERACION O SUPRESION DE ESTADO CIVIL` (1), `DISPOSITIVOS PARA ASISTIR A LA DECODIFICACION DE SEÑALES DE SATELITE PORTADORAS DE PROGRAMAS` (1), `ELABORACION CLANDESTINA DE PRODUCTOS` (1), `APOLOGIA AGRAVADA` (1), `BENEFICIO POR EXPLOTACION SEXUAL` (1), `CONTABILIDAD PARALELA` (1), `VER LEYES ESPECIALES - LEY PENAL TRIBUTARIA (D.LEG. 813 DE 20/04/96)` (1), `ESPECULACION` (1), `OMISION DE PROVISIONES ESPECIFICAS` (1), `ACTOS ILICITOS` (1), `TRAFICO ILEGAL DE ESPECIES DE FLORA Y FAUNA SILVESTRE AGRAVADO` (1), `EXTRACCION ILEGAL DE ESPECIES ACUATICAS AGRAVADA` (1), `MOTIN` (1), `REVELACION INDEBIDA DE IDENTIDAD` (1), `COMERCIO CLANDESTINO DE UNIFORMES DE LA POLICIA NACIONAL DEL PERU O DE LAS FUERZAS ARMADAS` (1), `DESVIO FRAUDULENTO DE CREDITO PROMOCIONAL` (1), `PUBLICIDAD ILEGAL DEL SENTIDO DE VOTO` (1), `DEPREDACION DE FLORA Y FAUNA SILVESTRE AGRAVADA` (1), `REQUERIMIENTO INDEBIDO DE LA FUERZA PUBLICA` (1), `ALTERACIÓN O SUPRESIÓN DE FILIACIÓN DE MENOR` (1), `DELITO DE CRIMINALIDAD SISTEMATICA` (1)

**Cobertura de meses (`MES`) por `ANIO`:**

- `2025`: 12 mes(es) -> `['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12']`

**Columnas geográficas / UBIGEO en esta hoja:**

- `UBIGEO_HECHO`: 1684 únicos | longitudes={'6': 93778, '5': 40590} | ejemplos=['10101', '10106', '10108', '10109', '10110', '10114', '10115', '10118']
- `DPTO_HECHO_NEW`: 26 únicos | longitudes={'5': 25133, '18': 23020, '8': 19595, '11': 16532, '10': 13357, '6': 10156, '3': 6683, '7': 5981, '9': 5337, '4': 3477, '23': 2489, '12': 1382, '13': 1226} | ejemplos=['AMAZONAS', 'ANCASH', 'APURIMAC', 'AREQUIPA', 'AYACUCHO', 'CAJAMARCA', 'PROV. CONST. DEL CALLAO', 'CUSCO']
- `PROV_HECHO`: 195 únicos | longitudes={'8': 27348, '4': 27153, '5': 19322, '6': 18056, '7': 10436, '9': 9109, '10': 6954, '11': 3978, '3': 3140, '13': 2896, '16': 1679, '12': 1676, '14': 715, '21': 469, '15': 378, '20': 329, '17': 292, '22': 141, '23': 129, '25': 101, '18': 67} | ejemplos=['CHACHAPOYAS', 'BAGUA', 'BONGARA', 'CONDORCANQUI', 'LUYA', 'RODRIGUEZ DE MENDOZA', 'UTCUBAMBA', 'HUARAZ']
- `DIST_HECHO`: 1552 únicos | longitudes={'8': 19581, '5': 16622, '10': 14713, '7': 14582, '6': 12254, '9': 11385, '11': 10180, '12': 5955, '4': 5719, '13': 4230, '17': 3751, '14': 2388, '20': 2363, '22': 2215, '3': 1842, '19': 1086, '15': 936, '23': 904, '21': 870, '16': 778, '18': 717, '29': 468, '36': 335, '26': 229, '25': 130, '27': 50, '24': 40, '28': 27, '35': 18} | ejemplos=['CHACHAPOYAS', 'CHUQUIBAMBA', 'HUANCAS', 'LA JALCA', 'LEIMEBAMBA', 'MOLINOPAMPA', 'MONTEVIDEO', 'SAN FRANCISCO DE DAGUAS']
- `n_dist_ID_DGC`: 266 únicos | longitudes={'1': 124205, '2': 9758, '3': 405} | ejemplos=['1', '2', '5', '10', '7', '16', '3', '11']

**3 filas de muestra:**

```json
[
  {
    "ANIO": "2025",
    "MES": "1",
    "UBIGEO_HECHO": "10101",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "CHACHAPOYAS",
    "DIST_HECHO": "CHACHAPOYAS",
    "TIPO": "ADMINISTRACION PUBLICA (DELITO)",
    "SUB_TIPO": "COMETIDOS POR FUNCIONARIOS PUBLICOS",
    "MODALIDAD": "ABUSO DE AUTORIDAD",
    "n_dist_ID_DGC": "1"
  },
  {
    "ANIO": "2025",
    "MES": "1",
    "UBIGEO_HECHO": "10101",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "CHACHAPOYAS",
    "DIST_HECHO": "CHACHAPOYAS",
    "TIPO": "ADMINISTRACION PUBLICA (DELITO)",
    "SUB_TIPO": "COMETIDOS POR PARTICULARES",
    "MODALIDAD": "OSTENTACION DE DISTINTIVOS DE FUNCION O CARGOS QUE NO EJERCE",
    "n_dist_ID_DGC": "1"
  },
  {
    "ANIO": "2025",
    "MES": "1",
    "UBIGEO_HECHO": "10101",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "CHACHAPOYAS",
    "DIST_HECHO": "CHACHAPOYAS",
    "TIPO": "FE PUBLICA (DELITO)",
    "SUB_TIPO": "FALSIFICACION DE DOCUMENTOS EN GENERAL",
    "MODALIDAD": "FALSIFICACION DE DOCUMENTOS",
    "n_dist_ID_DGC": "1"
  }
]
```

#### Hoja `Temp7` (30,540 filas × 10 columnas)

| Columna | Tipo lectura | No nulos | Nulos | Valores únicos |
| --- | --- | --- | --- | --- |
| ANIO | str | 30,540 | 0 | 1 |
| MES | str | 30,540 | 0 | 3 |
| UBIGEO_HECHO | str | 30,540 | 0 | 1,310 |
| DPTO_HECHO_NEW | str | 30,540 | 0 | 26 |
| PROV_HECHO | str | 30,540 | 0 | 193 |
| DIST_HECHO | str | 30,540 | 0 | 1,224 |
| TIPO | str | 30,540 | 0 | 21 |
| SUB_TIPO | str | 30,540 | 0 | 61 |
| MODALIDAD | str | 30,540 | 0 | 305 |
| n_dist_ID_DGC | str | 30,540 | 0 | 161 |

**Valores únicos de años / delitos / modalidades:**

- **ANIO:** `2026` (30,540)
- **TIPO:** `PATRIMONIO (DELITO)` (14,343), `VIDA, EL CUERPO Y LA SALUD (DELITO)` (4,901), `LIBERTAD (DELITO)` (4,755), `SEGURIDAD PUBLICA (DELITO)` (2,731), `ADMINISTRACION PUBLICA (DELITO)` (1,489), `FAMILIA (DELITO)` (858), `FE PUBLICA (DELITO)` (503), `HONOR (DELITO)` (261), `TRANQUILIDAD PUBLICA (DELITO)` (218), `AMBIENTALES(DELITO)` (161), `DERECHOS INTELECTUALES (DELITO)` (86), `CONTRA LA DIGNIDAD HUMANA` (75), `ORDEN FINANCIERO Y MONETARIO (DELITO)` (69), `TRIBUTARIOS (DELITO)` (31), `PATRIMONIO CULTURAL (DELITO)` (20), `CONFIANZA Y LA BUENA FE EN LOS NEGOCIOS (DELITO)` (17), `ORDEN ECONOMICO (DELITO)` (13), `HUMANIDAD (DELITO)` (4), `VOLUNTAD POPULAR (DELITO)` (2), `PODERES DEL ESTADO Y EL ORDEN CONSTITUCIONAL (DELITO)` (2), `ESTADO Y LA DEFENSA NACIONAL (DELITO)` (1)
- **SUB_TIPO:** `HURTO` (5,108), `LESIONES` (3,633), `ROBO` (2,747), `VIOLACION DE LA LIBERTAD SEXUAL` (2,532), `PELIGRO COMUN` (2,034), `USURPACION` (1,523), `DAÑOS` (1,426), `ESTAFA Y OTRAS DEFRAUDACIONES` (1,342), `VIOLACION DE LA LIBERTAD PERSONAL` (1,293), `HOMICIDIO` (1,047), `COMETIDOS POR PARTICULARES` (949), `EXTORSION` (891), `ATENTADOS CONTRA LA PATRIA POTESTAD` (739), `SALUD PUBLICA` (639), `APROPIACION ILICITA` (607), `RECEPTACION` (505), `VIOLACION DE DOMICILIO` (472), `COMETIDOS POR FUNCIONARIOS PUBLICOS` (365), `VIOLACION DE LA INTIMIDAD` (331), `DISPOSICIONES COMUNES` (293), `ABIGEATO` (189), `FALSIFICACION DE DOCUMENTOS EN GENERAL` (184), `ADMINISTRACION DE JUSTICIA` (175), `DIFAMACION` (165), `EXPOSICION A PELIGRO O ABANDONO DE PERSONAS EN PELIGRO` (143), `OMISION DE ASISTENCIA FAMILIAR` (119), `CONTRA LA HUMANIDAD` (112), `PAZ PUBLICA` (110), `DELITO DE CONTAMINACION` (93), `OFENSAS AL PUDOR PUBLICO` (85), `PROPIEDAD INDUSTRIAL` (79), `ABORTO` (78), `CONTRA LOS RECURSOS NATURALES` (68), `MONETARIOS (DELITOS)` (62), `MEDIOS DE TRANSPORTE, COMUNICACIONES Y OTROS SERVICIOS PUBLICOS` (49), `INJURIA` (49), `CALUMNIA` (47), `EXPLOTACION` (38), `TRATA DE PERSONAS` (37), `FALSIFICACION DE SELLOS, TIMBRES Y MARCAS OFICIALES` (26), `ELABORACION Y COMERCIO CLANDESTINO DE PRODUCTOS` (26), `PROXENETISMO` (21), `BIENES CULTURALES` (20), `VIOLACION DE LA LIBERTAD DE TRABAJO` (14), `USURA` (14), `CONTRA EL ORDEN MIGRATORIO` (9), `OTROS DELITOS ECONOMICOS` (9), `FINANCIEROS (DELITOS)` (7), `DERECHOS DE AUTOR Y CONEXOS` (7), `CONTRABANDO` (5), `FRAUDE EN LA ADMINISTRACION DE PERSONAS JURIDICAS` (5), `VIOLACION DEL SECRETO DE LAS COMUNICACIONES` (4), `LIBRAMIENTOS INDEBIDOS` (3), `DERECHO DE SUFRAGIO` (2), `REBELION, SEDICION Y MOTIN` (2), `VIOLACION DE LA LIBERTAD DE EXPRESION` (2), `ACAPARAMIENTO, ESPECULACION Y ADULTERACION` (2), `ATENTADOS CONTRA LA SEGURIDAD NACIONAL Y TRAICION A LA PATRIA` (1), `ABUSO DEL PODER ECONOMICO` (1), `VIOLACION DE LA LIBERTAD DE REUNION` (1), `VENTA ILICITA DE MERCADERIAS` (1)
- **MODALIDAD:** `LESIONES` (1,535), `HURTO` (1,442), `CONDUCCION EN ESTADO DE EBRIEDAD O DROGADICCION` (1,249), `USURPACION` (1,143), `HURTO AGRAVADO` (1,022), `ESTAFA` (1,012), `DAÑO SIMPLE` (908), `HURTO DE VEHICULO` (785), `LESIONES LEVES` (779), `ROBO AGRAVADO` (681), `DESOBEDIENCIA O RESISTENCIA A LA AUTORIDAD` (668), `ROBO` (646), `EXTORSION` (617), `VIOLACION SEXUAL` (594), `ACOSO` (558), `HURTO DE CELULAR` (509), `RECEPTACION` (505), `SUSTRACCION DE MENOR` (481), `COACCION` (472), `ACTOS CONTRA EL PUDOR DE MENORES` (467), `ROBO AGRAVADO A MANO ARMADA` (464), `VIOLACION DE DOMICILIO` (457), `HURTO DE ACCESORIOS Y AUTOPARTES DE VEHICULOS` (441), `LESIONES CULPOSAS` (417), `AGRESIONES EN CONTRA DE LAS MUJERES O INTEGRANTES DEL GRUPO FAMILIAR` (417), `HURTO AGRAVADO DURANTE LA NOCHE` (416), `HURTO AGRAVADO EN CASA HABITADA` (370), `USURPACION AGRAVADA` (364), `TENTATIVA DE HOMICIDIO` (364), `APROPIACION ILICITA COMUN` (364), `VIOLACION SEXUAL DE MENOR DE 14 AÑOS` (342), `ACTOS CONTRA EL PUDOR` (341), `ESTAFA AGRAVADA` (319), `TENTATIVA DE VIOLACION SEXUAL` (309), `FALSEDAD GENERICA` (292), `LESIONES GRAVES` (277), `DAÑO AGRAVADO` (269), `TENTATIVA DE ROBO` (268), `ACOSO SEXUAL` (267), `ASALTO Y ROBO DE VEHICULOS` (263), `MICROCOMERCIALIZACION DE DROGAS` (252), `ABUSO DE AUTORIDAD` (252), `ABANDONO Y ACTOS DE CRUELDAD CONTRA ANIMALES DOMESTICOS Y SILVESTRES` (249), `INDUCCION A LA FUGA DE MENOR` (248), `APROPIACION IRREGULAR` (224), `ROBO DE CELULAR` (208), `FABRICACION, SUMINISTRO O TENENCIA DE MATERIALES PELIGROSOS (ARMAS, EXPLOSIVOS)` (204), `LESIONES GRAVES POR VIOLENCIA CONTRA LAS MUJERES E INTEGRANTES DEL GRUPO FAMILIAR` (198), `HOMICIDIO CULPOSO` (190), `EXTORSION AGRAVADA` (189), `TRAFICO ILICITO DE DROGAS` (187), `VIOLACION DE LA INTIMIDAD` (179), `FABRICACION,COMERCIALIZACION,USO O PORTE DE ARMAS` (169), `DIFAMACION` (165), `HURTO DE GANADO` (165), `HOMICIDIO POR PAF` (145), `VIOLENCIA CONTRA LA AUTORIDAD PARA IMPEDIR EL EJERCICIO DE SUS FUNCIONES` (143), `PRODUCCION DE PELIGRO EN EL SERVICIO PUBLICO DE TRANSPORTE DE PASAJEROS` (136), `FALSIFICACION DE DOCUMENTOS` (135), `PELIGRO POR MEDIO DE INCENDIO O EXPLOSION` (133), `SECUESTRO` (127), `DIFUSION DE IMAGENES ,MATERIALES AUDIOVISUALES O AUDIOS C/CONTENIDO SEXUAL` (125), `OMISION DE PRESTACION DE ALIMENTOS` (110), `ROBO AGRAVADO DURANTE LA NOCHE O EN LUGAR DESOLADO` (109), `HOMICIDIO SIMPLE` (108), `TENTATIVA DE FEMINICIDIO` (106), `EXPOSICION O ABANDONO PELIGROSO` (105), `CHANTAJE SEXUAL` (104), `HURTO FRUSTRADO` (103), `PROMOCION O FAVORECIMIENTO AL TRAFICO ILICITO DE DROGAS` (94), `ROBO AGRAVADO EN BANDA` (89), `CHANTAJE` (85), `HOMICIDIO CALIFICADO - ASESINATO` (79), `FUGA DEL LUGAR DEL ACCIDENTE DE TRANSITO` (71), `DISCRIMINACION E INCITACION  A LA DISCRIMINACION` (64), `EXHIBICIONES Y PUBLICACIONES OBSENAS` (60), `TENTATIVA DE SECUESTRO` (56), `MARCAJE O REGLAJE` (56), `FABRICACION,SUMINISTRO O TENENCIA DE MATERIALES PELIGROSOS Y RESIDUOS PELIGROSOS` (55), `INJURIA` (49), `CALUMNIA` (47), `ACOSO AGRAVADO` (45), `FALSEDAD IDEOLOGICA` (45), `INGRESO INDEBIDO DE EQUIPOS O SISTEMAS DE COMUNICACION, FOTOGRAFIA Y/O FILMACION EN CENTROS DE DETEN` (42), `CONTAMINACION DEL MEDIO AMBIENTE` (41), `VIOLACION A PERSONA EN ESTADO DE INCONSCIENCIA` (41), `AUTOABORTO` (38), `ENTORPECIMIENTO AL FUNCIONAMIENTO DE SERVICIOS PUBLICOS` (35), `TRAFICO DE MONEDA FALSA` (33), `TRAFICO ILEGAL DE PRODUCTOS FORESTALES MADERABLES` (32), `DELITO DE MINERIA ILEGAL` (31), `TRATA DE PERSONAS` (31), `USO DE ARMAS EN ESTADO DE EBRIEDAD O DROGADICCION` (30), `DAÑOS DE OBRAS PARA LA DEFENSA COMUN` (30), `DISCRIMINACION AGRAVADA` (29), `OMISION, REHUSAMIENTO O DEMORA DE ACTOS FUNCIONALES` (29), `USURPACION DE FUNCION PUBLICA` (29), `OMISION DE SOCORRO Y EXPOSICI0N A PELIGRO` (28), `FUGA EN ACCIDENTE DE TRANSITO` (27), `PENALIZACION DE LA CLONACION O ADULTERACION DE TERMINALES DE TELECOMUNICACIONES` (26), `PROPOSICIONES A NIÑOS,NIÑAS Y ADOLESCENTES CON FINES SEXUALES` (25), `MICROCOMERCIALIZACION O MICROPRODUCCION` (25), `BANDA CRIMINAL` (24), `REVELAR LA INTIMIDAD PERSONAL O FAMILIAR CONFIADA` (23), `SECUESTRO AGRAVADO` (22), `DENEGACION O DEFICIENTE APOYO POLICIAL` (22), `ACOSO SEXUAL AGRAVADO` (20), `VIOLACION A PERSONA EN INCAPACIDAD DE RESISTENCIA` (20), `POSESION INDEBIDA DE TELEFONOS CELULARES O ARMAS,MUNICIONES O MATERIALES EXPLOSIVOS,INFLAMABLES,ASFI` (20), `HURTO DE USO` (20), `FABRICACION O FALSIFICACION DE MARCAS O CONTRASEÑAS OFICIALES` (19), `PUBLICACION EN LOS MEDIOS DE COMUNICACION SOBRE DELITOS CONTRA LA LIBERTAD SEXUAL CONTRA NIÑAS, NIÑO` (18), `ROBO FRUSTRADO` (18), `DENUNCIA CALUMNIOSA` (17), `DISTURBIOS` (17), `USO O VENTA NO AUTORIZADA DE DISEÑO O MODELO INDUSTRIAL` (17), `ABORTO SIN CONSENTIMIENTO` (16), `FEMINICIDIO` (16), `DESVIO ILEGAL DEL CURSO DE LAS AGUAS` (16), `COMERCIO CLANDESTINO` (15), `DISCRIMINACION  POR IDENTIDAD DE GENERO U ORIENTACION SEXUAL` (15), `ALLANAMIENTO ILEGAL DE DOMICILIO` (15), `ALTERACION DE BILLETES Y MONEDAS` (14), `APROPIACION DE PRENDA` (14), `FABRICACION O USO NO AUTORIZADO DE PATENTE` (14), `USURA` (14), `DELITOS CONTRA LOS BOSQUES O FORMACIONES BOSCOSAS` (13), `PORNOGRAFIA INFANTIL` (13), `SECUESTRO AL PASO` (13), `ROBO DE GANADO` (12), `FAVORECIMIENTO A LA PROSTITUCION` (12), `NEGATIVA A COLABORAR CON LA ADMINISTRACION DE JUSTICIA` (12), `INDUCCION O INSTIGACION AL CONSUMO DE DROGA` (12), `PARRICIDIO` (12), `DESTRUIR, ALTERAR, EXTRAER BIENES CULTURALES` (11), `FAVORECIMIENTO A LA FUGA` (11), `DEFRAUDACION` (11), `COMERCIALIZACION ILEGAL DE SERVICIOS PUBLICOS MOVILES` (11), `OMISION DE AUXILIO O AVISO A AUTORIDAD` (10), `PECULADO POR USO` (10), `TRAFICO DE PRODUCTOS PIROTECNICOS` (10), `SEDUCCION` (10), `SICARIATO` (10), `INSTIGACION O PARTICIPACION DE MENOR EN PANDILLAJE PERNICIOSO` (10), `COHECHO PASIVO PROPIO` (10), `COMERCIALIZACION DE PRODUCTOS FARMACEUTICOS, DISPOSITIVOS MEDICOS O PRODUCTOS SANITARIOS SIN GARANTI` (9), `VIOLACION DE PERSONA EN IMPOSIBILIDAD DE RESISTIR` (9), `ATENTADO CONTRA LAS CONDICIONES DE SEGURIDAD Y SALUD EN EL TRABAJO` (9), `FRAUDE PROCESAL` (9), `INSTIGACION Y/O AYUDA AL SUICIDIO` (9), `ABORTO PRETERINTENCIONAL` (9), `TRAFICO ILICITO DE INSUMOS QUIMICOS Y MAQUINARIAS DESTINADOS A MINERIA ILEGAL` (9), `ATENTADO SOBRE LA SEGURIDAD COMUN` (9), `ABANDONO DE MUJER GESTANTE Y EN SITUACION CRITICA` (9), `VIOLACION SEXUAL DE PERSONA BAJO AUTORIDAD O VIGILANCIA` (8), `HURTO DE USO DE GANADO` (8), `OBSTRUCCION DE LA JUSTICIA` (8), `COHECHO ACTIVO GENERICO` (8), `COMERCIALIZACION DE EQUIPOS TERMINALES MOVILES CON IMEI LOGICO O FISICO ALTERADO, REEMPLAZADO, DUPLI` (8), `ABORTO CONSENTIDO` (8), `PRODUCCION,COMERCIALIZACION O TRAFICO ILICITO DE ALIMENTOS Y OTROS PRODUCTOS DESTINADOS AL USO O CON` (7), `SUSTRACCION O ARREBATO DE ARMAS DE FUEGO EN GENERAL` (7), `FABRICACION O FALSIFICACION DE SELLOS O TIMBRES OFICIALES` (7), `CONTAMINACION O ADULTERACION DE BIENES O INSUMOS DESTINADOS AL USO O CONSUMO HUMANO Y ALTERACION DE` (7), `EJERCICIO ILEGAL DE PROFESION` (7), `USO ILICITO DE MODELO O DISEÑO INDUSTRIAL` (7), `ALTERACION DEL AMBIENTE O PAISAJE` (7), `FABRICACION Y FALSIFICACION DE MONEDA DE CURSO LEGAL` (7), `PERTURBACION DEL ORDEN DONDE LA AUTORIDAD EJERCE SU FUNCION` (6), `ABORTO CON MUERTE SUBITA` (6), `TRAFICO ILICITO DE INSUMOS QUIMICOS Y PRODUCTOS` (6), `VIOLACION DE LAS MEDIDAS SANITARIAS` (6), `CORRUPCION ACTIVA DE FUNCIONARIO` (6), `ENCUBRIMIENTO PERSONAL` (6), `TRATA DE PERSONAS AGRAVADO` (6), `TRAFICO ILICITO DE MIGRANTES` (6), `LESIONES PRETERINTENCIONALES CON RESULTADO FORTUITO` (5), `OMISION DE DEBERES DE FUNCIONARIOS PUBLICOS` (5), `OFENSAS A LA MEMORIA DE LOS MUERTOS` (5), `INGRESO INDEBIDO DE MATERIALES O COMPONENTES CON FINES DE ELABORACION DE EQUIPOS DE COMUNICACION EN` (5), `SUSTRACCION DE BIEN PROPIO` (5), `ENCUBRIMIENTO REAL` (5), `MANIPULACION EN ESTADO DE EBRIEDAD O DROGADICCION` (5), `DEPREDACION DE FLORA Y FAUNA SILVESTRE` (5), `PROXENETISMO` (5), `DAÑOS AL CONCEBIDO` (5), `POSESION ILEGITIMA DE UNA SIM CARD U OTRO MEDIO ACTIVADO QUE ESTE ASOCIADO A UNA LINEA DE SERVICIO M` (5), `ATENTADO CONTRA LA LIBERTAD DE TRABAJO Y ASOCIACION` (5), `VER LEYES ESPECIALES - LEY DE DELITOS ADUANEROS (LEY 26461 DE 08/06/95)` (5), `ADMINISTRACION FRAUDULENTA` (5), `FRAUDE EN REMATES, LICITACIONES Y CONCURSOS PUBLICOS` (5), `OMISION DE DENUNCIA` (5), `EJERCICIO ARBITRARIO DE DERECHO (JUSTICIA POR PROPIA MANO` (4), `INGRESO INDEBIDO DE ARMAS, MUNICIONES O MATERIALES EXPLOSIVOS, INFLAMABLES, ASFIXIANTES O TOXICOS EN` (4), `CONTAMINACION DE AGUAS O SUSTANCIAS DESTINADAS AL CONSUMO` (4), `VIOLENCIA CONTRA LA AUTORIDAD PARA OBLIGARLE A ALGO` (4), `COACCION AL CONSUMO DE DROGA` (4), `EMISION ILEGAL DE BILLETES Y OTROS` (4), `COHECHO PASIVO IMPROPIO` (4), `FABRICACION O INTRODUCCION DE INSTRUMENTOS PARA FALSIFICACION DE BILLETES O MONEDA` (4), `TRAFICO ILEGAL DE DATOS PERSONALES` (4), `DELITO DE MINERIA ILEGAL AGRAVADA` (4), `OSTENTACION DE DISTINTIVOS DE FUNCION O CARGOS QUE NO EJERCE` (4), `ABUSO DE AUTORIDAD CONDICIONANDO ILEGALMENTE LA ENTREGA DE BIENES Y SERVICIOS` (4), `TORTURA` (4), `HURTO FRUSTRADO DE GANADO` (3), `SUMINISTRO INDEBIDO DE DROGA` (3), `COMERCIALIZACION O TRAFICO DE PRODUCTOS NOCIVOS` (3), `PANICO FINANCIERO` (3), `EVASION MEDIANTE VIOLENCIA` (3), `VIOLENCIA CONTRA AUTORIDADES ELEGIDAS` (3), `ORGANIZACION CRIMINAL` (3), `REPROD., DIFUSION, DISTRIB. Y CIRCULACION DE LA OBRA SIN AUTORIZACION DEL AUTOR` (3), `CONTAMINACION O ADULTERACION DE ALIMENTOS O BEBIDAS Y ALTERACION DE LA FECHA DE VENCIMIENTO` (3), `REINGRESO CLANDESTINO O ILEGAL` (3), `PECULADO DOLOSO` (3), `TRAFICO DE INFLUENCIAS` (3), `LIBRAMIENTOS INDEBIDOS` (3), `MANIPULACION EN ESTADO DE EBRIEDAD O DROGADICCION AGRAVADA` (3), `CONTAMINACION DEL MEDIO AMBIENTE AGRAVADA` (3), `INCUMPLIMIENTO DE LAS NORMAS RELATIVAS AL MANEJO DE RESIDUOS SOLIDOS` (3), `COLUSION SIMPLE` (3), `CONSPIRACION Y OFRECIMIENTO PARA EL DELITO DE SICARIATO` (3), `OCULTAMIENTO DE MENOR A LAS INVESTIGACIONES` (3), `FALSIFICACION, CONTAMINACION O ADULTERACION DE PRODUCTOS FARMACEUTICOS, DISPOSITIVOS MEDICOS O PRODU` (3), `FUNCIONAMIENTO ILEGAL DE CASINOS DE JUEGO` (3), `DELITO DE CRIMINALIDAD SISTEMATICA` (3), `USO DE PRODUCTOS TOXICOS O PELIGROSOS` (3), `COHECHO PASIVO IMPROPIO EN EL EJERCICIO DE LA FUNCION POLICIAL` (3), `ATENTADO CONTRA DOCUMENTOS QUE SIRVEN DE PRUEBA EN EL PROCESO` (2), `ATENTADO CONTRA MONUMENTOS ARQUEOLOGICOS` (2), `INTERFERENCIA DE COMUNICACIONES ELECTRONICAS,DE MENSAJERIA INSTANTANEA Y SIMILARES` (2), `ATENTADO CONTRA LOS MEDIOS DE TRANSPORTE COLECTIVO O DE COMUNICACION` (2), `TRABAJO FORZOSO` (2), `EXPEDICION DE CERTIFICADO MEDICO FALSO` (2), `TRAFICO ILEGAL DE ESPECIES DE FLORA Y FAUNA SILVESTRE` (2), `FALSEDAD EN EL REPORTE DE LOS VOLUMENES DE PESCA CAPTURADOS` (2), `EJERCICIO ILEGAL DE LA MEDICINA` (2), `HOMICIDIO CALIFICADO POR LA CONDICION DE LA VICTIMA` (2), `FAVORECIMIENTO A LA PROSTITUCION AGRAVADA` (2), `OCULTAMIENTO, OMISION O FALSEDAD DE INFORMACION` (2), `COHECHO PASIVO PROPIO EN EL EJERCICIO DE LA FUNCION POLICIAL` (2), `ABANDONO DE CARGO` (2), `ESTRAGOS ESPECIALES` (2), `VIOLACION DE CORRESPONDENCIA` (2), `HOMICIDIO POR EMOCION VIOLENTA` (2), `PROMOCION O FAVORECIMIENTO DE LA EXPLOTACION SEXUAL` (2), `COMERCIALIZACION Y CULTIVO DE AMAPOLA Y MARIHUANA Y SUS SIEMBRAS COMPULSIVA` (2), `SEDUCCION, USURPACION Y RETENCION ILEGAL DE MANDO` (2), `VIOLACION DE LA LIBERTAD DE EXPRESION` (2), `ABANDONO DE SERVICIO DE TRANSPORTE` (2), `DELITOS CONTRA LOS BOSQUES O FORMACIONES BOSCOSAS AGRAVADOS` (2), `DISTURBIOS AGRAVADA` (2), `PROPAGACION DE ENFERMEDAD PELIGROSA O CONTAGIOSA` (2), `VENTA DE MEDICINAS ADULTERADAS` (2), `EXTRACCION ILEGAL DE ESPECIES ACUATICAS` (2), `TRAFICO ILEGAL DE ESPECIES ACUATICAS  DE LA FLORA Y FAUNA SILVESTRE` (2), `FALSA DECLARACION EN PROCEDIMIENTO ADMINISTRATIVO` (2), `ROBO FRUSTRADO DE GANADO` (1), `PRODUCCION O COMERCIALIZACION DE BEBIDAS ALCOHOLICAS ILEGALES` (1), `BENEFICIO DE LA EXPLOTACION SEXUAL DE NIÑAS, NIÑOS Y ADOLESCENTES` (1), `FABRICACION O TENENCIA DE INSTRUMENTOS PARA FALSIFICAR` (1), `DETENCION ILEGAL` (1), `INDUCCION A NO VOTAR O HACERLO EN SENTIDO DETERMINADO` (1), `POSESION ILEGITIMA DE DISPOSITIVOS PARA ADULTERAR, REEMPLAZAR, DUPLICAR O MODIFICAR IMEI` (1), `DESVIO FRAUDULENTO DE CREDITO PROMOCIONAL` (1), `REPRODUCCION, DIFUSION, DISTRIBUCION Y CIRCULACION DE LA OBRA SIN LA AUTORIZACION DEL AUTOR` (1), `COPIA O REPRODUCCION  NO AUTORIZADA` (1), `PRODUCCION, DESARROLLO Y COMERCIALIZACION ILEGAL DE ARMAS QUIMICAS` (1), `BENEFICIO POR EXPLOTACION SEXUAL` (1), `PROVOCACION PUBLICA A DESOBEDIENCIA MILITAR` (1), `REQUERIMIENTO INDEBIDO DE LA FUERZA PUBLICA` (1), `SUSTITUCION O IMPEDIMENTO DE FUNCIONES EN MEDIO DE TRANSPORTE` (1), `TRAFICO ILEGAL DE PRODUCTOS FORESTALES MADERABLES AGRAVADO` (1), `TRAFICO ILEGAL DE RECURSOS GENETICOS` (1), `TRAFICO ILEGAL DE RESIDUOS PELIGROSOS` (1), `ADULTERACION` (1), `PROXENETISMO AGRAVADO` (1), `ABUSO DEL PODER ECONOMICO` (1), `TENTATIVA` (1), `PATROCINIO INDEBIDO DE ABOGADO O MANDATARIO JUDICIAL` (1), `ETIQUETAS, CARATULAS Y EMPAQUES` (1), `FINANCIAMIENTO POR MEDIO DE INFORMACION FRAUDULENTA` (1), `ACAPARAMIENTO` (1), `USO INDEBIDO DE MARCA` (1), `PERTURBACION DE REUNION PUBLICA` (1), `RESPONSABIULIDAD DE PERITOS, ARBITROS Y CONTADORES PARTICULARES` (1), `TRAFICO ILEGAL DE ESPECIES ACUATICAS  DE LA FLORA Y FAUNA SILVESTRE AGRAVADO` (1), `MALVERSACION` (1), `AVOCAMIENTO ILEGAL DE PROCESO EN TRAMITE` (1), `COHECHO PASIVO ESPECIFICO` (1), `EXPLOTACION SEXUAL DE NIÑAS, NIÑOS Y ADOLESCENTES` (1), `INFANTICIDIO` (1), `ATENTADO CONTRA EL DERECHO DE SUFRAGIO` (1), `REVELACION INDEBIDA DE IDENTIDAD` (1), `INDUCCION A LA COMISION DE ATENTADOS CONTRA YACIMIENTOS ARQUEOLOGICOS PREHISPANICOS` (1), `ROBO DE PASAPORTE` (1), `ADULTERACION DE SUSTANCIAS O BIENES DESTINADOS A USO PUBLICO` (1), `REHUSAMIENTO A PRESTAR INFORMACION ECONOMICA, INDUSTRIAL O COMERCIAL` (1), `EXTRACCION ILEGAL DE BIENES CULTURALES` (1), `PLAGIO` (1), `POSESION NO PUNIBLE` (1), `VENTA ILEGAL DE MERCADERIAS` (1), `DELITO DE OBSTACULIZACION DE LA FISCALIZACION ADMINISTRATIVA` (1), `RUFIANISMO` (1)

**Cobertura de meses (`MES`) por `ANIO`:**

- `2026`: 3 mes(es) -> `['1', '2', '3']`

**Columnas geográficas / UBIGEO en esta hoja:**

- `UBIGEO_HECHO`: 1310 únicos | longitudes={'6': 21659, '5': 8881} | ejemplos=['10101', '10103', '10106', '10109', '10112', '10114', '10118', '10201']
- `DPTO_HECHO_NEW`: 26 únicos | longitudes={'18': 5743, '5': 5542, '8': 4265, '11': 3529, '10': 3290, '6': 2218, '3': 1507, '7': 1354, '9': 1150, '4': 703, '23': 658, '12': 301, '13': 280} | ejemplos=['AMAZONAS', 'ANCASH', 'APURIMAC', 'AREQUIPA', 'AYACUCHO', 'CAJAMARCA', 'PROV. CONST. DEL CALLAO', 'CUSCO']
- `PROV_HECHO`: 193 únicos | longitudes={'4': 6545, '8': 6228, '5': 4374, '6': 4010, '7': 2302, '9': 2008, '10': 1554, '11': 849, '3': 703, '13': 641, '16': 374, '12': 354, '14': 159, '21': 116, '20': 102, '15': 85, '17': 49, '22': 35, '23': 19, '25': 17, '18': 16} | ejemplos=['CHACHAPOYAS', 'BAGUA', 'BONGARA', 'CONDORCANQUI', 'LUYA', 'RODRIGUEZ DE MENDOZA', 'UTCUBAMBA', 'HUARAZ']
- `DIST_HECHO`: 1224 únicos | longitudes={'8': 4491, '5': 3848, '10': 3418, '7': 3184, '6': 2729, '9': 2587, '11': 2315, '12': 1358, '4': 1253, '13': 980, '17': 814, '22': 571, '14': 555, '20': 550, '3': 408, '19': 256, '23': 221, '15': 214, '18': 176, '21': 170, '16': 161, '29': 104, '36': 72, '26': 54, '25': 26, '27': 13, '24': 5, '28': 4, '35': 3} | ejemplos=['CHACHAPOYAS', 'BALSAS', 'CHUQUIBAMBA', 'LA JALCA', 'MAGDALENA', 'MOLINOPAMPA', 'SAN FRANCISCO DE DAGUAS', 'BAGUA']
- `n_dist_ID_DGC`: 161 únicos | longitudes={'1': 28299, '2': 2167, '3': 74} | ejemplos=['1', '3', '2', '4', '5', '10', '8', '7']

**3 filas de muestra:**

```json
[
  {
    "ANIO": "2026",
    "MES": "1",
    "UBIGEO_HECHO": "10101",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "CHACHAPOYAS",
    "DIST_HECHO": "CHACHAPOYAS",
    "TIPO": "FE PUBLICA (DELITO)",
    "SUB_TIPO": "FALSIFICACION DE DOCUMENTOS EN GENERAL",
    "MODALIDAD": "FALSIFICACION DE DOCUMENTOS",
    "n_dist_ID_DGC": "1"
  },
  {
    "ANIO": "2026",
    "MES": "1",
    "UBIGEO_HECHO": "10101",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "CHACHAPOYAS",
    "DIST_HECHO": "CHACHAPOYAS",
    "TIPO": "LIBERTAD (DELITO)",
    "SUB_TIPO": "VIOLACION DE DOMICILIO",
    "MODALIDAD": "VIOLACION DE DOMICILIO",
    "n_dist_ID_DGC": "3"
  },
  {
    "ANIO": "2026",
    "MES": "1",
    "UBIGEO_HECHO": "10101",
    "DPTO_HECHO_NEW": "AMAZONAS",
    "PROV_HECHO": "CHACHAPOYAS",
    "DIST_HECHO": "CHACHAPOYAS",
    "TIPO": "LIBERTAD (DELITO)",
    "SUB_TIPO": "VIOLACION DE LA LIBERTAD PERSONAL",
    "MODALIDAD": "ACOSO",
    "n_dist_ID_DGC": "2"
  }
]
```

### 3.4 INEI Población Proyectada (`6894980-...xlsx`)

- **Hoja:** `POB. PROYECTADA 2018-2026` | Filas de cabecera institucional antes de datos: filas 1–6
- **Registros válidos de UBIGEO:** 2,114 (Nacional: 1, Departamentos: 25, Provincias: 196, Distritos: 1892)
- **Calidad detectada:** 41 nombres con superíndice de nota (`1/`, `7/`, etc.); valores no numéricos en columnas de población: `['pob_2018: Distrito creado en 2021', 'pob_2018: Distrito creado en 2020', 'pob_2018: Distrito creado en 2022', 'pob_2019: Distrito creado en 2021', 'pob_2019: Distrito creado en 2020', 'pob_2019: Distrito creado en 2022', 'pob_2020: Distrito creado en 2021', 'pob_2020: Distrito creado en 2022', 'pob_2020: Distrito creado en 2025', 'pob_2021: Distrito creado en 2022', 'pob_2021: Distrito creado en 2025', 'pob_2022: Distrito creado en 2022', 'pob_2022: Distrito creado en 2025', 'pob_2023: Distrito creado en 2025', 'pob_2024: Distrito creado en 2025']`

| Columna normalizada | Tipo | Nulos | Mínimo | Máximo |
| --- | --- | --- | --- | --- |
| UBIGEO | object | 0 | - | - |
| Departamento_Provincia_Distrito | str | 0 | - | - |
| pob_2018 | object (no-num: 18) | 0 | 151 | 31562130 |
| pob_2019 | object (no-num: 18) | 0 | 145 | 32131400 |
| pob_2020 | object (no-num: 17) | 0 | 137 | 32625948 |
| pob_2021 | object (no-num: 2) | 0 | 131 | 33035304 |
| pob_2022 | object (no-num: 2) | 0 | 127 | 33396698 |
| pob_2023 | object (no-num: 1) | 0 | 120 | 33725844 |
| pob_2024 | object (no-num: 1) | 0 | 114 | 34038457 |
| pob_2025 | int64 | 0 | 109 | 34350244 |
| pob_2026 | int64 | 0 | 104 | 34660114 |

**3 filas de muestra (nivel distrital):**

```json
[
  {
    "UBIGEO": "010101",
    "Departamento_Provincia_Distrito": "CHACHAPOYAS",
    "pob_2018": 36602,
    "pob_2019": 37870,
    "pob_2020": 39051,
    "pob_2021": 39691,
    "pob_2022": 40274,
    "pob_2023": 40817,
    "pob_2024": 41335,
    "pob_2025": 41843,
    "pob_2026": 42342
  },
  {
    "UBIGEO": "010102",
    "Departamento_Provincia_Distrito": "ASUNCION",
    "pob_2018": 283,
    "pob_2019": 281,
    "pob_2020": 278,
    "pob_2021": 277,
    "pob_2022": 276,
    "pob_2023": 273,
    "pob_2024": 271,
    "pob_2025": 269,
    "pob_2026": 267
  },
  {
    "UBIGEO": "010103",
    "Departamento_Provincia_Distrito": "BALSAS",
    "pob_2018": 1222,
    "pob_2019": 1202,
    "pob_2020": 1180,
    "pob_2021": 1169,
    "pob_2022": 1158,
    "pob_2023": 1147,
    "pob_2024": 1137,
    "pob_2025": 1125,
    "pob_2026": 1113
  }
]
```

### 3.5 SUNAT — Padrón Reducido RUC (`padron_reducido_ruc.txt`)

- **Registros totales:** 18,544,701 (18,544,701 RUC distintos) | Encoding: `cp1252` | Delimitador: `|` (con `|` final en cada línea)
- **Subconjunto `ACTIVO` y `HABIDO`:** 13,250,179 | Con UBIGEO válido (6 dígitos): 884,673

| # | Columna | Tipo inferido (DuckDB) |
| --- | --- | --- |
| 1 | RUC | BIGINT |
| 2 | NOMBRE O RAZÓN SOCIAL | VARCHAR |
| 3 | ESTADO DEL CONTRIBUYENTE | VARCHAR |
| 4 | CONDICIÓN DE DOMICILIO | VARCHAR |
| 5 | UBIGEO | VARCHAR |
| 6 | TIPO DE VÍA | VARCHAR |
| 7 | NOMBRE DE VÍA | VARCHAR |
| 8 | CÓDIGO DE ZONA | VARCHAR |
| 9 | TIPO DE ZONA | VARCHAR |
| 10 | NÚMERO | VARCHAR |
| 11 | INTERIOR | VARCHAR |
| 12 | LOTE | VARCHAR |
| 13 | DEPARTAMENTO | VARCHAR |
| 14 | MANZANA | VARCHAR |
| 15 | KILÓMETRO | VARCHAR |
| 16 | column15 | VARCHAR |

**Distribución `ESTADO DEL CONTRIBUYENTE` (Top 10):**

| Estado | Registros |
| --- | --- |
| ACTIVO | 13,477,276 |
| BAJA DE OFICIO | 2,912,354 |
| BAJA DEFINITIVA | 1,114,387 |
| NUM. INTERNO IDENTIF | 430,779 |
| SUSPENSION TEMPORAL | 422,516 |
| BAJA PROV. POR OFICI | 72,982 |
| BAJA NO ACTIV. SISEV | 54,270 |
| INHABILITADO-VENT.UN | 31,772 |
| BAJA MULT.INSCR. Y O | 21,865 |
| OTROS OBLIGADOS | 4,220 |

**Distribución `CONDICIÓN DE DOMICILIO` (Top 10):**

| Condición | Registros |
| --- | --- |
| HABIDO | 16,870,044 |
| NO HABIDO | 757,156 |
| NO APLICABLE | 581,713 |
| - | 88,848 |
| NO HALLADO SE MUDO D | 55,732 |
| NO HALLADO DESTINATA | 44,840 |
| NO HALLADO CERRADO | 33,953 |
| NO HALLADO OTROS MOT | 28,706 |
| PENDIENTE | 25,703 |
| NO HALLADO RECHAZADO | 16,002 |

**Formato de `UBIGEO` en SUNAT:**

| Patrón | Registros | Ejemplo |
| --- | --- | --- |
| - | 15,806,355 | - |
| 6_DIGITOS_NUMERICOS | 2,738,343 | 150114 |
| OTRO_LEN_6 | 3 | HABIDO |

**3 filas de muestra (`padron_reducido_ruc.txt`):**

```json
[
  {
    "RUC": "10452159428",
    "NOMBRE O RAZÓN SOCIAL": "GARCIA CHANCO CARLOS AUGUSTO",
    "ESTADO DEL CONTRIBUYENTE": "ACTIVO",
    "CONDICIÓN DE DOMICILIO": "HABIDO",
    "UBIGEO": "-",
    "TIPO DE VÍA": "-",
    "NOMBRE DE VÍA": "-",
    "CÓDIGO DE ZONA": "-",
    "TIPO DE ZONA": "-",
    "NÚMERO": "-",
    "INTERIOR": "-",
    "LOTE": "-",
    "DEPARTAMENTO": "-",
    "MANZANA": "-",
    "KILÓMETRO": "-",
    "column15": null
  },
  {
    "RUC": "10806173695",
    "NOMBRE O RAZÓN SOCIAL": "TOQUE GOMEZ ALEJANDRO",
    "ESTADO DEL CONTRIBUYENTE": "ACTIVO",
    "CONDICIÓN DE DOMICILIO": "HABIDO",
    "UBIGEO": "-",
    "TIPO DE VÍA": "-",
    "NOMBRE DE VÍA": "-",
    "CÓDIGO DE ZONA": "-",
    "TIPO DE ZONA": "-",
    "NÚMERO": "-",
    "INTERIOR": "-",
    "LOTE": "-",
    "DEPARTAMENTO": "-",
    "MANZANA": "-",
    "KILÓMETRO": "-",
    "column15": null
  },
  {
    "RUC": "10706792126",
    "NOMBRE O RAZÓN SOCIAL": "HUAYANAY JUAREZ ARIEL ABRAHAM",
    "ESTADO DEL CONTRIBUYENTE": "ACTIVO",
    "CONDICIÓN DE DOMICILIO": "HABIDO",
    "UBIGEO": "-",
    "TIPO DE VÍA": "-",
    "NOMBRE DE VÍA": "-",
    "CÓDIGO DE ZONA": "-",
    "TIPO DE ZONA": "-",
    "NÚMERO": "-",
    "INTERIOR": "-",
    "LOTE": "-",
    "DEPARTAMENTO": "-",
    "MANZANA": "-",
    "KILÓMETRO": "-",
    "column15": null
  }
]
```

### 3.6 INEI RENAMU (`inei_renamu_2022_2023_2024_2025_csv/`)

- **Diccionarios PDF adjuntos:** `2.Diccionario de Datos - RENAMU 2022.pdf, 2.Diccionario de VariablesF01 - RENAMU 2023.pdf, 2.Diccionario de VariablesF01-RENAMU 2024.pdf, 2.Diccionario de VariablesF01-RENAMU 2025.pdf`

#### `Base-Datos_2023_f.csv`
- **Registros:** 1,891 | UBIGEOs únicos: 1,891 | Columnas: 1383 | Año(s): `['2023']` | UBIGEO 6 dígitos: 1,891 (min_len=6, max_len=6, nulos=0)

**3 filas de muestra (primeras 12 columnas):**

```json
[
  {
    "Año": "2023",
    "idmunici": "130812",
    "ccdd": "13",
    "ccpp": "08",
    "ccdi": "12",
    "Ubigeo": "130812",
    "Departamento": "LA LIBERTAD",
    "Provincia": "PATAZ",
    "Distrito": "TAURIJA",
    "Tipomuni": "2",
    "VFI": "1",
    "P04_1": "6"
  },
  {
    "Año": "2023",
    "idmunici": "130813",
    "ccdd": "13",
    "ccpp": "08",
    "ccdi": "13",
    "Ubigeo": "130813",
    "Departamento": "LA LIBERTAD",
    "Provincia": "PATAZ",
    "Distrito": "URPAY",
    "Tipomuni": "2",
    "VFI": "1",
    "P04_1": "2"
  },
  {
    "Año": "2023",
    "idmunici": "130901",
    "ccdd": "13",
    "ccpp": "09",
    "ccdi": "01",
    "Ubigeo": "130901",
    "Departamento": "LA LIBERTAD",
    "Provincia": "SANCHEZ CARRION",
    "Distrito": "HUAMACHUCO",
    "Tipomuni": "1",
    "VFI": "1",
    "P04_1": "2"
  }
]
```

<details>
<summary>Listado completo de las 1383 variables recibidas en Base-Datos_2023_f.csv</summary>

| # | Columna | Tipo inferido (DuckDB) |
| --- | --- | --- |
| 1 | Año | BIGINT |
| 2 | idmunici | VARCHAR |
| 3 | ccdd | VARCHAR |
| 4 | ccpp | VARCHAR |
| 5 | ccdi | VARCHAR |
| 6 | Ubigeo | VARCHAR |
| 7 | Departamento | VARCHAR |
| 8 | Provincia | VARCHAR |
| 9 | Distrito | VARCHAR |
| 10 | Tipomuni | BIGINT |
| 11 | VFI | BIGINT |
| 12 | P04_1 | BIGINT |
| 13 | P04_2 | VARCHAR |
| 14 | P04_3 | VARCHAR |
| 15 | P04_4 | VARCHAR |
| 16 | P04_5 | VARCHAR |
| 17 | P04_6 | DOUBLE |
| 18 | P05_CC | VARCHAR |
| 19 | P05_1 | VARCHAR |
| 20 | P05_2 | VARCHAR |
| 21 | P05_3 | VARCHAR |
| 22 | P06_CC | VARCHAR |
| 23 | P06 | VARCHAR |
| 24 | P07 | VARCHAR |
| 25 | P08 | VARCHAR |
| 26 | P09 | VARCHAR |
| 27 | P10_1 | VARCHAR |
| 28 | P10_2 | VARCHAR |
| 29 | P10_3 | VARCHAR |
| 30 | P10_4 | BIGINT |
| 31 | P10_5 | VARCHAR |
| 32 | P10_6 | VARCHAR |
| 33 | VFI_P11A | BIGINT |
| 34 | P11A_1 | BIGINT |
| 35 | P11A_1_1 | VARCHAR |
| 36 | P11A_1_2 | VARCHAR |
| 37 | P11A_2 | BIGINT |
| 38 | P11A_2_1 | VARCHAR |
| 39 | P11A_2_2 | VARCHAR |
| 40 | P11A_3 | BIGINT |
| 41 | P11A_3_1 | VARCHAR |
| 42 | P11A_3_2 | VARCHAR |
| 43 | P11A_4 | BIGINT |
| 44 | P11A_4_1 | VARCHAR |
| 45 | P11A_4_2 | VARCHAR |
| 46 | P11A_5 | BIGINT |
| 47 | P11A_5_1 | VARCHAR |
| 48 | P11A_5_2 | VARCHAR |
| 49 | P11A_6 | BIGINT |
| 50 | P11A_6_1 | VARCHAR |
| 51 | P11A_6_2 | VARCHAR |
| 52 | P11A_7 | BIGINT |
| 53 | P11A_7_1 | VARCHAR |
| 54 | P11A_7_2 | VARCHAR |
| 55 | P11A_8 | BIGINT |
| 56 | P11A_8_1 | VARCHAR |
| 57 | P11A_8_2 | VARCHAR |
| 58 | P11A_9 | BIGINT |
| 59 | P11A_9_1 | VARCHAR |
| 60 | P11A_9_2 | VARCHAR |
| 61 | P11A_10 | BIGINT |
| 62 | P11A_10_1 | VARCHAR |
| 63 | P11A_10_2 | VARCHAR |
| 64 | P11A_10_O | VARCHAR |
| 65 | VFI_P11B | BIGINT |
| 66 | P11B_11 | BIGINT |
| 67 | P11B_11_1 | VARCHAR |
| 68 | P11B_11_2 | VARCHAR |
| 69 | P11B_12 | BIGINT |
| 70 | P11B_12_1 | VARCHAR |
| 71 | P11B_12_2 | VARCHAR |
| 72 | P11B_13 | BIGINT |
| 73 | P11B_13_1 | VARCHAR |
| 74 | P11B_13_2 | VARCHAR |
| 75 | P11B_14 | BIGINT |
| 76 | P11B_14_1 | VARCHAR |
| 77 | P11B_14_2 | VARCHAR |
| 78 | P11B_15 | BIGINT |
| 79 | P11B_15_1 | VARCHAR |
| 80 | P11B_15_2 | VARCHAR |
| 81 | P11B_16 | BIGINT |
| 82 | P11B_16_1 | VARCHAR |
| 83 | P11B_16_2 | VARCHAR |
| 84 | P11B_17 | BIGINT |
| 85 | P11B_17_1 | VARCHAR |
| 86 | P11B_17_2 | VARCHAR |
| 87 | P11B_18 | BIGINT |
| 88 | P11B_18_1 | VARCHAR |
| 89 | P11B_18_2 | VARCHAR |
| 90 | P11B_18_O | VARCHAR |
| 91 | VFI_P12 | BIGINT |
| 92 | P12_1 | BIGINT |
| 93 | P12A_1 | VARCHAR |
| 94 | P12_2 | BIGINT |
| 95 | P12A_2 | VARCHAR |
| 96 | VFI_P13 | BIGINT |
| 97 | P13_1 | BIGINT |
| 98 | P13A_1 | VARCHAR |
| 99 | P13_2 | BIGINT |
| 100 | P13A_2 | VARCHAR |
| 101 | P13_3 | BIGINT |
| 102 | P13A_3 | VARCHAR |
| 103 | P13_4 | BIGINT |
| 104 | P13A_4 | VARCHAR |
| 105 | P13_5 | BIGINT |
| 106 | P13A_5 | VARCHAR |
| 107 | P13_6 | BIGINT |
| 108 | P13A_6 | VARCHAR |
| 109 | P13_7 | BIGINT |
| 110 | P13A_7 | VARCHAR |
| 111 | P13_10 | BIGINT |
| 112 | P13A_10 | VARCHAR |
| 113 | P13_8 | BIGINT |
| 114 | P13A_8 | VARCHAR |
| 115 | P13_9 | BIGINT |
| 116 | P13A_9 | VARCHAR |
| 117 | P13A_9_O | VARCHAR |
| 118 | VFI_P14 | BIGINT |
| 119 | P14 | BIGINT |
| 120 | P14A_1 | VARCHAR |
| 121 | P14A_2 | VARCHAR |
| 122 | VFI_P15 | BIGINT |
| 123 | P15_1 | BIGINT |
| 124 | P15A_1 | VARCHAR |
| 125 | P15_2 | BIGINT |
| 126 | P15A_2 | VARCHAR |
| 127 | P15_3 | BIGINT |
| 128 | P15A_3 | VARCHAR |
| 129 | P15_4 | BIGINT |
| 130 | P15A_4 | VARCHAR |
| 131 | P15_5 | BIGINT |
| 132 | P15A_5 | VARCHAR |
| 133 | P15_6 | BIGINT |
| 134 | P15A_6 | VARCHAR |
| 135 | P15A_6_O | VARCHAR |
| 136 | VFI_P16 | BIGINT |
| 137 | P16_1 | BIGINT |
| 138 | P16_2 | BIGINT |
| 139 | P16_3 | BIGINT |
| 140 | P16_4 | BIGINT |
| 141 | P16_5 | BIGINT |
| 142 | P16_6 | BIGINT |
| 143 | P16_7 | BIGINT |
| 144 | P16_8 | BIGINT |
| 145 | P16_9 | BIGINT |
| 146 | P16_9_O | VARCHAR |
| 147 | VFI_P17 | BIGINT |
| 148 | P17_1 | BIGINT |
| 149 | P17_2 | BIGINT |
| 150 | P17_3 | BIGINT |
| 151 | P17_4 | BIGINT |
| 152 | P17_5 | BIGINT |
| 153 | P17_6 | BIGINT |
| 154 | P17_7 | BIGINT |
| 155 | P17_8 | BIGINT |
| 156 | P17_9 | BIGINT |
| 157 | P17_10 | BIGINT |
| 158 | P17_11 | BIGINT |
| 159 | P17_12 | BIGINT |
| 160 | P17_13 | BIGINT |
| 161 | P17_13_O | VARCHAR |
| 162 | P17_14 | BIGINT |
| 163 | VFI_P18 | BIGINT |
| 164 | P18 | BIGINT |
| 165 | P18_Portal | VARCHAR |
| 166 | VFI_P19 | BIGINT |
| 167 | P19 | BIGINT |
| 168 | P19D_T | VARCHAR |
| 169 | P19D_NM | VARCHAR |
| 170 | P19D_NH | VARCHAR |
| 171 | P19D_CM | VARCHAR |
| 172 | P19D_CH | VARCHAR |
| 173 | P19D_LM | VARCHAR |
| 174 | P19D_LH | VARCHAR |
| 175 | P19D_VM | VARCHAR |
| 176 | P19D_VH | VARCHAR |
| 177 | P19_1_T | VARCHAR |
| 178 | P19_1_NM | VARCHAR |
| 179 | P19_1_NH | VARCHAR |
| 180 | P19_1_CM | VARCHAR |
| 181 | P19_1_CH | VARCHAR |
| 182 | P19_1_LM | VARCHAR |
| 183 | P19_1_LH | VARCHAR |
| 184 | P19_1_VM | VARCHAR |
| 185 | P19_1_VH | VARCHAR |
| 186 | P19_2_T | VARCHAR |
| 187 | P19_2_NM | VARCHAR |
| 188 | P19_2_NH | VARCHAR |
| 189 | P19_2_CM | VARCHAR |
| 190 | P19_2_CH | VARCHAR |
| 191 | P19_2_LM | VARCHAR |
| 192 | P19_2_LH | VARCHAR |
| 193 | P19_2_VM | VARCHAR |
| 194 | P19_2_VH | VARCHAR |
| 195 | P19_3_T | VARCHAR |
| 196 | P19_3_NM | VARCHAR |
| 197 | P19_3_NH | VARCHAR |
| 198 | P19_3_CM | VARCHAR |
| 199 | P19_3_CH | VARCHAR |
| 200 | P19_3_LM | VARCHAR |
| 201 | P19_3_LH | VARCHAR |
| 202 | P19_3_VM | VARCHAR |
| 203 | P19_3_VH | VARCHAR |
| 204 | P19_4_T | VARCHAR |
| 205 | P19_4_NM | VARCHAR |
| 206 | P19_4_NH | VARCHAR |
| 207 | P19_4_CM | VARCHAR |
| 208 | P19_4_CH | VARCHAR |
| 209 | P19_4_LM | VARCHAR |
| 210 | P19_4_LH | VARCHAR |
| 211 | P19_4_VM | VARCHAR |
| 212 | P19_4_VH | VARCHAR |
| 213 | P19_5_T | VARCHAR |
| 214 | P19_5_NM | VARCHAR |
| 215 | P19_5_NH | VARCHAR |
| 216 | P19_5_CM | VARCHAR |
| 217 | P19_5_CH | VARCHAR |
| 218 | P19_5_LM | VARCHAR |
| 219 | P19_5_LH | VARCHAR |
| 220 | P19_5_VM | VARCHAR |
| 221 | P19_5_VH | VARCHAR |
| 222 | P19_6_T | VARCHAR |
| 223 | P19_6_NM | VARCHAR |
| 224 | P19_6_NH | VARCHAR |
| 225 | P19_6_CM | VARCHAR |
| 226 | P19_6_CH | VARCHAR |
| 227 | P19_6_LM | VARCHAR |
| 228 | P19_6_LH | VARCHAR |
| 229 | P19_6_VM | VARCHAR |
| 230 | P19_6_VH | VARCHAR |
| 231 | P19_7_T | VARCHAR |
| 232 | P19_7_NM | VARCHAR |
| 233 | P19_7_NH | VARCHAR |
| 234 | P19_7_CM | VARCHAR |
| 235 | P19_7_CH | VARCHAR |
| 236 | P19_7_LM | VARCHAR |
| 237 | P19_7_LH | VARCHAR |
| 238 | P19_7_VM | VARCHAR |
| 239 | P19_7_VH | VARCHAR |
| 240 | P19M_T | VARCHAR |
| 241 | P19M_NM | VARCHAR |
| 242 | P19M_NH | VARCHAR |
| 243 | P19M_CM | VARCHAR |
| 244 | P19M_CH | VARCHAR |
| 245 | P19M_LM | VARCHAR |
| 246 | P19M_LH | VARCHAR |
| 247 | P19M_VM | VARCHAR |
| 248 | P19M_VH | VARCHAR |
| 249 | VFI_P19A | BIGINT |
| 250 | P19A | BIGINT |
| 251 | P19A_1_T | VARCHAR |
| 252 | P19A_1_M | VARCHAR |
| 253 | P19A_1_H | VARCHAR |
| 254 | P19A_2_T | VARCHAR |
| 255 | P19A_2_M | VARCHAR |
| 256 | P19A_2_H | VARCHAR |
| 257 | VFI_P20 | BIGINT |
| 258 | P20 | BIGINT |
| 259 | P20_1_T | VARCHAR |
| 260 | P20_1_M | VARCHAR |
| 261 | P20_1_H | VARCHAR |
| 262 | P20_2_T | VARCHAR |
| 263 | P20_2_M | VARCHAR |
| 264 | P20_2_H | VARCHAR |
| 265 | VFI_P21 | BIGINT |
| 266 | P21 | BIGINT |
| 267 | P21_1_T | VARCHAR |
| 268 | P21_1_M | VARCHAR |
| 269 | P21_1_H | VARCHAR |
| 270 | P21_1_T_20 | VARCHAR |
| 271 | P21_1_M_20 | VARCHAR |
| 272 | P21_1_H_20 | VARCHAR |
| 273 | P21_2_T | VARCHAR |
| 274 | P21_2_M | VARCHAR |
| 275 | P21_2_H | VARCHAR |
| 276 | P21_2_T_20 | VARCHAR |
| 277 | P21_2_M_20 | VARCHAR |
| 278 | P21_2_H_20 | VARCHAR |
| 279 | VFI_P22 | BIGINT |
| 280 | P22_AT1 | VARCHAR |
| 281 | P22_AT2 | VARCHAR |
| 282 | P22_AT3 | VARCHAR |
| 283 | P22_AT4 | VARCHAR |
| 284 | P22_AT5 | VARCHAR |
| 285 | P22_AT6 | VARCHAR |
| 286 | P22_AT7 | VARCHAR |
| 287 | P22_AT8 | VARCHAR |
| 288 | P22_AT9 | VARCHAR |
| 289 | P22_AT10 | VARCHAR |
| 290 | P22_AT11 | VARCHAR |
| 291 | P22_AT12 | VARCHAR |
| 292 | P22_AT13 | VARCHAR |
| 293 | P22_AT14 | VARCHAR |
| 294 | P22_AT15 | VARCHAR |
| 295 | P22_AT16 | VARCHAR |
| 296 | P22_AT17 | VARCHAR |
| 297 | P22_AT18 | VARCHAR |
| 298 | P22_AT19 | VARCHAR |
| 299 | P22_AT20 | VARCHAR |
| 300 | P22_AT21 | VARCHAR |
| 301 | P22_AT22 | VARCHAR |
| 302 | P22_AT23 | VARCHAR |
| 303 | P22_AT24 | BIGINT |
| 304 | P22_AT24_O | VARCHAR |
| 305 | P22_C1 | VARCHAR |
| 306 | P22_C2 | VARCHAR |
| 307 | P22_C3 | VARCHAR |
| 308 | P22_C4 | VARCHAR |
| 309 | P22_C5 | VARCHAR |
| 310 | P22_C6 | VARCHAR |
| 311 | P22_C7 | VARCHAR |
| 312 | P22_C8 | VARCHAR |
| 313 | P22_C9 | VARCHAR |
| 314 | P22_C10 | VARCHAR |
| 315 | P22_C11 | VARCHAR |
| 316 | P22_C12 | VARCHAR |
| 317 | P22_C13 | VARCHAR |
| 318 | P22_C14 | VARCHAR |
| 319 | P22_C15 | VARCHAR |
| 320 | P22_C16 | VARCHAR |
| 321 | P22_C17 | VARCHAR |
| 322 | P22_C18 | VARCHAR |
| 323 | P22_C19 | VARCHAR |
| 324 | P22_C20 | VARCHAR |
| 325 | P22_C21 | VARCHAR |
| 326 | P22_C22 | VARCHAR |
| 327 | P22_C23 | VARCHAR |
| 328 | P22_C24 | BIGINT |
| 329 | P22_C24_O | VARCHAR |
| 330 | VFI_P23 | BIGINT |
| 331 | P23_1 | BIGINT |
| 332 | P23_1_1 | VARCHAR |
| 333 | P23_1_2 | VARCHAR |
| 334 | P23_1_3 | VARCHAR |
| 335 | P23_1_4 | VARCHAR |
| 336 | P23_1_4_O | VARCHAR |
| 337 | P23_2 | BIGINT |
| 338 | P23_2_1 | VARCHAR |
| 339 | P23_2_2 | VARCHAR |
| 340 | P23_2_3 | VARCHAR |
| 341 | P23_2_4 | VARCHAR |
| 342 | P23_2_4_O | VARCHAR |
| 343 | P23_3 | BIGINT |
| 344 | P23_3_1 | VARCHAR |
| 345 | P23_3_2 | VARCHAR |
| 346 | P23_3_4 | VARCHAR |
| 347 | P23_3_4_O | VARCHAR |
| 348 | P23_4 | VARCHAR |
| 349 | P23_4_1 | VARCHAR |
| 350 | P23_4_2 | VARCHAR |
| 351 | P23_4_3 | VARCHAR |
| 352 | P23_4_4 | VARCHAR |
| 353 | P23_4_4_O | VARCHAR |
| 354 | P23_5 | BIGINT |
| 355 | P23_5_1 | VARCHAR |
| 356 | P23_5_2 | VARCHAR |
| 357 | P23_5_3 | VARCHAR |
| 358 | P23_5_4 | VARCHAR |
| 359 | P23_5_4_O | VARCHAR |
| 360 | P23_6 | BIGINT |
| 361 | P23_6_1 | VARCHAR |
| 362 | P23_6_2 | VARCHAR |
| 363 | P23_6_3 | VARCHAR |
| 364 | P23_6_4 | VARCHAR |
| 365 | P23_6_4_O | VARCHAR |
| 366 | P23_7 | BIGINT |
| 367 | P23_7_1 | VARCHAR |
| 368 | P23_7_2 | VARCHAR |
| 369 | P23_7_3 | VARCHAR |
| 370 | P23_7_4 | VARCHAR |
| 371 | P23_7_4_O | VARCHAR |
| 372 | P23_8 | BIGINT |
| 373 | P23_8_1 | VARCHAR |
| 374 | P23_8_2 | VARCHAR |
| 375 | P23_8_3 | VARCHAR |
| 376 | P23_8_4 | VARCHAR |
| 377 | P23_8_4_O | VARCHAR |
| 378 | P23_9 | BIGINT |
| 379 | P23_9_1 | VARCHAR |
| 380 | P23_9_2 | VARCHAR |
| 381 | P23_9_3 | VARCHAR |
| 382 | P23_9_4 | VARCHAR |
| 383 | P23_9_4_O | VARCHAR |
| 384 | P23_10 | BIGINT |
| 385 | P23_10_1 | VARCHAR |
| 386 | P23_10_2 | VARCHAR |
| 387 | P23_10_3 | VARCHAR |
| 388 | P23_10_4 | VARCHAR |
| 389 | P23_10_4_O | VARCHAR |
| 390 | P23_11 | BIGINT |
| 391 | P23_11_1 | VARCHAR |
| 392 | P23_11_2 | VARCHAR |
| 393 | P23_11_4 | VARCHAR |
| 394 | P23_11_4_O | VARCHAR |
| 395 | P23_12 | BIGINT |
| 396 | P23_12_1 | VARCHAR |
| 397 | P23_12_2 | VARCHAR |
| 398 | P23_12_4 | VARCHAR |
| 399 | P23_12_4_O | VARCHAR |
| 400 | P23_13 | BIGINT |
| 401 | P23_13_1 | VARCHAR |
| 402 | P23_13_2 | VARCHAR |
| 403 | P23_13_4 | VARCHAR |
| 404 | P23_13_4_O | VARCHAR |
| 405 | P23_15 | BIGINT |
| 406 | P23_15_1 | VARCHAR |
| 407 | P23_15_2 | VARCHAR |
| 408 | P23_15_4 | VARCHAR |
| 409 | P23_15_4_O | VARCHAR |
| 410 | P23_16 | BIGINT |
| 411 | P23_16_1 | VARCHAR |
| 412 | P23_16_2 | VARCHAR |
| 413 | P23_16_3 | VARCHAR |
| 414 | P23_16_4 | VARCHAR |
| 415 | P23_16_4_O | VARCHAR |
| 416 | P23_14 | VARCHAR |
| 417 | P23_14_1_O | VARCHAR |
| 418 | P23_14_1 | VARCHAR |
| 419 | P23_14_2 | VARCHAR |
| 420 | P23_14_3 | VARCHAR |
| 421 | VFI_P24 | BIGINT |
| 422 | P24 | BIGINT |
| 423 | P24_1_T | VARCHAR |
| 424 | P24_1_M | VARCHAR |
| 425 | P24_1_H | VARCHAR |
| 426 | P24_2_T | VARCHAR |
| 427 | P24_2_M | VARCHAR |
| 428 | P24_2_H | VARCHAR |
| 429 | P24_3_T | VARCHAR |
| 430 | P24_3_M | VARCHAR |
| 431 | P24_3_H | VARCHAR |
| 432 | P24_4_T | VARCHAR |
| 433 | P24_4_M | VARCHAR |
| 434 | P24_4_H | VARCHAR |
| 435 | VFI_P25 | VARCHAR |
| 436 | P25_1 | VARCHAR |
| 437 | P25_1_1 | VARCHAR |
| 438 | P25_2 | VARCHAR |
| 439 | P25_3 | VARCHAR |
| 440 | P25_4 | VARCHAR |
| 441 | P25_4_O | VARCHAR |
| 442 | P25_5 | VARCHAR |
| 443 | VFI_P26A | BIGINT |
| 444 | P26A | BIGINT |
| 445 | VFI_P26 | VARCHAR |
| 446 | P26 | VARCHAR |
| 447 | P26A_1 | VARCHAR |
| 448 | VFI_P27 | VARCHAR |
| 449 | P27 | VARCHAR |
| 450 | VFI_P28 | VARCHAR |
| 451 | P28_1 | VARCHAR |
| 452 | P28_2 | VARCHAR |
| 453 | P28_3 | VARCHAR |
| 454 | P28_4 | VARCHAR |
| 455 | P28_5 | VARCHAR |
| 456 | P28_5_O | VARCHAR |
| 457 | VFI_P29 | BIGINT |
| 458 | P29_1 | BIGINT |
| 459 | P29_1_1 | VARCHAR |
| 460 | P29_1_2 | VARCHAR |
| 461 | P29_1_3 | VARCHAR |
| 462 | P29_1_4 | VARCHAR |
| 463 | P29_1_5 | VARCHAR |
| 464 | P29_1_6 | VARCHAR |
| 465 | P29_2 | BIGINT |
| 466 | P29_2_1 | VARCHAR |
| 467 | P29_2_2 | VARCHAR |
| 468 | P29_2_3 | VARCHAR |
| 469 | P29_2_4 | VARCHAR |
| 470 | P29_2_5 | VARCHAR |
| 471 | P29_2_6 | VARCHAR |
| 472 | P29_3 | BIGINT |
| 473 | P29_3_1 | VARCHAR |
| 474 | P29_3_2 | VARCHAR |
| 475 | P29_3_3 | VARCHAR |
| 476 | P29_3_4 | VARCHAR |
| 477 | P29_3_5 | VARCHAR |
| 478 | P29_3_6 | VARCHAR |
| 479 | P29_4 | BIGINT |
| 480 | P29_4_1 | VARCHAR |
| 481 | P29_4_2 | VARCHAR |
| 482 | P29_4_3 | VARCHAR |
| 483 | P29_4_4 | VARCHAR |
| 484 | P29_4_5 | VARCHAR |
| 485 | P29_4_6 | VARCHAR |
| 486 | P29_5 | BIGINT |
| 487 | P29_5_1 | VARCHAR |
| 488 | P29_5_2 | VARCHAR |
| 489 | P29_5_3 | VARCHAR |
| 490 | P29_5_4 | VARCHAR |
| 491 | P29_5_5 | VARCHAR |
| 492 | P29_5_6 | VARCHAR |
| 493 | P29_6 | BIGINT |
| 494 | P29_6_1 | VARCHAR |
| 495 | P29_6_2 | VARCHAR |
| 496 | P29_6_3 | VARCHAR |
| 497 | P29_6_4 | VARCHAR |
| 498 | P29_6_5 | VARCHAR |
| 499 | P29_6_6 | VARCHAR |
| 500 | P29_7 | BIGINT |
| 501 | P29_7_1 | VARCHAR |
| 502 | P29_7_2 | VARCHAR |
| 503 | P29_7_3 | VARCHAR |
| 504 | P29_7_4 | VARCHAR |
| 505 | P29_7_5 | VARCHAR |
| 506 | P29_7_6 | VARCHAR |
| 507 | P29_8 | BIGINT |
| 508 | P29_8_1 | VARCHAR |
| 509 | P29_8_2 | VARCHAR |
| 510 | P29_8_3 | VARCHAR |
| 511 | P29_8_4 | VARCHAR |
| 512 | P29_8_5 | VARCHAR |
| 513 | P29_8_6 | VARCHAR |
| 514 | P29_9 | BIGINT |
| 515 | P29_9_1 | VARCHAR |
| 516 | P29_9_4 | VARCHAR |
| 517 | P29_9_5 | VARCHAR |
| 518 | P29_9_6 | VARCHAR |
| 519 | VFI_P30 | BIGINT |
| 520 | P30_1 | BIGINT |
| 521 | P30_2 | BIGINT |
| 522 | P30_3 | BIGINT |
| 523 | P30_4 | BIGINT |
| 524 | P30_5 | BIGINT |
| 525 | P30_7 | BIGINT |
| 526 | P30_8 | BIGINT |
| 527 | P30_6 | BIGINT |
| 528 | P30_6_O | VARCHAR |
| 529 | VFI_P31 | BIGINT |
| 530 | P31_1 | VARCHAR |
| 531 | P31_2 | VARCHAR |
| 532 | P31_3 | VARCHAR |
| 533 | P31_4 | VARCHAR |
| 534 | P31_5 | VARCHAR |
| 535 | P31_5_O | VARCHAR |
| 536 | VFI_P32 | BIGINT |
| 537 | P32 | BIGINT |
| 538 | P32_1_T | VARCHAR |
| 539 | P32_1_M | VARCHAR |
| 540 | P32_1_H | VARCHAR |
| 541 | P32_2_T | VARCHAR |
| 542 | P32_2_M | VARCHAR |
| 543 | P32_2_H | VARCHAR |
| 544 | VFI_P33 | BIGINT |
| 545 | P33A | BIGINT |
| 546 | VFI_P34 | BIGINT |
| 547 | P34_1 | BIGINT |
| 548 | P34A_1 | VARCHAR |
| 549 | P34_2 | BIGINT |
| 550 | P34A_2 | VARCHAR |
| 551 | P34_3 | BIGINT |
| 552 | P34A_3 | VARCHAR |
| 553 | P34_4 | BIGINT |
| 554 | P34A_4 | VARCHAR |
| 555 | P34_5 | BIGINT |
| 556 | P34A_5 | VARCHAR |
| 557 | P34_6 | BIGINT |
| 558 | P34A_6 | VARCHAR |
| 559 | P34_7 | BIGINT |
| 560 | P34A_7 | VARCHAR |
| 561 | P34_8 | BIGINT |
| 562 | P34A_8 | VARCHAR |
| 563 | P34_9 | BIGINT |
| 564 | P34A_9 | VARCHAR |
| 565 | P34_10 | BIGINT |
| 566 | P34A_10 | VARCHAR |
| 567 | P34_11 | BIGINT |
| 568 | P34A_11 | VARCHAR |
| 569 | P34_12 | BIGINT |
| 570 | P34A_12 | VARCHAR |
| 571 | P34_13 | BIGINT |
| 572 | P34A_13 | VARCHAR |
| 573 | P34A_13_O | VARCHAR |
| 574 | P34_14 | BIGINT |
| 575 | P34A_14 | VARCHAR |
| 576 | P34_15 | BIGINT |
| 577 | P34A_15 | VARCHAR |
| 578 | P34_16 | BIGINT |
| 579 | P34A_16 | VARCHAR |
| 580 | P34A_16_O | VARCHAR |
| 581 | P34_17 | BIGINT |
| 582 | P34A_17 | VARCHAR |
| 583 | P34_18 | BIGINT |
| 584 | P34A_18 | VARCHAR |
| 585 | P34_19 | BIGINT |
| 586 | P34A_19 | VARCHAR |
| 587 | P34_20 | BIGINT |
| 588 | P34A_20 | VARCHAR |
| 589 | P34_21 | BIGINT |
| 590 | P34A_21 | VARCHAR |
| 591 | P34_22 | BIGINT |
| 592 | P34A_22 | VARCHAR |
| 593 | P34A_22_O | VARCHAR |
| 594 | P34_23 | BIGINT |
| 595 | P34A_23 | VARCHAR |
| 596 | P34_24 | BIGINT |
| 597 | P34A_24 | VARCHAR |
| 598 | P34_25 | BIGINT |
| 599 | P34A_25 | VARCHAR |
| 600 | P34_26 | BIGINT |
| 601 | P34A_26 | VARCHAR |
| 602 | P34_27 | BIGINT |
| 603 | P34A_27 | VARCHAR |
| 604 | P34_28 | BIGINT |
| 605 | P34A_28 | VARCHAR |
| 606 | P34_29 | BIGINT |
| 607 | P34A_29 | VARCHAR |
| 608 | P34_30 | BIGINT |
| 609 | P34A_30 | VARCHAR |
| 610 | P34_31 | BIGINT |
| 611 | P34A_31 | VARCHAR |
| 612 | P34A_31_O | VARCHAR |
| 613 | VFI_P35 | BIGINT |
| 614 | P35_1 | BIGINT |
| 615 | P35A_1 | VARCHAR |
| 616 | P35_2 | BIGINT |
| 617 | P35A_2 | VARCHAR |
| 618 | P35_3 | BIGINT |
| 619 | P35A_3 | VARCHAR |
| 620 | P35_4 | BIGINT |
| 621 | P35A_4 | VARCHAR |
| 622 | P35_5 | BIGINT |
| 623 | P35A_5 | VARCHAR |
| 624 | P35_6 | BIGINT |
| 625 | P35A_6 | VARCHAR |
| 626 | P35_7 | BIGINT |
| 627 | P35A_7 | VARCHAR |
| 628 | P35_8 | BIGINT |
| 629 | P35A_8 | VARCHAR |
| 630 | P35_9 | BIGINT |
| 631 | P35A_9 | VARCHAR |
| 632 | P35_10 | BIGINT |
| 633 | P35A_10 | VARCHAR |
| 634 | P35_11 | BIGINT |
| 635 | P35A_11 | VARCHAR |
| 636 | P35A_11_O | VARCHAR |
| 637 | VFI_P36 | BIGINT |
| 638 | P36 | BIGINT |
| 639 | P36_1 | VARCHAR |
| 640 | P36_2 | VARCHAR |
| 641 | P36_3 | VARCHAR |
| 642 | VFI_P37 | BIGINT |
| 643 | P37_1 | BIGINT |
| 644 | P37A_1 | VARCHAR |
| 645 | P37_2 | BIGINT |
| 646 | P37A_2 | VARCHAR |
| 647 | P37_3 | BIGINT |
| 648 | P37A_3 | VARCHAR |
| 649 | P37_4 | BIGINT |
| 650 | P37A_4 | VARCHAR |
| 651 | P37_5 | BIGINT |
| 652 | P37A_5 | VARCHAR |
| 653 | P37A_5_O | VARCHAR |
| 654 | VFI_P38 | BIGINT |
| 655 | P38 | BIGINT |
| 656 | P38_1 | VARCHAR |
| 657 | P38_2 | VARCHAR |
| 658 | P38A_1 | VARCHAR |
| 659 | P38A_2 | VARCHAR |
| 660 | P38A_3 | VARCHAR |
| 661 | VFI_P39B | BIGINT |
| 662 | P39B_1 | BIGINT |
| 663 | P39B_2 | BIGINT |
| 664 | P39B_3 | BIGINT |
| 665 | VFI_P40 | BIGINT |
| 666 | P40_1 | BIGINT |
| 667 | VFI_P41 | VARCHAR |
| 668 | P41_1 | VARCHAR |
| 669 | VFI_P42 | VARCHAR |
| 670 | P42_1 | VARCHAR |
| 671 | VFI_P43 | VARCHAR |
| 672 | P43_1 | VARCHAR |
| 673 | P43_2 | VARCHAR |
| 674 | P43_3 | VARCHAR |
| 675 | P43_4 | VARCHAR |
| 676 | P43_5 | VARCHAR |
| 677 | P43_6 | VARCHAR |
| 678 | P43_7 | VARCHAR |
| 679 | P43_8 | VARCHAR |
| 680 | P43_8_O | VARCHAR |
| 681 | P43_9 | VARCHAR |
| 682 | VFI_P44 | VARCHAR |
| 683 | P44_1 | VARCHAR |
| 684 | P44_1_1 | VARCHAR |
| 685 | P44_2 | VARCHAR |
| 686 | P44_2_1 | VARCHAR |
| 687 | P44_3 | VARCHAR |
| 688 | P44_3_1 | VARCHAR |
| 689 | P44_4 | VARCHAR |
| 690 | P44_4_1 | VARCHAR |
| 691 | P44_5 | VARCHAR |
| 692 | P44_5_1 | VARCHAR |
| 693 | P44_5_O | VARCHAR |
| 694 | VFI_P46 | BIGINT |
| 695 | P46_1 | BIGINT |
| 696 | P46A_1 | VARCHAR |
| 697 | P46_2 | BIGINT |
| 698 | P46A_2 | VARCHAR |
| 699 | VFI_P47 | BIGINT |
| 700 | P47 | BIGINT |
| 701 | P47_T | VARCHAR |
| 702 | P47_M | VARCHAR |
| 703 | P47_H | VARCHAR |
| 704 | VFI_P48 | BIGINT |
| 705 | P48_1 | BIGINT |
| 706 | P48A_1 | VARCHAR |
| 707 | P48_2 | BIGINT |
| 708 | P48A_2 | VARCHAR |
| 709 | P48_3 | BIGINT |
| 710 | P48A_3 | VARCHAR |
| 711 | P48_4 | BIGINT |
| 712 | P48A_4 | VARCHAR |
| 713 | P48_5 | BIGINT |
| 714 | P48A_5 | VARCHAR |
| 715 | P48_6 | BIGINT |
| 716 | P48A_6 | VARCHAR |
| 717 | P48_7 | BIGINT |
| 718 | P48A_7 | VARCHAR |
| 719 | P48_8 | BIGINT |
| 720 | P48A_8 | VARCHAR |
| 721 | P48_9 | BIGINT |
| 722 | P48A_9 | VARCHAR |
| 723 | P48_10 | BIGINT |
| 724 | P48A_10 | VARCHAR |
| 725 | P48_11 | BIGINT |
| 726 | P48A_11 | VARCHAR |
| 727 | P48_12 | BIGINT |
| 728 | P48A_12 | VARCHAR |
| 729 | P48_12_O | VARCHAR |
| 730 | VFI_P48B | BIGINT |
| 731 | P48B_1 | BIGINT |
| 732 | P48B_2 | BIGINT |
| 733 | P48B_3 | BIGINT |
| 734 | VFI_P49 | BIGINT |
| 735 | P49 | BIGINT |
| 736 | P49_1 | VARCHAR |
| 737 | P49_2 | VARCHAR |
| 738 | VFI_P50 | BIGINT |
| 739 | P50A | BIGINT |
| 740 | P50A_C | VARCHAR |
| 741 | P50B | BIGINT |
| 742 | P50B_C | VARCHAR |
| 743 | P50C | BIGINT |
| 744 | P50C_C | VARCHAR |
| 745 | P50D | BIGINT |
| 746 | P50D_C | VARCHAR |
| 747 | P50E | BIGINT |
| 748 | P50E_C | VARCHAR |
| 749 | P50F | BIGINT |
| 750 | P50F_C | VARCHAR |
| 751 | VFI_P51 | BIGINT |
| 752 | P51 | BIGINT |
| 753 | P51_1 | VARCHAR |
| 754 | VFI_P52 | VARCHAR |
| 755 | P52 | VARCHAR |
| 756 | P51_2 | VARCHAR |
| 757 | VFI_P53 | VARCHAR |
| 758 | P53_1 | VARCHAR |
| 759 | P53A_1 | VARCHAR |
| 760 | P53_2 | VARCHAR |
| 761 | P53_3 | VARCHAR |
| 762 | P53_4 | VARCHAR |
| 763 | P53_5 | VARCHAR |
| 764 | P53_6 | VARCHAR |
| 765 | P53_7 | VARCHAR |
| 766 | P53_8 | VARCHAR |
| 767 | P53_9 | VARCHAR |
| 768 | VFI_P54 | VARCHAR |
| 769 | P54 | VARCHAR |
| 770 | P54_T | VARCHAR |
| 771 | P54_M | VARCHAR |
| 772 | P54_H | VARCHAR |
| 773 | P54_1_T | VARCHAR |
| 774 | P54_1_M | VARCHAR |
| 775 | P54_1_H | VARCHAR |
| 776 | P54_2_T | VARCHAR |
| 777 | P54_2_M | VARCHAR |
| 778 | P54_2_H | VARCHAR |
| 779 | VFI_P55 | VARCHAR |
| 780 | P55_1 | VARCHAR |
| 781 | P55_1_1 | VARCHAR |
| 782 | P55_2 | VARCHAR |
| 783 | P55_2_1 | VARCHAR |
| 784 | P55_3 | VARCHAR |
| 785 | P55_3_1 | VARCHAR |
| 786 | P55_4 | VARCHAR |
| 787 | P55_4_1 | VARCHAR |
| 788 | P55_5 | VARCHAR |
| 789 | P55_5_1 | VARCHAR |
| 790 | P55_6 | VARCHAR |
| 791 | P55_6_1 | VARCHAR |
| 792 | P55_8 | VARCHAR |
| 793 | P55_8_1 | VARCHAR |
| 794 | P55_9 | VARCHAR |
| 795 | P55_9_1 | VARCHAR |
| 796 | P55_7 | VARCHAR |
| 797 | P55_7_1 | VARCHAR |
| 798 | P55_7_O | VARCHAR |
| 799 | VFI_P56 | VARCHAR |
| 800 | P56 | VARCHAR |
| 801 | P56_T | VARCHAR |
| 802 | P56_A | VARCHAR |
| 803 | VFI_P57 | VARCHAR |
| 804 | P57_1 | VARCHAR |
| 805 | P57_1_1 | VARCHAR |
| 806 | P57_2 | VARCHAR |
| 807 | P57_2_1 | VARCHAR |
| 808 | P57_3 | VARCHAR |
| 809 | P57_3_1 | VARCHAR |
| 810 | P57_4 | VARCHAR |
| 811 | P57_4_1 | VARCHAR |
| 812 | P57_5 | VARCHAR |
| 813 | P57_5_1 | VARCHAR |
| 814 | P57_6 | VARCHAR |
| 815 | P57_6_1 | VARCHAR |
| 816 | P57_6_O | VARCHAR |
| 817 | VFI_P58 | BIGINT |
| 818 | P58_1 | BIGINT |
| 819 | P58_1_1 | VARCHAR |
| 820 | P58_1_2 | VARCHAR |
| 821 | P58_2 | BIGINT |
| 822 | P58_2_1 | VARCHAR |
| 823 | P58_2_2 | VARCHAR |
| 824 | P58_3 | BIGINT |
| 825 | P58_3_1 | VARCHAR |
| 826 | P58_3_2 | VARCHAR |
| 827 | P58_4 | BIGINT |
| 828 | P58_4_1 | VARCHAR |
| 829 | P58_4_2 | VARCHAR |
| 830 | P58_4_O | VARCHAR |
| 831 | VFI_P59 | BIGINT |
| 832 | P59_1 | BIGINT |
| 833 | P59_1_1 | VARCHAR |
| 834 | P59_2 | BIGINT |
| 835 | P59_2_1 | VARCHAR |
| 836 | P59_3 | BIGINT |
| 837 | P59_3_1 | VARCHAR |
| 838 | P59_4 | BIGINT |
| 839 | P59_4_1 | VARCHAR |
| 840 | P59_5 | BIGINT |
| 841 | P59_5_1 | VARCHAR |
| 842 | P59_6 | BIGINT |
| 843 | P59_6_1 | VARCHAR |
| 844 | P59_7 | BIGINT |
| 845 | P59_7_1 | VARCHAR |
| 846 | P59_8 | BIGINT |
| 847 | P59_8_1 | VARCHAR |
| 848 | P59_9 | BIGINT |
| 849 | P59_9_1 | VARCHAR |
| 850 | P59_10 | BIGINT |
| 851 | P59_10_1 | VARCHAR |
| 852 | P59_11 | BIGINT |
| 853 | P59_11_1 | VARCHAR |
| 854 | P59_11_O | VARCHAR |
| 855 | VFI_P60A | BIGINT |
| 856 | P60A_1 | BIGINT |
| 857 | P60A_1_1 | VARCHAR |
| 858 | P60A_1_2 | VARCHAR |
| 859 | P60A_2 | BIGINT |
| 860 | P60A_2_1 | VARCHAR |
| 861 | P60A_2_2 | VARCHAR |
| 862 | P60A_3 | BIGINT |
| 863 | P60A_3_1 | VARCHAR |
| 864 | P60A_3_2 | VARCHAR |
| 865 | P60A_4 | BIGINT |
| 866 | P60A_4_1 | VARCHAR |
| 867 | P60A_4_2 | VARCHAR |
| 868 | P60A_6 | BIGINT |
| 869 | P60A_6_1 | VARCHAR |
| 870 | P60A_6_2 | VARCHAR |
| 871 | P60A_5 | BIGINT |
| 872 | P60A_5_1 | VARCHAR |
| 873 | P60A_5_2 | VARCHAR |
| 874 | P60A_5_O | VARCHAR |
| 875 | VFI_P60B | BIGINT |
| 876 | P60B_1A_1 | BIGINT |
| 877 | P60B_1_1 | VARCHAR |
| 878 | P60B_2A_1 | BIGINT |
| 879 | P60B_2_1 | VARCHAR |
| 880 | P60B_3A_1 | BIGINT |
| 881 | P60B_3_1 | VARCHAR |
| 882 | P60B_4A_1 | BIGINT |
| 883 | P60B_4_1 | VARCHAR |
| 884 | P60B_5A_1 | BIGINT |
| 885 | P60B_5_1 | VARCHAR |
| 886 | P60B_6A_1 | BIGINT |
| 887 | P60B_6_1 | VARCHAR |
| 888 | P60B_7A_1 | BIGINT |
| 889 | P60B_7_1 | VARCHAR |
| 890 | P60B_T_1 | VARCHAR |
| 891 | VFI_P61 | BIGINT |
| 892 | P61 | BIGINT |
| 893 | P61_1 | VARCHAR |
| 894 | P61_2 | VARCHAR |
| 895 | VFI_P62 | BIGINT |
| 896 | P62 | BIGINT |
| 897 | P62_1 | VARCHAR |
| 898 | VFI_P63 | BIGINT |
| 899 | P63 | BIGINT |
| 900 | VFI_P64 | BIGINT |
| 901 | P64 | BIGINT |
| 902 | P64_1 | VARCHAR |
| 903 | P64_1_1 | VARCHAR |
| 904 | P64_2 | VARCHAR |
| 905 | P64_2_1 | VARCHAR |
| 906 | P64_3 | VARCHAR |
| 907 | P64_3_1 | VARCHAR |
| 908 | P64_4 | VARCHAR |
| 909 | P64_4_1 | VARCHAR |
| 910 | P64_5 | VARCHAR |
| 911 | P64_5_1 | VARCHAR |
| 912 | P64_6 | VARCHAR |
| 913 | P64_6_1 | VARCHAR |
| 914 | P64_7 | VARCHAR |
| 915 | P64_7_1 | VARCHAR |
| 916 | P64_8 | VARCHAR |
| 917 | P64_8_1 | VARCHAR |
| 918 | P64_9 | VARCHAR |
| 919 | P64_9_1 | VARCHAR |
| 920 | P64_10 | VARCHAR |
| 921 | P64_10_1 | VARCHAR |
| 922 | P64_11 | VARCHAR |
| 923 | P64_11_1 | VARCHAR |
| 924 | P64_12 | VARCHAR |
| 925 | P64_12_1 | VARCHAR |
| 926 | P64_13 | VARCHAR |
| 927 | P64_13_1 | VARCHAR |
| 928 | P64_14 | VARCHAR |
| 929 | P64_14_1 | VARCHAR |
| 930 | P64_15 | VARCHAR |
| 931 | P64_15_1 | VARCHAR |
| 932 | P64_16 | VARCHAR |
| 933 | P64_16_1 | VARCHAR |
| 934 | P64_17 | VARCHAR |
| 935 | P64_17_1 | VARCHAR |
| 936 | P64_18 | VARCHAR |
| 937 | P64_18_1 | VARCHAR |
| 938 | P64_18_O | VARCHAR |
| 939 | P64_19 | BIGINT |
| 940 | P64_19_1 | VARCHAR |
| 941 | VFI_P66 | BIGINT |
| 942 | P66_1 | BIGINT |
| 943 | P66_1_1 | VARCHAR |
| 944 | P66_2 | BIGINT |
| 945 | P66_2_1 | VARCHAR |
| 946 | P66_3 | BIGINT |
| 947 | P66_3_1 | VARCHAR |
| 948 | P66_4 | BIGINT |
| 949 | P66_4_1 | VARCHAR |
| 950 | P66_5 | BIGINT |
| 951 | P66_5_1 | VARCHAR |
| 952 | P66_6 | BIGINT |
| 953 | P66_6_1 | VARCHAR |
| 954 | P66_7 | BIGINT |
| 955 | P66_7_1 | VARCHAR |
| 956 | P66_8 | BIGINT |
| 957 | P66_8_1 | VARCHAR |
| 958 | P66_9 | BIGINT |
| 959 | P66_9_1 | VARCHAR |
| 960 | P66_10 | BIGINT |
| 961 | P66_10_1 | VARCHAR |
| 962 | VFI_P67 | BIGINT |
| 963 | P67_1 | VARCHAR |
| 964 | P67_2 | VARCHAR |
| 965 | P67_3 | VARCHAR |
| 966 | P67_4 | VARCHAR |
| 967 | P67_5 | VARCHAR |
| 968 | P67_6 | VARCHAR |
| 969 | P67_7 | VARCHAR |
| 970 | P67_8 | VARCHAR |
| 971 | P67_9 | VARCHAR |
| 972 | P67_10 | VARCHAR |
| 973 | P67_11 | VARCHAR |
| 974 | P67_11_O | VARCHAR |
| 975 | P67_12 | BIGINT |
| 976 | VFI_P68 | BIGINT |
| 977 | P68_1 | VARCHAR |
| 978 | P68_2 | VARCHAR |
| 979 | P68_3 | VARCHAR |
| 980 | P68_4 | VARCHAR |
| 981 | P68_5 | VARCHAR |
| 982 | P68_6 | VARCHAR |
| 983 | P68_7 | VARCHAR |
| 984 | P68_10 | VARCHAR |
| 985 | P68_11 | VARCHAR |
| 986 | P68_8 | VARCHAR |
| 987 | P68_8_O | VARCHAR |
| 988 | P68_9 | BIGINT |
| 989 | VFI_P69 | BIGINT |
| 990 | P69_1 | BIGINT |
| 991 | P69_1_T | VARCHAR |
| 992 | P69_1_M | VARCHAR |
| 993 | P69_1_H | VARCHAR |
| 994 | P69_2 | BIGINT |
| 995 | P69_2_T | VARCHAR |
| 996 | P69_2_M | VARCHAR |
| 997 | P69_2_H | VARCHAR |
| 998 | VFI_P70 | VARCHAR |
| 999 | P70_1 | VARCHAR |
| 1000 | P70A_1_1 | VARCHAR |
| 1001 | P70A_1_2 | VARCHAR |
| 1002 | P70A_1_3 | VARCHAR |
| 1003 | P70A_1_4 | VARCHAR |
| 1004 | P70_2 | VARCHAR |
| 1005 | P70A_2_1 | VARCHAR |
| 1006 | P70A_2_2 | VARCHAR |
| 1007 | P70A_2_3 | VARCHAR |
| 1008 | P70_3 | VARCHAR |
| 1009 | P70A_3_1 | VARCHAR |
| 1010 | P70A_3_2 | VARCHAR |
| 1011 | P70A_3_3 | VARCHAR |
| 1012 | P70_4 | VARCHAR |
| 1013 | P70A_4_1 | VARCHAR |
| 1014 | P70A_4_2 | VARCHAR |
| 1015 | P70A_4_3 | VARCHAR |
| 1016 | P70_5 | VARCHAR |
| 1017 | P70A_5_1 | VARCHAR |
| 1018 | P70A_5_2 | VARCHAR |
| 1019 | P70A_5_3 | VARCHAR |
| 1020 | P70A_5_O | VARCHAR |
| 1021 | P70_6 | VARCHAR |
| 1022 | P70A_6_1 | VARCHAR |
| 1023 | P70A_6_2 | VARCHAR |
| 1024 | P70A_6_3 | VARCHAR |
| 1025 | P70_7 | VARCHAR |
| 1026 | P70A_7_1 | VARCHAR |
| 1027 | P70A_7_2 | VARCHAR |
| 1028 | P70A_7_3 | VARCHAR |
| 1029 | P70A_7_4 | VARCHAR |
| 1030 | P70_8 | VARCHAR |
| 1031 | P70A_8_1 | VARCHAR |
| 1032 | P70A_8_2 | VARCHAR |
| 1033 | P70A_8_3 | VARCHAR |
| 1034 | P70A_8_O | VARCHAR |
| 1035 | P70_9 | VARCHAR |
| 1036 | P70A_9_1 | VARCHAR |
| 1037 | P70A_9_2 | VARCHAR |
| 1038 | P70A_9_3 | VARCHAR |
| 1039 | P70_10 | VARCHAR |
| 1040 | P70A_10_1 | VARCHAR |
| 1041 | P70A_10_2 | VARCHAR |
| 1042 | P70A_10_3 | VARCHAR |
| 1043 | P70_11 | VARCHAR |
| 1044 | P70A_11_1 | VARCHAR |
| 1045 | P70A_11_2 | VARCHAR |
| 1046 | P70A_11_3 | VARCHAR |
| 1047 | P70A_11_O | VARCHAR |
| 1048 | P70_12 | VARCHAR |
| 1049 | P70A_12_1 | VARCHAR |
| 1050 | P70_13 | VARCHAR |
| 1051 | P70A_13_1 | VARCHAR |
| 1052 | P70_14 | VARCHAR |
| 1053 | P70A_14_1 | VARCHAR |
| 1054 | P70_15 | VARCHAR |
| 1055 | P70A_15_1 | VARCHAR |
| 1056 | P70_16 | VARCHAR |
| 1057 | P70A_16_1 | VARCHAR |
| 1058 | P70A_16_O | VARCHAR |
| 1059 | VFI_P71 | VARCHAR |
| 1060 | P71 | VARCHAR |
| 1061 | P71_1 | VARCHAR |
| 1062 | P71A_1 | VARCHAR |
| 1063 | P71_2 | VARCHAR |
| 1064 | P71A_2 | VARCHAR |
| 1065 | P71_3 | VARCHAR |
| 1066 | P71A_3 | VARCHAR |
| 1067 | P71_4 | VARCHAR |
| 1068 | P71A_4 | VARCHAR |
| 1069 | P71_5 | VARCHAR |
| 1070 | P71A_5 | VARCHAR |
| 1071 | P71_6 | VARCHAR |
| 1072 | P71A_6 | VARCHAR |
| 1073 | P71_7 | VARCHAR |
| 1074 | P71A_7 | VARCHAR |
| 1075 | P71_8 | VARCHAR |
| 1076 | P71A_8 | VARCHAR |
| 1077 | P71_9 | VARCHAR |
| 1078 | P71A_9 | VARCHAR |
| 1079 | P71_10 | VARCHAR |
| 1080 | P71A_10 | VARCHAR |
| 1081 | P71_11 | VARCHAR |
| 1082 | P71A_11 | VARCHAR |
| 1083 | P71_12 | VARCHAR |
| 1084 | P71A_12 | VARCHAR |
| 1085 | P71A_12_O | VARCHAR |
| 1086 | VFI_P72A_1 | VARCHAR |
| 1087 | P72A_1 | VARCHAR |
| 1088 | P72A_1_1 | VARCHAR |
| 1089 | P72A_2_1 | VARCHAR |
| 1090 | VFI_P72B | VARCHAR |
| 1091 | P72B | VARCHAR |
| 1092 | P72B_1 | VARCHAR |
| 1093 | VFI_P73_1 | VARCHAR |
| 1094 | P73_1_1 | VARCHAR |
| 1095 | P73_2_1 | VARCHAR |
| 1096 | P73_3_1 | VARCHAR |
| 1097 | P73_4_1 | VARCHAR |
| 1098 | P73_4_O_1 | VARCHAR |
| 1099 | VFI_P74_1 | VARCHAR |
| 1100 | P74_1 | VARCHAR |
| 1101 | VFI_P75 | BIGINT |
| 1102 | P75 | BIGINT |
| 1103 | VFI_P76 | VARCHAR |
| 1104 | P76_1 | VARCHAR |
| 1105 | P76A_1 | VARCHAR |
| 1106 | P76_2 | VARCHAR |
| 1107 | P76A_2 | VARCHAR |
| 1108 | P76A_2_1 | VARCHAR |
| 1109 | P76_3 | VARCHAR |
| 1110 | P76A_3 | VARCHAR |
| 1111 | P76_4 | VARCHAR |
| 1112 | P76A_4 | VARCHAR |
| 1113 | P76_5_1 | VARCHAR |
| 1114 | P76_6 | VARCHAR |
| 1115 | P76_7 | VARCHAR |
| 1116 | P76_8 | VARCHAR |
| 1117 | VFI_P77 | VARCHAR |
| 1118 | P77_1 | VARCHAR |
| 1119 | P77_2 | VARCHAR |
| 1120 | P77_3 | VARCHAR |
| 1121 | P77_4 | VARCHAR |
| 1122 | VFI_P78 | VARCHAR |
| 1123 | P78_1 | VARCHAR |
| 1124 | P78_2 | VARCHAR |
| 1125 | P78_3 | VARCHAR |
| 1126 | P78_4 | VARCHAR |
| 1127 | P78_4_O | VARCHAR |
| 1128 | P78_5 | VARCHAR |
| 1129 | VFI_P79 | BIGINT |
| 1130 | P79_1 | BIGINT |
| 1131 | P79A_1_1 | VARCHAR |
| 1132 | P79A_1_2 | VARCHAR |
| 1133 | P79_2 | BIGINT |
| 1134 | P79A_2_1 | VARCHAR |
| 1135 | P79A_2_2 | VARCHAR |
| 1136 | P79_3 | BIGINT |
| 1137 | P79A_3_1 | VARCHAR |
| 1138 | P79A_3_2 | VARCHAR |
| 1139 | P79_4 | BIGINT |
| 1140 | P79A_4_1 | VARCHAR |
| 1141 | P79A_4_2 | VARCHAR |
| 1142 | P79_5 | BIGINT |
| 1143 | P79A_5_1 | VARCHAR |
| 1144 | P79A_5_2 | VARCHAR |
| 1145 | P79A_5_O | VARCHAR |
| 1146 | P79_6 | BIGINT |
| 1147 | P79A_6_1 | VARCHAR |
| 1148 | P79A_6_2 | VARCHAR |
| 1149 | VFI_P80 | BIGINT |
| 1150 | P80_1 | BIGINT |
| 1151 | P80_2 | BIGINT |
| 1152 | P80_3 | BIGINT |
| 1153 | P80_4 | BIGINT |
| 1154 | P80_5 | BIGINT |
| 1155 | P80_6 | BIGINT |
| 1156 | P80_7 | BIGINT |
| 1157 | P80_8 | BIGINT |
| 1158 | P80_9 | BIGINT |
| 1159 | P80_9_O | VARCHAR |
| 1160 | P80_10 | BIGINT |
| 1161 | VFI_P84A | BIGINT |
| 1162 | P84A | BIGINT |
| 1163 | P84A_1A | VARCHAR |
| 1164 | VFI_P85 | BIGINT |
| 1165 | P85_1 | BIGINT |
| 1166 | VFI_P86 | VARCHAR |
| 1167 | P86_1 | VARCHAR |
| 1168 | VFI_P87 | VARCHAR |
| 1169 | P87_1 | VARCHAR |
| 1170 | P87_2 | VARCHAR |
| 1171 | P87_3 | VARCHAR |
| 1172 | P87_4 | VARCHAR |
| 1173 | P87_5 | VARCHAR |
| 1174 | P87_6 | VARCHAR |
| 1175 | P87_6_O | VARCHAR |
| 1176 | VFI_P87A | BIGINT |
| 1177 | P87A | BIGINT |
| 1178 | P87A_1A | VARCHAR |
| 1179 | VFI_P88 | BIGINT |
| 1180 | P88 | BIGINT |
| 1181 | P88_1 | VARCHAR |
| 1182 | P88_2 | VARCHAR |
| 1183 | P88_3 | VARCHAR |
| 1184 | P88_4 | VARCHAR |
| 1185 | P88_5 | VARCHAR |
| 1186 | P88_6 | VARCHAR |
| 1187 | P88_7 | VARCHAR |
| 1188 | P88_8 | VARCHAR |
| 1189 | P88_8_O | VARCHAR |
| 1190 | P88_9 | VARCHAR |
| 1191 | VFI_P89 | BIGINT |
| 1192 | P89 | BIGINT |
| 1193 | P89_1 | VARCHAR |
| 1194 | P89_2 | VARCHAR |
| 1195 | P89_3 | VARCHAR |
| 1196 | P89_4 | VARCHAR |
| 1197 | P89_5 | VARCHAR |
| 1198 | P89_5_O | VARCHAR |
| 1199 | P89_6 | VARCHAR |
| 1200 | VFI_P90 | VARCHAR |
| 1201 | P90_1 | VARCHAR |
| 1202 | P90_2 | VARCHAR |
| 1203 | P90A_2 | VARCHAR |
| 1204 | P90_3 | VARCHAR |
| 1205 | P90_4 | VARCHAR |
| 1206 | P90_5 | VARCHAR |
| 1207 | P90_6 | VARCHAR |
| 1208 | P90_6_O | VARCHAR |
| 1209 | P90_7 | VARCHAR |
| 1210 | VFI_P94 | BIGINT |
| 1211 | P94_1 | BIGINT |
| 1212 | P94_2 | BIGINT |
| 1213 | P94_3 | BIGINT |
| 1214 | P94_4 | BIGINT |
| 1215 | P94_5 | BIGINT |
| 1216 | P94_6 | BIGINT |
| 1217 | P94_7 | BIGINT |
| 1218 | P94_7_O | VARCHAR |
| 1219 | P94_8 | BIGINT |
| 1220 | P94_9 | BIGINT |
| 1221 | VFI_P95 | BIGINT |
| 1222 | P95_1 | BIGINT |
| 1223 | P95_2 | BIGINT |
| 1224 | P95_3 | BIGINT |
| 1225 | P95_4 | BIGINT |
| 1226 | P95_5 | BIGINT |
| 1227 | P95_5_O | VARCHAR |
| 1228 | P95_6 | BIGINT |
| 1229 | P95_7 | BIGINT |
| 1230 | VFI_P96 | BIGINT |
| 1231 | P96 | BIGINT |
| 1232 | VFI_P97 | BIGINT |
| 1233 | P97_1 | BIGINT |
| 1234 | P97_2 | BIGINT |
| 1235 | P97_3 | BIGINT |
| 1236 | P97_4 | BIGINT |
| 1237 | P97_5 | BIGINT |
| 1238 | P97_6 | BIGINT |
| 1239 | P97_7 | BIGINT |
| 1240 | P97_8 | BIGINT |
| 1241 | P97_9 | BIGINT |
| 1242 | P97_9_O | VARCHAR |
| 1243 | P97_10 | BIGINT |
| 1244 | VFI_P98 | BIGINT |
| 1245 | P98_1 | BIGINT |
| 1246 | P98_2 | BIGINT |
| 1247 | P98_3 | BIGINT |
| 1248 | P98_4 | BIGINT |
| 1249 | P98_5 | BIGINT |
| 1250 | P98_6 | BIGINT |
| 1251 | P98_7 | BIGINT |
| 1252 | P98_8 | BIGINT |
| 1253 | P98_9 | BIGINT |
| 1254 | P98_10 | BIGINT |
| 1255 | P98_10_O | VARCHAR |
| 1256 | P98_11 | BIGINT |
| 1257 | VFI_P99 | BIGINT |
| 1258 | P99_1 | BIGINT |
| 1259 | P99_2 | BIGINT |
| 1260 | P99_3 | BIGINT |
| 1261 | P99_4 | BIGINT |
| 1262 | P99_5 | BIGINT |
| 1263 | P99_6 | BIGINT |
| 1264 | P99_7 | BIGINT |
| 1265 | P99_8 | BIGINT |
| 1266 | P99_9 | BIGINT |
| 1267 | P99_10 | BIGINT |
| 1268 | P99_10_O | VARCHAR |
| 1269 | P99_11 | BIGINT |
| 1270 | VFI_P100 | BIGINT |
| 1271 | P100_1 | VARCHAR |
| 1272 | P100_2 | VARCHAR |
| 1273 | P100_3 | VARCHAR |
| 1274 | P100_4 | VARCHAR |
| 1275 | P100_5 | VARCHAR |
| 1276 | P100_6 | VARCHAR |
| 1277 | P100_7 | VARCHAR |
| 1278 | P100_8 | VARCHAR |
| 1279 | P100_9 | VARCHAR |
| 1280 | P100_10 | VARCHAR |
| 1281 | P100_11 | VARCHAR |
| 1282 | P100_11_O | VARCHAR |
| 1283 | P100_12 | BIGINT |
| 1284 | VFI_P101 | BIGINT |
| 1285 | P101_1 | VARCHAR |
| 1286 | P101_2 | VARCHAR |
| 1287 | P101_3 | VARCHAR |
| 1288 | P101_4 | VARCHAR |
| 1289 | P101_5 | VARCHAR |
| 1290 | P101_5_O | VARCHAR |
| 1291 | P101_6 | BIGINT |
| 1292 | VFI_P102 | BIGINT |
| 1293 | P102 | BIGINT |
| 1294 | P102_1_T | VARCHAR |
| 1295 | P102_1_M | VARCHAR |
| 1296 | P102_1_H | VARCHAR |
| 1297 | P102_2 | VARCHAR |
| 1298 | VFI_C96 | VARCHAR |
| 1299 | C96 | VARCHAR |
| 1300 | C96_1 | VARCHAR |
| 1301 | C96_1_1 | VARCHAR |
| 1302 | C96_1_1_1 | VARCHAR |
| 1303 | C96_1_1_2 | VARCHAR |
| 1304 | C96_1_1_3 | VARCHAR |
| 1305 | C96_1_1_4 | VARCHAR |
| 1306 | C96_1_1_5 | VARCHAR |
| 1307 | C96_1_1_6 | VARCHAR |
| 1308 | C96_1_1_7 | VARCHAR |
| 1309 | C96_1_1_8 | VARCHAR |
| 1310 | C96_1_2 | VARCHAR |
| 1311 | C96_1_2_1 | VARCHAR |
| 1312 | C96_1_2_2 | VARCHAR |
| 1313 | C96_1_2_3 | VARCHAR |
| 1314 | C96_1_2_4 | VARCHAR |
| 1315 | C96_1_2_5 | VARCHAR |
| 1316 | C96_1_2_6 | VARCHAR |
| 1317 | C96_1_2_7 | VARCHAR |
| 1318 | C96_1_2_8 | VARCHAR |
| 1319 | C96_1_2_9 | VARCHAR |
| 1320 | C96_1_2_10 | VARCHAR |
| 1321 | C96_1_2_11 | VARCHAR |
| 1322 | C96_1_2_12 | VARCHAR |
| 1323 | C96_1_2_13 | VARCHAR |
| 1324 | C96_1_2_14 | VARCHAR |
| 1325 | C96_1_2_15 | VARCHAR |
| 1326 | C96_1_2_16 | VARCHAR |
| 1327 | C96_1_2_17 | VARCHAR |
| 1328 | C96_1_2_18 | VARCHAR |
| 1329 | C96_1_2_19 | VARCHAR |
| 1330 | C96_1_3 | VARCHAR |
| 1331 | C96_1_3_1 | VARCHAR |
| 1332 | C96_1_3_2 | VARCHAR |
| 1333 | C96_1_4 | VARCHAR |
| 1334 | C96_1_5 | VARCHAR |
| 1335 | C96_2 | VARCHAR |
| 1336 | C96_2_1 | VARCHAR |
| 1337 | C96_2_2 | VARCHAR |
| 1338 | C96_3 | VARCHAR |
| 1339 | C96_3_1 | VARCHAR |
| 1340 | C96_3_1_1 | VARCHAR |
| 1341 | C96_3_1_2 | VARCHAR |
| 1342 | C96_3_1_3 | VARCHAR |
| 1343 | C96_3_1_4 | VARCHAR |
| 1344 | C96_3_1_5 | VARCHAR |
| 1345 | C96_3_1_6 | VARCHAR |
| 1346 | C96_3_1_7 | VARCHAR |
| 1347 | C96_3_2 | VARCHAR |
| 1348 | C96_3_2_1 | VARCHAR |
| 1349 | C96_3_2_2 | VARCHAR |
| 1350 | C96_3_3 | VARCHAR |
| 1351 | C96_3_4 | VARCHAR |
| 1352 | C96_3_5 | VARCHAR |
| 1353 | C96_4 | VARCHAR |
| 1354 | C96_4_1 | VARCHAR |
| 1355 | C96_4_2 | VARCHAR |
| 1356 | VFI_C97 | VARCHAR |
| 1357 | C97 | VARCHAR |
| 1358 | C97_1 | VARCHAR |
| 1359 | C97_1_1 | VARCHAR |
| 1360 | C97_1_2 | VARCHAR |
| 1361 | C97_1_3 | VARCHAR |
| 1362 | C97_1_4 | VARCHAR |
| 1363 | C97_1_5 | VARCHAR |
| 1364 | C97_2 | VARCHAR |
| 1365 | C97_2_2 | VARCHAR |
| 1366 | C97_2_2_1 | VARCHAR |
| 1367 | C97_2_2_2 | VARCHAR |
| 1368 | C97_2_2_3 | VARCHAR |
| 1369 | C97_2_2_3_1 | VARCHAR |
| 1370 | C97_2_2_3_2 | VARCHAR |
| 1371 | C97_2_2_3_3 | VARCHAR |
| 1372 | C97_2_2_3_4 | VARCHAR |
| 1373 | C97_2_2_3_5 | VARCHAR |
| 1374 | C97_2_2_3_6 | VARCHAR |
| 1375 | C97_2_2_3_7 | VARCHAR |
| 1376 | C97_2_2_3_8 | VARCHAR |
| 1377 | C97_2_2_3_9 | VARCHAR |
| 1378 | C97_2_2_3_10 | VARCHAR |
| 1379 | C97_2_2_3_11 | VARCHAR |
| 1380 | C97_2_2_4 | VARCHAR |
| 1381 | C97_2_3 | VARCHAR |
| 1382 | C97_2_4 | VARCHAR |
| 1383 | C97_3 | VARCHAR |

</details>

#### `Base-Datos_2024_f.csv`
- **Registros:** 1,891 | UBIGEOs únicos: 1,891 | Columnas: 1388 | Año(s): `['2024']` | UBIGEO 6 dígitos: 1,891 (min_len=6, max_len=6, nulos=0)

**3 filas de muestra (primeras 12 columnas):**

```json
[
  {
    "Año": "2024",
    "idmunici": "150114",
    "ccdd": "15",
    "ccpp": "01",
    "ccdi": "14",
    "Ubigeo": "150114",
    "Departamento": "LIMA",
    "Provincia": "LIMA",
    "Distrito": "LA MOLINA",
    "Tipomuni": "2",
    "VFI": "1",
    "P04_1": "1"
  },
  {
    "Año": "2024",
    "idmunici": "150115",
    "ccdd": "15",
    "ccpp": "01",
    "ccdi": "15",
    "Ubigeo": "150115",
    "Departamento": "LIMA",
    "Provincia": "LIMA",
    "Distrito": "LA VICTORIA",
    "Tipomuni": "2",
    "VFI": "1",
    "P04_1": "1"
  },
  {
    "Año": "2024",
    "idmunici": "150116",
    "ccdd": "15",
    "ccpp": "01",
    "ccdi": "16",
    "Ubigeo": "150116",
    "Departamento": "LIMA",
    "Provincia": "LIMA",
    "Distrito": "LINCE",
    "Tipomuni": "2",
    "VFI": "1",
    "P04_1": "1"
  }
]
```

<details>
<summary>Listado completo de las 1388 variables recibidas en Base-Datos_2024_f.csv</summary>

| # | Columna | Tipo inferido (DuckDB) |
| --- | --- | --- |
| 1 | Año | BIGINT |
| 2 | idmunici | VARCHAR |
| 3 | ccdd | VARCHAR |
| 4 | ccpp | VARCHAR |
| 5 | ccdi | VARCHAR |
| 6 | Ubigeo | VARCHAR |
| 7 | Departamento | VARCHAR |
| 8 | Provincia | VARCHAR |
| 9 | Distrito | VARCHAR |
| 10 | Tipomuni | BIGINT |
| 11 | VFI | BIGINT |
| 12 | P04_1 | BIGINT |
| 13 | P04_2 | VARCHAR |
| 14 | P04_3 | VARCHAR |
| 15 | P04_4 | VARCHAR |
| 16 | P04_5 | VARCHAR |
| 17 | P04_6 | DOUBLE |
| 18 | P05_CC | VARCHAR |
| 19 | P05_1 | VARCHAR |
| 20 | P05_2 | VARCHAR |
| 21 | P05_3 | VARCHAR |
| 22 | P06_CC | VARCHAR |
| 23 | P06 | VARCHAR |
| 24 | P07 | VARCHAR |
| 25 | P08 | VARCHAR |
| 26 | P09 | VARCHAR |
| 27 | P10_1 | VARCHAR |
| 28 | P10_2 | VARCHAR |
| 29 | P10_3 | VARCHAR |
| 30 | P10_4 | BIGINT |
| 31 | P10_5 | VARCHAR |
| 32 | P10_6 | VARCHAR |
| 33 | VFI_P11A | BIGINT |
| 34 | P11A_1 | BIGINT |
| 35 | P11A_1_1 | VARCHAR |
| 36 | P11A_1_2 | VARCHAR |
| 37 | P11A_2 | BIGINT |
| 38 | P11A_2_1 | VARCHAR |
| 39 | P11A_2_2 | VARCHAR |
| 40 | P11A_3 | BIGINT |
| 41 | P11A_3_1 | VARCHAR |
| 42 | P11A_3_2 | VARCHAR |
| 43 | P11A_4 | BIGINT |
| 44 | P11A_4_1 | VARCHAR |
| 45 | P11A_4_2 | VARCHAR |
| 46 | P11A_5 | BIGINT |
| 47 | P11A_5_1 | VARCHAR |
| 48 | P11A_5_2 | VARCHAR |
| 49 | P11A_6 | BIGINT |
| 50 | P11A_6_1 | VARCHAR |
| 51 | P11A_6_2 | VARCHAR |
| 52 | P11A_7 | BIGINT |
| 53 | P11A_7_1 | VARCHAR |
| 54 | P11A_7_2 | VARCHAR |
| 55 | P11A_8 | BIGINT |
| 56 | P11A_8_1 | VARCHAR |
| 57 | P11A_8_2 | VARCHAR |
| 58 | P11A_9 | BIGINT |
| 59 | P11A_9_1 | VARCHAR |
| 60 | P11A_9_2 | VARCHAR |
| 61 | P11A_10 | BIGINT |
| 62 | P11A_10_1 | VARCHAR |
| 63 | P11A_10_2 | VARCHAR |
| 64 | P11A_10_O | VARCHAR |
| 65 | VFI_P11B | BIGINT |
| 66 | P11B_11 | BIGINT |
| 67 | P11B_11_1 | VARCHAR |
| 68 | P11B_11_2 | VARCHAR |
| 69 | P11B_12 | BIGINT |
| 70 | P11B_12_1 | VARCHAR |
| 71 | P11B_12_2 | VARCHAR |
| 72 | P11B_13 | BIGINT |
| 73 | P11B_13_1 | VARCHAR |
| 74 | P11B_13_2 | VARCHAR |
| 75 | P11B_14 | BIGINT |
| 76 | P11B_14_1 | VARCHAR |
| 77 | P11B_14_2 | VARCHAR |
| 78 | P11B_15 | BIGINT |
| 79 | P11B_15_1 | VARCHAR |
| 80 | P11B_15_2 | VARCHAR |
| 81 | P11B_16 | BIGINT |
| 82 | P11B_16_1 | VARCHAR |
| 83 | P11B_16_2 | VARCHAR |
| 84 | P11B_17 | BIGINT |
| 85 | P11B_17_1 | VARCHAR |
| 86 | P11B_17_2 | VARCHAR |
| 87 | P11B_18 | BIGINT |
| 88 | P11B_18_1 | VARCHAR |
| 89 | P11B_18_2 | VARCHAR |
| 90 | P11B_18_O | VARCHAR |
| 91 | VFI_P12 | BIGINT |
| 92 | P12_1 | BIGINT |
| 93 | P12A_1 | VARCHAR |
| 94 | P12_2 | BIGINT |
| 95 | P12A_2 | VARCHAR |
| 96 | VFI_P13 | BIGINT |
| 97 | P13_1 | BIGINT |
| 98 | P13A_1 | VARCHAR |
| 99 | P13_2 | BIGINT |
| 100 | P13A_2 | VARCHAR |
| 101 | P13_3 | BIGINT |
| 102 | P13A_3 | VARCHAR |
| 103 | P13_4 | BIGINT |
| 104 | P13A_4 | VARCHAR |
| 105 | P13_5 | BIGINT |
| 106 | P13A_5 | VARCHAR |
| 107 | P13_6 | BIGINT |
| 108 | P13A_6 | VARCHAR |
| 109 | P13_7 | BIGINT |
| 110 | P13A_7 | VARCHAR |
| 111 | P13_10 | BIGINT |
| 112 | P13A_10 | VARCHAR |
| 113 | P13_8 | BIGINT |
| 114 | P13A_8 | VARCHAR |
| 115 | P13_9 | BIGINT |
| 116 | P13A_9 | VARCHAR |
| 117 | P13A_9_O | VARCHAR |
| 118 | VFI_P14 | BIGINT |
| 119 | P14 | BIGINT |
| 120 | P14A_1 | VARCHAR |
| 121 | P14A_2 | VARCHAR |
| 122 | VFI_P15 | BIGINT |
| 123 | P15_1 | BIGINT |
| 124 | P15A_1 | VARCHAR |
| 125 | P15_2 | BIGINT |
| 126 | P15A_2 | VARCHAR |
| 127 | P15_3 | BIGINT |
| 128 | P15A_3 | VARCHAR |
| 129 | P15_4 | BIGINT |
| 130 | P15A_4 | VARCHAR |
| 131 | P15_5 | BIGINT |
| 132 | P15A_5 | VARCHAR |
| 133 | P15_6 | BIGINT |
| 134 | P15A_6 | VARCHAR |
| 135 | P15A_6_O | VARCHAR |
| 136 | VFI_P16 | BIGINT |
| 137 | P16_1 | BIGINT |
| 138 | P16_2 | BIGINT |
| 139 | P16_3 | BIGINT |
| 140 | P16_4 | BIGINT |
| 141 | P16_5 | BIGINT |
| 142 | P16_6 | BIGINT |
| 143 | P16_7 | BIGINT |
| 144 | P16_8 | BIGINT |
| 145 | P16_9 | BIGINT |
| 146 | P16_9_O | VARCHAR |
| 147 | VFI_P17 | BIGINT |
| 148 | P17_1 | BIGINT |
| 149 | P17_2 | BIGINT |
| 150 | P17_3 | BIGINT |
| 151 | P17_4 | BIGINT |
| 152 | P17_5 | BIGINT |
| 153 | P17_6 | BIGINT |
| 154 | P17_7 | BIGINT |
| 155 | P17_8 | BIGINT |
| 156 | P17_9 | BIGINT |
| 157 | P17_10 | BIGINT |
| 158 | P17_11 | BIGINT |
| 159 | P17_12 | BIGINT |
| 160 | P17_13 | BIGINT |
| 161 | P17_13_O | VARCHAR |
| 162 | P17_14 | BIGINT |
| 163 | VFI_P18 | BIGINT |
| 164 | P18 | BIGINT |
| 165 | P18_Portal | VARCHAR |
| 166 | VFI_P19 | BIGINT |
| 167 | P19 | BIGINT |
| 168 | P19D_T | VARCHAR |
| 169 | P19D_NM | VARCHAR |
| 170 | P19D_NH | VARCHAR |
| 171 | P19D_CM | VARCHAR |
| 172 | P19D_CH | VARCHAR |
| 173 | P19D_LM | VARCHAR |
| 174 | P19D_LH | VARCHAR |
| 175 | P19D_VM | VARCHAR |
| 176 | P19D_VH | VARCHAR |
| 177 | P19_1_T | VARCHAR |
| 178 | P19_1_NM | VARCHAR |
| 179 | P19_1_NH | VARCHAR |
| 180 | P19_1_CM | VARCHAR |
| 181 | P19_1_CH | VARCHAR |
| 182 | P19_1_LM | VARCHAR |
| 183 | P19_1_LH | VARCHAR |
| 184 | P19_1_VM | VARCHAR |
| 185 | P19_1_VH | VARCHAR |
| 186 | P19_2_T | VARCHAR |
| 187 | P19_2_NM | VARCHAR |
| 188 | P19_2_NH | VARCHAR |
| 189 | P19_2_CM | VARCHAR |
| 190 | P19_2_CH | VARCHAR |
| 191 | P19_2_LM | VARCHAR |
| 192 | P19_2_LH | VARCHAR |
| 193 | P19_2_VM | VARCHAR |
| 194 | P19_2_VH | VARCHAR |
| 195 | P19_3_T | VARCHAR |
| 196 | P19_3_NM | VARCHAR |
| 197 | P19_3_NH | VARCHAR |
| 198 | P19_3_CM | VARCHAR |
| 199 | P19_3_CH | VARCHAR |
| 200 | P19_3_LM | VARCHAR |
| 201 | P19_3_LH | VARCHAR |
| 202 | P19_3_VM | VARCHAR |
| 203 | P19_3_VH | VARCHAR |
| 204 | P19_4_T | VARCHAR |
| 205 | P19_4_NM | VARCHAR |
| 206 | P19_4_NH | VARCHAR |
| 207 | P19_4_CM | VARCHAR |
| 208 | P19_4_CH | VARCHAR |
| 209 | P19_4_LM | VARCHAR |
| 210 | P19_4_LH | VARCHAR |
| 211 | P19_4_VM | VARCHAR |
| 212 | P19_4_VH | VARCHAR |
| 213 | P19_5_T | VARCHAR |
| 214 | P19_5_NM | VARCHAR |
| 215 | P19_5_NH | VARCHAR |
| 216 | P19_5_CM | VARCHAR |
| 217 | P19_5_CH | VARCHAR |
| 218 | P19_5_LM | VARCHAR |
| 219 | P19_5_LH | VARCHAR |
| 220 | P19_5_VM | VARCHAR |
| 221 | P19_5_VH | VARCHAR |
| 222 | P19_6_T | VARCHAR |
| 223 | P19_6_NM | VARCHAR |
| 224 | P19_6_NH | VARCHAR |
| 225 | P19_6_CM | VARCHAR |
| 226 | P19_6_CH | VARCHAR |
| 227 | P19_6_LM | VARCHAR |
| 228 | P19_6_LH | VARCHAR |
| 229 | P19_6_VM | VARCHAR |
| 230 | P19_6_VH | VARCHAR |
| 231 | P19_7_T | VARCHAR |
| 232 | P19_7_NM | VARCHAR |
| 233 | P19_7_NH | VARCHAR |
| 234 | P19_7_CM | VARCHAR |
| 235 | P19_7_CH | VARCHAR |
| 236 | P19_7_LM | VARCHAR |
| 237 | P19_7_LH | VARCHAR |
| 238 | P19_7_VM | VARCHAR |
| 239 | P19_7_VH | VARCHAR |
| 240 | P19M_T | VARCHAR |
| 241 | P19M_NM | VARCHAR |
| 242 | P19M_NH | VARCHAR |
| 243 | P19M_CM | VARCHAR |
| 244 | P19M_CH | VARCHAR |
| 245 | P19M_LM | VARCHAR |
| 246 | P19M_LH | VARCHAR |
| 247 | P19M_VM | VARCHAR |
| 248 | P19M_VH | VARCHAR |
| 249 | VFI_P19A | BIGINT |
| 250 | P19A | BIGINT |
| 251 | P19A_1_T | VARCHAR |
| 252 | P19A_1_M | VARCHAR |
| 253 | P19A_1_H | VARCHAR |
| 254 | P19A_2_T | VARCHAR |
| 255 | P19A_2_M | VARCHAR |
| 256 | P19A_2_H | VARCHAR |
| 257 | VFI_P20 | BIGINT |
| 258 | P20 | BIGINT |
| 259 | P20_1_T | VARCHAR |
| 260 | P20_1_M | VARCHAR |
| 261 | P20_1_H | VARCHAR |
| 262 | P20_2_T | VARCHAR |
| 263 | P20_2_M | VARCHAR |
| 264 | P20_2_H | VARCHAR |
| 265 | VFI_P21 | BIGINT |
| 266 | P21 | BIGINT |
| 267 | P21_1_T | VARCHAR |
| 268 | P21_1_M | VARCHAR |
| 269 | P21_1_H | VARCHAR |
| 270 | P21_1_T_20 | VARCHAR |
| 271 | P21_1_M_20 | VARCHAR |
| 272 | P21_1_H_20 | VARCHAR |
| 273 | P21_2_T | VARCHAR |
| 274 | P21_2_M | VARCHAR |
| 275 | P21_2_H | VARCHAR |
| 276 | P21_2_T_20 | VARCHAR |
| 277 | P21_2_M_20 | VARCHAR |
| 278 | P21_2_H_20 | VARCHAR |
| 279 | VFI_P22 | BIGINT |
| 280 | P22_AT1 | BIGINT |
| 281 | P22_AT2 | BIGINT |
| 282 | P22_AT3 | BIGINT |
| 283 | P22_AT4 | BIGINT |
| 284 | P22_AT5 | BIGINT |
| 285 | P22_AT6 | BIGINT |
| 286 | P22_AT7 | BIGINT |
| 287 | P22_AT8 | BIGINT |
| 288 | P22_AT9 | BIGINT |
| 289 | P22_AT10 | BIGINT |
| 290 | P22_AT11 | BIGINT |
| 291 | P22_AT12 | BIGINT |
| 292 | P22_AT13 | BIGINT |
| 293 | P22_AT14 | BIGINT |
| 294 | P22_AT15 | BIGINT |
| 295 | P22_AT16 | BIGINT |
| 296 | P22_AT17 | BIGINT |
| 297 | P22_AT18 | BIGINT |
| 298 | P22_AT19 | BIGINT |
| 299 | P22_AT20 | BIGINT |
| 300 | P22_AT21 | BIGINT |
| 301 | P22_AT22 | BIGINT |
| 302 | P22_AT23 | BIGINT |
| 303 | P22_AT24 | BIGINT |
| 304 | P22_AT24_O | VARCHAR |
| 305 | P22_C1 | BIGINT |
| 306 | P22_C2 | BIGINT |
| 307 | P22_C3 | BIGINT |
| 308 | P22_C4 | BIGINT |
| 309 | P22_C5 | BIGINT |
| 310 | P22_C6 | BIGINT |
| 311 | P22_C7 | BIGINT |
| 312 | P22_C8 | BIGINT |
| 313 | P22_C9 | BIGINT |
| 314 | P22_C10 | BIGINT |
| 315 | P22_C11 | BIGINT |
| 316 | P22_C12 | BIGINT |
| 317 | P22_C13 | BIGINT |
| 318 | P22_C14 | BIGINT |
| 319 | P22_C15 | BIGINT |
| 320 | P22_C16 | BIGINT |
| 321 | P22_C17 | BIGINT |
| 322 | P22_C18 | BIGINT |
| 323 | P22_C19 | BIGINT |
| 324 | P22_C20 | BIGINT |
| 325 | P22_C21 | BIGINT |
| 326 | P22_C22 | BIGINT |
| 327 | P22_C23 | BIGINT |
| 328 | P22_C24 | BIGINT |
| 329 | P22_C24_O | VARCHAR |
| 330 | VFI_P23 | BIGINT |
| 331 | P23_1 | BIGINT |
| 332 | P23_1_1 | VARCHAR |
| 333 | P23_1_2 | VARCHAR |
| 334 | P23_1_3 | BIGINT |
| 335 | P23_1_4 | BIGINT |
| 336 | P23_1_4_O | VARCHAR |
| 337 | P23_2 | BIGINT |
| 338 | P23_2_1 | VARCHAR |
| 339 | P23_2_2 | VARCHAR |
| 340 | P23_2_3 | BIGINT |
| 341 | P23_2_4 | BIGINT |
| 342 | P23_2_4_O | VARCHAR |
| 343 | P23_3 | BIGINT |
| 344 | P23_3_1 | VARCHAR |
| 345 | P23_3_2 | VARCHAR |
| 346 | P23_3_4 | BIGINT |
| 347 | P23_3_4_O | VARCHAR |
| 348 | P23_4 | BIGINT |
| 349 | P23_4_1 | VARCHAR |
| 350 | P23_4_2 | VARCHAR |
| 351 | P23_4_3 | BIGINT |
| 352 | P23_4_4 | BIGINT |
| 353 | P23_4_4_O | VARCHAR |
| 354 | P23_5 | BIGINT |
| 355 | P23_5_1 | VARCHAR |
| 356 | P23_5_2 | VARCHAR |
| 357 | P23_5_3 | BIGINT |
| 358 | P23_5_4 | BIGINT |
| 359 | P23_5_4_O | VARCHAR |
| 360 | P23_6 | BIGINT |
| 361 | P23_6_1 | VARCHAR |
| 362 | P23_6_2 | VARCHAR |
| 363 | P23_6_3 | BIGINT |
| 364 | P23_6_4 | BIGINT |
| 365 | P23_6_4_O | VARCHAR |
| 366 | P23_7 | BIGINT |
| 367 | P23_7_1 | VARCHAR |
| 368 | P23_7_2 | VARCHAR |
| 369 | P23_7_3 | BIGINT |
| 370 | P23_7_4 | BIGINT |
| 371 | P23_7_4_O | VARCHAR |
| 372 | P23_8 | BIGINT |
| 373 | P23_8_1 | VARCHAR |
| 374 | P23_8_2 | VARCHAR |
| 375 | P23_8_3 | BIGINT |
| 376 | P23_8_4 | BIGINT |
| 377 | P23_8_4_O | VARCHAR |
| 378 | P23_9 | BIGINT |
| 379 | P23_9_1 | VARCHAR |
| 380 | P23_9_2 | VARCHAR |
| 381 | P23_9_3 | BIGINT |
| 382 | P23_9_4 | BIGINT |
| 383 | P23_9_4_O | VARCHAR |
| 384 | P23_10 | BIGINT |
| 385 | P23_10_1 | VARCHAR |
| 386 | P23_10_2 | VARCHAR |
| 387 | P23_10_3 | BIGINT |
| 388 | P23_10_4 | BIGINT |
| 389 | P23_10_4_O | VARCHAR |
| 390 | P23_11 | BIGINT |
| 391 | P23_11_1 | VARCHAR |
| 392 | P23_11_2 | VARCHAR |
| 393 | P23_11_4 | BIGINT |
| 394 | P23_11_4_O | VARCHAR |
| 395 | P23_12 | BIGINT |
| 396 | P23_12_1 | VARCHAR |
| 397 | P23_12_2 | VARCHAR |
| 398 | P23_12_4 | BIGINT |
| 399 | P23_12_4_O | VARCHAR |
| 400 | P23_13 | BIGINT |
| 401 | P23_13_1 | VARCHAR |
| 402 | P23_13_2 | VARCHAR |
| 403 | P23_13_4 | BIGINT |
| 404 | P23_13_4_O | VARCHAR |
| 405 | P23_15 | BIGINT |
| 406 | P23_15_1 | VARCHAR |
| 407 | P23_15_2 | VARCHAR |
| 408 | P23_15_4 | BIGINT |
| 409 | P23_15_4_O | VARCHAR |
| 410 | P23_16 | BIGINT |
| 411 | P23_16_1 | VARCHAR |
| 412 | P23_16_2 | VARCHAR |
| 413 | P23_16_3 | BIGINT |
| 414 | P23_16_4 | BIGINT |
| 415 | P23_16_4_O | VARCHAR |
| 416 | P23_14 | BIGINT |
| 417 | P23_14_1_O | VARCHAR |
| 418 | P23_14_1 | VARCHAR |
| 419 | P23_14_2 | VARCHAR |
| 420 | P23_14_3 | BIGINT |
| 421 | VFI_P24 | BIGINT |
| 422 | P24 | BIGINT |
| 423 | P24_1_T | VARCHAR |
| 424 | P24_1_M | VARCHAR |
| 425 | P24_1_H | VARCHAR |
| 426 | P24_2_T | VARCHAR |
| 427 | P24_2_M | VARCHAR |
| 428 | P24_2_H | VARCHAR |
| 429 | P24_3_T | VARCHAR |
| 430 | P24_3_M | VARCHAR |
| 431 | P24_3_H | VARCHAR |
| 432 | P24_4_T | VARCHAR |
| 433 | P24_4_M | VARCHAR |
| 434 | P24_4_H | VARCHAR |
| 435 | VFI_P25 | VARCHAR |
| 436 | P25_1 | VARCHAR |
| 437 | P25_1_1 | VARCHAR |
| 438 | P25_2 | VARCHAR |
| 439 | P25_3 | VARCHAR |
| 440 | P25_4 | VARCHAR |
| 441 | P25_4_O | VARCHAR |
| 442 | P25_5 | VARCHAR |
| 443 | VFI_P26A | BIGINT |
| 444 | P26A | BIGINT |
| 445 | VFI_P26 | VARCHAR |
| 446 | P26 | VARCHAR |
| 447 | P26A_1 | VARCHAR |
| 448 | VFI_P27 | VARCHAR |
| 449 | P27 | VARCHAR |
| 450 | VFI_P28 | VARCHAR |
| 451 | P28_1 | VARCHAR |
| 452 | P28_2 | VARCHAR |
| 453 | P28_3 | VARCHAR |
| 454 | P28_4 | VARCHAR |
| 455 | P28_5 | VARCHAR |
| 456 | P28_5_O | VARCHAR |
| 457 | VFI_P29 | BIGINT |
| 458 | P29_1 | BIGINT |
| 459 | P29_1_1 | VARCHAR |
| 460 | P29_1_2 | VARCHAR |
| 461 | P29_1_3 | VARCHAR |
| 462 | P29_1_4 | VARCHAR |
| 463 | P29_1_5 | VARCHAR |
| 464 | P29_1_6 | VARCHAR |
| 465 | P29_2 | BIGINT |
| 466 | P29_2_1 | VARCHAR |
| 467 | P29_2_2 | VARCHAR |
| 468 | P29_2_3 | VARCHAR |
| 469 | P29_2_4 | VARCHAR |
| 470 | P29_2_5 | VARCHAR |
| 471 | P29_2_6 | VARCHAR |
| 472 | P29_3 | BIGINT |
| 473 | P29_3_1 | VARCHAR |
| 474 | P29_3_2 | VARCHAR |
| 475 | P29_3_3 | VARCHAR |
| 476 | P29_3_4 | VARCHAR |
| 477 | P29_3_5 | VARCHAR |
| 478 | P29_3_6 | VARCHAR |
| 479 | P29_4 | BIGINT |
| 480 | P29_4_1 | VARCHAR |
| 481 | P29_4_2 | VARCHAR |
| 482 | P29_4_3 | VARCHAR |
| 483 | P29_4_4 | VARCHAR |
| 484 | P29_4_5 | VARCHAR |
| 485 | P29_4_6 | VARCHAR |
| 486 | P29_5 | BIGINT |
| 487 | P29_5_1 | VARCHAR |
| 488 | P29_5_2 | VARCHAR |
| 489 | P29_5_3 | VARCHAR |
| 490 | P29_5_4 | VARCHAR |
| 491 | P29_5_5 | VARCHAR |
| 492 | P29_5_6 | VARCHAR |
| 493 | P29_6 | BIGINT |
| 494 | P29_6_1 | VARCHAR |
| 495 | P29_6_2 | VARCHAR |
| 496 | P29_6_3 | VARCHAR |
| 497 | P29_6_4 | VARCHAR |
| 498 | P29_6_5 | VARCHAR |
| 499 | P29_6_6 | VARCHAR |
| 500 | P29_7 | BIGINT |
| 501 | P29_7_1 | VARCHAR |
| 502 | P29_7_2 | VARCHAR |
| 503 | P29_7_3 | VARCHAR |
| 504 | P29_7_4 | VARCHAR |
| 505 | P29_7_5 | VARCHAR |
| 506 | P29_7_6 | VARCHAR |
| 507 | P29_8 | BIGINT |
| 508 | P29_8_1 | VARCHAR |
| 509 | P29_8_2 | VARCHAR |
| 510 | P29_8_3 | VARCHAR |
| 511 | P29_8_4 | VARCHAR |
| 512 | P29_8_5 | VARCHAR |
| 513 | P29_8_6 | VARCHAR |
| 514 | P29_9 | BIGINT |
| 515 | P29_9_1 | VARCHAR |
| 516 | P29_9_4 | VARCHAR |
| 517 | P29_9_5 | VARCHAR |
| 518 | P29_9_6 | VARCHAR |
| 519 | VFI_P30 | BIGINT |
| 520 | P30_1 | BIGINT |
| 521 | P30_2 | BIGINT |
| 522 | P30_3 | BIGINT |
| 523 | P30_4 | BIGINT |
| 524 | P30_5 | BIGINT |
| 525 | P30_7 | BIGINT |
| 526 | P30_8 | BIGINT |
| 527 | P30_6 | BIGINT |
| 528 | P30_6_O | VARCHAR |
| 529 | VFI_P31 | BIGINT |
| 530 | P31_1 | VARCHAR |
| 531 | P31_2 | VARCHAR |
| 532 | P31_3 | VARCHAR |
| 533 | P31_4 | VARCHAR |
| 534 | P31_6 | VARCHAR |
| 535 | P31_5 | VARCHAR |
| 536 | P31_5_O | VARCHAR |
| 537 | VFI_P32 | BIGINT |
| 538 | P32 | BIGINT |
| 539 | P32_1_T | VARCHAR |
| 540 | P32_1_M | VARCHAR |
| 541 | P32_1_H | VARCHAR |
| 542 | P32_2_T | VARCHAR |
| 543 | P32_2_M | VARCHAR |
| 544 | P32_2_H | VARCHAR |
| 545 | VFI_P33 | BIGINT |
| 546 | P33A | BIGINT |
| 547 | VFI_P34 | BIGINT |
| 548 | P34_1 | BIGINT |
| 549 | P34A_1 | VARCHAR |
| 550 | P34_2 | BIGINT |
| 551 | P34A_2 | VARCHAR |
| 552 | P34_3 | BIGINT |
| 553 | P34A_3 | VARCHAR |
| 554 | P34_4 | BIGINT |
| 555 | P34A_4 | VARCHAR |
| 556 | P34_5 | BIGINT |
| 557 | P34A_5 | VARCHAR |
| 558 | P34_6 | BIGINT |
| 559 | P34A_6 | VARCHAR |
| 560 | P34_7 | BIGINT |
| 561 | P34A_7 | VARCHAR |
| 562 | P34_8 | BIGINT |
| 563 | P34A_8 | VARCHAR |
| 564 | P34_9 | BIGINT |
| 565 | P34A_9 | VARCHAR |
| 566 | P34_10 | BIGINT |
| 567 | P34A_10 | VARCHAR |
| 568 | P34_11 | BIGINT |
| 569 | P34A_11 | VARCHAR |
| 570 | P34_12 | BIGINT |
| 571 | P34A_12 | VARCHAR |
| 572 | P34_13 | BIGINT |
| 573 | P34A_13 | VARCHAR |
| 574 | P34A_13_O | VARCHAR |
| 575 | P34_14 | BIGINT |
| 576 | P34A_14 | VARCHAR |
| 577 | P34_15 | BIGINT |
| 578 | P34A_15 | VARCHAR |
| 579 | P34_16 | BIGINT |
| 580 | P34A_16 | VARCHAR |
| 581 | P34A_16_O | VARCHAR |
| 582 | P34_17 | BIGINT |
| 583 | P34A_17 | VARCHAR |
| 584 | P34_18 | BIGINT |
| 585 | P34A_18 | VARCHAR |
| 586 | P34_19 | BIGINT |
| 587 | P34A_19 | VARCHAR |
| 588 | P34_20 | BIGINT |
| 589 | P34A_20 | VARCHAR |
| 590 | P34_21 | BIGINT |
| 591 | P34A_21 | VARCHAR |
| 592 | P34_22 | BIGINT |
| 593 | P34A_22 | VARCHAR |
| 594 | P34A_22_O | VARCHAR |
| 595 | P34_23 | BIGINT |
| 596 | P34A_23 | VARCHAR |
| 597 | P34_24 | BIGINT |
| 598 | P34A_24 | VARCHAR |
| 599 | P34_25 | BIGINT |
| 600 | P34A_25 | VARCHAR |
| 601 | P34_26 | BIGINT |
| 602 | P34A_26 | VARCHAR |
| 603 | P34_27 | BIGINT |
| 604 | P34A_27 | VARCHAR |
| 605 | P34_28 | BIGINT |
| 606 | P34A_28 | VARCHAR |
| 607 | P34_29 | BIGINT |
| 608 | P34A_29 | VARCHAR |
| 609 | P34_30 | BIGINT |
| 610 | P34A_30 | VARCHAR |
| 611 | P34_31 | BIGINT |
| 612 | P34A_31 | VARCHAR |
| 613 | P34A_31_O | VARCHAR |
| 614 | VFI_P35 | BIGINT |
| 615 | P35_1 | BIGINT |
| 616 | P35A_1 | VARCHAR |
| 617 | P35_2 | BIGINT |
| 618 | P35A_2 | VARCHAR |
| 619 | P35_3 | BIGINT |
| 620 | P35A_3 | VARCHAR |
| 621 | P35_4 | BIGINT |
| 622 | P35A_4 | VARCHAR |
| 623 | P35_5 | BIGINT |
| 624 | P35A_5 | VARCHAR |
| 625 | P35_6 | BIGINT |
| 626 | P35A_6 | VARCHAR |
| 627 | P35_7 | BIGINT |
| 628 | P35A_7 | VARCHAR |
| 629 | P35_8 | BIGINT |
| 630 | P35A_8 | VARCHAR |
| 631 | P35_9 | BIGINT |
| 632 | P35A_9 | VARCHAR |
| 633 | P35_10 | BIGINT |
| 634 | P35A_10 | VARCHAR |
| 635 | P35_11 | BIGINT |
| 636 | P35A_11 | VARCHAR |
| 637 | P35A_11_O | VARCHAR |
| 638 | VFI_P36 | BIGINT |
| 639 | P36 | BIGINT |
| 640 | P36_1 | VARCHAR |
| 641 | P36_2 | VARCHAR |
| 642 | P36_3 | VARCHAR |
| 643 | VFI_P37 | BIGINT |
| 644 | P37_1 | BIGINT |
| 645 | P37A_1 | VARCHAR |
| 646 | P37_2 | BIGINT |
| 647 | P37A_2 | VARCHAR |
| 648 | P37_3 | BIGINT |
| 649 | P37A_3 | VARCHAR |
| 650 | P37_4 | BIGINT |
| 651 | P37A_4 | VARCHAR |
| 652 | P37_5 | BIGINT |
| 653 | P37A_5 | VARCHAR |
| 654 | P37A_5_O | VARCHAR |
| 655 | VFI_P38 | BIGINT |
| 656 | P38 | BIGINT |
| 657 | P38_1 | VARCHAR |
| 658 | P38_2 | VARCHAR |
| 659 | P38A_1 | VARCHAR |
| 660 | P38A_2 | VARCHAR |
| 661 | P38A_3 | VARCHAR |
| 662 | VFI_P39B | BIGINT |
| 663 | P39B_1 | BIGINT |
| 664 | P39B_2 | BIGINT |
| 665 | P39B_3 | BIGINT |
| 666 | VFI_P40 | BIGINT |
| 667 | P40_1 | BIGINT |
| 668 | VFI_P41 | VARCHAR |
| 669 | P41_1 | VARCHAR |
| 670 | VFI_P42 | VARCHAR |
| 671 | P42_1 | VARCHAR |
| 672 | VFI_P43 | VARCHAR |
| 673 | P43_1 | VARCHAR |
| 674 | P43_2 | VARCHAR |
| 675 | P43_3 | VARCHAR |
| 676 | P43_4 | VARCHAR |
| 677 | P43_5 | VARCHAR |
| 678 | P43_6 | VARCHAR |
| 679 | P43_7 | VARCHAR |
| 680 | P43_8 | VARCHAR |
| 681 | P43_8_O | VARCHAR |
| 682 | P43_9 | VARCHAR |
| 683 | VFI_P44 | VARCHAR |
| 684 | P44_1 | VARCHAR |
| 685 | P44_1_1 | VARCHAR |
| 686 | P44_2 | VARCHAR |
| 687 | P44_2_1 | VARCHAR |
| 688 | P44_3 | VARCHAR |
| 689 | P44_3_1 | VARCHAR |
| 690 | P44_4 | VARCHAR |
| 691 | P44_4_1 | VARCHAR |
| 692 | P44_6 | VARCHAR |
| 693 | P44_6_1 | VARCHAR |
| 694 | P44_5 | VARCHAR |
| 695 | P44_5_1 | VARCHAR |
| 696 | P44_5_O | VARCHAR |
| 697 | VFI_P46 | BIGINT |
| 698 | P46_1 | BIGINT |
| 699 | P46A_1 | VARCHAR |
| 700 | P46_2 | BIGINT |
| 701 | P46A_2 | VARCHAR |
| 702 | VFI_P47 | BIGINT |
| 703 | P47 | BIGINT |
| 704 | P47_T | VARCHAR |
| 705 | P47_M | VARCHAR |
| 706 | P47_H | VARCHAR |
| 707 | VFI_P48 | BIGINT |
| 708 | P48_1 | BIGINT |
| 709 | P48A_1 | VARCHAR |
| 710 | P48_2 | BIGINT |
| 711 | P48A_2 | VARCHAR |
| 712 | P48_3 | BIGINT |
| 713 | P48A_3 | VARCHAR |
| 714 | P48_4 | BIGINT |
| 715 | P48A_4 | VARCHAR |
| 716 | P48_5 | BIGINT |
| 717 | P48A_5 | VARCHAR |
| 718 | P48_6 | BIGINT |
| 719 | P48A_6 | VARCHAR |
| 720 | P48_7 | BIGINT |
| 721 | P48A_7 | VARCHAR |
| 722 | P48_8 | BIGINT |
| 723 | P48A_8 | VARCHAR |
| 724 | P48_9 | BIGINT |
| 725 | P48A_9 | VARCHAR |
| 726 | P48_10 | BIGINT |
| 727 | P48A_10 | VARCHAR |
| 728 | P48_11 | BIGINT |
| 729 | P48A_11 | VARCHAR |
| 730 | P48_12 | BIGINT |
| 731 | P48A_12 | VARCHAR |
| 732 | P48_12_O | VARCHAR |
| 733 | VFI_P48B | BIGINT |
| 734 | P48B_1 | BIGINT |
| 735 | P48B_2 | BIGINT |
| 736 | P48B_3 | BIGINT |
| 737 | VFI_P49 | BIGINT |
| 738 | P49 | BIGINT |
| 739 | P49_1 | VARCHAR |
| 740 | P49_2 | VARCHAR |
| 741 | VFI_P50 | BIGINT |
| 742 | P50A | BIGINT |
| 743 | P50A_C | VARCHAR |
| 744 | P50B | BIGINT |
| 745 | P50B_C | VARCHAR |
| 746 | P50C | BIGINT |
| 747 | P50C_C | VARCHAR |
| 748 | P50D | BIGINT |
| 749 | P50D_C | VARCHAR |
| 750 | P50E | BIGINT |
| 751 | P50E_C | VARCHAR |
| 752 | P50F | BIGINT |
| 753 | P50F_C | VARCHAR |
| 754 | VFI_P51 | BIGINT |
| 755 | P51 | BIGINT |
| 756 | P51_1 | VARCHAR |
| 757 | VFI_P52 | VARCHAR |
| 758 | P52 | VARCHAR |
| 759 | P51_2 | VARCHAR |
| 760 | VFI_P53 | VARCHAR |
| 761 | P53_1 | VARCHAR |
| 762 | P53A_1 | VARCHAR |
| 763 | P53_2 | VARCHAR |
| 764 | P53_3 | VARCHAR |
| 765 | P53_4 | VARCHAR |
| 766 | P53_5 | VARCHAR |
| 767 | P53_6 | VARCHAR |
| 768 | P53_7 | VARCHAR |
| 769 | P53_8 | VARCHAR |
| 770 | P53_9 | VARCHAR |
| 771 | VFI_P54 | VARCHAR |
| 772 | P54 | VARCHAR |
| 773 | P54_T | VARCHAR |
| 774 | P54_M | VARCHAR |
| 775 | P54_H | VARCHAR |
| 776 | P54_1_T | VARCHAR |
| 777 | P54_1_M | VARCHAR |
| 778 | P54_1_H | VARCHAR |
| 779 | P54_2_T | VARCHAR |
| 780 | P54_2_M | VARCHAR |
| 781 | P54_2_H | VARCHAR |
| 782 | VFI_P55 | VARCHAR |
| 783 | P55_1 | VARCHAR |
| 784 | P55_1_1 | VARCHAR |
| 785 | P55_2 | VARCHAR |
| 786 | P55_2_1 | VARCHAR |
| 787 | P55_3 | VARCHAR |
| 788 | P55_3_1 | VARCHAR |
| 789 | P55_4 | VARCHAR |
| 790 | P55_4_1 | VARCHAR |
| 791 | P55_5 | VARCHAR |
| 792 | P55_5_1 | VARCHAR |
| 793 | P55_6 | VARCHAR |
| 794 | P55_6_1 | VARCHAR |
| 795 | P55_8 | VARCHAR |
| 796 | P55_8_1 | VARCHAR |
| 797 | P55_9 | VARCHAR |
| 798 | P55_9_1 | VARCHAR |
| 799 | P55_7 | VARCHAR |
| 800 | P55_7_1 | VARCHAR |
| 801 | P55_7_O | VARCHAR |
| 802 | VFI_P56 | VARCHAR |
| 803 | P56 | VARCHAR |
| 804 | P56_T | VARCHAR |
| 805 | P56_A | VARCHAR |
| 806 | VFI_P57 | VARCHAR |
| 807 | P57_1 | VARCHAR |
| 808 | P57_1_1 | VARCHAR |
| 809 | P57_2 | VARCHAR |
| 810 | P57_2_1 | VARCHAR |
| 811 | P57_3 | VARCHAR |
| 812 | P57_3_1 | VARCHAR |
| 813 | P57_4 | VARCHAR |
| 814 | P57_4_1 | VARCHAR |
| 815 | P57_5 | VARCHAR |
| 816 | P57_5_1 | VARCHAR |
| 817 | P57_6 | VARCHAR |
| 818 | P57_6_1 | VARCHAR |
| 819 | P57_6_O | VARCHAR |
| 820 | VFI_P58 | BIGINT |
| 821 | P58_1 | BIGINT |
| 822 | P58_1_1 | VARCHAR |
| 823 | P58_1_2 | VARCHAR |
| 824 | P58_2 | BIGINT |
| 825 | P58_2_1 | VARCHAR |
| 826 | P58_2_2 | VARCHAR |
| 827 | P58_3 | BIGINT |
| 828 | P58_3_1 | VARCHAR |
| 829 | P58_3_2 | VARCHAR |
| 830 | P58_4 | BIGINT |
| 831 | P58_4_1 | VARCHAR |
| 832 | P58_4_2 | VARCHAR |
| 833 | P58_4_O | VARCHAR |
| 834 | VFI_P59 | BIGINT |
| 835 | P59_1 | BIGINT |
| 836 | P59_1_1 | VARCHAR |
| 837 | P59_2 | BIGINT |
| 838 | P59_2_1 | VARCHAR |
| 839 | P59_3 | BIGINT |
| 840 | P59_3_1 | VARCHAR |
| 841 | P59_4 | BIGINT |
| 842 | P59_4_1 | VARCHAR |
| 843 | P59_5 | BIGINT |
| 844 | P59_5_1 | VARCHAR |
| 845 | P59_6 | BIGINT |
| 846 | P59_6_1 | VARCHAR |
| 847 | P59_7 | BIGINT |
| 848 | P59_7_1 | VARCHAR |
| 849 | P59_8 | BIGINT |
| 850 | P59_8_1 | VARCHAR |
| 851 | P59_9 | BIGINT |
| 852 | P59_9_1 | VARCHAR |
| 853 | P59_10 | BIGINT |
| 854 | P59_10_1 | VARCHAR |
| 855 | P59_11 | BIGINT |
| 856 | P59_11_1 | VARCHAR |
| 857 | P59_11_O | VARCHAR |
| 858 | VFI_P60A | BIGINT |
| 859 | P60A_1 | BIGINT |
| 860 | P60A_1_1 | BIGINT |
| 861 | P60A_1_2 | BIGINT |
| 862 | P60A_2 | BIGINT |
| 863 | P60A_2_1 | VARCHAR |
| 864 | P60A_2_2 | VARCHAR |
| 865 | P60A_3 | BIGINT |
| 866 | P60A_3_1 | VARCHAR |
| 867 | P60A_3_2 | VARCHAR |
| 868 | P60A_4 | BIGINT |
| 869 | P60A_4_1 | VARCHAR |
| 870 | P60A_4_2 | VARCHAR |
| 871 | P60A_6 | BIGINT |
| 872 | P60A_6_1 | VARCHAR |
| 873 | P60A_6_2 | VARCHAR |
| 874 | P60A_5 | BIGINT |
| 875 | P60A_5_1 | VARCHAR |
| 876 | P60A_5_2 | VARCHAR |
| 877 | P60A_5_O | VARCHAR |
| 878 | VFI_P60B | BIGINT |
| 879 | P60B_1A_1 | BIGINT |
| 880 | P60B_1_1 | VARCHAR |
| 881 | P60B_2A_1 | BIGINT |
| 882 | P60B_2_1 | VARCHAR |
| 883 | P60B_3A_1 | BIGINT |
| 884 | P60B_3_1 | VARCHAR |
| 885 | P60B_4A_1 | BIGINT |
| 886 | P60B_4_1 | VARCHAR |
| 887 | P60B_5A_1 | BIGINT |
| 888 | P60B_5_1 | VARCHAR |
| 889 | P60B_6A_1 | BIGINT |
| 890 | P60B_6_1 | VARCHAR |
| 891 | P60B_7A_1 | BIGINT |
| 892 | P60B_7_1 | VARCHAR |
| 893 | P60B_T_1 | BIGINT |
| 894 | VFI_P61 | BIGINT |
| 895 | P61 | BIGINT |
| 896 | P61_1 | VARCHAR |
| 897 | P61_2 | VARCHAR |
| 898 | VFI_P62 | BIGINT |
| 899 | P62 | BIGINT |
| 900 | P62_1 | VARCHAR |
| 901 | VFI_P63 | BIGINT |
| 902 | P63 | BIGINT |
| 903 | VFI_P64 | BIGINT |
| 904 | P64 | BIGINT |
| 905 | P64_1 | VARCHAR |
| 906 | P64_1_1 | VARCHAR |
| 907 | P64_2 | VARCHAR |
| 908 | P64_2_1 | VARCHAR |
| 909 | P64_3 | VARCHAR |
| 910 | P64_3_1 | VARCHAR |
| 911 | P64_4 | VARCHAR |
| 912 | P64_4_1 | VARCHAR |
| 913 | P64_5 | VARCHAR |
| 914 | P64_5_1 | VARCHAR |
| 915 | P64_6 | VARCHAR |
| 916 | P64_6_1 | VARCHAR |
| 917 | P64_7 | VARCHAR |
| 918 | P64_7_1 | VARCHAR |
| 919 | P64_8 | VARCHAR |
| 920 | P64_8_1 | VARCHAR |
| 921 | P64_9 | VARCHAR |
| 922 | P64_9_1 | VARCHAR |
| 923 | P64_10 | VARCHAR |
| 924 | P64_10_1 | VARCHAR |
| 925 | P64_11 | VARCHAR |
| 926 | P64_11_1 | VARCHAR |
| 927 | P64_12 | VARCHAR |
| 928 | P64_12_1 | VARCHAR |
| 929 | P64_13 | VARCHAR |
| 930 | P64_13_1 | VARCHAR |
| 931 | P64_14 | VARCHAR |
| 932 | P64_14_1 | VARCHAR |
| 933 | P64_15 | VARCHAR |
| 934 | P64_15_1 | VARCHAR |
| 935 | P64_16 | VARCHAR |
| 936 | P64_16_1 | VARCHAR |
| 937 | P64_17 | VARCHAR |
| 938 | P64_17_1 | VARCHAR |
| 939 | P64_19 | VARCHAR |
| 940 | P64_19_1 | VARCHAR |
| 941 | P64_18 | VARCHAR |
| 942 | P64_18_1 | VARCHAR |
| 943 | P64_18_O | VARCHAR |
| 944 | VFI_P66 | BIGINT |
| 945 | P66_1 | BIGINT |
| 946 | P66_1_1 | VARCHAR |
| 947 | P66_2 | BIGINT |
| 948 | P66_2_1 | VARCHAR |
| 949 | P66_3 | BIGINT |
| 950 | P66_3_1 | VARCHAR |
| 951 | P66_4 | BIGINT |
| 952 | P66_4_1 | VARCHAR |
| 953 | P66_5 | BIGINT |
| 954 | P66_5_1 | VARCHAR |
| 955 | P66_6 | BIGINT |
| 956 | P66_6_1 | VARCHAR |
| 957 | P66_7 | BIGINT |
| 958 | P66_7_1 | VARCHAR |
| 959 | P66_8 | BIGINT |
| 960 | P66_8_1 | VARCHAR |
| 961 | P66_9 | BIGINT |
| 962 | P66_9_1 | VARCHAR |
| 963 | P66_10 | BIGINT |
| 964 | P66_10_1 | VARCHAR |
| 965 | VFI_P67 | BIGINT |
| 966 | P67_1 | BIGINT |
| 967 | P67_2 | BIGINT |
| 968 | P67_3 | BIGINT |
| 969 | P67_4 | BIGINT |
| 970 | P67_5 | BIGINT |
| 971 | P67_6 | BIGINT |
| 972 | P67_7 | BIGINT |
| 973 | P67_8 | BIGINT |
| 974 | P67_9 | BIGINT |
| 975 | P67_10 | BIGINT |
| 976 | P67_13 | BIGINT |
| 977 | P67_14 | BIGINT |
| 978 | P67_11 | BIGINT |
| 979 | P67_11_O | VARCHAR |
| 980 | P67_12 | BIGINT |
| 981 | VFI_P68 | BIGINT |
| 982 | P68_1 | BIGINT |
| 983 | P68_2 | BIGINT |
| 984 | P68_3 | BIGINT |
| 985 | P68_4 | BIGINT |
| 986 | P68_5 | BIGINT |
| 987 | P68_6 | BIGINT |
| 988 | P68_7 | BIGINT |
| 989 | P68_10 | BIGINT |
| 990 | P68_13 | BIGINT |
| 991 | P68_12 | BIGINT |
| 992 | P68_8 | BIGINT |
| 993 | P68_8_O | VARCHAR |
| 994 | P68_9 | BIGINT |
| 995 | VFI_P69 | BIGINT |
| 996 | P69_1 | BIGINT |
| 997 | P69_1_T | VARCHAR |
| 998 | P69_1_M | VARCHAR |
| 999 | P69_1_H | VARCHAR |
| 1000 | P69_2 | BIGINT |
| 1001 | P69_2_T | VARCHAR |
| 1002 | P69_2_M | VARCHAR |
| 1003 | P69_2_H | VARCHAR |
| 1004 | VFI_P70 | BIGINT |
| 1005 | P70_1 | BIGINT |
| 1006 | P70A_1_1 | VARCHAR |
| 1007 | P70A_1_2 | VARCHAR |
| 1008 | P70A_1_3 | VARCHAR |
| 1009 | P70A_1_4 | VARCHAR |
| 1010 | P70_2 | BIGINT |
| 1011 | P70A_2_1 | VARCHAR |
| 1012 | P70A_2_2 | VARCHAR |
| 1013 | P70A_2_3 | VARCHAR |
| 1014 | P70_3 | BIGINT |
| 1015 | P70A_3_1 | VARCHAR |
| 1016 | P70A_3_2 | VARCHAR |
| 1017 | P70A_3_3 | VARCHAR |
| 1018 | P70_4 | BIGINT |
| 1019 | P70A_4_1 | VARCHAR |
| 1020 | P70A_4_2 | VARCHAR |
| 1021 | P70A_4_3 | VARCHAR |
| 1022 | P70_5 | BIGINT |
| 1023 | P70A_5_1 | VARCHAR |
| 1024 | P70A_5_2 | VARCHAR |
| 1025 | P70A_5_3 | VARCHAR |
| 1026 | P70A_5_O | VARCHAR |
| 1027 | P70_6 | BIGINT |
| 1028 | P70A_6_1 | VARCHAR |
| 1029 | P70A_6_2 | VARCHAR |
| 1030 | P70A_6_3 | VARCHAR |
| 1031 | P70_7 | BIGINT |
| 1032 | P70A_7_1 | VARCHAR |
| 1033 | P70A_7_2 | VARCHAR |
| 1034 | P70A_7_3 | VARCHAR |
| 1035 | P70A_7_4 | VARCHAR |
| 1036 | P70_8 | BIGINT |
| 1037 | P70A_8_1 | VARCHAR |
| 1038 | P70A_8_2 | VARCHAR |
| 1039 | P70A_8_3 | VARCHAR |
| 1040 | P70A_8_O | VARCHAR |
| 1041 | P70_9 | BIGINT |
| 1042 | P70A_9_1 | VARCHAR |
| 1043 | P70A_9_2 | VARCHAR |
| 1044 | P70A_9_3 | VARCHAR |
| 1045 | P70_10 | BIGINT |
| 1046 | P70A_10_1 | VARCHAR |
| 1047 | P70A_10_2 | VARCHAR |
| 1048 | P70A_10_3 | VARCHAR |
| 1049 | P70_11 | BIGINT |
| 1050 | P70A_11_1 | VARCHAR |
| 1051 | P70A_11_2 | VARCHAR |
| 1052 | P70A_11_3 | VARCHAR |
| 1053 | P70A_11_O | VARCHAR |
| 1054 | P70_12 | BIGINT |
| 1055 | P70A_12_1 | VARCHAR |
| 1056 | P70_13 | BIGINT |
| 1057 | P70A_13_1 | VARCHAR |
| 1058 | P70_14 | BIGINT |
| 1059 | P70A_14_1 | VARCHAR |
| 1060 | P70_15 | BIGINT |
| 1061 | P70A_15_1 | VARCHAR |
| 1062 | P70_16 | BIGINT |
| 1063 | P70A_16_1 | VARCHAR |
| 1064 | P70A_16_O | VARCHAR |
| 1065 | VFI_P71 | BIGINT |
| 1066 | P71_1 | BIGINT |
| 1067 | P71A_1 | VARCHAR |
| 1068 | P71_2 | BIGINT |
| 1069 | P71A_2 | VARCHAR |
| 1070 | P71_3 | BIGINT |
| 1071 | P71A_3 | VARCHAR |
| 1072 | P71_4 | BIGINT |
| 1073 | P71A_4 | VARCHAR |
| 1074 | P71_5 | BIGINT |
| 1075 | P71A_5 | VARCHAR |
| 1076 | P71_6 | BIGINT |
| 1077 | P71A_6 | VARCHAR |
| 1078 | P71_7 | BIGINT |
| 1079 | P71A_7 | VARCHAR |
| 1080 | P71_8 | BIGINT |
| 1081 | P71A_8 | VARCHAR |
| 1082 | P71_9 | BIGINT |
| 1083 | P71A_9 | VARCHAR |
| 1084 | P71_10 | BIGINT |
| 1085 | P71A_10 | VARCHAR |
| 1086 | P71_11 | BIGINT |
| 1087 | P71A_11 | VARCHAR |
| 1088 | P71_12 | BIGINT |
| 1089 | P71A_12 | VARCHAR |
| 1090 | P71A_12_O | VARCHAR |
| 1091 | VFI_P72A_1 | BIGINT |
| 1092 | P72A_1 | BIGINT |
| 1093 | VFI_P72B | VARCHAR |
| 1094 | P72A_1_1 | VARCHAR |
| 1095 | P72A_2_1 | VARCHAR |
| 1096 | P72B_1 | VARCHAR |
| 1097 | VFI_P73_1 | VARCHAR |
| 1098 | P73_1_1 | VARCHAR |
| 1099 | P73_2_1 | VARCHAR |
| 1100 | P73_3_1 | VARCHAR |
| 1101 | P73_4_1 | VARCHAR |
| 1102 | P73_4_O_1 | VARCHAR |
| 1103 | VFI_P74_1 | VARCHAR |
| 1104 | P74_1 | VARCHAR |
| 1105 | VFI_P75 | BIGINT |
| 1106 | P75 | BIGINT |
| 1107 | VFI_P76 | VARCHAR |
| 1108 | P76_1 | VARCHAR |
| 1109 | P76A_1 | VARCHAR |
| 1110 | P76_2 | VARCHAR |
| 1111 | P76A_2 | VARCHAR |
| 1112 | P76A_2_1 | VARCHAR |
| 1113 | P76_3 | VARCHAR |
| 1114 | P76A_3 | VARCHAR |
| 1115 | P76_4 | VARCHAR |
| 1116 | P76A_4 | VARCHAR |
| 1117 | P76_5_1 | VARCHAR |
| 1118 | P76_6 | VARCHAR |
| 1119 | P76_8 | VARCHAR |
| 1120 | P76_7 | VARCHAR |
| 1121 | VFI_P77 | VARCHAR |
| 1122 | P77_1 | VARCHAR |
| 1123 | P77_2 | VARCHAR |
| 1124 | P77_3 | VARCHAR |
| 1125 | P77_4 | VARCHAR |
| 1126 | VFI_P78 | VARCHAR |
| 1127 | P78_1 | VARCHAR |
| 1128 | P78_2 | VARCHAR |
| 1129 | P78_3 | VARCHAR |
| 1130 | P78_4 | VARCHAR |
| 1131 | P78_4_O | VARCHAR |
| 1132 | P78_5 | VARCHAR |
| 1133 | VFI_P79 | BIGINT |
| 1134 | P79_1 | BIGINT |
| 1135 | P79A_1_1 | VARCHAR |
| 1136 | P79A_1_2 | VARCHAR |
| 1137 | P79_2 | BIGINT |
| 1138 | P79A_2_1 | VARCHAR |
| 1139 | P79A_2_2 | VARCHAR |
| 1140 | P79_3 | BIGINT |
| 1141 | P79A_3_1 | VARCHAR |
| 1142 | P79A_3_2 | VARCHAR |
| 1143 | P79_4 | BIGINT |
| 1144 | P79A_4_1 | VARCHAR |
| 1145 | P79A_4_2 | VARCHAR |
| 1146 | P79_6 | BIGINT |
| 1147 | P79A_6_1 | VARCHAR |
| 1148 | P79A_6_2 | VARCHAR |
| 1149 | P79_5 | BIGINT |
| 1150 | P79A_5_1 | VARCHAR |
| 1151 | P79A_5_2 | VARCHAR |
| 1152 | P79A_5_O | VARCHAR |
| 1153 | VFI_P80 | BIGINT |
| 1154 | P80_1 | BIGINT |
| 1155 | P80_2 | BIGINT |
| 1156 | P80_3 | BIGINT |
| 1157 | P80_4 | BIGINT |
| 1158 | P80_5 | BIGINT |
| 1159 | P80_6 | BIGINT |
| 1160 | P80_7 | BIGINT |
| 1161 | P80_8 | BIGINT |
| 1162 | P80_9 | BIGINT |
| 1163 | P80_9_O | VARCHAR |
| 1164 | P80_10 | BIGINT |
| 1165 | VFI_P84A | BIGINT |
| 1166 | P84A | BIGINT |
| 1167 | P84A_1A | VARCHAR |
| 1168 | VFI_P85 | BIGINT |
| 1169 | P85_1 | BIGINT |
| 1170 | VFI_P86 | VARCHAR |
| 1171 | P86_1 | VARCHAR |
| 1172 | VFI_P87 | BIGINT |
| 1173 | P87_1 | VARCHAR |
| 1174 | P87_2 | VARCHAR |
| 1175 | P87_3 | VARCHAR |
| 1176 | P87_4 | VARCHAR |
| 1177 | P87_5 | VARCHAR |
| 1178 | P87_6 | VARCHAR |
| 1179 | P87_6_O | VARCHAR |
| 1180 | VFI_P87A | BIGINT |
| 1181 | P87A | BIGINT |
| 1182 | P87A_1A | VARCHAR |
| 1183 | VFI_P88 | BIGINT |
| 1184 | P88 | BIGINT |
| 1185 | P88_1 | VARCHAR |
| 1186 | P88_2 | VARCHAR |
| 1187 | P88_3 | VARCHAR |
| 1188 | P88_4 | VARCHAR |
| 1189 | P88_5 | VARCHAR |
| 1190 | P88_6 | VARCHAR |
| 1191 | P88_7 | VARCHAR |
| 1192 | P88_8 | VARCHAR |
| 1193 | P88_8_O | VARCHAR |
| 1194 | P88_9 | VARCHAR |
| 1195 | VFI_P89 | BIGINT |
| 1196 | P89 | BIGINT |
| 1197 | P89_1 | VARCHAR |
| 1198 | P89_2 | VARCHAR |
| 1199 | P89_3 | VARCHAR |
| 1200 | P89_4 | VARCHAR |
| 1201 | P89_5 | VARCHAR |
| 1202 | P89_5_O | VARCHAR |
| 1203 | P89_6 | VARCHAR |
| 1204 | VFI_P90 | VARCHAR |
| 1205 | P90_1 | VARCHAR |
| 1206 | P90_2 | VARCHAR |
| 1207 | P90A_2 | VARCHAR |
| 1208 | P90_3 | VARCHAR |
| 1209 | P90_4 | VARCHAR |
| 1210 | P90_5 | VARCHAR |
| 1211 | P90_6 | VARCHAR |
| 1212 | P90_6_O | VARCHAR |
| 1213 | P90_7 | VARCHAR |
| 1214 | VFI_P94 | BIGINT |
| 1215 | P94_1 | BIGINT |
| 1216 | P94_2 | BIGINT |
| 1217 | P94_3 | BIGINT |
| 1218 | P94_4 | BIGINT |
| 1219 | P94_5 | BIGINT |
| 1220 | P94_6 | BIGINT |
| 1221 | P94_9 | BIGINT |
| 1222 | P94_7 | BIGINT |
| 1223 | P94_7_O | VARCHAR |
| 1224 | P94_8 | BIGINT |
| 1225 | VFI_P95 | BIGINT |
| 1226 | P95_1 | BIGINT |
| 1227 | P95_2 | BIGINT |
| 1228 | P95_3 | BIGINT |
| 1229 | P95_4 | BIGINT |
| 1230 | P95_7 | BIGINT |
| 1231 | P95_5 | BIGINT |
| 1232 | P95_5_O | VARCHAR |
| 1233 | P95_6 | BIGINT |
| 1234 | VFI_P96 | BIGINT |
| 1235 | P96 | BIGINT |
| 1236 | VFI_P97 | BIGINT |
| 1237 | P97_1 | BIGINT |
| 1238 | P97_2 | BIGINT |
| 1239 | P97_3 | BIGINT |
| 1240 | P97_4 | BIGINT |
| 1241 | P97_5 | BIGINT |
| 1242 | P97_6 | BIGINT |
| 1243 | P97_7 | BIGINT |
| 1244 | P97_8 | BIGINT |
| 1245 | P97_9 | BIGINT |
| 1246 | P97_9_O | VARCHAR |
| 1247 | P97_10 | BIGINT |
| 1248 | VFI_P98 | BIGINT |
| 1249 | P98_1 | BIGINT |
| 1250 | P98_2 | BIGINT |
| 1251 | P98_3 | BIGINT |
| 1252 | P98_4 | BIGINT |
| 1253 | P98_5 | BIGINT |
| 1254 | P98_6 | BIGINT |
| 1255 | P98_7 | BIGINT |
| 1256 | P98_8 | BIGINT |
| 1257 | P98_9 | BIGINT |
| 1258 | P98_10 | BIGINT |
| 1259 | P98_10_O | VARCHAR |
| 1260 | P98_11 | BIGINT |
| 1261 | VFI_P99 | BIGINT |
| 1262 | P99_1 | BIGINT |
| 1263 | P99_2 | BIGINT |
| 1264 | P99_3 | BIGINT |
| 1265 | P99_4 | BIGINT |
| 1266 | P99_5 | BIGINT |
| 1267 | P99_6 | BIGINT |
| 1268 | P99_7 | BIGINT |
| 1269 | P99_8 | BIGINT |
| 1270 | P99_9 | BIGINT |
| 1271 | P99_10 | BIGINT |
| 1272 | P99_10_O | VARCHAR |
| 1273 | P99_11 | BIGINT |
| 1274 | VFI_P100 | BIGINT |
| 1275 | P100_1 | BIGINT |
| 1276 | P100_2 | BIGINT |
| 1277 | P100_3 | BIGINT |
| 1278 | P100_4 | BIGINT |
| 1279 | P100_5 | BIGINT |
| 1280 | P100_6 | BIGINT |
| 1281 | P100_7 | BIGINT |
| 1282 | P100_8 | BIGINT |
| 1283 | P100_9 | BIGINT |
| 1284 | P100_10 | BIGINT |
| 1285 | P100_11 | BIGINT |
| 1286 | P100_11_O | VARCHAR |
| 1287 | P100_12 | BIGINT |
| 1288 | VFI_P101 | BIGINT |
| 1289 | P101_1 | BIGINT |
| 1290 | P101_2 | BIGINT |
| 1291 | P101_3 | BIGINT |
| 1292 | P101_4 | BIGINT |
| 1293 | P101_5 | BIGINT |
| 1294 | P101_5_O | VARCHAR |
| 1295 | P101_6 | BIGINT |
| 1296 | VFI_P102 | BIGINT |
| 1297 | P102 | BIGINT |
| 1298 | P102_1_T | VARCHAR |
| 1299 | P102_1_M | VARCHAR |
| 1300 | P102_1_H | VARCHAR |
| 1301 | P102_2 | VARCHAR |
| 1302 | VFI_C96 | BIGINT |
| 1303 | C96 | VARCHAR |
| 1304 | C96_1 | VARCHAR |
| 1305 | C96_1_1 | VARCHAR |
| 1306 | C96_1_1_1 | VARCHAR |
| 1307 | C96_1_1_2 | VARCHAR |
| 1308 | C96_1_1_3 | VARCHAR |
| 1309 | C96_1_1_4 | VARCHAR |
| 1310 | C96_1_1_5 | VARCHAR |
| 1311 | C96_1_1_6 | VARCHAR |
| 1312 | C96_1_1_7 | VARCHAR |
| 1313 | C96_1_1_8 | VARCHAR |
| 1314 | C96_1_2 | VARCHAR |
| 1315 | C96_1_2_1 | VARCHAR |
| 1316 | C96_1_2_2 | VARCHAR |
| 1317 | C96_1_2_3 | VARCHAR |
| 1318 | C96_1_2_4 | VARCHAR |
| 1319 | C96_1_2_5 | VARCHAR |
| 1320 | C96_1_2_6 | VARCHAR |
| 1321 | C96_1_2_7 | VARCHAR |
| 1322 | C96_1_2_8 | VARCHAR |
| 1323 | C96_1_2_9 | VARCHAR |
| 1324 | C96_1_2_10 | VARCHAR |
| 1325 | C96_1_2_11 | VARCHAR |
| 1326 | C96_1_2_12 | VARCHAR |
| 1327 | C96_1_2_13 | VARCHAR |
| 1328 | C96_1_2_14 | VARCHAR |
| 1329 | C96_1_2_15 | VARCHAR |
| 1330 | C96_1_2_16 | VARCHAR |
| 1331 | C96_1_2_17 | VARCHAR |
| 1332 | C96_1_2_18 | VARCHAR |
| 1333 | C96_1_2_19 | VARCHAR |
| 1334 | C96_1_3 | VARCHAR |
| 1335 | C96_1_3_1 | VARCHAR |
| 1336 | C96_1_3_2 | VARCHAR |
| 1337 | C96_1_4 | VARCHAR |
| 1338 | C96_1_5 | VARCHAR |
| 1339 | C96_2 | VARCHAR |
| 1340 | C96_2_1 | VARCHAR |
| 1341 | C96_2_2 | VARCHAR |
| 1342 | C96_3 | VARCHAR |
| 1343 | C96_3_1 | VARCHAR |
| 1344 | C96_3_1_1 | VARCHAR |
| 1345 | C96_3_1_2 | VARCHAR |
| 1346 | C96_3_1_3 | VARCHAR |
| 1347 | C96_3_1_4 | VARCHAR |
| 1348 | C96_3_1_5 | VARCHAR |
| 1349 | C96_3_1_6 | VARCHAR |
| 1350 | C96_3_1_7 | VARCHAR |
| 1351 | C96_3_2 | VARCHAR |
| 1352 | C96_3_2_1 | VARCHAR |
| 1353 | C96_3_2_2 | VARCHAR |
| 1354 | C96_3_3 | VARCHAR |
| 1355 | C96_3_4 | VARCHAR |
| 1356 | C96_3_5 | VARCHAR |
| 1357 | C96_4 | VARCHAR |
| 1358 | C96_4_1 | VARCHAR |
| 1359 | C96_4_2 | VARCHAR |
| 1360 | VFI_C97 | BIGINT |
| 1361 | C97 | VARCHAR |
| 1362 | C97_1 | VARCHAR |
| 1363 | C97_1_1 | VARCHAR |
| 1364 | C97_1_2 | VARCHAR |
| 1365 | C97_1_3 | VARCHAR |
| 1366 | C97_1_4 | VARCHAR |
| 1367 | C97_1_5 | VARCHAR |
| 1368 | C97_2 | VARCHAR |
| 1369 | C97_2_1 | VARCHAR |
| 1370 | C97_2_2 | VARCHAR |
| 1371 | C97_2_2_1 | VARCHAR |
| 1372 | C97_2_2_2 | VARCHAR |
| 1373 | C97_2_2_3 | VARCHAR |
| 1374 | C97_2_2_3_1 | VARCHAR |
| 1375 | C97_2_2_3_2 | VARCHAR |
| 1376 | C97_2_2_3_3 | VARCHAR |
| 1377 | C97_2_2_3_4 | VARCHAR |
| 1378 | C97_2_2_3_5 | VARCHAR |
| 1379 | C97_2_2_3_6 | VARCHAR |
| 1380 | C97_2_2_3_7 | VARCHAR |
| 1381 | C97_2_2_3_8 | VARCHAR |
| 1382 | C97_2_2_3_9 | VARCHAR |
| 1383 | C97_2_2_3_10 | VARCHAR |
| 1384 | C97_2_2_3_11 | VARCHAR |
| 1385 | C97_2_2_4 | VARCHAR |
| 1386 | C97_2_3 | VARCHAR |
| 1387 | C97_2_4 | VARCHAR |
| 1388 | C97_3 | VARCHAR |

</details>

#### `Base-Datos_2025_f_.csv`
- **Registros:** 1,891 | UBIGEOs únicos: 1,891 | Columnas: 1388 | Año(s): `['2025']` | UBIGEO 6 dígitos: 1,891 (min_len=6, max_len=6, nulos=0)

**3 filas de muestra (primeras 12 columnas):**

```json
[
  {
    "Año": "2025",
    "idmunici": "140309",
    "ccdd": "14",
    "ccpp": "03",
    "ccdi": "09",
    "Ubigeo": "140309",
    "Departamento": "LAMBAYEQUE",
    "Provincia": "LAMBAYEQUE",
    "Distrito": "PACORA",
    "Tipomuni": "2",
    "VFI": "1",
    "P04_1": "3"
  },
  {
    "Año": "2025",
    "idmunici": "140310",
    "ccdd": "14",
    "ccpp": "03",
    "ccdi": "10",
    "Ubigeo": "140310",
    "Departamento": "LAMBAYEQUE",
    "Provincia": "LAMBAYEQUE",
    "Distrito": "SALAS",
    "Tipomuni": "2",
    "VFI": "1",
    "P04_1": "3"
  },
  {
    "Año": "2025",
    "idmunici": "140311",
    "ccdd": "14",
    "ccpp": "03",
    "ccdi": "11",
    "Ubigeo": "140311",
    "Departamento": "LAMBAYEQUE",
    "Provincia": "LAMBAYEQUE",
    "Distrito": "SAN JOSE",
    "Tipomuni": "2",
    "VFI": "1",
    "P04_1": "3"
  }
]
```

<details>
<summary>Listado completo de las 1388 variables recibidas en Base-Datos_2025_f_.csv</summary>

| # | Columna | Tipo inferido (DuckDB) |
| --- | --- | --- |
| 1 | Año | BIGINT |
| 2 | idmunici | VARCHAR |
| 3 | ccdd | VARCHAR |
| 4 | ccpp | VARCHAR |
| 5 | ccdi | VARCHAR |
| 6 | Ubigeo | VARCHAR |
| 7 | Departamento | VARCHAR |
| 8 | Provincia | VARCHAR |
| 9 | Distrito | VARCHAR |
| 10 | Tipomuni | BIGINT |
| 11 | VFI | BIGINT |
| 12 | P04_1 | BIGINT |
| 13 | P04_2 | VARCHAR |
| 14 | P04_3 | VARCHAR |
| 15 | P04_4 | VARCHAR |
| 16 | P04_5 | VARCHAR |
| 17 | P04_6 | DOUBLE |
| 18 | P05_CC | VARCHAR |
| 19 | P05_1 | VARCHAR |
| 20 | P05_2 | VARCHAR |
| 21 | P05_3 | VARCHAR |
| 22 | P06_CC | VARCHAR |
| 23 | P06 | VARCHAR |
| 24 | P07 | VARCHAR |
| 25 | P08 | VARCHAR |
| 26 | P09 | VARCHAR |
| 27 | P10_1 | VARCHAR |
| 28 | P10_2 | VARCHAR |
| 29 | P10_3 | VARCHAR |
| 30 | P10_4 | BIGINT |
| 31 | P10_5 | VARCHAR |
| 32 | P10_6 | VARCHAR |
| 33 | VFI_P11A | BIGINT |
| 34 | P11A_1 | BIGINT |
| 35 | P11A_1_1 | VARCHAR |
| 36 | P11A_1_2 | VARCHAR |
| 37 | P11A_2 | BIGINT |
| 38 | P11A_2_1 | VARCHAR |
| 39 | P11A_2_2 | VARCHAR |
| 40 | P11A_3 | BIGINT |
| 41 | P11A_3_1 | VARCHAR |
| 42 | P11A_3_2 | VARCHAR |
| 43 | P11A_4 | BIGINT |
| 44 | P11A_4_1 | VARCHAR |
| 45 | P11A_4_2 | VARCHAR |
| 46 | P11A_5 | BIGINT |
| 47 | P11A_5_1 | VARCHAR |
| 48 | P11A_5_2 | VARCHAR |
| 49 | P11A_6 | BIGINT |
| 50 | P11A_6_1 | VARCHAR |
| 51 | P11A_6_2 | VARCHAR |
| 52 | P11A_7 | BIGINT |
| 53 | P11A_7_1 | VARCHAR |
| 54 | P11A_7_2 | VARCHAR |
| 55 | P11A_8 | BIGINT |
| 56 | P11A_8_1 | VARCHAR |
| 57 | P11A_8_2 | VARCHAR |
| 58 | P11A_9 | BIGINT |
| 59 | P11A_9_1 | VARCHAR |
| 60 | P11A_9_2 | VARCHAR |
| 61 | P11A_10 | BIGINT |
| 62 | P11A_10_1 | VARCHAR |
| 63 | P11A_10_2 | VARCHAR |
| 64 | P11A_10_O | VARCHAR |
| 65 | VFI_P11B | BIGINT |
| 66 | P11B_11 | BIGINT |
| 67 | P11B_11_1 | VARCHAR |
| 68 | P11B_11_2 | VARCHAR |
| 69 | P11B_12 | BIGINT |
| 70 | P11B_12_1 | VARCHAR |
| 71 | P11B_12_2 | VARCHAR |
| 72 | P11B_13 | BIGINT |
| 73 | P11B_13_1 | VARCHAR |
| 74 | P11B_13_2 | VARCHAR |
| 75 | P11B_14 | BIGINT |
| 76 | P11B_14_1 | VARCHAR |
| 77 | P11B_14_2 | VARCHAR |
| 78 | P11B_15 | BIGINT |
| 79 | P11B_15_1 | VARCHAR |
| 80 | P11B_15_2 | VARCHAR |
| 81 | P11B_16 | BIGINT |
| 82 | P11B_16_1 | VARCHAR |
| 83 | P11B_16_2 | VARCHAR |
| 84 | P11B_17 | BIGINT |
| 85 | P11B_17_1 | VARCHAR |
| 86 | P11B_17_2 | VARCHAR |
| 87 | P11B_18 | BIGINT |
| 88 | P11B_18_1 | VARCHAR |
| 89 | P11B_18_2 | VARCHAR |
| 90 | P11B_18_O | VARCHAR |
| 91 | VFI_P12 | BIGINT |
| 92 | P12_1 | BIGINT |
| 93 | P12A_1 | VARCHAR |
| 94 | P12_2 | BIGINT |
| 95 | P12A_2 | VARCHAR |
| 96 | VFI_P13 | BIGINT |
| 97 | P13_1 | BIGINT |
| 98 | P13A_1 | VARCHAR |
| 99 | P13_2 | BIGINT |
| 100 | P13A_2 | VARCHAR |
| 101 | P13_3 | BIGINT |
| 102 | P13A_3 | VARCHAR |
| 103 | P13_4 | BIGINT |
| 104 | P13A_4 | VARCHAR |
| 105 | P13_5 | BIGINT |
| 106 | P13A_5 | VARCHAR |
| 107 | P13_6 | BIGINT |
| 108 | P13A_6 | VARCHAR |
| 109 | P13_7 | BIGINT |
| 110 | P13A_7 | VARCHAR |
| 111 | P13_10 | BIGINT |
| 112 | P13A_10 | VARCHAR |
| 113 | P13_8 | BIGINT |
| 114 | P13A_8 | VARCHAR |
| 115 | P13_9 | BIGINT |
| 116 | P13A_9 | VARCHAR |
| 117 | P13A_9_O | VARCHAR |
| 118 | P13A_T | BIGINT |
| 119 | VFI_P14 | BIGINT |
| 120 | P14 | BIGINT |
| 121 | P14A_1 | VARCHAR |
| 122 | P14A_2 | VARCHAR |
| 123 | VFI_P15 | BIGINT |
| 124 | P15_1 | BIGINT |
| 125 | P15A_1 | VARCHAR |
| 126 | P15_2 | BIGINT |
| 127 | P15A_2 | VARCHAR |
| 128 | P15_3 | BIGINT |
| 129 | P15A_3 | VARCHAR |
| 130 | P15_4 | BIGINT |
| 131 | P15A_4 | VARCHAR |
| 132 | P15_5 | BIGINT |
| 133 | P15A_5 | VARCHAR |
| 134 | P15_6 | BIGINT |
| 135 | P15A_6 | VARCHAR |
| 136 | P15A_6_O | VARCHAR |
| 137 | VFI_P16 | BIGINT |
| 138 | P16_1 | BIGINT |
| 139 | P16_2 | BIGINT |
| 140 | P16_3 | BIGINT |
| 141 | P16_4 | BIGINT |
| 142 | P16_5 | BIGINT |
| 143 | P16_6 | BIGINT |
| 144 | P16_7 | BIGINT |
| 145 | P16_8 | BIGINT |
| 146 | P16_9 | BIGINT |
| 147 | P16_9_O | VARCHAR |
| 148 | VFI_P17 | BIGINT |
| 149 | P17_1 | BIGINT |
| 150 | P17_2 | BIGINT |
| 151 | P17_3 | BIGINT |
| 152 | P17_4 | BIGINT |
| 153 | P17_5 | BIGINT |
| 154 | P17_6 | BIGINT |
| 155 | P17_7 | BIGINT |
| 156 | P17_8 | BIGINT |
| 157 | P17_9 | BIGINT |
| 158 | P17_10 | BIGINT |
| 159 | P17_11 | BIGINT |
| 160 | P17_12 | BIGINT |
| 161 | P17_13 | BIGINT |
| 162 | P17_13_O | VARCHAR |
| 163 | P17_14 | BIGINT |
| 164 | VFI_P18 | BIGINT |
| 165 | P18 | BIGINT |
| 166 | P18_Portal | VARCHAR |
| 167 | VFI_P19 | BIGINT |
| 168 | P19 | BIGINT |
| 169 | P19_1_T | VARCHAR |
| 170 | P19_1_NM | VARCHAR |
| 171 | P19_1_NH | VARCHAR |
| 172 | P19_1_CM | VARCHAR |
| 173 | P19_1_CH | VARCHAR |
| 174 | P19_1_LM | VARCHAR |
| 175 | P19_1_LH | VARCHAR |
| 176 | P19_1_VM | VARCHAR |
| 177 | P19_1_VH | VARCHAR |
| 178 | P19_2_T | VARCHAR |
| 179 | P19_2_NM | VARCHAR |
| 180 | P19_2_NH | VARCHAR |
| 181 | P19_2_CM | VARCHAR |
| 182 | P19_2_CH | VARCHAR |
| 183 | P19_2_LM | VARCHAR |
| 184 | P19_2_LH | VARCHAR |
| 185 | P19_2_VM | VARCHAR |
| 186 | P19_2_VH | VARCHAR |
| 187 | P19_3_T | VARCHAR |
| 188 | P19_3_NM | VARCHAR |
| 189 | P19_3_NH | VARCHAR |
| 190 | P19_3_CM | VARCHAR |
| 191 | P19_3_CH | VARCHAR |
| 192 | P19_3_LM | VARCHAR |
| 193 | P19_3_LH | VARCHAR |
| 194 | P19_3_VM | VARCHAR |
| 195 | P19_3_VH | VARCHAR |
| 196 | P19_4_T | VARCHAR |
| 197 | P19_4_NM | VARCHAR |
| 198 | P19_4_NH | VARCHAR |
| 199 | P19_4_CM | VARCHAR |
| 200 | P19_4_CH | VARCHAR |
| 201 | P19_4_LM | VARCHAR |
| 202 | P19_4_LH | VARCHAR |
| 203 | P19_4_VM | VARCHAR |
| 204 | P19_4_VH | VARCHAR |
| 205 | P19_5_T | VARCHAR |
| 206 | P19_5_NM | VARCHAR |
| 207 | P19_5_NH | VARCHAR |
| 208 | P19_5_CM | VARCHAR |
| 209 | P19_5_CH | VARCHAR |
| 210 | P19_5_LM | VARCHAR |
| 211 | P19_5_LH | VARCHAR |
| 212 | P19_5_VM | VARCHAR |
| 213 | P19_5_VH | VARCHAR |
| 214 | P19_6_T | VARCHAR |
| 215 | P19_6_NM | VARCHAR |
| 216 | P19_6_NH | VARCHAR |
| 217 | P19_6_CM | VARCHAR |
| 218 | P19_6_CH | VARCHAR |
| 219 | P19_6_LM | VARCHAR |
| 220 | P19_6_LH | VARCHAR |
| 221 | P19_6_VM | VARCHAR |
| 222 | P19_6_VH | VARCHAR |
| 223 | P19_7_T | VARCHAR |
| 224 | P19_7_NM | VARCHAR |
| 225 | P19_7_NH | VARCHAR |
| 226 | P19_7_CM | VARCHAR |
| 227 | P19_7_CH | VARCHAR |
| 228 | P19_7_LM | VARCHAR |
| 229 | P19_7_LH | VARCHAR |
| 230 | P19_7_VM | VARCHAR |
| 231 | P19_7_VH | VARCHAR |
| 232 | P19D_T | VARCHAR |
| 233 | P19D_NM | VARCHAR |
| 234 | P19D_NH | VARCHAR |
| 235 | P19D_CM | VARCHAR |
| 236 | P19D_CH | VARCHAR |
| 237 | P19D_LM | VARCHAR |
| 238 | P19D_LH | VARCHAR |
| 239 | P19D_VM | VARCHAR |
| 240 | P19D_VH | VARCHAR |
| 241 | P19M_T | VARCHAR |
| 242 | P19M_NM | VARCHAR |
| 243 | P19M_NH | VARCHAR |
| 244 | P19M_CM | VARCHAR |
| 245 | P19M_CH | VARCHAR |
| 246 | P19M_LM | VARCHAR |
| 247 | P19M_LH | VARCHAR |
| 248 | P19M_VM | VARCHAR |
| 249 | P19M_VH | VARCHAR |
| 250 | VFI_P19A | BIGINT |
| 251 | P19A | BIGINT |
| 252 | P19A_1_T | VARCHAR |
| 253 | P19A_1_M | VARCHAR |
| 254 | P19A_1_H | VARCHAR |
| 255 | P19A_2_T | VARCHAR |
| 256 | P19A_2_M | VARCHAR |
| 257 | P19A_2_H | VARCHAR |
| 258 | VFI_P20 | BIGINT |
| 259 | P20 | BIGINT |
| 260 | P20_1_T | VARCHAR |
| 261 | P20_1_M | VARCHAR |
| 262 | P20_1_H | VARCHAR |
| 263 | P20_2_T | VARCHAR |
| 264 | P20_2_M | VARCHAR |
| 265 | P20_2_H | VARCHAR |
| 266 | VFI_P21 | BIGINT |
| 267 | P21 | BIGINT |
| 268 | P21_1_T | VARCHAR |
| 269 | P21_1_M | VARCHAR |
| 270 | P21_1_H | VARCHAR |
| 271 | P21_1_T_20 | VARCHAR |
| 272 | P21_1_M_20 | VARCHAR |
| 273 | P21_1_H_20 | VARCHAR |
| 274 | P21_2_T | VARCHAR |
| 275 | P21_2_M | VARCHAR |
| 276 | P21_2_H | VARCHAR |
| 277 | P21_2_T_20 | VARCHAR |
| 278 | P21_2_M_20 | VARCHAR |
| 279 | P21_2_H_20 | VARCHAR |
| 280 | VFI_P22 | BIGINT |
| 281 | P22_AT1 | BIGINT |
| 282 | P22_AT2 | BIGINT |
| 283 | P22_AT3 | BIGINT |
| 284 | P22_AT4 | BIGINT |
| 285 | P22_AT5 | BIGINT |
| 286 | P22_AT6 | BIGINT |
| 287 | P22_AT7 | BIGINT |
| 288 | P22_AT8 | BIGINT |
| 289 | P22_AT9 | BIGINT |
| 290 | P22_AT10 | BIGINT |
| 291 | P22_AT11 | BIGINT |
| 292 | P22_AT12 | BIGINT |
| 293 | P22_AT13 | BIGINT |
| 294 | P22_AT14 | BIGINT |
| 295 | P22_AT15 | BIGINT |
| 296 | P22_AT16 | BIGINT |
| 297 | P22_AT17 | BIGINT |
| 298 | P22_AT18 | BIGINT |
| 299 | P22_AT19 | BIGINT |
| 300 | P22_AT20 | BIGINT |
| 301 | P22_AT21 | BIGINT |
| 302 | P22_AT22 | BIGINT |
| 303 | P22_AT23 | BIGINT |
| 304 | P22_AT24 | BIGINT |
| 305 | P22_AT24_O | VARCHAR |
| 306 | P22_C1 | BIGINT |
| 307 | P22_C2 | BIGINT |
| 308 | P22_C3 | BIGINT |
| 309 | P22_C4 | BIGINT |
| 310 | P22_C5 | BIGINT |
| 311 | P22_C6 | BIGINT |
| 312 | P22_C7 | BIGINT |
| 313 | P22_C8 | BIGINT |
| 314 | P22_C9 | BIGINT |
| 315 | P22_C10 | BIGINT |
| 316 | P22_C11 | BIGINT |
| 317 | P22_C12 | BIGINT |
| 318 | P22_C13 | BIGINT |
| 319 | P22_C14 | BIGINT |
| 320 | P22_C15 | BIGINT |
| 321 | P22_C16 | BIGINT |
| 322 | P22_C17 | BIGINT |
| 323 | P22_C18 | BIGINT |
| 324 | P22_C19 | BIGINT |
| 325 | P22_C20 | BIGINT |
| 326 | P22_C21 | BIGINT |
| 327 | P22_C22 | BIGINT |
| 328 | P22_C23 | BIGINT |
| 329 | P22_C24 | BIGINT |
| 330 | P22_C24_O | VARCHAR |
| 331 | VFI_P23 | BIGINT |
| 332 | P23_1 | BIGINT |
| 333 | P23_1_1 | VARCHAR |
| 334 | P23_1_2 | VARCHAR |
| 335 | P23_1_3 | VARCHAR |
| 336 | P23_1_4 | VARCHAR |
| 337 | P23_1_4_O | VARCHAR |
| 338 | P23_2 | BIGINT |
| 339 | P23_2_1 | VARCHAR |
| 340 | P23_2_2 | VARCHAR |
| 341 | P23_2_3 | VARCHAR |
| 342 | P23_2_4 | VARCHAR |
| 343 | P23_2_4_O | VARCHAR |
| 344 | P23_3 | BIGINT |
| 345 | P23_3_1 | VARCHAR |
| 346 | P23_3_2 | VARCHAR |
| 347 | P23_3_4 | VARCHAR |
| 348 | P23_3_4_O | VARCHAR |
| 349 | P23_4 | BIGINT |
| 350 | P23_4_1 | VARCHAR |
| 351 | P23_4_2 | VARCHAR |
| 352 | P23_4_3 | VARCHAR |
| 353 | P23_4_4 | VARCHAR |
| 354 | P23_4_4_O | VARCHAR |
| 355 | P23_5 | BIGINT |
| 356 | P23_5_1 | VARCHAR |
| 357 | P23_5_2 | VARCHAR |
| 358 | P23_5_3 | VARCHAR |
| 359 | P23_5_4 | VARCHAR |
| 360 | P23_5_4_O | VARCHAR |
| 361 | P23_6 | BIGINT |
| 362 | P23_6_1 | VARCHAR |
| 363 | P23_6_2 | VARCHAR |
| 364 | P23_6_3 | VARCHAR |
| 365 | P23_6_4 | VARCHAR |
| 366 | P23_6_4_O | VARCHAR |
| 367 | P23_7 | BIGINT |
| 368 | P23_7_1 | VARCHAR |
| 369 | P23_7_2 | VARCHAR |
| 370 | P23_7_3 | VARCHAR |
| 371 | P23_7_4 | VARCHAR |
| 372 | P23_7_4_O | VARCHAR |
| 373 | P23_8 | BIGINT |
| 374 | P23_8_1 | VARCHAR |
| 375 | P23_8_2 | VARCHAR |
| 376 | P23_8_3 | VARCHAR |
| 377 | P23_8_4 | VARCHAR |
| 378 | P23_8_4_O | VARCHAR |
| 379 | P23_9 | BIGINT |
| 380 | P23_9_1 | VARCHAR |
| 381 | P23_9_2 | VARCHAR |
| 382 | P23_9_3 | VARCHAR |
| 383 | P23_9_4 | VARCHAR |
| 384 | P23_9_4_O | VARCHAR |
| 385 | P23_10 | BIGINT |
| 386 | P23_10_1 | VARCHAR |
| 387 | P23_10_2 | VARCHAR |
| 388 | P23_10_3 | VARCHAR |
| 389 | P23_10_4 | VARCHAR |
| 390 | P23_10_4_O | VARCHAR |
| 391 | P23_11 | BIGINT |
| 392 | P23_11_1 | VARCHAR |
| 393 | P23_11_2 | VARCHAR |
| 394 | P23_11_4 | VARCHAR |
| 395 | P23_11_4_O | VARCHAR |
| 396 | P23_12 | BIGINT |
| 397 | P23_12_1 | VARCHAR |
| 398 | P23_12_2 | VARCHAR |
| 399 | P23_12_4 | VARCHAR |
| 400 | P23_12_4_O | VARCHAR |
| 401 | P23_13 | BIGINT |
| 402 | P23_13_1 | VARCHAR |
| 403 | P23_13_2 | VARCHAR |
| 404 | P23_13_4 | VARCHAR |
| 405 | P23_13_4_O | VARCHAR |
| 406 | P23_15 | BIGINT |
| 407 | P23_15_1 | VARCHAR |
| 408 | P23_15_2 | VARCHAR |
| 409 | P23_15_4 | VARCHAR |
| 410 | P23_15_4_O | VARCHAR |
| 411 | P23_16 | BIGINT |
| 412 | P23_16_1 | VARCHAR |
| 413 | P23_16_2 | VARCHAR |
| 414 | P23_16_3 | VARCHAR |
| 415 | P23_16_4 | VARCHAR |
| 416 | P23_16_4_O | VARCHAR |
| 417 | P23_14 | BIGINT |
| 418 | P23_14_1_O | VARCHAR |
| 419 | P23_14_1 | VARCHAR |
| 420 | P23_14_2 | VARCHAR |
| 421 | P23_14_3 | VARCHAR |
| 422 | VFI_P24 | BIGINT |
| 423 | P24 | BIGINT |
| 424 | P24_1_T | VARCHAR |
| 425 | P24_1_M | VARCHAR |
| 426 | P24_1_H | VARCHAR |
| 427 | P24_2_T | VARCHAR |
| 428 | P24_2_M | VARCHAR |
| 429 | P24_2_H | VARCHAR |
| 430 | P24_3_T | VARCHAR |
| 431 | P24_3_M | VARCHAR |
| 432 | P24_3_H | VARCHAR |
| 433 | P24_4_T | VARCHAR |
| 434 | P24_4_M | VARCHAR |
| 435 | P24_4_H | VARCHAR |
| 436 | VFI_P25 | VARCHAR |
| 437 | P25_1 | VARCHAR |
| 438 | P25_1_1 | VARCHAR |
| 439 | P25_2 | VARCHAR |
| 440 | P25_3 | VARCHAR |
| 441 | P25_4 | VARCHAR |
| 442 | P25_4_O | VARCHAR |
| 443 | P25_5 | VARCHAR |
| 444 | VFI_P26A | BIGINT |
| 445 | P26A | BIGINT |
| 446 | VFI_P26 | VARCHAR |
| 447 | P26 | VARCHAR |
| 448 | P26A_1 | VARCHAR |
| 449 | VFI_P27 | VARCHAR |
| 450 | P27 | VARCHAR |
| 451 | VFI_P28 | VARCHAR |
| 452 | P28_1 | VARCHAR |
| 453 | P28_2 | VARCHAR |
| 454 | P28_3 | VARCHAR |
| 455 | P28_4 | VARCHAR |
| 456 | P28_5 | VARCHAR |
| 457 | P28_5_O | VARCHAR |
| 458 | VFI_P29 | BIGINT |
| 459 | P29_1 | BIGINT |
| 460 | P29_1_1 | VARCHAR |
| 461 | P29_1_2 | VARCHAR |
| 462 | P29_1_3 | VARCHAR |
| 463 | P29_1_4 | VARCHAR |
| 464 | P29_1_5 | VARCHAR |
| 465 | P29_1_6 | VARCHAR |
| 466 | P29_2 | BIGINT |
| 467 | P29_2_1 | VARCHAR |
| 468 | P29_2_2 | VARCHAR |
| 469 | P29_2_3 | VARCHAR |
| 470 | P29_2_4 | VARCHAR |
| 471 | P29_2_5 | VARCHAR |
| 472 | P29_2_6 | VARCHAR |
| 473 | P29_3 | BIGINT |
| 474 | P29_3_1 | VARCHAR |
| 475 | P29_3_2 | VARCHAR |
| 476 | P29_3_3 | VARCHAR |
| 477 | P29_3_4 | VARCHAR |
| 478 | P29_3_5 | VARCHAR |
| 479 | P29_3_6 | VARCHAR |
| 480 | P29_4 | BIGINT |
| 481 | P29_4_1 | VARCHAR |
| 482 | P29_4_2 | VARCHAR |
| 483 | P29_4_3 | VARCHAR |
| 484 | P29_4_4 | VARCHAR |
| 485 | P29_4_5 | VARCHAR |
| 486 | P29_4_6 | VARCHAR |
| 487 | P29_5 | BIGINT |
| 488 | P29_5_1 | VARCHAR |
| 489 | P29_5_2 | VARCHAR |
| 490 | P29_5_3 | VARCHAR |
| 491 | P29_5_4 | VARCHAR |
| 492 | P29_5_5 | VARCHAR |
| 493 | P29_5_6 | VARCHAR |
| 494 | P29_6 | BIGINT |
| 495 | P29_6_1 | VARCHAR |
| 496 | P29_6_2 | VARCHAR |
| 497 | P29_6_3 | VARCHAR |
| 498 | P29_6_4 | VARCHAR |
| 499 | P29_6_5 | VARCHAR |
| 500 | P29_6_6 | VARCHAR |
| 501 | P29_7 | BIGINT |
| 502 | P29_7_1 | VARCHAR |
| 503 | P29_7_2 | VARCHAR |
| 504 | P29_7_3 | VARCHAR |
| 505 | P29_7_4 | VARCHAR |
| 506 | P29_7_5 | VARCHAR |
| 507 | P29_7_6 | VARCHAR |
| 508 | P29_8 | BIGINT |
| 509 | P29_8_1 | VARCHAR |
| 510 | P29_8_2 | VARCHAR |
| 511 | P29_8_3 | VARCHAR |
| 512 | P29_8_4 | VARCHAR |
| 513 | P29_8_5 | VARCHAR |
| 514 | P29_8_6 | VARCHAR |
| 515 | P29_9 | BIGINT |
| 516 | P29_9_1 | VARCHAR |
| 517 | P29_9_4 | VARCHAR |
| 518 | P29_9_5 | VARCHAR |
| 519 | P29_9_6 | VARCHAR |
| 520 | VFI_P30 | BIGINT |
| 521 | P30_1 | BIGINT |
| 522 | P30_2 | BIGINT |
| 523 | P30_3 | BIGINT |
| 524 | P30_4 | BIGINT |
| 525 | P30_5 | BIGINT |
| 526 | P30_7 | BIGINT |
| 527 | P30_8 | BIGINT |
| 528 | P30_6 | BIGINT |
| 529 | P30_6_O | VARCHAR |
| 530 | VFI_P31 | BIGINT |
| 531 | P31_1 | VARCHAR |
| 532 | P31_2 | VARCHAR |
| 533 | P31_3 | VARCHAR |
| 534 | P31_4 | VARCHAR |
| 535 | P31_6 | VARCHAR |
| 536 | P31_5 | VARCHAR |
| 537 | P31_5_O | VARCHAR |
| 538 | VFI_P32 | BIGINT |
| 539 | P32 | BIGINT |
| 540 | P32_1_T | VARCHAR |
| 541 | P32_1_M | VARCHAR |
| 542 | P32_1_H | VARCHAR |
| 543 | P32_2_T | VARCHAR |
| 544 | P32_2_M | VARCHAR |
| 545 | P32_2_H | VARCHAR |
| 546 | VFI_P33 | BIGINT |
| 547 | P33A | BIGINT |
| 548 | VFI_P34 | BIGINT |
| 549 | P34_1 | BIGINT |
| 550 | P34A_1 | VARCHAR |
| 551 | P34_2 | BIGINT |
| 552 | P34A_2 | VARCHAR |
| 553 | P34_3 | BIGINT |
| 554 | P34A_3 | VARCHAR |
| 555 | P34_4 | BIGINT |
| 556 | P34A_4 | VARCHAR |
| 557 | P34_5 | BIGINT |
| 558 | P34A_5 | VARCHAR |
| 559 | P34_6 | BIGINT |
| 560 | P34A_6 | VARCHAR |
| 561 | P34_7 | BIGINT |
| 562 | P34A_7 | VARCHAR |
| 563 | P34_8 | BIGINT |
| 564 | P34A_8 | VARCHAR |
| 565 | P34_9 | BIGINT |
| 566 | P34A_9 | VARCHAR |
| 567 | P34_10 | BIGINT |
| 568 | P34A_10 | VARCHAR |
| 569 | P34_11 | BIGINT |
| 570 | P34A_11 | VARCHAR |
| 571 | P34_12 | BIGINT |
| 572 | P34A_12 | VARCHAR |
| 573 | P34_13 | BIGINT |
| 574 | P34A_13 | VARCHAR |
| 575 | P34A_13_O | VARCHAR |
| 576 | P34_14 | BIGINT |
| 577 | P34A_14 | VARCHAR |
| 578 | P34_15 | BIGINT |
| 579 | P34A_15 | VARCHAR |
| 580 | P34_16 | BIGINT |
| 581 | P34A_16 | VARCHAR |
| 582 | P34A_16_O | VARCHAR |
| 583 | P34_17 | BIGINT |
| 584 | P34A_17 | VARCHAR |
| 585 | P34_18 | BIGINT |
| 586 | P34A_18 | VARCHAR |
| 587 | P34_19 | BIGINT |
| 588 | P34A_19 | VARCHAR |
| 589 | P34_20 | BIGINT |
| 590 | P34A_20 | VARCHAR |
| 591 | P34_21 | BIGINT |
| 592 | P34A_21 | VARCHAR |
| 593 | P34_22 | BIGINT |
| 594 | P34A_22 | VARCHAR |
| 595 | P34A_22_O | VARCHAR |
| 596 | P34_23 | BIGINT |
| 597 | P34A_23 | VARCHAR |
| 598 | P34_24 | BIGINT |
| 599 | P34A_24 | VARCHAR |
| 600 | P34_25 | BIGINT |
| 601 | P34A_25 | VARCHAR |
| 602 | P34_26 | BIGINT |
| 603 | P34A_26 | VARCHAR |
| 604 | P34_27 | BIGINT |
| 605 | P34A_27 | VARCHAR |
| 606 | P34_28 | BIGINT |
| 607 | P34A_28 | VARCHAR |
| 608 | P34_29 | BIGINT |
| 609 | P34A_29 | VARCHAR |
| 610 | P34_30 | BIGINT |
| 611 | P34A_30 | VARCHAR |
| 612 | P34_31 | BIGINT |
| 613 | P34A_31 | VARCHAR |
| 614 | P34A_31_O | VARCHAR |
| 615 | VFI_P35 | BIGINT |
| 616 | P35_1 | BIGINT |
| 617 | P35A_1 | VARCHAR |
| 618 | P35_2 | BIGINT |
| 619 | P35A_2 | VARCHAR |
| 620 | P35_3 | BIGINT |
| 621 | P35A_3 | VARCHAR |
| 622 | P35_4 | BIGINT |
| 623 | P35A_4 | VARCHAR |
| 624 | P35_5 | BIGINT |
| 625 | P35A_5 | VARCHAR |
| 626 | P35_6 | BIGINT |
| 627 | P35A_6 | VARCHAR |
| 628 | P35_7 | BIGINT |
| 629 | P35A_7 | VARCHAR |
| 630 | P35_8 | BIGINT |
| 631 | P35A_8 | VARCHAR |
| 632 | P35_9 | BIGINT |
| 633 | P35A_9 | VARCHAR |
| 634 | P35_10 | BIGINT |
| 635 | P35A_10 | VARCHAR |
| 636 | P35_11 | BIGINT |
| 637 | P35A_11 | VARCHAR |
| 638 | P35A_11_O | VARCHAR |
| 639 | VFI_P36 | BIGINT |
| 640 | P36 | BIGINT |
| 641 | P36_1 | VARCHAR |
| 642 | P36_2 | VARCHAR |
| 643 | P36_3 | VARCHAR |
| 644 | VFI_P37 | BIGINT |
| 645 | P37_1 | BIGINT |
| 646 | P37A_1 | VARCHAR |
| 647 | P37_2 | BIGINT |
| 648 | P37A_2 | VARCHAR |
| 649 | P37_3 | BIGINT |
| 650 | P37A_3 | VARCHAR |
| 651 | P37_4 | BIGINT |
| 652 | P37A_4 | VARCHAR |
| 653 | P37_5 | BIGINT |
| 654 | P37A_5 | VARCHAR |
| 655 | P37A_5_O | VARCHAR |
| 656 | VFI_P38 | BIGINT |
| 657 | P38 | BIGINT |
| 658 | P38_1 | VARCHAR |
| 659 | P38_2 | VARCHAR |
| 660 | P38A_1 | VARCHAR |
| 661 | P38A_2 | VARCHAR |
| 662 | P38A_3 | VARCHAR |
| 663 | VFI_P39B | BIGINT |
| 664 | P39B_1 | BIGINT |
| 665 | P39B_2 | BIGINT |
| 666 | P39B_3 | BIGINT |
| 667 | VFI_P40 | BIGINT |
| 668 | P40_1 | BIGINT |
| 669 | VFI_P41 | VARCHAR |
| 670 | P41_1 | VARCHAR |
| 671 | VFI_P42 | VARCHAR |
| 672 | P42_1 | VARCHAR |
| 673 | VFI_P43 | VARCHAR |
| 674 | P43_1 | VARCHAR |
| 675 | P43_2 | VARCHAR |
| 676 | P43_3 | VARCHAR |
| 677 | P43_4 | VARCHAR |
| 678 | P43_5 | VARCHAR |
| 679 | P43_6 | VARCHAR |
| 680 | P43_7 | VARCHAR |
| 681 | P43_8 | VARCHAR |
| 682 | P43_8_O | VARCHAR |
| 683 | P43_9 | VARCHAR |
| 684 | VFI_P44 | VARCHAR |
| 685 | P44_1 | VARCHAR |
| 686 | P44_1_1 | VARCHAR |
| 687 | P44_2 | VARCHAR |
| 688 | P44_2_1 | VARCHAR |
| 689 | P44_3 | VARCHAR |
| 690 | P44_3_1 | VARCHAR |
| 691 | P44_4 | VARCHAR |
| 692 | P44_4_1 | VARCHAR |
| 693 | P44_6 | VARCHAR |
| 694 | P44_6_1 | VARCHAR |
| 695 | P44_5 | VARCHAR |
| 696 | P44_5_1 | VARCHAR |
| 697 | P44_5_O | VARCHAR |
| 698 | VFI_P46 | BIGINT |
| 699 | P46_1 | BIGINT |
| 700 | P46A_1 | VARCHAR |
| 701 | P46_2 | BIGINT |
| 702 | P46A_2 | VARCHAR |
| 703 | VFI_P47 | BIGINT |
| 704 | P47 | BIGINT |
| 705 | P47_T | VARCHAR |
| 706 | P47_M | VARCHAR |
| 707 | P47_H | VARCHAR |
| 708 | VFI_P48 | BIGINT |
| 709 | P48_1 | BIGINT |
| 710 | P48A_1 | VARCHAR |
| 711 | P48_2 | BIGINT |
| 712 | P48A_2 | VARCHAR |
| 713 | P48_3 | BIGINT |
| 714 | P48A_3 | VARCHAR |
| 715 | P48_4 | BIGINT |
| 716 | P48A_4 | VARCHAR |
| 717 | P48_5 | BIGINT |
| 718 | P48A_5 | VARCHAR |
| 719 | P48_6 | BIGINT |
| 720 | P48A_6 | VARCHAR |
| 721 | P48_7 | BIGINT |
| 722 | P48A_7 | VARCHAR |
| 723 | P48_8 | BIGINT |
| 724 | P48A_8 | VARCHAR |
| 725 | P48_9 | BIGINT |
| 726 | P48A_9 | VARCHAR |
| 727 | P48_10 | BIGINT |
| 728 | P48A_10 | VARCHAR |
| 729 | P48_11 | BIGINT |
| 730 | P48A_11 | VARCHAR |
| 731 | P48_12 | BIGINT |
| 732 | P48A_12 | VARCHAR |
| 733 | P48_12_O | VARCHAR |
| 734 | VFI_P48B | BIGINT |
| 735 | P48B_1 | BIGINT |
| 736 | P48B_2 | BIGINT |
| 737 | P48B_3 | BIGINT |
| 738 | VFI_P49 | BIGINT |
| 739 | P49 | BIGINT |
| 740 | P49_1 | VARCHAR |
| 741 | P49_2 | VARCHAR |
| 742 | VFI_P50 | BIGINT |
| 743 | P50A | BIGINT |
| 744 | P50A_C | VARCHAR |
| 745 | P50B | BIGINT |
| 746 | P50B_C | VARCHAR |
| 747 | P50C | BIGINT |
| 748 | P50C_C | VARCHAR |
| 749 | P50D | BIGINT |
| 750 | P50D_C | VARCHAR |
| 751 | P50E | BIGINT |
| 752 | P50E_C | VARCHAR |
| 753 | P50F | BIGINT |
| 754 | P50F_C | VARCHAR |
| 755 | VFI_P51 | BIGINT |
| 756 | P51 | BIGINT |
| 757 | P51_1 | VARCHAR |
| 758 | VFI_P52 | VARCHAR |
| 759 | P52 | VARCHAR |
| 760 | P51_2 | VARCHAR |
| 761 | VFI_P53 | VARCHAR |
| 762 | P53_1 | VARCHAR |
| 763 | P53A_1 | VARCHAR |
| 764 | P53_2 | VARCHAR |
| 765 | P53_3 | VARCHAR |
| 766 | P53_4 | VARCHAR |
| 767 | P53_5 | VARCHAR |
| 768 | P53_6 | VARCHAR |
| 769 | P53_7 | VARCHAR |
| 770 | P53_8 | VARCHAR |
| 771 | P53_9 | VARCHAR |
| 772 | VFI_P54 | VARCHAR |
| 773 | P54 | VARCHAR |
| 774 | P54_T | VARCHAR |
| 775 | P54_M | VARCHAR |
| 776 | P54_H | VARCHAR |
| 777 | P54_1_T | VARCHAR |
| 778 | P54_1_M | VARCHAR |
| 779 | P54_1_H | VARCHAR |
| 780 | P54_2_T | VARCHAR |
| 781 | P54_2_M | VARCHAR |
| 782 | P54_2_H | VARCHAR |
| 783 | VFI_P55 | VARCHAR |
| 784 | P55_1 | VARCHAR |
| 785 | P55_1_1 | VARCHAR |
| 786 | P55_2 | VARCHAR |
| 787 | P55_2_1 | VARCHAR |
| 788 | P55_3 | VARCHAR |
| 789 | P55_3_1 | VARCHAR |
| 790 | P55_4 | VARCHAR |
| 791 | P55_4_1 | VARCHAR |
| 792 | P55_5 | VARCHAR |
| 793 | P55_5_1 | VARCHAR |
| 794 | P55_6 | VARCHAR |
| 795 | P55_6_1 | VARCHAR |
| 796 | P55_8 | VARCHAR |
| 797 | P55_8_1 | VARCHAR |
| 798 | P55_9 | VARCHAR |
| 799 | P55_9_1 | VARCHAR |
| 800 | P55_7 | VARCHAR |
| 801 | P55_7_1 | VARCHAR |
| 802 | P55_7_O | VARCHAR |
| 803 | VFI_P56 | VARCHAR |
| 804 | P56 | VARCHAR |
| 805 | P56_T | VARCHAR |
| 806 | P56_A | VARCHAR |
| 807 | VFI_P57 | VARCHAR |
| 808 | P57_1 | VARCHAR |
| 809 | P57_1_1 | VARCHAR |
| 810 | P57_2 | VARCHAR |
| 811 | P57_2_1 | VARCHAR |
| 812 | P57_3 | VARCHAR |
| 813 | P57_3_1 | VARCHAR |
| 814 | P57_4 | VARCHAR |
| 815 | P57_4_1 | VARCHAR |
| 816 | P57_5 | VARCHAR |
| 817 | P57_5_1 | VARCHAR |
| 818 | P57_6 | VARCHAR |
| 819 | P57_6_1 | VARCHAR |
| 820 | P57_6_O | VARCHAR |
| 821 | VFI_P58 | BIGINT |
| 822 | P58_1 | BIGINT |
| 823 | P58_1_1 | VARCHAR |
| 824 | P58_1_2 | VARCHAR |
| 825 | P58_2 | BIGINT |
| 826 | P58_2_1 | VARCHAR |
| 827 | P58_2_2 | VARCHAR |
| 828 | P58_3 | BIGINT |
| 829 | P58_3_1 | VARCHAR |
| 830 | P58_3_2 | VARCHAR |
| 831 | P58_4 | BIGINT |
| 832 | P58_4_1 | VARCHAR |
| 833 | P58_4_2 | VARCHAR |
| 834 | P58_4_O | VARCHAR |
| 835 | VFI_P59 | BIGINT |
| 836 | P59_1 | BIGINT |
| 837 | P59_1_1 | VARCHAR |
| 838 | P59_2 | BIGINT |
| 839 | P59_2_1 | VARCHAR |
| 840 | P59_3 | BIGINT |
| 841 | P59_3_1 | VARCHAR |
| 842 | P59_4 | BIGINT |
| 843 | P59_4_1 | VARCHAR |
| 844 | P59_5 | BIGINT |
| 845 | P59_5_1 | VARCHAR |
| 846 | P59_6 | BIGINT |
| 847 | P59_6_1 | VARCHAR |
| 848 | P59_7 | BIGINT |
| 849 | P59_7_1 | VARCHAR |
| 850 | P59_8 | BIGINT |
| 851 | P59_8_1 | VARCHAR |
| 852 | P59_9 | BIGINT |
| 853 | P59_9_1 | VARCHAR |
| 854 | P59_10 | BIGINT |
| 855 | P59_10_1 | VARCHAR |
| 856 | P59_11 | BIGINT |
| 857 | P59_11_1 | VARCHAR |
| 858 | P59_11_O | VARCHAR |
| 859 | VFI_P60A | BIGINT |
| 860 | P60A_1 | BIGINT |
| 861 | P60A_1_1 | BIGINT |
| 862 | P60A_1_2 | BIGINT |
| 863 | P60A_2 | BIGINT |
| 864 | P60A_2_1 | VARCHAR |
| 865 | P60A_2_2 | VARCHAR |
| 866 | P60A_3 | BIGINT |
| 867 | P60A_3_1 | VARCHAR |
| 868 | P60A_3_2 | VARCHAR |
| 869 | P60A_4 | BIGINT |
| 870 | P60A_4_1 | VARCHAR |
| 871 | P60A_4_2 | VARCHAR |
| 872 | P60A_6 | BIGINT |
| 873 | P60A_6_1 | VARCHAR |
| 874 | P60A_6_2 | VARCHAR |
| 875 | P60A_5 | BIGINT |
| 876 | P60A_5_1 | VARCHAR |
| 877 | P60A_5_2 | VARCHAR |
| 878 | P60A_5_O | VARCHAR |
| 879 | VFI_P60B | BIGINT |
| 880 | P60B_1A_1 | BIGINT |
| 881 | P60B_1_1 | VARCHAR |
| 882 | P60B_2A_1 | BIGINT |
| 883 | P60B_2_1 | VARCHAR |
| 884 | P60B_3A_1 | BIGINT |
| 885 | P60B_3_1 | VARCHAR |
| 886 | P60B_4A_1 | BIGINT |
| 887 | P60B_4_1 | VARCHAR |
| 888 | P60B_5A_1 | BIGINT |
| 889 | P60B_5_1 | VARCHAR |
| 890 | P60B_6A_1 | BIGINT |
| 891 | P60B_6_1 | VARCHAR |
| 892 | P60B_7A_1 | BIGINT |
| 893 | P60B_7_1 | VARCHAR |
| 894 | P60B_T_1 | BIGINT |
| 895 | VFI_P61 | BIGINT |
| 896 | P61 | BIGINT |
| 897 | P61_1 | VARCHAR |
| 898 | P61_2 | VARCHAR |
| 899 | VFI_P62 | BIGINT |
| 900 | P62 | BIGINT |
| 901 | P62_1 | VARCHAR |
| 902 | VFI_P63 | BIGINT |
| 903 | P63 | BIGINT |
| 904 | VFI_P64 | BIGINT |
| 905 | P64 | BIGINT |
| 906 | P64_1 | VARCHAR |
| 907 | P64_1_1 | VARCHAR |
| 908 | P64_2 | VARCHAR |
| 909 | P64_2_1 | VARCHAR |
| 910 | P64_3 | VARCHAR |
| 911 | P64_3_1 | VARCHAR |
| 912 | P64_4 | VARCHAR |
| 913 | P64_4_1 | VARCHAR |
| 914 | P64_5 | VARCHAR |
| 915 | P64_5_1 | VARCHAR |
| 916 | P64_6 | VARCHAR |
| 917 | P64_6_1 | VARCHAR |
| 918 | P64_7 | VARCHAR |
| 919 | P64_7_1 | VARCHAR |
| 920 | P64_8 | VARCHAR |
| 921 | P64_8_1 | VARCHAR |
| 922 | P64_9 | VARCHAR |
| 923 | P64_9_1 | VARCHAR |
| 924 | P64_10 | VARCHAR |
| 925 | P64_10_1 | VARCHAR |
| 926 | P64_11 | VARCHAR |
| 927 | P64_11_1 | VARCHAR |
| 928 | P64_12 | VARCHAR |
| 929 | P64_12_1 | VARCHAR |
| 930 | P64_13 | VARCHAR |
| 931 | P64_13_1 | VARCHAR |
| 932 | P64_14 | VARCHAR |
| 933 | P64_14_1 | VARCHAR |
| 934 | P64_15 | VARCHAR |
| 935 | P64_15_1 | VARCHAR |
| 936 | P64_16 | VARCHAR |
| 937 | P64_16_1 | VARCHAR |
| 938 | P64_17 | VARCHAR |
| 939 | P64_17_1 | VARCHAR |
| 940 | P64_19 | VARCHAR |
| 941 | P64_19_1 | VARCHAR |
| 942 | P64_18 | VARCHAR |
| 943 | P64_18_1 | VARCHAR |
| 944 | P64_18_O | VARCHAR |
| 945 | VFI_P66 | BIGINT |
| 946 | P66_1 | BIGINT |
| 947 | P66_1_1 | VARCHAR |
| 948 | P66_2 | BIGINT |
| 949 | P66_2_1 | VARCHAR |
| 950 | P66_3 | BIGINT |
| 951 | P66_3_1 | VARCHAR |
| 952 | P66_4 | BIGINT |
| 953 | P66_4_1 | VARCHAR |
| 954 | P66_5 | BIGINT |
| 955 | P66_5_1 | VARCHAR |
| 956 | P66_6 | BIGINT |
| 957 | P66_6_1 | VARCHAR |
| 958 | P66_7 | BIGINT |
| 959 | P66_7_1 | VARCHAR |
| 960 | P66_8 | BIGINT |
| 961 | P66_8_1 | VARCHAR |
| 962 | P66_9 | BIGINT |
| 963 | P66_9_1 | VARCHAR |
| 964 | P66_10 | BIGINT |
| 965 | P66_10_1 | VARCHAR |
| 966 | VFI_P67 | BIGINT |
| 967 | P67_1 | BIGINT |
| 968 | P67_2 | BIGINT |
| 969 | P67_3 | BIGINT |
| 970 | P67_4 | BIGINT |
| 971 | P67_5 | BIGINT |
| 972 | P67_6 | BIGINT |
| 973 | P67_7 | BIGINT |
| 974 | P67_8 | BIGINT |
| 975 | P67_9 | BIGINT |
| 976 | P67_10 | BIGINT |
| 977 | P67_13 | BIGINT |
| 978 | P67_14 | BIGINT |
| 979 | P67_11 | BIGINT |
| 980 | P67_11_O | VARCHAR |
| 981 | P67_12 | BIGINT |
| 982 | VFI_P68 | BIGINT |
| 983 | P68_1 | BIGINT |
| 984 | P68_2 | BIGINT |
| 985 | P68_3 | BIGINT |
| 986 | P68_4 | BIGINT |
| 987 | P68_5 | BIGINT |
| 988 | P68_6 | BIGINT |
| 989 | P68_7 | BIGINT |
| 990 | P68_10 | BIGINT |
| 991 | P68_13 | BIGINT |
| 992 | P68_12 | BIGINT |
| 993 | P68_8 | BIGINT |
| 994 | P68_8_O | VARCHAR |
| 995 | P68_9 | BIGINT |
| 996 | VFI_P69 | BIGINT |
| 997 | P69_1 | BIGINT |
| 998 | P69_1_T | VARCHAR |
| 999 | P69_1_M | VARCHAR |
| 1000 | P69_1_H | VARCHAR |
| 1001 | P69_2 | BIGINT |
| 1002 | P69_2_T | VARCHAR |
| 1003 | P69_2_M | VARCHAR |
| 1004 | P69_2_H | VARCHAR |
| 1005 | VFI_P70 | BIGINT |
| 1006 | P70_1 | BIGINT |
| 1007 | P70A_1_1 | VARCHAR |
| 1008 | P70A_1_2 | VARCHAR |
| 1009 | P70A_1_3 | VARCHAR |
| 1010 | P70A_1_4 | VARCHAR |
| 1011 | P70_2 | BIGINT |
| 1012 | P70A_2_1 | VARCHAR |
| 1013 | P70A_2_2 | VARCHAR |
| 1014 | P70A_2_3 | VARCHAR |
| 1015 | P70_3 | BIGINT |
| 1016 | P70A_3_1 | VARCHAR |
| 1017 | P70A_3_2 | VARCHAR |
| 1018 | P70A_3_3 | VARCHAR |
| 1019 | P70_4 | BIGINT |
| 1020 | P70A_4_1 | VARCHAR |
| 1021 | P70A_4_2 | VARCHAR |
| 1022 | P70A_4_3 | VARCHAR |
| 1023 | P70_5 | BIGINT |
| 1024 | P70A_5_1 | VARCHAR |
| 1025 | P70A_5_2 | VARCHAR |
| 1026 | P70A_5_3 | VARCHAR |
| 1027 | P70A_5_O | VARCHAR |
| 1028 | P70_6 | BIGINT |
| 1029 | P70A_6_1 | VARCHAR |
| 1030 | P70A_6_2 | VARCHAR |
| 1031 | P70A_6_3 | VARCHAR |
| 1032 | P70_7 | BIGINT |
| 1033 | P70A_7_1 | VARCHAR |
| 1034 | P70A_7_2 | VARCHAR |
| 1035 | P70A_7_3 | VARCHAR |
| 1036 | P70A_7_4 | VARCHAR |
| 1037 | P70_8 | BIGINT |
| 1038 | P70A_8_1 | VARCHAR |
| 1039 | P70A_8_2 | VARCHAR |
| 1040 | P70A_8_3 | VARCHAR |
| 1041 | P70A_8_O | VARCHAR |
| 1042 | P70_9 | BIGINT |
| 1043 | P70A_9_1 | VARCHAR |
| 1044 | P70A_9_2 | VARCHAR |
| 1045 | P70A_9_3 | VARCHAR |
| 1046 | P70_10 | BIGINT |
| 1047 | P70A_10_1 | VARCHAR |
| 1048 | P70A_10_2 | VARCHAR |
| 1049 | P70A_10_3 | VARCHAR |
| 1050 | P70_11 | BIGINT |
| 1051 | P70A_11_1 | VARCHAR |
| 1052 | P70A_11_2 | VARCHAR |
| 1053 | P70A_11_3 | VARCHAR |
| 1054 | P70A_11_O | VARCHAR |
| 1055 | P70_12 | BIGINT |
| 1056 | P70A_12_1 | VARCHAR |
| 1057 | P70_13 | BIGINT |
| 1058 | P70A_13_1 | VARCHAR |
| 1059 | P70_14 | BIGINT |
| 1060 | P70A_14_1 | VARCHAR |
| 1061 | P70_15 | BIGINT |
| 1062 | P70A_15_1 | VARCHAR |
| 1063 | P70_16 | BIGINT |
| 1064 | P70A_16_1 | VARCHAR |
| 1065 | P70A_16_O | VARCHAR |
| 1066 | VFI_P71 | BIGINT |
| 1067 | P71_1 | BIGINT |
| 1068 | P71A_1 | VARCHAR |
| 1069 | P71_2 | BIGINT |
| 1070 | P71A_2 | VARCHAR |
| 1071 | P71_3 | BIGINT |
| 1072 | P71A_3 | VARCHAR |
| 1073 | P71_4 | BIGINT |
| 1074 | P71A_4 | VARCHAR |
| 1075 | P71_5 | BIGINT |
| 1076 | P71A_5 | VARCHAR |
| 1077 | P71_6 | BIGINT |
| 1078 | P71A_6 | VARCHAR |
| 1079 | P71_7 | BIGINT |
| 1080 | P71A_7 | VARCHAR |
| 1081 | P71_8 | BIGINT |
| 1082 | P71A_8 | VARCHAR |
| 1083 | P71_9 | BIGINT |
| 1084 | P71A_9 | VARCHAR |
| 1085 | P71_10 | BIGINT |
| 1086 | P71A_10 | VARCHAR |
| 1087 | P71_11 | BIGINT |
| 1088 | P71A_11 | VARCHAR |
| 1089 | P71_12 | BIGINT |
| 1090 | P71A_12 | VARCHAR |
| 1091 | P71A_12_O | VARCHAR |
| 1092 | VFI_P72A_1 | BIGINT |
| 1093 | P72A_1 | BIGINT |
| 1094 | VFI_P72B | VARCHAR |
| 1095 | P72A_2_1 | VARCHAR |
| 1096 | P72B_1 | VARCHAR |
| 1097 | P72A_1_1 | VARCHAR |
| 1098 | VFI_P73_1 | VARCHAR |
| 1099 | P73_1_1 | VARCHAR |
| 1100 | P73_2_1 | VARCHAR |
| 1101 | P73_3_1 | VARCHAR |
| 1102 | P73_4_1 | VARCHAR |
| 1103 | P73_4_O_1 | VARCHAR |
| 1104 | VFI_P74_1 | VARCHAR |
| 1105 | P74_1 | VARCHAR |
| 1106 | VFI_P75 | BIGINT |
| 1107 | P75 | BIGINT |
| 1108 | VFI_P76 | VARCHAR |
| 1109 | P76_1 | VARCHAR |
| 1110 | P76A_1 | VARCHAR |
| 1111 | P76_2 | VARCHAR |
| 1112 | P76A_2 | VARCHAR |
| 1113 | P76A_2_1 | VARCHAR |
| 1114 | P76_3 | VARCHAR |
| 1115 | P76A_3 | VARCHAR |
| 1116 | P76_4 | VARCHAR |
| 1117 | P76A_4 | VARCHAR |
| 1118 | P76_5_1 | VARCHAR |
| 1119 | P76_6 | VARCHAR |
| 1120 | P76_8 | VARCHAR |
| 1121 | P76_7 | VARCHAR |
| 1122 | VFI_P77 | VARCHAR |
| 1123 | P77_1 | VARCHAR |
| 1124 | P77_2 | VARCHAR |
| 1125 | P77_3 | VARCHAR |
| 1126 | P77_4 | VARCHAR |
| 1127 | VFI_P78 | VARCHAR |
| 1128 | P78_1 | VARCHAR |
| 1129 | P78_2 | VARCHAR |
| 1130 | P78_3 | VARCHAR |
| 1131 | P78_4 | VARCHAR |
| 1132 | P78_4_O | VARCHAR |
| 1133 | P78_5 | VARCHAR |
| 1134 | VFI_P79 | BIGINT |
| 1135 | P79_1 | BIGINT |
| 1136 | P79A_1_1 | VARCHAR |
| 1137 | P79A_1_2 | VARCHAR |
| 1138 | P79_2 | BIGINT |
| 1139 | P79A_2_1 | VARCHAR |
| 1140 | P79A_2_2 | VARCHAR |
| 1141 | P79_3 | BIGINT |
| 1142 | P79A_3_1 | VARCHAR |
| 1143 | P79A_3_2 | VARCHAR |
| 1144 | P79_4 | BIGINT |
| 1145 | P79A_4_1 | VARCHAR |
| 1146 | P79A_4_2 | VARCHAR |
| 1147 | P79_6 | BIGINT |
| 1148 | P79A_6_1 | VARCHAR |
| 1149 | P79A_6_2 | VARCHAR |
| 1150 | P79_5 | BIGINT |
| 1151 | P79A_5_1 | VARCHAR |
| 1152 | P79A_5_2 | VARCHAR |
| 1153 | P79A_5_O | VARCHAR |
| 1154 | VFI_P80 | BIGINT |
| 1155 | P80_1 | BIGINT |
| 1156 | P80_2 | BIGINT |
| 1157 | P80_3 | BIGINT |
| 1158 | P80_4 | BIGINT |
| 1159 | P80_5 | BIGINT |
| 1160 | P80_6 | BIGINT |
| 1161 | P80_7 | BIGINT |
| 1162 | P80_8 | BIGINT |
| 1163 | P80_9 | BIGINT |
| 1164 | P80_9_O | VARCHAR |
| 1165 | P80_10 | BIGINT |
| 1166 | VFI_P84A | BIGINT |
| 1167 | P84A | BIGINT |
| 1168 | P84A_1A | VARCHAR |
| 1169 | VFI_P85 | BIGINT |
| 1170 | P85_1 | BIGINT |
| 1171 | VFI_P86 | VARCHAR |
| 1172 | P86_1 | VARCHAR |
| 1173 | VFI_P87 | VARCHAR |
| 1174 | P87_1 | VARCHAR |
| 1175 | P87_2 | VARCHAR |
| 1176 | P87_3 | VARCHAR |
| 1177 | P87_4 | VARCHAR |
| 1178 | P87_5 | VARCHAR |
| 1179 | P87_6 | VARCHAR |
| 1180 | P87_6_O | VARCHAR |
| 1181 | VFI_P87A | BIGINT |
| 1182 | P87A | BIGINT |
| 1183 | P87A_1A | VARCHAR |
| 1184 | VFI_P88 | BIGINT |
| 1185 | P88 | BIGINT |
| 1186 | P88_1 | VARCHAR |
| 1187 | P88_2 | VARCHAR |
| 1188 | P88_3 | VARCHAR |
| 1189 | P88_4 | VARCHAR |
| 1190 | P88_5 | VARCHAR |
| 1191 | P88_6 | VARCHAR |
| 1192 | P88_7 | VARCHAR |
| 1193 | P88_8 | VARCHAR |
| 1194 | P88_8_O | VARCHAR |
| 1195 | P88_9 | VARCHAR |
| 1196 | VFI_P89 | BIGINT |
| 1197 | P89 | BIGINT |
| 1198 | P89_1 | VARCHAR |
| 1199 | P89_2 | VARCHAR |
| 1200 | P89_3 | VARCHAR |
| 1201 | P89_4 | VARCHAR |
| 1202 | P89_5 | VARCHAR |
| 1203 | P89_5_O | VARCHAR |
| 1204 | P89_6 | VARCHAR |
| 1205 | VFI_P90 | VARCHAR |
| 1206 | P90_1 | VARCHAR |
| 1207 | P90_2 | VARCHAR |
| 1208 | P90A_2 | VARCHAR |
| 1209 | P90_3 | VARCHAR |
| 1210 | P90_4 | VARCHAR |
| 1211 | P90_5 | VARCHAR |
| 1212 | P90_6 | VARCHAR |
| 1213 | P90_6_O | VARCHAR |
| 1214 | P90_7 | VARCHAR |
| 1215 | VFI_P94 | BIGINT |
| 1216 | P94_1 | BIGINT |
| 1217 | P94_2 | BIGINT |
| 1218 | P94_3 | BIGINT |
| 1219 | P94_4 | BIGINT |
| 1220 | P94_5 | BIGINT |
| 1221 | P94_6 | BIGINT |
| 1222 | P94_9 | BIGINT |
| 1223 | P94_7 | BIGINT |
| 1224 | P94_7_O | VARCHAR |
| 1225 | P94_8 | BIGINT |
| 1226 | VFI_P95 | BIGINT |
| 1227 | P95_1 | BIGINT |
| 1228 | P95_2 | BIGINT |
| 1229 | P95_3 | BIGINT |
| 1230 | P95_4 | BIGINT |
| 1231 | P95_7 | BIGINT |
| 1232 | P95_5 | BIGINT |
| 1233 | P95_5_O | VARCHAR |
| 1234 | P95_6 | BIGINT |
| 1235 | VFI_P96 | BIGINT |
| 1236 | P96 | BIGINT |
| 1237 | VFI_P97 | BIGINT |
| 1238 | P97_1 | BIGINT |
| 1239 | P97_2 | BIGINT |
| 1240 | P97_3 | BIGINT |
| 1241 | P97_4 | BIGINT |
| 1242 | P97_5 | BIGINT |
| 1243 | P97_6 | BIGINT |
| 1244 | P97_7 | BIGINT |
| 1245 | P97_8 | BIGINT |
| 1246 | P97_9 | BIGINT |
| 1247 | P97_9_O | VARCHAR |
| 1248 | P97_10 | BIGINT |
| 1249 | VFI_P98 | BIGINT |
| 1250 | P98_1 | BIGINT |
| 1251 | P98_2 | BIGINT |
| 1252 | P98_3 | BIGINT |
| 1253 | P98_4 | BIGINT |
| 1254 | P98_5 | BIGINT |
| 1255 | P98_6 | BIGINT |
| 1256 | P98_7 | BIGINT |
| 1257 | P98_8 | BIGINT |
| 1258 | P98_9 | BIGINT |
| 1259 | P98_10 | BIGINT |
| 1260 | P98_10_O | VARCHAR |
| 1261 | P98_11 | BIGINT |
| 1262 | VFI_P99 | BIGINT |
| 1263 | P99_1 | BIGINT |
| 1264 | P99_2 | BIGINT |
| 1265 | P99_3 | BIGINT |
| 1266 | P99_4 | BIGINT |
| 1267 | P99_5 | BIGINT |
| 1268 | P99_6 | BIGINT |
| 1269 | P99_7 | BIGINT |
| 1270 | P99_8 | BIGINT |
| 1271 | P99_9 | BIGINT |
| 1272 | P99_10 | BIGINT |
| 1273 | P99_10_O | VARCHAR |
| 1274 | P99_11 | BIGINT |
| 1275 | VFI_P100 | BIGINT |
| 1276 | P100_1 | BIGINT |
| 1277 | P100_2 | BIGINT |
| 1278 | P100_3 | BIGINT |
| 1279 | P100_4 | BIGINT |
| 1280 | P100_5 | BIGINT |
| 1281 | P100_6 | BIGINT |
| 1282 | P100_7 | BIGINT |
| 1283 | P100_8 | BIGINT |
| 1284 | P100_9 | BIGINT |
| 1285 | P100_10 | BIGINT |
| 1286 | P100_11 | BIGINT |
| 1287 | P100_11_O | VARCHAR |
| 1288 | P100_12 | BIGINT |
| 1289 | VFI_P101 | BIGINT |
| 1290 | P101_1 | BIGINT |
| 1291 | P101_2 | BIGINT |
| 1292 | P101_3 | BIGINT |
| 1293 | P101_4 | BIGINT |
| 1294 | P101_5 | BIGINT |
| 1295 | P101_5_O | VARCHAR |
| 1296 | P101_6 | BIGINT |
| 1297 | VFI_P102 | BIGINT |
| 1298 | P102 | BIGINT |
| 1299 | P102_1_T | VARCHAR |
| 1300 | P102_1_M | VARCHAR |
| 1301 | P102_1_H | VARCHAR |
| 1302 | P102_2 | VARCHAR |
| 1303 | VFI_C96 | BIGINT |
| 1304 | C96 | VARCHAR |
| 1305 | C96_1 | VARCHAR |
| 1306 | C96_1_1 | VARCHAR |
| 1307 | C96_1_1_1 | VARCHAR |
| 1308 | C96_1_1_2 | VARCHAR |
| 1309 | C96_1_1_3 | VARCHAR |
| 1310 | C96_1_1_4 | VARCHAR |
| 1311 | C96_1_1_5 | VARCHAR |
| 1312 | C96_1_1_6 | VARCHAR |
| 1313 | C96_1_1_7 | VARCHAR |
| 1314 | C96_1_1_8 | VARCHAR |
| 1315 | C96_1_2 | VARCHAR |
| 1316 | C96_1_2_1 | VARCHAR |
| 1317 | C96_1_2_2 | VARCHAR |
| 1318 | C96_1_2_3 | VARCHAR |
| 1319 | C96_1_2_4 | VARCHAR |
| 1320 | C96_1_2_5 | VARCHAR |
| 1321 | C96_1_2_6 | VARCHAR |
| 1322 | C96_1_2_7 | VARCHAR |
| 1323 | C96_1_2_8 | VARCHAR |
| 1324 | C96_1_2_9 | VARCHAR |
| 1325 | C96_1_2_10 | VARCHAR |
| 1326 | C96_1_2_11 | VARCHAR |
| 1327 | C96_1_2_12 | VARCHAR |
| 1328 | C96_1_2_13 | VARCHAR |
| 1329 | C96_1_2_14 | VARCHAR |
| 1330 | C96_1_2_15 | VARCHAR |
| 1331 | C96_1_2_16 | VARCHAR |
| 1332 | C96_1_2_17 | VARCHAR |
| 1333 | C96_1_2_18 | VARCHAR |
| 1334 | C96_1_2_19 | VARCHAR |
| 1335 | C96_1_3 | VARCHAR |
| 1336 | C96_1_3_1 | VARCHAR |
| 1337 | C96_1_3_2 | VARCHAR |
| 1338 | C96_1_4 | VARCHAR |
| 1339 | C96_1_5 | VARCHAR |
| 1340 | C96_2 | VARCHAR |
| 1341 | C96_2_1 | VARCHAR |
| 1342 | C96_2_2 | VARCHAR |
| 1343 | C96_3 | VARCHAR |
| 1344 | C96_3_1 | VARCHAR |
| 1345 | C96_3_1_1 | VARCHAR |
| 1346 | C96_3_1_2 | VARCHAR |
| 1347 | C96_3_1_3 | VARCHAR |
| 1348 | C96_3_1_4 | VARCHAR |
| 1349 | C96_3_1_5 | VARCHAR |
| 1350 | C96_3_1_6 | VARCHAR |
| 1351 | C96_3_1_7 | VARCHAR |
| 1352 | C96_3_2 | VARCHAR |
| 1353 | C96_3_2_1 | VARCHAR |
| 1354 | C96_3_2_2 | VARCHAR |
| 1355 | C96_3_3 | VARCHAR |
| 1356 | C96_3_4 | VARCHAR |
| 1357 | C96_3_5 | VARCHAR |
| 1358 | C96_4 | VARCHAR |
| 1359 | C96_4_1 | VARCHAR |
| 1360 | C96_4_2 | VARCHAR |
| 1361 | VFI_C97 | BIGINT |
| 1362 | C97 | VARCHAR |
| 1363 | C97_1 | VARCHAR |
| 1364 | C97_1_1 | VARCHAR |
| 1365 | C97_1_2 | VARCHAR |
| 1366 | C97_1_3 | VARCHAR |
| 1367 | C97_1_4 | VARCHAR |
| 1368 | C97_1_5 | VARCHAR |
| 1369 | C97_2 | VARCHAR |
| 1370 | C97_2_2 | VARCHAR |
| 1371 | C97_2_2_1 | VARCHAR |
| 1372 | C97_2_2_2 | VARCHAR |
| 1373 | C97_2_2_3 | VARCHAR |
| 1374 | C97_2_2_3_1 | VARCHAR |
| 1375 | C97_2_2_3_2 | VARCHAR |
| 1376 | C97_2_2_3_3 | VARCHAR |
| 1377 | C97_2_2_3_4 | VARCHAR |
| 1378 | C97_2_2_3_5 | VARCHAR |
| 1379 | C97_2_2_3_6 | VARCHAR |
| 1380 | C97_2_2_3_7 | VARCHAR |
| 1381 | C97_2_2_3_8 | VARCHAR |
| 1382 | C97_2_2_3_9 | VARCHAR |
| 1383 | C97_2_2_3_10 | VARCHAR |
| 1384 | C97_2_2_3_11 | VARCHAR |
| 1385 | C97_2_2_4 | VARCHAR |
| 1386 | C97_2_3 | VARCHAR |
| 1387 | C97_2_4 | VARCHAR |
| 1388 | C97_3 | VARCHAR |

</details>

#### `Base_RENAMU_2022_f.csv`
- **Registros:** 1,874 | UBIGEOs únicos: 1,874 | Columnas: 1368 | Año(s): `['2022']` | UBIGEO 6 dígitos: 1,874 (min_len=6, max_len=6, nulos=0)

**3 filas de muestra (primeras 12 columnas):**

```json
[
  {
    "Año": "2022",
    "idmunici": "140309",
    "ccdd": "14",
    "ccpp": "03",
    "ccdi": "09",
    "Ubigeo": "140309",
    "Departamento": "LAMBAYEQUE",
    "Provincia": "LAMBAYEQUE",
    "Distrito": "PACORA",
    "Tipomuni": "2",
    "VFI": "1",
    "P04_1": "3"
  },
  {
    "Año": "2022",
    "idmunici": "140310",
    "ccdd": "14",
    "ccpp": "03",
    "ccdi": "10",
    "Ubigeo": "140310",
    "Departamento": "LAMBAYEQUE",
    "Provincia": "LAMBAYEQUE",
    "Distrito": "SALAS",
    "Tipomuni": "2",
    "VFI": "1",
    "P04_1": "3"
  },
  {
    "Año": "2022",
    "idmunici": "140311",
    "ccdd": "14",
    "ccpp": "03",
    "ccdi": "11",
    "Ubigeo": "140311",
    "Departamento": "LAMBAYEQUE",
    "Provincia": "LAMBAYEQUE",
    "Distrito": "SAN JOSE",
    "Tipomuni": "2",
    "VFI": "1",
    "P04_1": "3"
  }
]
```

<details>
<summary>Listado completo de las 1368 variables recibidas en Base_RENAMU_2022_f.csv</summary>

| # | Columna | Tipo inferido (DuckDB) |
| --- | --- | --- |
| 1 | Año | BIGINT |
| 2 | idmunici | VARCHAR |
| 3 | ccdd | VARCHAR |
| 4 | ccpp | VARCHAR |
| 5 | ccdi | VARCHAR |
| 6 | Ubigeo | VARCHAR |
| 7 | Departamento | VARCHAR |
| 8 | Provincia | VARCHAR |
| 9 | Distrito | VARCHAR |
| 10 | Tipomuni | BIGINT |
| 11 | VFI | BIGINT |
| 12 | P04_1 | BIGINT |
| 13 | P04_2 | VARCHAR |
| 14 | P04_3 | VARCHAR |
| 15 | P04_4 | VARCHAR |
| 16 | P04_5 | VARCHAR |
| 17 | P04_6 | DOUBLE |
| 18 | P05_CC | VARCHAR |
| 19 | P05_1 | VARCHAR |
| 20 | P05_2 | VARCHAR |
| 21 | P05_3 | VARCHAR |
| 22 | P06_CC | VARCHAR |
| 23 | P06 | VARCHAR |
| 24 | P07 | VARCHAR |
| 25 | P08 | VARCHAR |
| 26 | P09 | VARCHAR |
| 27 | P10_1 | VARCHAR |
| 28 | P10_2 | VARCHAR |
| 29 | P10_3 | VARCHAR |
| 30 | P10_4 | BIGINT |
| 31 | VFI_P11A | BIGINT |
| 32 | P11A_1 | BIGINT |
| 33 | P11A_1_1 | VARCHAR |
| 34 | P11A_1_2 | VARCHAR |
| 35 | P11A_2 | BIGINT |
| 36 | P11A_2_1 | VARCHAR |
| 37 | P11A_2_2 | VARCHAR |
| 38 | P11A_3 | BIGINT |
| 39 | P11A_3_1 | VARCHAR |
| 40 | P11A_3_2 | VARCHAR |
| 41 | P11A_4 | BIGINT |
| 42 | P11A_4_1 | VARCHAR |
| 43 | P11A_4_2 | VARCHAR |
| 44 | P11A_5 | BIGINT |
| 45 | P11A_5_1 | VARCHAR |
| 46 | P11A_5_2 | VARCHAR |
| 47 | P11A_6 | BIGINT |
| 48 | P11A_6_1 | VARCHAR |
| 49 | P11A_6_2 | VARCHAR |
| 50 | P11A_7 | BIGINT |
| 51 | P11A_7_1 | VARCHAR |
| 52 | P11A_7_2 | VARCHAR |
| 53 | P11A_8 | BIGINT |
| 54 | P11A_8_1 | VARCHAR |
| 55 | P11A_8_2 | VARCHAR |
| 56 | P11A_9 | BIGINT |
| 57 | P11A_9_1 | VARCHAR |
| 58 | P11A_9_2 | VARCHAR |
| 59 | P11A_10 | BIGINT |
| 60 | P11A_10_1 | VARCHAR |
| 61 | P11A_10_2 | VARCHAR |
| 62 | P11A_10_O | VARCHAR |
| 63 | VFI_P11B | BIGINT |
| 64 | P11B_11 | BIGINT |
| 65 | P11B_11_1 | VARCHAR |
| 66 | P11B_11_2 | VARCHAR |
| 67 | P11B_12 | BIGINT |
| 68 | P11B_12_1 | VARCHAR |
| 69 | P11B_12_2 | VARCHAR |
| 70 | P11B_13 | BIGINT |
| 71 | P11B_13_1 | VARCHAR |
| 72 | P11B_13_2 | VARCHAR |
| 73 | P11B_14 | BIGINT |
| 74 | P11B_14_1 | VARCHAR |
| 75 | P11B_14_2 | VARCHAR |
| 76 | P11B_15 | BIGINT |
| 77 | P11B_15_1 | VARCHAR |
| 78 | P11B_15_2 | VARCHAR |
| 79 | P11B_16 | BIGINT |
| 80 | P11B_16_1 | VARCHAR |
| 81 | P11B_16_2 | VARCHAR |
| 82 | P11B_17 | BIGINT |
| 83 | P11B_17_1 | VARCHAR |
| 84 | P11B_17_2 | VARCHAR |
| 85 | P11B_18 | BIGINT |
| 86 | P11B_18_1 | VARCHAR |
| 87 | P11B_18_2 | VARCHAR |
| 88 | P11B_18_O | VARCHAR |
| 89 | VFI_P12 | BIGINT |
| 90 | P12_1 | BIGINT |
| 91 | P12A_1 | VARCHAR |
| 92 | P12_2 | BIGINT |
| 93 | P12A_2 | VARCHAR |
| 94 | VFI_P13 | BIGINT |
| 95 | P13_1 | BIGINT |
| 96 | P13A_1 | VARCHAR |
| 97 | P13_2 | BIGINT |
| 98 | P13A_2 | VARCHAR |
| 99 | P13_3 | BIGINT |
| 100 | P13A_3 | VARCHAR |
| 101 | P13_4 | BIGINT |
| 102 | P13A_4 | VARCHAR |
| 103 | P13_5 | BIGINT |
| 104 | P13A_5 | VARCHAR |
| 105 | P13_6 | BIGINT |
| 106 | P13A_6 | VARCHAR |
| 107 | P13_7 | BIGINT |
| 108 | P13A_7 | VARCHAR |
| 109 | P13_8 | BIGINT |
| 110 | P13A_8 | VARCHAR |
| 111 | P13_9 | BIGINT |
| 112 | P13A_9 | VARCHAR |
| 113 | P13A_9_O | VARCHAR |
| 114 | VFI_P14 | BIGINT |
| 115 | P14 | BIGINT |
| 116 | P14A_1 | VARCHAR |
| 117 | P14A_2 | VARCHAR |
| 118 | VFI_P15 | BIGINT |
| 119 | P15_1 | BIGINT |
| 120 | P15A_1 | VARCHAR |
| 121 | P15_2 | BIGINT |
| 122 | P15A_2 | VARCHAR |
| 123 | P15_3 | BIGINT |
| 124 | P15A_3 | VARCHAR |
| 125 | P15_4 | BIGINT |
| 126 | P15A_4 | VARCHAR |
| 127 | P15_5 | BIGINT |
| 128 | P15A_5 | VARCHAR |
| 129 | P15_6 | BIGINT |
| 130 | P15A_6 | VARCHAR |
| 131 | P15A_6_O | VARCHAR |
| 132 | VFI_P16 | BIGINT |
| 133 | P16_1 | BIGINT |
| 134 | P16_2 | BIGINT |
| 135 | P16_3 | BIGINT |
| 136 | P16_4 | BIGINT |
| 137 | P16_5 | BIGINT |
| 138 | P16_6 | BIGINT |
| 139 | P16_7 | BIGINT |
| 140 | P16_8 | BIGINT |
| 141 | P16_9 | BIGINT |
| 142 | P16_9_O | VARCHAR |
| 143 | VFI_P17 | BIGINT |
| 144 | P17_1 | BIGINT |
| 145 | P17_2 | BIGINT |
| 146 | P17_3 | BIGINT |
| 147 | P17_4 | BIGINT |
| 148 | P17_5 | BIGINT |
| 149 | P17_6 | BIGINT |
| 150 | P17_7 | BIGINT |
| 151 | P17_8 | BIGINT |
| 152 | P17_9 | BIGINT |
| 153 | P17_10 | BIGINT |
| 154 | P17_11 | BIGINT |
| 155 | P17_12 | BIGINT |
| 156 | P17_13 | BIGINT |
| 157 | P17_13_O | VARCHAR |
| 158 | P17_14 | BIGINT |
| 159 | VFI_P18 | BIGINT |
| 160 | P18 | BIGINT |
| 161 | P18_Portal | VARCHAR |
| 162 | VFI_P19 | BIGINT |
| 163 | P19D_T | BIGINT |
| 164 | P19D_NM | BIGINT |
| 165 | P19D_NH | BIGINT |
| 166 | P19D_CM | BIGINT |
| 167 | P19D_CH | BIGINT |
| 168 | P19D_LM | BIGINT |
| 169 | P19D_LH | BIGINT |
| 170 | P19D_VM | BIGINT |
| 171 | P19D_VH | BIGINT |
| 172 | P19_1_T | BIGINT |
| 173 | P19_1_NM | BIGINT |
| 174 | P19_1_NH | BIGINT |
| 175 | P19_1_CM | BIGINT |
| 176 | P19_1_CH | BIGINT |
| 177 | P19_1_LM | BIGINT |
| 178 | P19_1_LH | BIGINT |
| 179 | P19_1_VM | BIGINT |
| 180 | P19_1_VH | BIGINT |
| 181 | P19_2_T | BIGINT |
| 182 | P19_2_NM | BIGINT |
| 183 | P19_2_NH | BIGINT |
| 184 | P19_2_CM | BIGINT |
| 185 | P19_2_CH | BIGINT |
| 186 | P19_2_LM | BIGINT |
| 187 | P19_2_LH | BIGINT |
| 188 | P19_2_VM | BIGINT |
| 189 | P19_2_VH | BIGINT |
| 190 | P19_3_T | BIGINT |
| 191 | P19_3_NM | BIGINT |
| 192 | P19_3_NH | BIGINT |
| 193 | P19_3_CM | BIGINT |
| 194 | P19_3_CH | BIGINT |
| 195 | P19_3_LM | BIGINT |
| 196 | P19_3_LH | BIGINT |
| 197 | P19_3_VM | BIGINT |
| 198 | P19_3_VH | BIGINT |
| 199 | P19_4_T | BIGINT |
| 200 | P19_4_NM | BIGINT |
| 201 | P19_4_NH | BIGINT |
| 202 | P19_4_CM | BIGINT |
| 203 | P19_4_CH | BIGINT |
| 204 | P19_4_LM | BIGINT |
| 205 | P19_4_LH | BIGINT |
| 206 | P19_4_VM | BIGINT |
| 207 | P19_4_VH | BIGINT |
| 208 | P19_5_T | BIGINT |
| 209 | P19_5_NM | BIGINT |
| 210 | P19_5_NH | BIGINT |
| 211 | P19_5_CM | BIGINT |
| 212 | P19_5_CH | BIGINT |
| 213 | P19_5_LM | BIGINT |
| 214 | P19_5_LH | BIGINT |
| 215 | P19_5_VM | BIGINT |
| 216 | P19_5_VH | BIGINT |
| 217 | P19_6_T | BIGINT |
| 218 | P19_6_NM | BIGINT |
| 219 | P19_6_NH | BIGINT |
| 220 | P19_6_CM | BIGINT |
| 221 | P19_6_CH | BIGINT |
| 222 | P19_6_LM | BIGINT |
| 223 | P19_6_LH | BIGINT |
| 224 | P19_6_VM | BIGINT |
| 225 | P19_6_VH | BIGINT |
| 226 | P19_7_T | BIGINT |
| 227 | P19_7_NM | BIGINT |
| 228 | P19_7_NH | BIGINT |
| 229 | P19_7_CM | BIGINT |
| 230 | P19_7_CH | BIGINT |
| 231 | P19_7_LM | BIGINT |
| 232 | P19_7_LH | BIGINT |
| 233 | P19_7_VM | BIGINT |
| 234 | P19_7_VH | BIGINT |
| 235 | P19M_T | BIGINT |
| 236 | P19M_NM | BIGINT |
| 237 | P19M_NH | BIGINT |
| 238 | P19M_CM | BIGINT |
| 239 | P19M_CH | BIGINT |
| 240 | P19M_LM | BIGINT |
| 241 | P19M_LH | BIGINT |
| 242 | P19M_VM | BIGINT |
| 243 | P19M_VH | BIGINT |
| 244 | VFI_P19A | BIGINT |
| 245 | P19A | BIGINT |
| 246 | P19A_1_T | VARCHAR |
| 247 | P19A_1_M | VARCHAR |
| 248 | P19A_1_H | VARCHAR |
| 249 | P19A_2_T | VARCHAR |
| 250 | P19A_2_M | VARCHAR |
| 251 | P19A_2_H | VARCHAR |
| 252 | VFI_P20 | BIGINT |
| 253 | P20 | BIGINT |
| 254 | P20_1_T | VARCHAR |
| 255 | P20_1_M | VARCHAR |
| 256 | P20_1_H | VARCHAR |
| 257 | P20_2_T | VARCHAR |
| 258 | P20_2_M | VARCHAR |
| 259 | P20_2_H | VARCHAR |
| 260 | VFI_P21 | BIGINT |
| 261 | P21 | BIGINT |
| 262 | P21_1_T | VARCHAR |
| 263 | P21_1_M | VARCHAR |
| 264 | P21_1_H | VARCHAR |
| 265 | P21_1_T_20 | VARCHAR |
| 266 | P21_1_M_20 | VARCHAR |
| 267 | P21_1_H_20 | VARCHAR |
| 268 | P21_2_T | VARCHAR |
| 269 | P21_2_M | VARCHAR |
| 270 | P21_2_H | VARCHAR |
| 271 | P21_2_T_20 | VARCHAR |
| 272 | P21_2_M_20 | VARCHAR |
| 273 | P21_2_H_20 | VARCHAR |
| 274 | VFI_P22 | BIGINT |
| 275 | P22_AT1 | BIGINT |
| 276 | P22_AT2 | BIGINT |
| 277 | P22_AT3 | BIGINT |
| 278 | P22_AT4 | BIGINT |
| 279 | P22_AT5 | BIGINT |
| 280 | P22_AT6 | BIGINT |
| 281 | P22_AT7 | BIGINT |
| 282 | P22_AT8 | BIGINT |
| 283 | P22_AT9 | BIGINT |
| 284 | P22_AT10 | BIGINT |
| 285 | P22_AT11 | BIGINT |
| 286 | P22_AT12 | BIGINT |
| 287 | P22_AT13 | BIGINT |
| 288 | P22_AT14 | BIGINT |
| 289 | P22_AT15 | BIGINT |
| 290 | P22_AT16 | BIGINT |
| 291 | P22_AT17 | BIGINT |
| 292 | P22_AT18 | BIGINT |
| 293 | P22_AT19 | BIGINT |
| 294 | P22_AT20 | BIGINT |
| 295 | P22_AT21 | BIGINT |
| 296 | P22_AT22 | BIGINT |
| 297 | P22_AT23 | BIGINT |
| 298 | P22_AT24 | BIGINT |
| 299 | P22_AT24_O | VARCHAR |
| 300 | P22_C1 | BIGINT |
| 301 | P22_C2 | BIGINT |
| 302 | P22_C3 | BIGINT |
| 303 | P22_C4 | BIGINT |
| 304 | P22_C5 | BIGINT |
| 305 | P22_C6 | BIGINT |
| 306 | P22_C7 | BIGINT |
| 307 | P22_C8 | BIGINT |
| 308 | P22_C9 | BIGINT |
| 309 | P22_C10 | BIGINT |
| 310 | P22_C11 | BIGINT |
| 311 | P22_C12 | BIGINT |
| 312 | P22_C13 | BIGINT |
| 313 | P22_C14 | BIGINT |
| 314 | P22_C15 | BIGINT |
| 315 | P22_C16 | BIGINT |
| 316 | P22_C17 | BIGINT |
| 317 | P22_C18 | BIGINT |
| 318 | P22_C19 | BIGINT |
| 319 | P22_C20 | BIGINT |
| 320 | P22_C21 | BIGINT |
| 321 | P22_C22 | BIGINT |
| 322 | P22_C23 | BIGINT |
| 323 | P22_C24 | BIGINT |
| 324 | P22_C24_O | VARCHAR |
| 325 | VFI_P23 | BIGINT |
| 326 | P23_1 | BIGINT |
| 327 | P23_1_1 | VARCHAR |
| 328 | P23_1_2 | VARCHAR |
| 329 | P23_1_3 | VARCHAR |
| 330 | P23_1_4 | VARCHAR |
| 331 | P23_1_4_O | VARCHAR |
| 332 | P23_2 | BIGINT |
| 333 | P23_2_1 | VARCHAR |
| 334 | P23_2_2 | VARCHAR |
| 335 | P23_2_3 | VARCHAR |
| 336 | P23_2_4 | VARCHAR |
| 337 | P23_2_4_O | VARCHAR |
| 338 | P23_3 | BIGINT |
| 339 | P23_3_1 | VARCHAR |
| 340 | P23_3_2 | VARCHAR |
| 341 | P23_3_4 | VARCHAR |
| 342 | P23_3_4_O | VARCHAR |
| 343 | P23_4 | VARCHAR |
| 344 | P23_4_1 | VARCHAR |
| 345 | P23_4_2 | VARCHAR |
| 346 | P23_4_3 | VARCHAR |
| 347 | P23_4_4 | VARCHAR |
| 348 | P23_4_4_O | VARCHAR |
| 349 | P23_5 | BIGINT |
| 350 | P23_5_1 | VARCHAR |
| 351 | P23_5_2 | VARCHAR |
| 352 | P23_5_3 | VARCHAR |
| 353 | P23_5_4 | VARCHAR |
| 354 | P23_5_4_O | VARCHAR |
| 355 | P23_6 | BIGINT |
| 356 | P23_6_1 | VARCHAR |
| 357 | P23_6_2 | VARCHAR |
| 358 | P23_6_3 | VARCHAR |
| 359 | P23_6_4 | VARCHAR |
| 360 | P23_6_4_O | VARCHAR |
| 361 | P23_7 | BIGINT |
| 362 | P23_7_1 | VARCHAR |
| 363 | P23_7_2 | VARCHAR |
| 364 | P23_7_3 | VARCHAR |
| 365 | P23_7_4 | VARCHAR |
| 366 | P23_7_4_O | VARCHAR |
| 367 | P23_8 | BIGINT |
| 368 | P23_8_1 | VARCHAR |
| 369 | P23_8_2 | VARCHAR |
| 370 | P23_8_3 | VARCHAR |
| 371 | P23_8_4 | VARCHAR |
| 372 | P23_8_4_O | VARCHAR |
| 373 | P23_9 | BIGINT |
| 374 | P23_9_1 | VARCHAR |
| 375 | P23_9_2 | VARCHAR |
| 376 | P23_9_3 | VARCHAR |
| 377 | P23_9_4 | VARCHAR |
| 378 | P23_9_4_O | VARCHAR |
| 379 | P23_10 | BIGINT |
| 380 | P23_10_1 | VARCHAR |
| 381 | P23_10_2 | VARCHAR |
| 382 | P23_10_3 | VARCHAR |
| 383 | P23_10_4 | VARCHAR |
| 384 | P23_10_4_O | VARCHAR |
| 385 | P23_11 | BIGINT |
| 386 | P23_11_1 | VARCHAR |
| 387 | P23_11_2 | VARCHAR |
| 388 | P23_11_4 | VARCHAR |
| 389 | P23_11_4_O | VARCHAR |
| 390 | P23_12 | BIGINT |
| 391 | P23_12_1 | VARCHAR |
| 392 | P23_12_2 | VARCHAR |
| 393 | P23_12_4 | VARCHAR |
| 394 | P23_12_4_O | VARCHAR |
| 395 | P23_13 | BIGINT |
| 396 | P23_13_1 | VARCHAR |
| 397 | P23_13_2 | VARCHAR |
| 398 | P23_13_4 | VARCHAR |
| 399 | P23_13_4_O | VARCHAR |
| 400 | P23_15 | BIGINT |
| 401 | P23_15_1 | VARCHAR |
| 402 | P23_15_2 | VARCHAR |
| 403 | P23_15_4 | VARCHAR |
| 404 | P23_15_4_O | VARCHAR |
| 405 | P23_16 | BIGINT |
| 406 | P23_16_1 | VARCHAR |
| 407 | P23_16_2 | VARCHAR |
| 408 | P23_16_3 | VARCHAR |
| 409 | P23_16_4 | VARCHAR |
| 410 | P23_16_4_O | VARCHAR |
| 411 | P23_14 | VARCHAR |
| 412 | P23_14_1_O | VARCHAR |
| 413 | P23_14_1 | VARCHAR |
| 414 | P23_14_2 | VARCHAR |
| 415 | P23_14_3 | VARCHAR |
| 416 | VFI_P24 | BIGINT |
| 417 | P24 | BIGINT |
| 418 | P24_1_T | VARCHAR |
| 419 | P24_1_M | VARCHAR |
| 420 | P24_1_H | VARCHAR |
| 421 | P24_2_T | VARCHAR |
| 422 | P24_2_M | VARCHAR |
| 423 | P24_2_H | VARCHAR |
| 424 | P24_3_T | VARCHAR |
| 425 | P24_3_M | VARCHAR |
| 426 | P24_3_H | VARCHAR |
| 427 | P24_4_T | VARCHAR |
| 428 | P24_4_M | VARCHAR |
| 429 | P24_4_H | VARCHAR |
| 430 | VFI_P25 | VARCHAR |
| 431 | P25_1 | VARCHAR |
| 432 | P25_1_1 | VARCHAR |
| 433 | P25_2 | VARCHAR |
| 434 | P25_3 | VARCHAR |
| 435 | P25_4 | VARCHAR |
| 436 | P25_4_O | VARCHAR |
| 437 | P25_5 | VARCHAR |
| 438 | VFI_P26A | BIGINT |
| 439 | P26A | BIGINT |
| 440 | VFI_P26 | VARCHAR |
| 441 | P26 | VARCHAR |
| 442 | P26A_1 | VARCHAR |
| 443 | VFI_P27 | VARCHAR |
| 444 | P27 | VARCHAR |
| 445 | VFI_P28 | VARCHAR |
| 446 | P28_1 | VARCHAR |
| 447 | P28_2 | VARCHAR |
| 448 | P28_3 | VARCHAR |
| 449 | P28_4 | VARCHAR |
| 450 | P28_5 | VARCHAR |
| 451 | P28_5_O | VARCHAR |
| 452 | VFI_P29 | BIGINT |
| 453 | P29_1 | BIGINT |
| 454 | P29_1_1 | VARCHAR |
| 455 | P29_1_2 | VARCHAR |
| 456 | P29_1_3 | VARCHAR |
| 457 | P29_1_4 | VARCHAR |
| 458 | P29_1_5 | VARCHAR |
| 459 | P29_1_6 | VARCHAR |
| 460 | P29_2 | BIGINT |
| 461 | P29_2_1 | VARCHAR |
| 462 | P29_2_2 | VARCHAR |
| 463 | P29_2_3 | VARCHAR |
| 464 | P29_2_4 | VARCHAR |
| 465 | P29_2_5 | VARCHAR |
| 466 | P29_2_6 | VARCHAR |
| 467 | P29_3 | BIGINT |
| 468 | P29_3_1 | VARCHAR |
| 469 | P29_3_2 | VARCHAR |
| 470 | P29_3_3 | VARCHAR |
| 471 | P29_3_4 | VARCHAR |
| 472 | P29_3_5 | VARCHAR |
| 473 | P29_3_6 | VARCHAR |
| 474 | P29_4 | BIGINT |
| 475 | P29_4_1 | VARCHAR |
| 476 | P29_4_2 | VARCHAR |
| 477 | P29_4_3 | VARCHAR |
| 478 | P29_4_4 | VARCHAR |
| 479 | P29_4_5 | VARCHAR |
| 480 | P29_4_6 | VARCHAR |
| 481 | P29_5 | BIGINT |
| 482 | P29_5_1 | VARCHAR |
| 483 | P29_5_2 | VARCHAR |
| 484 | P29_5_3 | VARCHAR |
| 485 | P29_5_4 | VARCHAR |
| 486 | P29_5_5 | VARCHAR |
| 487 | P29_5_6 | VARCHAR |
| 488 | P29_6 | BIGINT |
| 489 | P29_6_1 | VARCHAR |
| 490 | P29_6_2 | VARCHAR |
| 491 | P29_6_3 | VARCHAR |
| 492 | P29_6_4 | VARCHAR |
| 493 | P29_6_5 | VARCHAR |
| 494 | P29_6_6 | VARCHAR |
| 495 | P29_7 | BIGINT |
| 496 | P29_7_1 | VARCHAR |
| 497 | P29_7_2 | VARCHAR |
| 498 | P29_7_3 | VARCHAR |
| 499 | P29_7_4 | VARCHAR |
| 500 | P29_7_5 | VARCHAR |
| 501 | P29_7_6 | VARCHAR |
| 502 | P29_8 | BIGINT |
| 503 | P29_8_1 | VARCHAR |
| 504 | P29_8_2 | VARCHAR |
| 505 | P29_8_3 | VARCHAR |
| 506 | P29_8_4 | VARCHAR |
| 507 | P29_8_5 | VARCHAR |
| 508 | P29_8_6 | VARCHAR |
| 509 | P29_9 | BIGINT |
| 510 | P29_9_1 | VARCHAR |
| 511 | P29_9_4 | VARCHAR |
| 512 | P29_9_5 | VARCHAR |
| 513 | P29_9_6 | VARCHAR |
| 514 | VFI_P30 | BIGINT |
| 515 | P30_1 | BIGINT |
| 516 | P30_2 | BIGINT |
| 517 | P30_3 | BIGINT |
| 518 | P30_4 | BIGINT |
| 519 | P30_5 | BIGINT |
| 520 | P30_7 | BIGINT |
| 521 | P30_8 | BIGINT |
| 522 | P30_6 | BIGINT |
| 523 | P30_6_O | VARCHAR |
| 524 | VFI_P31 | BIGINT |
| 525 | P31_1 | BIGINT |
| 526 | P31_2 | BIGINT |
| 527 | P31_3 | BIGINT |
| 528 | P31_4 | BIGINT |
| 529 | P31_5 | BIGINT |
| 530 | P31_5_O | VARCHAR |
| 531 | VFI_P32 | BIGINT |
| 532 | P32 | BIGINT |
| 533 | P32_1_T | VARCHAR |
| 534 | P32_1_M | VARCHAR |
| 535 | P32_1_H | VARCHAR |
| 536 | P32_2_T | VARCHAR |
| 537 | P32_2_M | VARCHAR |
| 538 | P32_2_H | VARCHAR |
| 539 | VFI_P33 | BIGINT |
| 540 | P33A | BIGINT |
| 541 | VFI_P34 | BIGINT |
| 542 | P34_1 | BIGINT |
| 543 | P34A_1 | VARCHAR |
| 544 | P34_2 | BIGINT |
| 545 | P34A_2 | VARCHAR |
| 546 | P34_3 | BIGINT |
| 547 | P34A_3 | VARCHAR |
| 548 | P34_4 | BIGINT |
| 549 | P34A_4 | VARCHAR |
| 550 | P34_5 | BIGINT |
| 551 | P34A_5 | VARCHAR |
| 552 | P34_6 | BIGINT |
| 553 | P34A_6 | VARCHAR |
| 554 | P34_7 | BIGINT |
| 555 | P34A_7 | VARCHAR |
| 556 | P34_8 | BIGINT |
| 557 | P34A_8 | VARCHAR |
| 558 | P34_9 | BIGINT |
| 559 | P34A_9 | VARCHAR |
| 560 | P34_10 | BIGINT |
| 561 | P34A_10 | VARCHAR |
| 562 | P34_11 | BIGINT |
| 563 | P34A_11 | VARCHAR |
| 564 | P34_12 | BIGINT |
| 565 | P34A_12 | VARCHAR |
| 566 | P34_13 | BIGINT |
| 567 | P34A_13 | VARCHAR |
| 568 | P34A_13_O | VARCHAR |
| 569 | P34_14 | BIGINT |
| 570 | P34A_14 | VARCHAR |
| 571 | P34_15 | BIGINT |
| 572 | P34A_15 | VARCHAR |
| 573 | P34_16 | BIGINT |
| 574 | P34A_16 | VARCHAR |
| 575 | P34A_16_O | VARCHAR |
| 576 | P34_17 | BIGINT |
| 577 | P34A_17 | VARCHAR |
| 578 | P34_18 | BIGINT |
| 579 | P34A_18 | VARCHAR |
| 580 | P34_19 | BIGINT |
| 581 | P34A_19 | VARCHAR |
| 582 | P34_20 | BIGINT |
| 583 | P34A_20 | VARCHAR |
| 584 | P34_21 | BIGINT |
| 585 | P34A_21 | VARCHAR |
| 586 | P34_22 | BIGINT |
| 587 | P34A_22 | VARCHAR |
| 588 | P34A_22_O | VARCHAR |
| 589 | P34_23 | BIGINT |
| 590 | P34A_23 | VARCHAR |
| 591 | P34_24 | BIGINT |
| 592 | P34A_24 | VARCHAR |
| 593 | P34_25 | BIGINT |
| 594 | P34A_25 | VARCHAR |
| 595 | P34_26 | BIGINT |
| 596 | P34A_26 | VARCHAR |
| 597 | P34_27 | BIGINT |
| 598 | P34A_27 | VARCHAR |
| 599 | P34_28 | BIGINT |
| 600 | P34A_28 | VARCHAR |
| 601 | P34_29 | BIGINT |
| 602 | P34A_29 | VARCHAR |
| 603 | P34_30 | BIGINT |
| 604 | P34A_30 | VARCHAR |
| 605 | P34_31 | BIGINT |
| 606 | P34A_31 | VARCHAR |
| 607 | P34A_31_O | VARCHAR |
| 608 | VFI_P35 | BIGINT |
| 609 | P35_1 | BIGINT |
| 610 | P35A_1 | VARCHAR |
| 611 | P35_2 | BIGINT |
| 612 | P35A_2 | VARCHAR |
| 613 | P35_3 | BIGINT |
| 614 | P35A_3 | VARCHAR |
| 615 | P35_4 | BIGINT |
| 616 | P35A_4 | VARCHAR |
| 617 | P35_5 | BIGINT |
| 618 | P35A_5 | VARCHAR |
| 619 | P35_6 | BIGINT |
| 620 | P35A_6 | VARCHAR |
| 621 | P35_7 | BIGINT |
| 622 | P35A_7 | VARCHAR |
| 623 | P35_8 | BIGINT |
| 624 | P35A_8 | VARCHAR |
| 625 | P35_9 | BIGINT |
| 626 | P35A_9 | VARCHAR |
| 627 | P35_10 | BIGINT |
| 628 | P35A_10 | VARCHAR |
| 629 | P35_11 | BIGINT |
| 630 | P35A_11 | VARCHAR |
| 631 | P35A_11_O | VARCHAR |
| 632 | VFI_P36 | BIGINT |
| 633 | P36 | BIGINT |
| 634 | P36_1 | VARCHAR |
| 635 | P36_2 | VARCHAR |
| 636 | P36_3 | VARCHAR |
| 637 | VFI_P37 | BIGINT |
| 638 | P37_1 | BIGINT |
| 639 | P37A_1 | VARCHAR |
| 640 | P37_2 | BIGINT |
| 641 | P37A_2 | VARCHAR |
| 642 | P37_3 | BIGINT |
| 643 | P37A_3 | VARCHAR |
| 644 | P37_4 | BIGINT |
| 645 | P37A_4 | VARCHAR |
| 646 | P37_5 | BIGINT |
| 647 | P37A_5 | VARCHAR |
| 648 | P37A_5_O | VARCHAR |
| 649 | VFI_P38 | BIGINT |
| 650 | P38 | BIGINT |
| 651 | P38_1 | VARCHAR |
| 652 | P38_2 | VARCHAR |
| 653 | P38A_1 | VARCHAR |
| 654 | P38A_2 | VARCHAR |
| 655 | P38A_3 | VARCHAR |
| 656 | VFI_P39B | BIGINT |
| 657 | P39B_1 | BIGINT |
| 658 | P39B_2 | BIGINT |
| 659 | P39B_3 | BIGINT |
| 660 | VFI_P40 | BIGINT |
| 661 | P40_1 | BIGINT |
| 662 | VFI_P41 | VARCHAR |
| 663 | P41_1 | VARCHAR |
| 664 | VFI_P42 | VARCHAR |
| 665 | P42_1 | VARCHAR |
| 666 | VFI_P43 | VARCHAR |
| 667 | P43_1 | VARCHAR |
| 668 | P43_2 | VARCHAR |
| 669 | P43_3 | VARCHAR |
| 670 | P43_4 | VARCHAR |
| 671 | P43_5 | VARCHAR |
| 672 | P43_6 | VARCHAR |
| 673 | P43_7 | VARCHAR |
| 674 | P43_8 | VARCHAR |
| 675 | P43_8_O | VARCHAR |
| 676 | P43_9 | VARCHAR |
| 677 | VFI_P44 | VARCHAR |
| 678 | P44_1 | VARCHAR |
| 679 | P44_1_1 | VARCHAR |
| 680 | P44_2 | VARCHAR |
| 681 | P44_2_1 | VARCHAR |
| 682 | P44_3 | VARCHAR |
| 683 | P44_3_1 | VARCHAR |
| 684 | P44_4 | VARCHAR |
| 685 | P44_4_1 | VARCHAR |
| 686 | P44_5 | VARCHAR |
| 687 | P44_5_1 | VARCHAR |
| 688 | P44_5_O | VARCHAR |
| 689 | VFI_P46 | BIGINT |
| 690 | P46_1 | BIGINT |
| 691 | P46A_1 | VARCHAR |
| 692 | P46_2 | BIGINT |
| 693 | P46A_2 | VARCHAR |
| 694 | VFI_P47 | BIGINT |
| 695 | P47 | BIGINT |
| 696 | P47_T | VARCHAR |
| 697 | P47_M | VARCHAR |
| 698 | P47_H | VARCHAR |
| 699 | VFI_P48 | BIGINT |
| 700 | P48_1 | BIGINT |
| 701 | P48A_1 | VARCHAR |
| 702 | P48_2 | BIGINT |
| 703 | P48A_2 | VARCHAR |
| 704 | P48_3 | BIGINT |
| 705 | P48A_3 | VARCHAR |
| 706 | P48_4 | BIGINT |
| 707 | P48A_4 | VARCHAR |
| 708 | P48_5 | BIGINT |
| 709 | P48A_5 | VARCHAR |
| 710 | P48_6 | BIGINT |
| 711 | P48A_6 | VARCHAR |
| 712 | P48_7 | BIGINT |
| 713 | P48A_7 | VARCHAR |
| 714 | P48_8 | BIGINT |
| 715 | P48A_8 | VARCHAR |
| 716 | P48_9 | BIGINT |
| 717 | P48A_9 | VARCHAR |
| 718 | P48_10 | BIGINT |
| 719 | P48A_10 | VARCHAR |
| 720 | P48_11 | BIGINT |
| 721 | P48A_11 | VARCHAR |
| 722 | P48_12 | BIGINT |
| 723 | P48A_12 | VARCHAR |
| 724 | P48_12_O | VARCHAR |
| 725 | VFI_P48B | BIGINT |
| 726 | P48B_1 | BIGINT |
| 727 | P48B_2 | BIGINT |
| 728 | P48B_3 | BIGINT |
| 729 | VFI_P49 | BIGINT |
| 730 | P49 | BIGINT |
| 731 | P49_1 | VARCHAR |
| 732 | P49_2 | VARCHAR |
| 733 | VFI_P50 | BIGINT |
| 734 | P50A | BIGINT |
| 735 | P50A_C | VARCHAR |
| 736 | P50B | BIGINT |
| 737 | P50B_C | VARCHAR |
| 738 | P50C | BIGINT |
| 739 | P50C_C | VARCHAR |
| 740 | P50D | BIGINT |
| 741 | P50D_C | VARCHAR |
| 742 | P50E | BIGINT |
| 743 | P50E_C | VARCHAR |
| 744 | P50F | BIGINT |
| 745 | P50F_C | VARCHAR |
| 746 | VFI_P51 | BIGINT |
| 747 | P51 | BIGINT |
| 748 | P51_1 | VARCHAR |
| 749 | P51_2 | VARCHAR |
| 750 | VFI_P52 | VARCHAR |
| 751 | P52 | VARCHAR |
| 752 | VFI_P53 | VARCHAR |
| 753 | P53_1 | VARCHAR |
| 754 | P53A_1 | VARCHAR |
| 755 | P53_2 | VARCHAR |
| 756 | P53_3 | VARCHAR |
| 757 | P53_4 | VARCHAR |
| 758 | P53_5 | VARCHAR |
| 759 | P53_6 | VARCHAR |
| 760 | P53_7 | VARCHAR |
| 761 | P53_8 | VARCHAR |
| 762 | P53_9 | VARCHAR |
| 763 | VFI_P54 | VARCHAR |
| 764 | P54 | VARCHAR |
| 765 | P54_T | VARCHAR |
| 766 | P54_M | VARCHAR |
| 767 | P54_H | VARCHAR |
| 768 | P54_1_T | VARCHAR |
| 769 | P54_1_M | VARCHAR |
| 770 | P54_1_H | VARCHAR |
| 771 | P54_2_T | VARCHAR |
| 772 | P54_2_M | VARCHAR |
| 773 | P54_2_H | VARCHAR |
| 774 | VFI_P55 | VARCHAR |
| 775 | P55_1 | VARCHAR |
| 776 | P55_1_1 | VARCHAR |
| 777 | P55_2 | VARCHAR |
| 778 | P55_2_1 | VARCHAR |
| 779 | P55_3 | VARCHAR |
| 780 | P55_3_1 | VARCHAR |
| 781 | P55_4 | VARCHAR |
| 782 | P55_4_1 | VARCHAR |
| 783 | P55_5 | VARCHAR |
| 784 | P55_5_1 | VARCHAR |
| 785 | P55_6 | VARCHAR |
| 786 | P55_6_1 | VARCHAR |
| 787 | P55_7 | VARCHAR |
| 788 | P55_7_1 | VARCHAR |
| 789 | P55_7_O | VARCHAR |
| 790 | P55_8 | VARCHAR |
| 791 | P55_8_1 | VARCHAR |
| 792 | P55_9 | VARCHAR |
| 793 | P55_9_1 | VARCHAR |
| 794 | VFI_P56 | VARCHAR |
| 795 | P56 | VARCHAR |
| 796 | P56_T | VARCHAR |
| 797 | P56_A | VARCHAR |
| 798 | VFI_P57 | VARCHAR |
| 799 | P57_1 | VARCHAR |
| 800 | P57_1_1 | VARCHAR |
| 801 | P57_2 | VARCHAR |
| 802 | P57_2_1 | VARCHAR |
| 803 | P57_3 | VARCHAR |
| 804 | P57_3_1 | VARCHAR |
| 805 | P57_4 | VARCHAR |
| 806 | P57_4_1 | VARCHAR |
| 807 | P57_5 | VARCHAR |
| 808 | P57_5_1 | VARCHAR |
| 809 | P57_6 | VARCHAR |
| 810 | P57_6_1 | VARCHAR |
| 811 | P57_6_O | VARCHAR |
| 812 | VFI_P58 | BIGINT |
| 813 | P58_1 | BIGINT |
| 814 | P58_1_1 | VARCHAR |
| 815 | P58_2 | BIGINT |
| 816 | P58_2_1 | VARCHAR |
| 817 | P58_3 | BIGINT |
| 818 | P58_3_1 | VARCHAR |
| 819 | P58_4 | BIGINT |
| 820 | P58_4_1 | VARCHAR |
| 821 | P58_4_O | VARCHAR |
| 822 | VFI_P59 | BIGINT |
| 823 | P59_1 | BIGINT |
| 824 | P59_1_1 | VARCHAR |
| 825 | P59_2 | BIGINT |
| 826 | P59_2_1 | VARCHAR |
| 827 | P59_3 | BIGINT |
| 828 | P59_3_1 | VARCHAR |
| 829 | P59_4 | BIGINT |
| 830 | P59_4_1 | VARCHAR |
| 831 | P59_5 | BIGINT |
| 832 | P59_5_1 | VARCHAR |
| 833 | P59_6 | BIGINT |
| 834 | P59_6_1 | VARCHAR |
| 835 | P59_7 | BIGINT |
| 836 | P59_7_1 | VARCHAR |
| 837 | P59_8 | BIGINT |
| 838 | P59_8_1 | VARCHAR |
| 839 | P59_9 | BIGINT |
| 840 | P59_9_1 | VARCHAR |
| 841 | P59_10 | BIGINT |
| 842 | P59_10_1 | VARCHAR |
| 843 | P59_11 | BIGINT |
| 844 | P59_11_1 | VARCHAR |
| 845 | P59_11_O | VARCHAR |
| 846 | VFI_P60A | BIGINT |
| 847 | P60A_1 | BIGINT |
| 848 | P60A_1_1 | BIGINT |
| 849 | P60A_1_2 | BIGINT |
| 850 | P60A_2 | BIGINT |
| 851 | P60A_2_1 | VARCHAR |
| 852 | P60A_2_2 | VARCHAR |
| 853 | P60A_3 | BIGINT |
| 854 | P60A_3_1 | VARCHAR |
| 855 | P60A_3_2 | VARCHAR |
| 856 | P60A_4 | BIGINT |
| 857 | P60A_4_1 | VARCHAR |
| 858 | P60A_4_2 | VARCHAR |
| 859 | P60A_5 | BIGINT |
| 860 | P60A_5_1 | VARCHAR |
| 861 | P60A_5_2 | VARCHAR |
| 862 | P60A_5_O | VARCHAR |
| 863 | VFI_P60B | BIGINT |
| 864 | P60B_1A_1 | BIGINT |
| 865 | P60B_1_1 | VARCHAR |
| 866 | P60B_2A_1 | BIGINT |
| 867 | P60B_2_1 | VARCHAR |
| 868 | P60B_3A_1 | BIGINT |
| 869 | P60B_3_1 | VARCHAR |
| 870 | P60B_4A_1 | BIGINT |
| 871 | P60B_4_1 | VARCHAR |
| 872 | P60B_5A_1 | BIGINT |
| 873 | P60B_5_1 | VARCHAR |
| 874 | P60B_6A_1 | BIGINT |
| 875 | P60B_6_1 | VARCHAR |
| 876 | P60B_7A_1 | BIGINT |
| 877 | P60B_7_1 | VARCHAR |
| 878 | P60B_T_1 | BIGINT |
| 879 | VFI_P61 | BIGINT |
| 880 | P61 | BIGINT |
| 881 | P61_1 | VARCHAR |
| 882 | P61_2 | VARCHAR |
| 883 | VFI_P62 | BIGINT |
| 884 | P62 | BIGINT |
| 885 | P62_1 | VARCHAR |
| 886 | VFI_P63 | BIGINT |
| 887 | P63 | BIGINT |
| 888 | VFI_P64 | BIGINT |
| 889 | P64 | BIGINT |
| 890 | P64_1 | VARCHAR |
| 891 | P64_1_1 | VARCHAR |
| 892 | P64_2 | VARCHAR |
| 893 | P64_2_1 | VARCHAR |
| 894 | P64_3 | VARCHAR |
| 895 | P64_3_1 | VARCHAR |
| 896 | P64_4 | VARCHAR |
| 897 | P64_4_1 | VARCHAR |
| 898 | P64_5 | VARCHAR |
| 899 | P64_5_1 | VARCHAR |
| 900 | P64_6 | VARCHAR |
| 901 | P64_6_1 | VARCHAR |
| 902 | P64_7 | VARCHAR |
| 903 | P64_7_1 | VARCHAR |
| 904 | P64_8 | VARCHAR |
| 905 | P64_8_1 | VARCHAR |
| 906 | P64_9 | VARCHAR |
| 907 | P64_9_1 | VARCHAR |
| 908 | P64_10 | VARCHAR |
| 909 | P64_10_1 | VARCHAR |
| 910 | P64_11 | VARCHAR |
| 911 | P64_11_1 | VARCHAR |
| 912 | P64_12 | VARCHAR |
| 913 | P64_12_1 | VARCHAR |
| 914 | P64_13 | VARCHAR |
| 915 | P64_13_1 | VARCHAR |
| 916 | P64_14 | VARCHAR |
| 917 | P64_14_1 | VARCHAR |
| 918 | P64_15 | VARCHAR |
| 919 | P64_15_1 | VARCHAR |
| 920 | P64_16 | VARCHAR |
| 921 | P64_16_1 | VARCHAR |
| 922 | P64_17 | VARCHAR |
| 923 | P64_17_1 | VARCHAR |
| 924 | P64_18 | VARCHAR |
| 925 | P64_18_1 | VARCHAR |
| 926 | P64_18_O | VARCHAR |
| 927 | P64_19 | VARCHAR |
| 928 | P64_19_1 | VARCHAR |
| 929 | VFI_P66 | BIGINT |
| 930 | P66_1 | VARCHAR |
| 931 | P66_1_1 | VARCHAR |
| 932 | P66_2 | VARCHAR |
| 933 | P66_2_1 | VARCHAR |
| 934 | P66_3 | VARCHAR |
| 935 | P66_3_1 | VARCHAR |
| 936 | P66_4 | VARCHAR |
| 937 | P66_4_1 | VARCHAR |
| 938 | P66_5 | VARCHAR |
| 939 | P66_5_1 | VARCHAR |
| 940 | P66_6 | VARCHAR |
| 941 | P66_6_1 | VARCHAR |
| 942 | P66_7 | VARCHAR |
| 943 | P66_7_1 | VARCHAR |
| 944 | P66_8 | VARCHAR |
| 945 | P66_8_1 | VARCHAR |
| 946 | P66_9 | VARCHAR |
| 947 | P66_9_1 | VARCHAR |
| 948 | P66_10 | VARCHAR |
| 949 | P66_10_1 | VARCHAR |
| 950 | VFI_P67 | BIGINT |
| 951 | P67_1 | BIGINT |
| 952 | P67_2 | BIGINT |
| 953 | P67_3 | BIGINT |
| 954 | P67_4 | BIGINT |
| 955 | P67_5 | BIGINT |
| 956 | P67_6 | BIGINT |
| 957 | P67_7 | BIGINT |
| 958 | P67_8 | BIGINT |
| 959 | P67_9 | BIGINT |
| 960 | P67_10 | BIGINT |
| 961 | P67_11 | BIGINT |
| 962 | P67_11_O | VARCHAR |
| 963 | P67_12 | BIGINT |
| 964 | VFI_P68 | BIGINT |
| 965 | P68_1 | BIGINT |
| 966 | P68_2 | BIGINT |
| 967 | P68_3 | BIGINT |
| 968 | P68_4 | BIGINT |
| 969 | P68_5 | BIGINT |
| 970 | P68_6 | BIGINT |
| 971 | P68_7 | BIGINT |
| 972 | P68_10 | BIGINT |
| 973 | P68_11 | BIGINT |
| 974 | P68_8 | BIGINT |
| 975 | P68_8_O | VARCHAR |
| 976 | P68_9 | BIGINT |
| 977 | VFI_P69 | BIGINT |
| 978 | P69_1 | BIGINT |
| 979 | P69_1_T | VARCHAR |
| 980 | P69_1_M | VARCHAR |
| 981 | P69_1_H | VARCHAR |
| 982 | P69_2 | BIGINT |
| 983 | P69_2_T | VARCHAR |
| 984 | P69_2_M | VARCHAR |
| 985 | P69_2_H | VARCHAR |
| 986 | VFI_P70 | VARCHAR |
| 987 | P70_1 | VARCHAR |
| 988 | P70A_1_1 | VARCHAR |
| 989 | P70A_1_2 | VARCHAR |
| 990 | P70A_1_3 | VARCHAR |
| 991 | P70_2 | VARCHAR |
| 992 | P70A_2_1 | VARCHAR |
| 993 | P70A_2_2 | VARCHAR |
| 994 | P70A_2_3 | VARCHAR |
| 995 | P70_3 | VARCHAR |
| 996 | P70A_3_1 | VARCHAR |
| 997 | P70A_3_2 | VARCHAR |
| 998 | P70A_3_3 | VARCHAR |
| 999 | P70_4 | VARCHAR |
| 1000 | P70A_4_1 | VARCHAR |
| 1001 | P70A_4_2 | VARCHAR |
| 1002 | P70A_4_3 | VARCHAR |
| 1003 | P70_5 | VARCHAR |
| 1004 | P70A_5_1 | VARCHAR |
| 1005 | P70A_5_2 | VARCHAR |
| 1006 | P70A_5_3 | VARCHAR |
| 1007 | P70A_5_O | VARCHAR |
| 1008 | P70_6 | VARCHAR |
| 1009 | P70A_6_1 | VARCHAR |
| 1010 | P70A_6_2 | VARCHAR |
| 1011 | P70A_6_3 | VARCHAR |
| 1012 | P70_7 | VARCHAR |
| 1013 | P70A_7_1 | VARCHAR |
| 1014 | P70A_7_2 | VARCHAR |
| 1015 | P70A_7_3 | VARCHAR |
| 1016 | P70_8 | VARCHAR |
| 1017 | P70A_8_1 | VARCHAR |
| 1018 | P70A_8_2 | VARCHAR |
| 1019 | P70A_8_3 | VARCHAR |
| 1020 | P70A_8_O | VARCHAR |
| 1021 | P70_9 | VARCHAR |
| 1022 | P70A_9_1 | VARCHAR |
| 1023 | P70A_9_2 | VARCHAR |
| 1024 | P70A_9_3 | VARCHAR |
| 1025 | P70_10 | VARCHAR |
| 1026 | P70A_10_1 | VARCHAR |
| 1027 | P70A_10_2 | VARCHAR |
| 1028 | P70A_10_3 | VARCHAR |
| 1029 | P70_11 | VARCHAR |
| 1030 | P70A_11_1 | VARCHAR |
| 1031 | P70A_11_2 | VARCHAR |
| 1032 | P70A_11_3 | VARCHAR |
| 1033 | P70A_11_O | VARCHAR |
| 1034 | P70_12 | VARCHAR |
| 1035 | P70A_12_1 | VARCHAR |
| 1036 | P70_13 | VARCHAR |
| 1037 | P70A_13_1 | VARCHAR |
| 1038 | P70_14 | VARCHAR |
| 1039 | P70A_14_1 | VARCHAR |
| 1040 | P70_15 | VARCHAR |
| 1041 | P70A_15_1 | VARCHAR |
| 1042 | P70_16 | VARCHAR |
| 1043 | P70A_16_1 | VARCHAR |
| 1044 | P70A_16_O | VARCHAR |
| 1045 | VFI_P71 | VARCHAR |
| 1046 | P71 | VARCHAR |
| 1047 | P71_1 | VARCHAR |
| 1048 | P71A_1 | VARCHAR |
| 1049 | P71_2 | VARCHAR |
| 1050 | P71A_2 | VARCHAR |
| 1051 | P71_3 | VARCHAR |
| 1052 | P71A_3 | VARCHAR |
| 1053 | P71_4 | VARCHAR |
| 1054 | P71A_4 | VARCHAR |
| 1055 | P71_5 | VARCHAR |
| 1056 | P71A_5 | VARCHAR |
| 1057 | P71_6 | VARCHAR |
| 1058 | P71A_6 | VARCHAR |
| 1059 | P71_7 | VARCHAR |
| 1060 | P71A_7 | VARCHAR |
| 1061 | P71_8 | VARCHAR |
| 1062 | P71A_8 | VARCHAR |
| 1063 | P71_9 | VARCHAR |
| 1064 | P71A_9 | VARCHAR |
| 1065 | P71_10 | VARCHAR |
| 1066 | P71A_10 | VARCHAR |
| 1067 | P71_11 | VARCHAR |
| 1068 | P71A_11 | VARCHAR |
| 1069 | P71_12 | VARCHAR |
| 1070 | P71A_12 | VARCHAR |
| 1071 | P71A_12_O | VARCHAR |
| 1072 | VFI_P72A | VARCHAR |
| 1073 | P72A | VARCHAR |
| 1074 | P72A_1 | VARCHAR |
| 1075 | P72A_2 | VARCHAR |
| 1076 | VFI_P72B | VARCHAR |
| 1077 | P72B | VARCHAR |
| 1078 | P72B_1 | VARCHAR |
| 1079 | VFI_P73 | VARCHAR |
| 1080 | P73_1 | VARCHAR |
| 1081 | P73_2 | VARCHAR |
| 1082 | P73_3 | VARCHAR |
| 1083 | P73_4 | VARCHAR |
| 1084 | P73_4_O | VARCHAR |
| 1085 | VFI_P74 | VARCHAR |
| 1086 | P74 | VARCHAR |
| 1087 | VFI_P75 | BIGINT |
| 1088 | P75 | BIGINT |
| 1089 | VFI_P76 | VARCHAR |
| 1090 | P76_1 | VARCHAR |
| 1091 | P76A_1 | VARCHAR |
| 1092 | P76_2 | VARCHAR |
| 1093 | P76A_2 | VARCHAR |
| 1094 | P76_3 | VARCHAR |
| 1095 | P76A_3 | VARCHAR |
| 1096 | P76_4 | VARCHAR |
| 1097 | P76A_4 | VARCHAR |
| 1098 | P76_5 | VARCHAR |
| 1099 | P76A_5 | VARCHAR |
| 1100 | P76_6 | VARCHAR |
| 1101 | P76_7 | VARCHAR |
| 1102 | VFI_P77 | VARCHAR |
| 1103 | P77_1 | VARCHAR |
| 1104 | P77_2 | VARCHAR |
| 1105 | P77_3 | VARCHAR |
| 1106 | P77_4 | VARCHAR |
| 1107 | VFI_P78 | VARCHAR |
| 1108 | P78_1 | VARCHAR |
| 1109 | P78_2 | VARCHAR |
| 1110 | P78_3 | VARCHAR |
| 1111 | P78_4 | VARCHAR |
| 1112 | P78_4_O | VARCHAR |
| 1113 | P78_5 | VARCHAR |
| 1114 | VFI_P79 | BIGINT |
| 1115 | P79_1 | BIGINT |
| 1116 | P79A_1_1 | VARCHAR |
| 1117 | P79A_1_2 | VARCHAR |
| 1118 | P79_2 | BIGINT |
| 1119 | P79A_2_1 | VARCHAR |
| 1120 | P79A_2_2 | VARCHAR |
| 1121 | P79_3 | BIGINT |
| 1122 | P79A_3_1 | VARCHAR |
| 1123 | P79A_3_2 | VARCHAR |
| 1124 | P79_4 | BIGINT |
| 1125 | P79A_4_1 | VARCHAR |
| 1126 | P79A_4_2 | VARCHAR |
| 1127 | P79_5 | BIGINT |
| 1128 | P79A_5_1 | VARCHAR |
| 1129 | P79A_5_2 | VARCHAR |
| 1130 | P79A_5_O | VARCHAR |
| 1131 | P79_6 | BIGINT |
| 1132 | P79A_6_1 | VARCHAR |
| 1133 | P79A_6_2 | VARCHAR |
| 1134 | VFI_P80 | BIGINT |
| 1135 | P80_1 | BIGINT |
| 1136 | P80_2 | BIGINT |
| 1137 | P80_3 | BIGINT |
| 1138 | P80_4 | BIGINT |
| 1139 | P80_5 | BIGINT |
| 1140 | P80_6 | BIGINT |
| 1141 | P80_7 | BIGINT |
| 1142 | P80_8 | BIGINT |
| 1143 | P80_9 | BIGINT |
| 1144 | P80_9_O | VARCHAR |
| 1145 | P80_10 | BIGINT |
| 1146 | VFI_P84A | BIGINT |
| 1147 | P84A | BIGINT |
| 1148 | P84A_1A | VARCHAR |
| 1149 | VFI_P85 | BIGINT |
| 1150 | P85_1 | BIGINT |
| 1151 | VFI_P86 | VARCHAR |
| 1152 | P86_1 | VARCHAR |
| 1153 | VFI_P87 | VARCHAR |
| 1154 | P87_1 | VARCHAR |
| 1155 | P87_2 | VARCHAR |
| 1156 | P87_3 | VARCHAR |
| 1157 | P87_4 | VARCHAR |
| 1158 | P87_5 | VARCHAR |
| 1159 | P87_6 | VARCHAR |
| 1160 | P87_6_O | VARCHAR |
| 1161 | VFI_P87A | BIGINT |
| 1162 | P87A | BIGINT |
| 1163 | P87A_1A | VARCHAR |
| 1164 | VFI_P88 | BIGINT |
| 1165 | P88 | BIGINT |
| 1166 | P88_1 | VARCHAR |
| 1167 | P88_2 | VARCHAR |
| 1168 | P88_3 | VARCHAR |
| 1169 | P88_4 | VARCHAR |
| 1170 | P88_5 | VARCHAR |
| 1171 | P88_6 | VARCHAR |
| 1172 | P88_7 | VARCHAR |
| 1173 | P88_8 | VARCHAR |
| 1174 | P88_8_O | VARCHAR |
| 1175 | P88_9 | VARCHAR |
| 1176 | VFI_P89 | BIGINT |
| 1177 | P89 | BIGINT |
| 1178 | P89_1 | VARCHAR |
| 1179 | P89_2 | VARCHAR |
| 1180 | P89_3 | VARCHAR |
| 1181 | P89_4 | VARCHAR |
| 1182 | P89_5 | VARCHAR |
| 1183 | P89_5_O | VARCHAR |
| 1184 | P89_6 | VARCHAR |
| 1185 | VFI_P90 | VARCHAR |
| 1186 | P90_1 | VARCHAR |
| 1187 | P90_2 | VARCHAR |
| 1188 | P90A_2 | VARCHAR |
| 1189 | P90_3 | VARCHAR |
| 1190 | P90_4 | VARCHAR |
| 1191 | P90_5 | VARCHAR |
| 1192 | P90_6 | VARCHAR |
| 1193 | P90_6_O | VARCHAR |
| 1194 | P90_7 | VARCHAR |
| 1195 | VFI_P94 | BIGINT |
| 1196 | P94_1 | BIGINT |
| 1197 | P94_2 | BIGINT |
| 1198 | P94_3 | BIGINT |
| 1199 | P94_4 | BIGINT |
| 1200 | P94_5 | BIGINT |
| 1201 | P94_6 | BIGINT |
| 1202 | P94_7 | BIGINT |
| 1203 | P94_7_O | VARCHAR |
| 1204 | P94_8 | BIGINT |
| 1205 | P94_9 | BIGINT |
| 1206 | VFI_P95 | BIGINT |
| 1207 | P95_1 | BIGINT |
| 1208 | P95_2 | BIGINT |
| 1209 | P95_3 | BIGINT |
| 1210 | P95_4 | BIGINT |
| 1211 | P95_5 | BIGINT |
| 1212 | P95_5_O | VARCHAR |
| 1213 | P95_6 | BIGINT |
| 1214 | P95_7 | BIGINT |
| 1215 | VFI_P96 | BIGINT |
| 1216 | P96 | BIGINT |
| 1217 | VFI_P97 | BIGINT |
| 1218 | P97_1 | BIGINT |
| 1219 | P97_2 | BIGINT |
| 1220 | P97_3 | BIGINT |
| 1221 | P97_4 | BIGINT |
| 1222 | P97_5 | BIGINT |
| 1223 | P97_6 | BIGINT |
| 1224 | P97_7 | BIGINT |
| 1225 | P97_8 | BIGINT |
| 1226 | P97_9 | BIGINT |
| 1227 | P97_9_O | VARCHAR |
| 1228 | P97_10 | BIGINT |
| 1229 | VFI_P98 | BIGINT |
| 1230 | P98_1 | BIGINT |
| 1231 | P98_2 | BIGINT |
| 1232 | P98_3 | BIGINT |
| 1233 | P98_4 | BIGINT |
| 1234 | P98_5 | BIGINT |
| 1235 | P98_6 | BIGINT |
| 1236 | P98_7 | BIGINT |
| 1237 | P98_8 | BIGINT |
| 1238 | P98_9 | BIGINT |
| 1239 | P98_10 | BIGINT |
| 1240 | P98_10_O | VARCHAR |
| 1241 | P98_11 | BIGINT |
| 1242 | VFI_P99 | BIGINT |
| 1243 | P99_1 | BIGINT |
| 1244 | P99_2 | BIGINT |
| 1245 | P99_3 | BIGINT |
| 1246 | P99_4 | BIGINT |
| 1247 | P99_5 | BIGINT |
| 1248 | P99_6 | BIGINT |
| 1249 | P99_7 | BIGINT |
| 1250 | P99_8 | BIGINT |
| 1251 | P99_9 | BIGINT |
| 1252 | P99_10 | BIGINT |
| 1253 | P99_10_O | VARCHAR |
| 1254 | P99_11 | BIGINT |
| 1255 | VFI_P100 | BIGINT |
| 1256 | P100_1 | BIGINT |
| 1257 | P100_2 | BIGINT |
| 1258 | P100_3 | BIGINT |
| 1259 | P100_4 | BIGINT |
| 1260 | P100_5 | BIGINT |
| 1261 | P100_6 | BIGINT |
| 1262 | P100_7 | BIGINT |
| 1263 | P100_8 | BIGINT |
| 1264 | P100_9 | BIGINT |
| 1265 | P100_10 | BIGINT |
| 1266 | P100_11 | BIGINT |
| 1267 | P100_11_O | VARCHAR |
| 1268 | P100_12 | BIGINT |
| 1269 | VFI_P101 | BIGINT |
| 1270 | P101_1 | BIGINT |
| 1271 | P101_2 | BIGINT |
| 1272 | P101_3 | BIGINT |
| 1273 | P101_4 | BIGINT |
| 1274 | P101_5 | BIGINT |
| 1275 | P101_5_O | VARCHAR |
| 1276 | P101_6 | BIGINT |
| 1277 | VFI_P102 | BIGINT |
| 1278 | P102 | BIGINT |
| 1279 | P102_1_T | VARCHAR |
| 1280 | P102_1_M | VARCHAR |
| 1281 | P102_1_H | VARCHAR |
| 1282 | P102_2 | VARCHAR |
| 1283 | VFI_C96 | BIGINT |
| 1284 | C96 | VARCHAR |
| 1285 | C96_1 | VARCHAR |
| 1286 | C96_1_1 | VARCHAR |
| 1287 | C96_1_1_1 | VARCHAR |
| 1288 | C96_1_1_2 | VARCHAR |
| 1289 | C96_1_1_3 | VARCHAR |
| 1290 | C96_1_1_4 | VARCHAR |
| 1291 | C96_1_1_5 | VARCHAR |
| 1292 | C96_1_1_6 | VARCHAR |
| 1293 | C96_1_1_7 | VARCHAR |
| 1294 | C96_1_1_8 | VARCHAR |
| 1295 | C96_1_2 | VARCHAR |
| 1296 | C96_1_2_1 | VARCHAR |
| 1297 | C96_1_2_2 | VARCHAR |
| 1298 | C96_1_2_3 | VARCHAR |
| 1299 | C96_1_2_4 | VARCHAR |
| 1300 | C96_1_2_5 | VARCHAR |
| 1301 | C96_1_2_6 | VARCHAR |
| 1302 | C96_1_2_7 | VARCHAR |
| 1303 | C96_1_2_8 | VARCHAR |
| 1304 | C96_1_2_9 | VARCHAR |
| 1305 | C96_1_2_10 | VARCHAR |
| 1306 | C96_1_2_11 | VARCHAR |
| 1307 | C96_1_2_12 | VARCHAR |
| 1308 | C96_1_2_13 | VARCHAR |
| 1309 | C96_1_2_14 | VARCHAR |
| 1310 | C96_1_2_15 | VARCHAR |
| 1311 | C96_1_2_16 | VARCHAR |
| 1312 | C96_1_2_17 | VARCHAR |
| 1313 | C96_1_2_18 | VARCHAR |
| 1314 | C96_1_2_19 | VARCHAR |
| 1315 | C96_1_3 | VARCHAR |
| 1316 | C96_1_3_1 | VARCHAR |
| 1317 | C96_1_3_2 | VARCHAR |
| 1318 | C96_1_4 | VARCHAR |
| 1319 | C96_1_5 | VARCHAR |
| 1320 | C96_2 | VARCHAR |
| 1321 | C96_2_1 | VARCHAR |
| 1322 | C96_2_2 | VARCHAR |
| 1323 | C96_3 | VARCHAR |
| 1324 | C96_3_1 | VARCHAR |
| 1325 | C96_3_1_1 | VARCHAR |
| 1326 | C96_3_1_2 | VARCHAR |
| 1327 | C96_3_1_3 | VARCHAR |
| 1328 | C96_3_1_4 | VARCHAR |
| 1329 | C96_3_1_5 | VARCHAR |
| 1330 | C96_3_1_6 | VARCHAR |
| 1331 | C96_3_1_7 | VARCHAR |
| 1332 | C96_3_2 | VARCHAR |
| 1333 | C96_3_2_1 | VARCHAR |
| 1334 | C96_3_2_2 | VARCHAR |
| 1335 | C96_3_3 | VARCHAR |
| 1336 | C96_3_4 | VARCHAR |
| 1337 | C96_3_5 | VARCHAR |
| 1338 | C96_4 | VARCHAR |
| 1339 | C96_4_1 | VARCHAR |
| 1340 | C96_4_2 | VARCHAR |
| 1341 | VFI_C97 | VARCHAR |
| 1342 | C97 | VARCHAR |
| 1343 | C97_1 | VARCHAR |
| 1344 | C97_1_1 | VARCHAR |
| 1345 | C97_1_2 | VARCHAR |
| 1346 | C97_1_3 | VARCHAR |
| 1347 | C97_1_4 | VARCHAR |
| 1348 | C97_1_5 | VARCHAR |
| 1349 | C97_2 | VARCHAR |
| 1350 | C97_2_2 | VARCHAR |
| 1351 | C97_2_2_1 | VARCHAR |
| 1352 | C97_2_2_2 | VARCHAR |
| 1353 | C97_2_2_3 | VARCHAR |
| 1354 | C97_2_2_3_1 | VARCHAR |
| 1355 | C97_2_2_3_2 | VARCHAR |
| 1356 | C97_2_2_3_3 | VARCHAR |
| 1357 | C97_2_2_3_4 | VARCHAR |
| 1358 | C97_2_2_3_5 | VARCHAR |
| 1359 | C97_2_2_3_6 | VARCHAR |
| 1360 | C97_2_2_3_7 | VARCHAR |
| 1361 | C97_2_2_3_8 | VARCHAR |
| 1362 | C97_2_2_3_9 | VARCHAR |
| 1363 | C97_2_2_3_10 | VARCHAR |
| 1364 | C97_2_2_3_11 | VARCHAR |
| 1365 | C97_2_2_4 | VARCHAR |
| 1366 | C97_2_3 | VARCHAR |
| 1367 | C97_2_4 | VARCHAR |
| 1368 | C97_3 | VARCHAR |

</details>

## 4. Observaciones Iniciales de Calidad y Decisiones Requeridas antes de Fase 2

1. **Formato de UBIGEO por fuente:**
   - **MEF:** No trae una columna `UBIGEO` única de 6 dígitos, sino 3 columnas separadas (`DEPARTAMENTO_EJECUTORA`, `PROVINCIA_EJECUTORA`, `DISTRITO_EJECUTORA`, cada una de 2 dígitos). Además existen filas de nivel Gobierno Regional (`R`) y Gobierno Nacional (`E`) o ejecutoras provinciales (`XXYY01`).
   - **SUNAT:** `UBIGEO` viene en formato texto, con valores `'-'` o vacíos para contribuyentes sin domicilio ubicado; los válidos tienen 6 dígitos.
   - **INEI Población:** Contiene 6 dígitos (`000000` nacional, `XX0000` departamento, `XXYY00` provincia, `XXYYZZ` distrito); deben filtrarse únicamente los registros distritales (`NOT LIKE '%00'`) y conservar el cero a la izquierda (`CHAR(6)`).
   - **INEI RENAMU:** Trae `Ubigeo` de 6 dígitos además de `ccdd`, `ccpp`, `ccdi` separados.
   - **SIDPOL:** Ver sección 3.3 para confirmar qué nivel geográfico trae exactamente cada hoja (departamento vs. provincia/distrito/UBIGEO).
2. **Encoding y delimitadores heterogéneos:**
   - MEF y RENAMU usan UTF-8 / UTF-8 con BOM (`\xef\xbb\xbf`), separados por `,` y `;` respectivamente.
   - SUNAT `padron_reducido_ruc.txt` usa `CP1252` / `Latin-1`, separador `|` y un pipe extra al final de cada línea.
3. **Integridad de MEF comparativo vs. archivos individuales:** Revisar sección 2.1 y 2.2 para confirmar la fuente canónica del ETL.
