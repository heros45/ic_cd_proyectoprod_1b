import * as echarts from "echarts";
import Papa from "papaparse";

type DiagCode = "EJECUCION" | "PRESUPUESTO" | "OPERATIVO" | "SIN_PP0030" | "CONTROL";
type MetricKey = "tasa_extorsion_x100k" | "denuncias_extorsion" | "devengado_pp0030_per_capita" | "pct_ejecucion";
type MacroRegion = "Norte" | "Lima+Callao" | "Sur" | "Centro/Oriente";

interface DistrictPriority {
  ubigeo: string;
  departamento_nombre: string;
  provincia_nombre: string;
  distrito_nombre: string;
  poblacion_2025: number | null;
  denuncias_extorsion_2022: number;
  denuncias_extorsion_2025: number;
  delta_denuncias_2022_2025: number;
  tasa_extorsion_x100k_2025: number | null;
  sunat_empresas_juridicas_20: number;
  empresas_juridicas_x1k_hab: number | null;
  pim_pp0030_2025: number;
  devengado_pp0030_2025: number;
  pct_ejecucion_pp0030_2025: number | null;
  devengado_pp0030_per_capita_2025: number | null;
  tiene_registro_renamu: boolean;
  serenos_total: number | null;
  serenos_x10k_hab: number | null;
  serenos_x100k_hab: number | null;
  patrullas_operativas: number | null;
  patrullas_op_x100k_hab: number | null;
  camaras_operativas: number | null;
  camaras_op_x10k_hab: number | null;
  camaras_op_x100k_hab: number | null;
  indice_exposicion_riesgo: number;
  indice_capacidad_respuesta: number;
  indice_brecha_prioridad: number | null;
  categoria_prioridad: string;
  denuncias_extorsion_2026_m3: number;
  pct_ejecucion_pp0030_2026_m10: number | null;
}

interface PanelRow {
  ubigeo: string;
  departamento_nombre: string;
  provincia_nombre: string;
  distrito_nombre: string;
  anio: number;
  es_anio_parcial: boolean;
  poblacion: number | null;
  denuncias_extorsion: number;
  tasa_extorsion_x100k: number | null;
  pim_total_gl: number | null;
  pct_pim_pp0030_sobre_total: number | null;
  pim_pp0030: number;
  devengado_pp0030: number;
  pct_ejecucion_pp0030: number | null;
  pim_pp0030_per_capita: number | null;
  devengado_pp0030_per_capita: number | null;
  tiene_registro_renamu: boolean;
  serenos_total: number | null;
  serenos_x10k_hab: number | null;
  serenos_x100k_hab: number | null;
  patrullas_operativas: number | null;
  patrullas_op_x100k_hab: number | null;
  camaras_operativas: number | null;
  camaras_op_x10k_hab: number | null;
  camaras_op_x100k_hab: number | null;
  sunat_empresas_juridicas_20: number;
  empresas_juridicas_x1k_hab: number | null;
}

// Fila unificada para el explorador en cualquier año (2022..2026)
interface ExplorerRow {
  ubigeo: string;
  departamento_nombre: string;
  provincia_nombre: string;
  distrito_nombre: string;
  anio: number;
  poblacion: number | null;
  denuncias: number;
  denuncias_2022: number;
  denuncias_2025: number;
  delta_22_25: number;
  tasa_x100k: number | null;
  pim_total_gl: number | null;
  pct_pim_pp0030_sobre_total: number | null;
  pim_pp0030: number;
  devengado_pp0030: number;
  pct_ejecucion: number | null;
  pim_per_capita: number | null;
  devengado_per_capita: number | null;
  serenos_total: number | null;
  serenos_x10k_hab: number | null;
  serenos_x100k_hab: number | null;
  patrullas_operativas: number | null;
  patrullas_op_x100k_hab: number | null;
  camaras_operativas: number | null;
  camaras_op_x10k_hab: number | null;
  camaras_op_x100k_hab: number | null;
  sunat_empresas_juridicas_20: number;
  empresas_juridicas_x1k_hab: number | null;
  tiene_registro_renamu: boolean;
  indice_operativo_municipal: number;
  indice_exposicion_riesgo: number;
  indice_capacidad_respuesta: number;
  indice_brecha_prioridad: number | null;
  categoria_prioridad: string;
  denuncias_2026_m3: number;
}

interface DptoAggRow {
  departamento_nombre: string;
  n_distritos: number;
  distritos_con_denuncia: number;
  poblacion: number;
  denuncias_extorsion: number;
  tasa_extorsion_x100k: number;
  pim_pp0030: number;
  devengado_pp0030: number;
  devengado_pp0030_per_capita: number;
  pct_ejecucion: number;
}

interface MonthlyPoint {
  anio: number;
  mes: number;
  denuncias: number | null;
  devengado_pp0030: number | null;
  certificado_pp0030?: number | null;
}

interface SummaryJson {
  yearly_evolution: Array<{
    anio: number;
    es_anio_parcial: boolean;
    denuncias: number;
    distritos_con_extorsion: number;
    pim_pp0030: number;
    devengado_pp0030: number;
    pct_ejecucion_global: number;
  }>;
  monthly_national?: MonthlyPoint[];
  monthly_by_dpto?: Record<string, MonthlyPoint[]>;
  department_2025: Array<{
    departamento_nombre: string;
    n_distritos: number;
    poblacion: number;
    denuncias_extorsion: number;
    tasa_extorsion_x100k: number;
    pim_pp0030?: number;
    devengado_pp0030?: number;
    devengado_pp0030_per_capita: number;
    pct_ejecucion: number;
  }>;
}

interface DiagInfo {
  code: DiagCode;
  label: string;
  shortLabel: string;
  badgeClass: string;
  color: string;
}

const DIAG_META: Record<DiagCode, DiagInfo> = {
  EJECUCION: {
    code: "EJECUCION",
    label: "Problema de ejecución (<85% PIM)",
    shortLabel: "Baja ejecución",
    badgeClass: "badge-diag-ejec",
    color: "#c0392b",
  },
  PRESUPUESTO: {
    code: "PRESUPUESTO",
    label: "Falta presupuesto (bajo S/ / hab.)",
    shortLabel: "Falta presupuesto",
    badgeClass: "badge-diag-ppto",
    color: "#d9822b",
  },
  OPERATIVO: {
    code: "OPERATIVO",
    label: "Problema operativo / políticas",
    shortLabel: "Operativo / políticas",
    badgeClass: "badge-diag-pol",
    color: "#5b46c6",
  },
  SIN_PP0030: {
    code: "SIN_PP0030",
    label: "Sin presupuesto PP 0030 (S/ 0)",
    shortLabel: "Sin PP 0030",
    badgeClass: "badge-diag-sin",
    color: "#4b4a46",
  },
  CONTROL: {
    code: "CONTROL",
    label: "Control preventivo",
    shortLabel: "Control",
    badgeClass: "badge-diag-ctrl",
    color: "#2e7d32",
  },
};

const MACRO_COLORS: Record<MacroRegion, string> = {
  Norte: "#c0392b",
  "Lima+Callao": "#1f2326",
  Sur: "#1f6c9f",
  "Centro/Oriente": "#2e7d32",
};

const SUR_SET = new Set(["AREQUIPA", "CUSCO", "PUNO", "TACNA", "MOQUEGUA", "APURÍMAC", "APURIMAC", "MADRE DE DIOS"]);
const NORTE_SET = new Set(["TUMBES", "PIURA", "LAMBAYEQUE", "LA LIBERTAD", "CAJAMARCA", "ÁNCASH", "ANCASH"]);

function getMacroRegion(dpto: string): MacroRegion {
  if (dpto === "LIMA" || dpto === "CALLAO") return "Lima+Callao";
  if (SUR_SET.has(dpto)) return "Sur";
  if (NORTE_SET.has(dpto)) return "Norte";
  return "Centro/Oriente";
}

const CAT_COLORS: Record<string, string> = {
  "Critico - Alta Brecha": "#c0392b",
  "Riesgo Alto con Capacidad Activa": "#d9822b",
  "Seguimiento Focalizado": "#2980b9",
  "Bajo Riesgo Relativo": "#2e7d32",
  "Requiere Revision": "#787774",
};

const CAT_BADGE_CLASS: Record<string, string> = {
  "Critico - Alta Brecha": "badge-critico",
  "Riesgo Alto con Capacidad Activa": "badge-alto",
  "Seguimiento Focalizado": "badge-seguimiento",
  "Bajo Riesgo Relativo": "badge-bajo",
  "Requiere Revision": "badge-revision",
};

function toNum(v: unknown): number | null {
  if (v === null || v === undefined || v === "" || String(v).toLowerCase() === "nan") return null;
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
}

function toBool(v: unknown): boolean {
  if (typeof v === "boolean") return v;
  return String(v).trim().toLowerCase() === "true" || String(v).trim() === "1";
}

function fmtInt(n: number | null | undefined): string {
  if (n === null || n === undefined || !Number.isFinite(n)) return "N/D";
  return Math.round(n).toLocaleString("es-PE");
}

function fmtDec(n: number | null | undefined, d = 2): string {
  if (n === null || n === undefined || !Number.isFinite(n)) return "N/D";
  return n.toLocaleString("es-PE", { minimumFractionDigits: d, maximumFractionDigits: d });
}

function fmtMillions(n: number | null | undefined): string {
  if (n === null || n === undefined || !Number.isFinite(n)) return "N/D";
  if (n >= 1e6) return `S/ ${fmtDec(n / 1e6, 2)}M`;
  if (n >= 1e3) return `S/ ${fmtDec(n / 1e3, 1)}k`;
  return `S/ ${fmtInt(n)}`;
}

function fmtDelta(delta: number, base22: number): string {
  const sign = delta > 0 ? "+" : "";
  if (base22 > 0) {
    const pct = ((delta / base22) * 100).toFixed(0);
    return `${sign}${fmtInt(delta)} (${sign}${pct}%)`;
  }
  return `${sign}${fmtInt(delta)}`;
}

function escapeHtml(text: string): string {
  return text
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function computeMedian(values: number[]): number {
  const sorted = [...values].sort((a, b) => a - b);
  if (sorted.length === 0) return 0;
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 === 0 ? (sorted[mid - 1] + sorted[mid]) / 2 : sorted[mid];
}

function pctRankSeries(values: (number | null | undefined)[]): number[] {
  const clean = values.map((v) => (v !== null && v !== undefined && Number.isFinite(v) && v > 0 ? v : 0));
  const n = clean.length;
  const posItems = clean
    .map((v, i) => ({ v, i }))
    .filter((x) => x.v > 0)
    .sort((a, b) => a.v - b.v);
  const posCount = posItems.length;
  const ranks = new Array<number>(n).fill(0);
  if (posCount === 0) return ranks;

  let start = 0;
  while (start < posCount) {
    let end = start + 1;
    while (end < posCount && posItems[end].v === posItems[start].v) end++;
    const avgRank1Based = (start + 1 + end) / 2;
    const pct = Number(((avgRank1Based / posCount) * 100).toFixed(2));
    for (let k = start; k < end; k++) {
      ranks[posItems[k].i] = pct;
    }
    start = end;
  }
  return ranks;
}

function classifyDistrictGap(
  exposicion: number | null,
  capacidad: number | null,
  poblacion: number | null,
  tieneRenamu: boolean
): { brecha: number | null; categoria: string } {
  if (
    exposicion === null ||
    capacidad === null ||
    poblacion === null ||
    !Number.isFinite(exposicion) ||
    !Number.isFinite(capacidad) ||
    poblacion <= 0 ||
    !tieneRenamu
  ) {
    return { brecha: null, categoria: "Requiere Revision" };
  }
  const brecha = Number((exposicion - 0.65 * capacidad).toFixed(2));
  if (exposicion >= 75 && capacidad < 50) return { brecha, categoria: "Critico - Alta Brecha" };
  if (exposicion >= 75) return { brecha, categoria: "Riesgo Alto con Capacidad Activa" };
  if (exposicion >= 50) return { brecha, categoria: "Seguimiento Focalizado" };
  return { brecha, categoria: "Bajo Riesgo Relativo" };
}

function pearsonR(xs: number[], ys: number[]): number {
  const n = xs.length;
  if (n < 3) return 0;
  const mx = xs.reduce((a, b) => a + b, 0) / n;
  const my = ys.reduce((a, b) => a + b, 0) / n;
  let num = 0;
  let dx = 0;
  let dy = 0;
  for (let i = 0; i < n; i++) {
    const vx = xs[i] - mx;
    const vy = ys[i] - my;
    num += vx * vy;
    dx += vx * vx;
    dy += vy * vy;
  }
  return dx > 0 && dy > 0 ? num / Math.sqrt(dx * dy) : 0;
}

function parsePriorityCsv(csvText: string): DistrictPriority[] {
  const parsed = Papa.parse<Record<string, string>>(csvText, {
    header: true,
    skipEmptyLines: true,
  });
  return parsed.data
    .filter((r) => r.ubigeo)
    .map((r) => ({
      ubigeo: String(r.ubigeo).trim().padStart(6, "0"),
      departamento_nombre: String(r.departamento_nombre || "").trim(),
      provincia_nombre: String(r.provincia_nombre || "").trim(),
      distrito_nombre: String(r.distrito_nombre || "").trim(),
      poblacion_2025: toNum(r.poblacion_2025),
      denuncias_extorsion_2022: toNum(r.denuncias_extorsion_2022) ?? 0,
      denuncias_extorsion_2025: toNum(r.denuncias_extorsion_2025) ?? 0,
      delta_denuncias_2022_2025: toNum(r.delta_denuncias_2022_2025) ?? 0,
      tasa_extorsion_x100k_2025: toNum(r.tasa_extorsion_x100k_2025),
      sunat_empresas_juridicas_20: toNum(r.sunat_empresas_juridicas_20) ?? 0,
      empresas_juridicas_x1k_hab: toNum(r.empresas_juridicas_x1k_hab),
      pim_pp0030_2025: toNum(r.pim_pp0030_2025) ?? 0,
      devengado_pp0030_2025: toNum(r.devengado_pp0030_2025) ?? 0,
      pct_ejecucion_pp0030_2025: toNum(r.pct_ejecucion_pp0030_2025),
      devengado_pp0030_per_capita_2025: toNum(r.devengado_pp0030_per_capita_2025),
      tiene_registro_renamu: toBool(r.tiene_registro_renamu),
      serenos_total: toNum(r.serenos_total),
      serenos_x10k_hab: toNum(r.serenos_x10k_hab),
      serenos_x100k_hab: toNum(r.serenos_x100k_hab),
      patrullas_operativas: toNum(r.patrullas_operativas),
      patrullas_op_x100k_hab: toNum(r.patrullas_op_x100k_hab),
      camaras_operativas: toNum(r.camaras_operativas),
      camaras_op_x10k_hab: toNum(r.camaras_op_x10k_hab),
      camaras_op_x100k_hab: toNum(r.camaras_op_x100k_hab),
      indice_exposicion_riesgo: toNum(r.indice_exposicion_riesgo) ?? 0,
      indice_capacidad_respuesta: toNum(r.indice_capacidad_respuesta) ?? 0,
      indice_brecha_prioridad: toNum(r.indice_brecha_prioridad),
      categoria_prioridad: String(r.categoria_prioridad || "Requiere Revision").trim(),
      denuncias_extorsion_2026_m3: toNum(r.denuncias_extorsion_2026_m3) ?? 0,
      pct_ejecucion_pp0030_2026_m10: toNum(r.pct_ejecucion_pp0030_2026_m10),
    }));
}

function getManagerialDiagnosis(d: ExplorerRow, urbanMedianDevHab: number, urbanMedianTasa: number): DiagInfo {
  const tasa = d.tasa_x100k ?? 0;
  const lowRisk =
    d.anio === 2025
      ? d.indice_exposicion_riesgo < 50 && d.denuncias < 10
      : d.denuncias < 10 && tasa < urbanMedianTasa;
  if (lowRisk) {
    return DIAG_META.CONTROL;
  }
  if (d.pim_pp0030 <= 0) {
    return DIAG_META.SIN_PP0030;
  }
  const ejecThreshold = d.anio === 2026 ? 65 : 85;
  if (d.pct_ejecucion !== null && d.pct_ejecucion < ejecThreshold) {
    return DIAG_META.EJECUCION;
  }
  if (d.devengado_per_capita === null || d.devengado_per_capita < urbanMedianDevHab) {
    return DIAG_META.PRESUPUESTO;
  }
  return DIAG_META.OPERATIVO;
}

function buildPrescription(d: ExplorerRow, diag: DiagInfo, urbanMedianDevHab: number): string {
  const yrTxt = d.anio === 2026 ? "2026* (parcial)" : String(d.anio);
  if (d.categoria_prioridad === "Requiere Revision" && d.anio === 2025) {
    return "Distrito de reciente creación sin encuesta RENAMU 2025. Requiere levantamiento de línea base CODISEC y validación presupuestal MEF.";
  }
  switch (diag.code) {
    case "SIN_PP0030":
      return `En ${yrTxt} no asignó presupuesto al PP 0030 (PIM S/ 0) pese a ${fmtInt(d.denuncias)} denuncias. Requiere abrir partida de Seguridad Ciudadana.`;
    case "EJECUCION":
      return `Problema de ejecución (${yrTxt}): tuvo ${fmtMillions(d.pim_pp0030)} aprobados pero solo ejecutó ${fmtDec(d.pct_ejecucion, 1)}%. Destrabar compras y gestión antes de pedir más presupuesto.`;
    case "PRESUPUESTO":
      return `Falta presupuesto por habitante (${yrTxt}): ejecutó ${fmtDec(d.pct_ejecucion, 1)}%, pero solo alcanza S/ ${fmtDec(d.devengado_per_capita, 1)}/hab. (debajo de la mediana urbana S/ ${fmtDec(urbanMedianDevHab, 1)}/hab.).`;
    case "OPERATIVO":
      return `Problema operativo / políticas (${yrTxt}): gasta S/ ${fmtDec(d.devengado_per_capita, 1)}/hab. (sobre la mediana urbana S/ ${fmtDec(urbanMedianDevHab, 1)}) con ${fmtDec(d.pct_ejecucion, 1)}% ejecutado, pero acumula ${fmtInt(d.denuncias)} denuncias. El cuello de botella requiere inteligencia PNP y estrategia contra crimen organizado, no solo serenazgo (${fmtInt(d.sunat_empresas_juridicas_20)} empresas RUC 20*).`;
    default:
      return `Exposición formal baja en ${yrTxt}. Mantener prevención comunitaria CODISEC y vigilancia frente a posible cifra negra.`;
  }
}

function initScrollReveal() {
  const els = document.querySelectorAll<HTMLElement>(".reveal");
  if (!("IntersectionObserver" in window)) {
    els.forEach((el) => el.classList.add("is-visible"));
    return;
  }
  const obs = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          obs.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.08 }
  );
  els.forEach((el) => obs.observe(el));
}

async function bootstrap() {
  initScrollReveal();

  const root = document.getElementById("monitor-app");
  if (!root) return;
  const rawBase = root.dataset.base || "/";
  const base = rawBase.endsWith("/") ? rawBase : `${rawBase}/`;

  const [resumenResp, prioResp, geoResp] = await Promise.all([
    fetch(`${base}data/resumen_monitor.json`),
    fetch(`${base}data/distritos_priorizados_riesgo.csv`),
    fetch(`${base}data/peru_departamentos.geojson`),
  ]);

  const resumen: SummaryJson = await resumenResp.json();
  const peruGeo = await geoResp.json();
  echarts.registerMap("peru", peruGeo);

  let districts2025: DistrictPriority[] = parsePriorityCsv(await prioResp.text());
  let prioLookup = new Map(districts2025.map((d) => [d.ubigeo, d]));

  let panelByUbigeo: Map<string, PanelRow[]> | null = null;
  const dptoByYear = new Map<number, DptoAggRow[]>();
  const districtsByYear = new Map<number, PanelRow[]>();

  // Semilla instantánea 2025
  dptoByYear.set(
    2025,
    resumen.department_2025.map((d) => ({
      departamento_nombre: d.departamento_nombre,
      n_distritos: d.n_distritos,
      distritos_con_denuncia: 0,
      poblacion: d.poblacion,
      denuncias_extorsion: d.denuncias_extorsion,
      tasa_extorsion_x100k: d.tasa_extorsion_x100k,
      pim_pp0030: d.pim_pp0030 ?? 0,
      devengado_pp0030: d.devengado_pp0030 ?? 0,
      devengado_pp0030_per_capita: d.devengado_pp0030_per_capita,
      pct_ejecucion: d.pct_ejecucion,
    }))
  );
  districtsByYear.set(
    2025,
    districts2025.map((d) => ({
      ubigeo: d.ubigeo,
      departamento_nombre: d.departamento_nombre,
      provincia_nombre: d.provincia_nombre,
      distrito_nombre: d.distrito_nombre,
      anio: 2025,
      es_anio_parcial: false,
      poblacion: d.poblacion_2025,
      denuncias_extorsion: d.denuncias_extorsion_2025,
      tasa_extorsion_x100k: d.tasa_extorsion_x100k_2025,
      pim_total_gl: null,
      pct_pim_pp0030_sobre_total: null,
      pim_pp0030: d.pim_pp0030_2025,
      devengado_pp0030: d.devengado_pp0030_2025,
      pct_ejecucion_pp0030: d.pct_ejecucion_pp0030_2025,
      pim_pp0030_per_capita:
        d.poblacion_2025 && d.poblacion_2025 > 0 ? d.pim_pp0030_2025 / d.poblacion_2025 : null,
      devengado_pp0030_per_capita: d.devengado_pp0030_per_capita_2025,
      tiene_registro_renamu: d.tiene_registro_renamu,
      serenos_total: d.serenos_total,
      serenos_x10k_hab: d.serenos_x10k_hab,
      serenos_x100k_hab: d.serenos_x100k_hab,
      patrullas_operativas: d.patrullas_operativas,
      patrullas_op_x100k_hab: d.patrullas_op_x100k_hab,
      camaras_operativas: d.camaras_operativas,
      camaras_op_x10k_hab: d.camaras_op_x10k_hab,
      camaras_op_x100k_hab: d.camaras_op_x100k_hab,
      sunat_empresas_juridicas_20: d.sunat_empresas_juridicas_20,
      empresas_juridicas_x1k_hab: d.empresas_juridicas_x1k_hab,
    }))
  );

  const evoByYear = new Map(resumen.yearly_evolution.map((y) => [y.anio, y]));
  const dpto2025Lookup = new Map(resumen.department_2025.map((d) => [d.departamento_nombre, d]));

  const mapEl = document.getElementById("chart-peru-map");
  const evoEl = document.getElementById("chart-evolution");
  const monthlyEl = document.getElementById("chart-monthly");
  const dptoEl = document.getElementById("chart-departments");
  const quadEl = document.getElementById("chart-quadrant");

  const mapChart = mapEl ? echarts.init(mapEl) : null;
  const evoChart = evoEl ? echarts.init(evoEl) : null;
  const monthlyChart = monthlyEl ? echarts.init(monthlyEl) : null;
  const dptoChart = dptoEl ? echarts.init(dptoEl) : null;
  const quadChart = quadEl ? echarts.init(quadEl) : null;

  let activeMapYear = 2025;
  let dptoMetric: MetricKey = "tasa_extorsion_x100k";
  let rankScope: "dpto" | "distrito" = "dpto";
  let selectedMapDpto: string | null = null;
  let lastMapMetricSig = "";
  let lastDptoRankSig = "";
  let mapPlayTimer: number | null = null;
  let pendingMapPlay = false;
  const dptoGeoCache = new Map<string, any>();
  const dptoNameToCode = new Map<string, string>();
  districts2025.forEach((d) => {
    if (!dptoNameToCode.has(d.departamento_nombre) && d.ubigeo.length >= 2) {
      dptoNameToCode.set(d.departamento_nombre, d.ubigeo.slice(0, 2));
    }
  });

  const TIMELINE_YEARS = [2022, 2023, 2024, 2025, 2026] as const;
  const base22Den = evoByYear.get(2022)?.denuncias || 1;
  const pctVs22 = (yr: number) => {
    const den = evoByYear.get(yr)?.denuncias ?? 0;
    const pct = ((den - base22Den) / base22Den) * 100;
    return `${pct >= 0 ? "+" : ""}${pct.toFixed(1)}%`;
  };
  const YEAR_STORIES: Record<number, string> = {
    2022: `<strong>2022 (Base):</strong> ${fmtInt(base22Den)} denuncias · Referencia inicial de denuncias y presupuesto PP 0030.`,
    2023: `<strong>2023 (${pctVs22(2023)} vs. 2022):</strong> Se expande la extorsión en la costa norte y corredores urbanos de Lima.`,
    2024: `<strong>2024 (${pctVs22(2024)} vs. 2022):</strong> Escalan tasas críticas y se amplía la brecha operativa municipal.`,
    2025: `<strong>2025 (${pctVs22(2025)} vs. 2022):</strong> Año cerrado con pico nacional de exposición extorsiva.`,
    2026: `<strong>2026* (Parcial):</strong> Alerta temprana (${fmtInt(evoByYear.get(2026)?.denuncias ?? 0)} den. ene–mar · MEF ene–oct · RENAMU ref. 2025).`,
  };

  let explorerYear = 2025;
  let explorerView: "ranking" | "delta" | "quadrant" | "sunat" | "capacidad" = "ranking";
  let lastRenderedExplorerView: string | null = null;
  let lastExplorerFilterSig = "";
  let selectedUbigeo = "";
  let tableSortCol = "den";
  let tableSortDir: "asc" | "desc" = "desc";
  let currentTablePage = 1;
  const TABLE_PAGE_SIZE = 40;
  let playTimer: number | null = null;
  let pendingPlay = false;

  const selSort = document.getElementById("filter-sort") as HTMLSelectElement;
  const selDiag = document.getElementById("filter-diag") as HTMLSelectElement;
  const selDpto = document.getElementById("filter-dpto") as HTMLSelectElement;
  const selProv = document.getElementById("filter-prov") as HTMLSelectElement;
  const selCat = document.getElementById("filter-cat") as HTMLSelectElement;
  const selSize = document.getElementById("filter-size") as HTMLSelectElement;
  const inpSearch = document.getElementById("filter-search") as HTMLInputElement;
  const summaryEl = document.getElementById("district-annual-summary") as HTMLElement | null;
  const tbody = document.getElementById("districts-tbody") as HTMLElement;
  const countEl = document.getElementById("filtered-count") as HTMLElement;

  const datasetCache = new Map<
    number,
    {
      rows: ExplorerRow[];
      urbanMedianDev: number;
      urbanMedianTasa: number;
      urbanMedianSer: number;
      urbanMedianPat: number;
      urbanMedianCam: number;
    }
  >();

  function buildExplorerDataset(yr: number): {
    rows: ExplorerRow[];
    urbanMedianDev: number;
    urbanMedianTasa: number;
    urbanMedianSer: number;
    urbanMedianPat: number;
    urbanMedianCam: number;
  } {
    const cached = datasetCache.get(yr);
    if (cached && districtsByYear.has(yr)) return cached;

    const panelRows = districtsByYear.get(yr) || districtsByYear.get(2025) || [];
    const base22Rows = districtsByYear.get(2022) || [];
    const base22Lookup = new Map(base22Rows.map((x) => [x.ubigeo, x.denuncias_extorsion]));

    // Calculo dinamico del modelo riesgo-capacidad para 2022..2026* (identico a 06_risk_gap_model.py)
    const pTasa = pctRankSeries(panelRows.map((p) => p.tasa_extorsion_x100k));
    const pDen = pctRankSeries(panelRows.map((p) => p.denuncias_extorsion));
    const pCrec =
      yr === 2022
        ? new Array<number>(panelRows.length).fill(0)
        : pctRankSeries(
            panelRows.map((p) => {
              const ref25 = prioLookup.get(p.ubigeo);
              const den22 = base22Lookup.get(p.ubigeo) ?? ref25?.denuncias_extorsion_2022 ?? 0;
              if (yr === 2026) {
                return Math.max(0, ref25?.delta_denuncias_2022_2025 ?? 0);
              }
              return Math.max(0, p.denuncias_extorsion - den22);
            })
          );
    const pEmp = pctRankSeries(panelRows.map((p) => p.empresas_juridicas_x1k_hab));

    const pDevHab = pctRankSeries(panelRows.map((p) => p.devengado_pp0030_per_capita));
    const pEjec = pctRankSeries(panelRows.map((p) => p.pct_ejecucion_pp0030));
    const pSer = pctRankSeries(
      panelRows.map((p) => (yr === 2026 ? prioLookup.get(p.ubigeo)?.serenos_x100k_hab ?? p.serenos_x100k_hab : p.serenos_x100k_hab))
    );
    const pPat = pctRankSeries(
      panelRows.map((p) => (yr === 2026 ? prioLookup.get(p.ubigeo)?.patrullas_op_x100k_hab ?? p.patrullas_op_x100k_hab : p.patrullas_op_x100k_hab))
    );
    const pCam = pctRankSeries(
      panelRows.map((p) => (yr === 2026 ? prioLookup.get(p.ubigeo)?.camaras_op_x100k_hab ?? p.camaras_op_x100k_hab : p.camaras_op_x100k_hab))
    );

    const rows: ExplorerRow[] = panelRows.map((p, idx) => {
      const ref25 = prioLookup.get(p.ubigeo);
      const den22 = base22Lookup.get(p.ubigeo) ?? ref25?.denuncias_extorsion_2022 ?? 0;
      const expoCalc =
        yr === 2022
          ? Number(((0.5 / 0.85) * pTasa[idx] + (0.25 / 0.85) * pDen[idx] + (0.1 / 0.85) * pEmp[idx]).toFixed(2))
          : Number((0.5 * pTasa[idx] + 0.25 * pDen[idx] + 0.15 * pCrec[idx] + 0.1 * pEmp[idx]).toFixed(2));
      const capCalc = Number((0.4 * pDevHab[idx] + 0.15 * pEjec[idx] + 0.2 * pSer[idx] + 0.1 * pPat[idx] + 0.15 * pCam[idx]).toFixed(2));
      const opCalc = Number((((0.2 * pSer[idx] + 0.1 * pPat[idx] + 0.15 * pCam[idx]) / 0.45)).toFixed(2));
      const hasRen = yr === 2026 ? Boolean(ref25?.tiene_registro_renamu) : p.tiene_registro_renamu;
      const gapCalc = classifyDistrictGap(expoCalc, capCalc, p.poblacion, hasRen);

      const useExact25 = yr === 2025 && ref25 !== undefined;
      return {
        ubigeo: p.ubigeo,
        departamento_nombre: p.departamento_nombre,
        provincia_nombre: p.provincia_nombre || ref25?.provincia_nombre || "",
        distrito_nombre: p.distrito_nombre,
        anio: yr,
        poblacion: p.poblacion,
        denuncias: p.denuncias_extorsion,
        denuncias_2022: den22,
        denuncias_2025: ref25?.denuncias_extorsion_2025 ?? 0,
        delta_22_25: ref25?.delta_denuncias_2022_2025 ?? 0,
        tasa_x100k: p.tasa_extorsion_x100k,
        pim_total_gl: p.pim_total_gl,
        pct_pim_pp0030_sobre_total: p.pct_pim_pp0030_sobre_total,
        pim_pp0030: p.pim_pp0030,
        devengado_pp0030: p.devengado_pp0030,
        pct_ejecucion: p.pct_ejecucion_pp0030,
        pim_per_capita:
          p.pim_pp0030_per_capita ?? (p.poblacion && p.poblacion > 0 ? p.pim_pp0030 / p.poblacion : null),
        devengado_per_capita: p.devengado_pp0030_per_capita,
        serenos_total: yr === 2026 ? ref25?.serenos_total ?? p.serenos_total : p.serenos_total,
        serenos_x10k_hab: yr === 2026 ? ref25?.serenos_x10k_hab ?? p.serenos_x10k_hab : p.serenos_x10k_hab,
        serenos_x100k_hab: yr === 2026 ? ref25?.serenos_x100k_hab ?? p.serenos_x100k_hab : p.serenos_x100k_hab,
        patrullas_operativas: yr === 2026 ? ref25?.patrullas_operativas ?? p.patrullas_operativas : p.patrullas_operativas,
        patrullas_op_x100k_hab: yr === 2026 ? ref25?.patrullas_op_x100k_hab ?? p.patrullas_op_x100k_hab : p.patrullas_op_x100k_hab,
        camaras_operativas: yr === 2026 ? ref25?.camaras_operativas ?? p.camaras_operativas : p.camaras_operativas,
        camaras_op_x10k_hab: yr === 2026 ? ref25?.camaras_op_x10k_hab ?? p.camaras_op_x10k_hab : p.camaras_op_x10k_hab,
        camaras_op_x100k_hab: yr === 2026 ? ref25?.camaras_op_x100k_hab ?? p.camaras_op_x100k_hab : p.camaras_op_x100k_hab,
        sunat_empresas_juridicas_20: p.sunat_empresas_juridicas_20,
        empresas_juridicas_x1k_hab: p.empresas_juridicas_x1k_hab,
        tiene_registro_renamu: hasRen,
        indice_operativo_municipal: opCalc,
        indice_exposicion_riesgo: useExact25 ? ref25.indice_exposicion_riesgo : expoCalc,
        indice_capacidad_respuesta: useExact25 ? ref25.indice_capacidad_respuesta : capCalc,
        indice_brecha_prioridad: useExact25 ? ref25.indice_brecha_prioridad : gapCalc.brecha,
        categoria_prioridad: useExact25 ? ref25.categoria_prioridad : gapCalc.categoria,
        denuncias_2026_m3: ref25?.denuncias_extorsion_2026_m3 ?? 0,
      };
    });

    const urbDev = rows
      .filter((r) => (r.poblacion ?? 0) >= 20000 && r.devengado_per_capita !== null)
      .map((r) => r.devengado_per_capita as number);
    const urbTasa = rows
      .filter((r) => (r.poblacion ?? 0) >= 20000 && r.tasa_x100k !== null)
      .map((r) => r.tasa_x100k as number);
    const urbSer = rows
      .filter((r) => (r.poblacion ?? 0) >= 20000 && r.serenos_x100k_hab !== null)
      .map((r) => r.serenos_x100k_hab as number);
    const urbPat = rows
      .filter((r) => (r.poblacion ?? 0) >= 20000 && r.patrullas_op_x100k_hab !== null)
      .map((r) => r.patrullas_op_x100k_hab as number);
    const urbCam = rows
      .filter((r) => (r.poblacion ?? 0) >= 20000 && r.camaras_op_x100k_hab !== null)
      .map((r) => r.camaras_op_x100k_hab as number);

    const out = {
      rows,
      urbanMedianDev: computeMedian(urbDev),
      urbanMedianTasa: computeMedian(urbTasa),
      urbanMedianSer: computeMedian(urbSer),
      urbanMedianPat: computeMedian(urbPat),
      urbanMedianCam: computeMedian(urbCam),
    };
    if (districtsByYear.has(yr)) datasetCache.set(yr, out);
    return out;
  }

  let currentDataset = buildExplorerDataset(explorerYear);

  // 1. Tendencia Histórica 2022–2026* (Nacional, Departamento o Distrito)
  const selEvoScope = document.getElementById("evo-scope-select") as HTMLSelectElement | null;

  function populateEvoScopeSelect() {
    if (!selEvoScope) return;
    const prev = selEvoScope.value || "PERU";
    const dptoCounts = new Map<string, number>();
    for (const dp of resumen.department_2025) {
      dptoCounts.set(dp.departamento_nombre, dp.denuncias_extorsion);
    }
    const dptos = Array.from(new Set(districts2025.map((d) => d.departamento_nombre))).sort(
      (a, b) => (dptoCounts.get(b) ?? 0) - (dptoCounts.get(a) ?? 0) || a.localeCompare(b, "es")
    );
    const topDists = [...districts2025]
      .filter((d) => d.denuncias_extorsion_2025 > 0 || d.denuncias_extorsion_2022 > 0)
      .sort((a, b) => b.denuncias_extorsion_2025 - a.denuncias_extorsion_2025)
      .slice(0, 60);

    selEvoScope.innerHTML =
      `<option value="PERU">Todo el Perú (Nacional)</option>` +
      `<optgroup label="Por Departamento (25 · ordenados por denuncias 2025)">` +
      dptos
        .map(
          (dp) =>
            `<option value="DPTO:${escapeHtml(dp)}">${escapeHtml(dp)} (${fmtInt(dptoCounts.get(dp) ?? 0)} den.)</option>`
        )
        .join("") +
      `</optgroup>` +
      `<optgroup label="Top 60 Distritos por extorsión">` +
      topDists
        .map(
          (d) =>
            `<option value="DIST:${d.ubigeo}">${escapeHtml(d.distrito_nombre)} (${escapeHtml(d.departamento_nombre.slice(0, 4))} · ${fmtInt(d.denuncias_extorsion_2025)} den.)</option>`
        )
        .join("") +
      `</optgroup>`;

    if (Array.from(selEvoScope.options).some((o) => o.value === prev)) {
      selEvoScope.value = prev;
    }
  }
  populateEvoScopeSelect();

  function renderEvolution() {
    if (!evoChart) return;
    const scope = selEvoScope?.value || "PERU";
    const titleEl = document.getElementById("evo-card-title");
    const noteEl = document.getElementById("evo-card-note");

    interface EvoPoint {
      anio: number;
      es_anio_parcial: boolean;
      denuncias: number;
      pim: number;
      dev: number;
      extra: string;
    }

    let labelTitle = "Todo el Perú (Nacional)";
    let points: EvoPoint[] = resumen.yearly_evolution.map((y) => ({
      anio: y.anio,
      es_anio_parcial: y.es_anio_parcial,
      denuncias: y.denuncias,
      pim: y.pim_pp0030,
      dev: y.devengado_pp0030,
      extra: `${y.distritos_con_extorsion} distritos con denuncias`,
    }));

    if (scope.startsWith("DPTO:") && dptoByYear.size > 1) {
      const dpName = scope.slice(5);
      labelTitle = `Departamento de ${dpName}`;
      points = [2022, 2023, 2024, 2025, 2026].map((yr) => {
        const row = (dptoByYear.get(yr) || []).find((x) => x.departamento_nombre === dpName);
        return {
          anio: yr,
          es_anio_parcial: yr === 2026,
          denuncias: row?.denuncias_extorsion ?? 0,
          pim: row?.pim_pp0030 ?? 0,
          dev: row?.devengado_pp0030 ?? 0,
          extra: `${row?.distritos_con_denuncia ?? 0} de ${row?.n_distritos ?? 0} distritos`,
        };
      });
    } else if (scope.startsWith("DIST:") && panelByUbigeo) {
      const ub = scope.slice(5);
      const ref = prioLookup.get(ub);
      const series = (panelByUbigeo.get(ub) || []).sort((a, b) => a.anio - b.anio);
      if (series.length > 0) {
        labelTitle = `${ref?.distrito_nombre || series[0].distrito_nombre} (${ref?.departamento_nombre || series[0].departamento_nombre})`;
        points = series.map((s) => ({
          anio: s.anio,
          es_anio_parcial: s.es_anio_parcial,
          denuncias: s.denuncias_extorsion,
          pim: s.pim_pp0030,
          dev: s.devengado_pp0030,
          extra: `S/ ${fmtDec(s.devengado_pp0030_per_capita, 1)}/hab.`,
        }));
      }
    }

    const maxMoney = Math.max(...points.map((p) => Math.max(p.pim, p.dev)), 1);
    const useMillions = maxMoney >= 5_000_000;
    const divisor = useMillions ? 1e6 : 1e3;
    const unitLabel = useMillions ? "S/ Millones" : "S/ Miles";

    const p22 = points.find((p) => p.anio === 2022);
    const p25 = points.find((p) => p.anio === 2025);
    const p26 = points.find((p) => p.anio === 2026);

    if (titleEl) titleEl.textContent = `Tendencia Histórica (2022–2026*): ${labelTitle}`;
    if (noteEl && p22 && p25) {
      const diff = p25.denuncias - p22.denuncias;
      const trendWord = diff > 0 ? "empeoró" : diff < 0 ? "mejoró (redujo)" : "se mantuvo estable";
      const sign = diff > 0 ? "+" : "";
      const pctTxt = p22.denuncias > 0 ? ` (${sign}${((diff / p22.denuncias) * 100).toFixed(1)}%)` : "";
      noteEl.innerHTML = `<strong>Lectura (${escapeHtml(labelTitle)}):</strong> Entre 2022 y 2025 ${trendWord} en <strong>${sign}${fmtInt(diff)} denuncias${pctTxt}</strong> (<code>${fmtInt(p22.denuncias)} → ${fmtInt(p25.denuncias)}</code>). La barra final <strong>2026*</strong> (<code>${fmtInt(p26?.denuncias ?? 0)}</code>) cae visualmente porque SIDPOL solo cubre <strong>enero–marzo (3 meses)</strong>.`;
    }

    const yrs = points.map((y) =>
      y.es_anio_parcial ? `${y.anio}*\n(Solo ene–mar)` : y.anio === 2025 ? "2025\n(Año cierre)" : `${y.anio}`
    );

    const closedDenVals = points.filter((p) => !p.es_anio_parcial).map((p) => p.denuncias);
    const closedMeanDen =
      closedDenVals.length > 0 ? closedDenVals.reduce((a, b) => a + b, 0) / closedDenVals.length : 0;

    evoChart.setOption(
      {
        tooltip: {
          trigger: "axis",
          formatter: (params: any[]) => {
            const idx = params[0]?.dataIndex ?? 0;
            const yr = points[idx];
            if (!yr) return "";
            const ejec = yr.pim > 0 ? (yr.dev / yr.pim) * 100 : 0;
            const note = yr.es_anio_parcial ? " <em>(Parcial: SIDPOL ene–mar / MEF ene–oct)</em>" : " <em>(12 meses)</em>";
            return `<strong>${escapeHtml(labelTitle)} · ${yr.anio}</strong>${note}<br/>
              Denuncias extorsión: <b>${fmtInt(yr.denuncias)}</b> (${escapeHtml(yr.extra)})<br/>
              PIM asignado PP 0030: <b>${fmtMillions(yr.pim)}</b><br/>
              Devengado ejecutado: <b>${fmtMillions(yr.dev)}</b> (${fmtDec(ejec, 1)}% ejec.)`;
          },
        },
        legend: {
          data: [
            "Denuncias extorsión (barras)",
            `Presupuesto asignado PIM (${unitLabel})`,
            `Gasto ejecutado Devengado (${unitLabel})`,
          ],
          bottom: 0,
          textStyle: { fontSize: 12 },
        },
        grid: { top: 42, left: 62, right: 68, bottom: 60 },
        xAxis: { type: "category", data: yrs, axisLabel: { fontSize: 12 } },
        yAxis: [
          { type: "value", name: "Denuncias", minInterval: 1, splitLine: { lineStyle: { color: "#efefef" } } },
          { type: "value", name: `${unitLabel} (PP 0030)`, splitLine: { show: false } },
        ],
        series: [
          {
            name: "Denuncias extorsión (barras)",
            type: "bar",
            barMaxWidth: 38,
            label: {
              show: true,
              position: "top",
              fontSize: 11,
              fontWeight: 600,
              formatter: (p: any) => {
                const yr = points[p.dataIndex];
                return yr?.es_anio_parcial ? `${fmtInt(p.value)} (3m)` : fmtInt(p.value);
              },
            },
            data: points.map((y) => ({
              value: y.denuncias,
              itemStyle: { color: y.es_anio_parcial ? "#c78d4e" : "#9f2f2d", borderRadius: [4, 4, 0, 0] },
            })),
            markLine:
              closedMeanDen > 0
                ? {
                    silent: true,
                    symbol: "none",
                    lineStyle: { type: "dashed", color: "#8c8982", width: 1.4 },
                    label: {
                      position: "insideStartTop",
                      formatter: `Prom. anual 2022–2025: ${fmtInt(closedMeanDen)}`,
                      fontSize: 11,
                      color: "#5f5e5a",
                    },
                    data: [{ yAxis: Number(closedMeanDen.toFixed(1)) }],
                  }
                : undefined,
          },
          {
            name: `Presupuesto asignado PIM (${unitLabel})`,
            type: "line",
            yAxisIndex: 1,
            symbolSize: 7,
            itemStyle: { color: "#5f5e5a" },
            lineStyle: { type: "dashed", width: 2 },
            data: points.map((y) => Number((y.pim / divisor).toFixed(2))),
          },
          {
            name: `Gasto ejecutado Devengado (${unitLabel})`,
            type: "line",
            yAxisIndex: 1,
            symbolSize: 7,
            itemStyle: { color: "#1f6c9f" },
            lineStyle: { width: 2.5 },
            data: points.map((y) => Number((y.dev / divisor).toFixed(2))),
          },
        ],
      },
      true
    );
  }
  renderEvolution();
  selEvoScope?.addEventListener("change", renderEvolution);

  // 1B. Estacionalidad Mensual (Ene–Dic): Denuncias SIDPOL y Gasto Mensual PP 0030 (MEF)
  const MONTH_LABELS = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"];
  const YEAR_COLORS: Record<number, string> = {
    2022: "#9a9994",
    2023: "#5c7cba",
    2024: "#d9822b",
    2025: "#9f2f2d",
    2026: "#1f6c9f",
  };
  let monthlyMode: "den_years" | "mef_years" | "dual_year" = "den_years";
  const selMonthlyYear = document.getElementById("monthly-year-select") as HTMLSelectElement | null;
  const selMonthlyScope = document.getElementById("monthly-scope-select") as HTMLSelectElement | null;

  if (selMonthlyScope && resumen.monthly_by_dpto) {
    const dptos = Object.keys(resumen.monthly_by_dpto).sort();
    selMonthlyScope.innerHTML =
      `<option value="PERU">Todo el Perú (Nacional)</option>` +
      dptos.map((dp) => `<option value="${escapeHtml(dp)}">${escapeHtml(dp)}</option>`).join("");
  }

  function renderMonthlyChart() {
    if (!monthlyChart) return;
    const scope = selMonthlyScope?.value || "PERU";
    const scopeLabel = scope === "PERU" ? "Todo el Perú" : `Departamento de ${scope}`;
    const rawPts: MonthlyPoint[] =
      scope === "PERU" ? resumen.monthly_national || [] : resumen.monthly_by_dpto?.[scope] || [];
    const titleEl = document.getElementById("monthly-card-title");
    const noteEl = document.getElementById("monthly-card-note");

    if (selMonthlyYear) {
      selMonthlyYear.style.display = monthlyMode === "dual_year" ? "inline-block" : "none";
    }

    if (rawPts.length === 0) {
      if (noteEl) noteEl.textContent = "Sin serie mensual exportada todavía (ejecutar Fase 2 y Fase 7).";
      return;
    }

    // Calcular mes pico histórico (2022-2025) de denuncias y gasto
    const closedPts = rawPts.filter((p) => p.anio >= 2022 && p.anio <= 2025);
    const denByMonth = Array.from({ length: 12 }, (_, i) => {
      const vals = closedPts.filter((p) => p.mes === i + 1 && p.denuncias !== null).map((p) => p.denuncias as number);
      return vals.length ? vals.reduce((a, b) => a + b, 0) / vals.length : 0;
    });
    const devByMonth = Array.from({ length: 12 }, (_, i) => {
      const vals = closedPts
        .filter((p) => p.mes === i + 1 && p.devengado_pp0030 !== null)
        .map((p) => p.devengado_pp0030 as number);
      return vals.length ? vals.reduce((a, b) => a + b, 0) / vals.length : 0;
    });
    const peakDenIdx = denByMonth.indexOf(Math.max(...denByMonth));
    const lowDenIdx = denByMonth.indexOf(Math.min(...denByMonth));
    const peakDevIdx = devByMonth.indexOf(Math.max(...devByMonth));
    const janDev = devByMonth[0];

    if (noteEl) {
      noteEl.innerHTML = `<strong>Hallazgo estacional (${escapeHtml(scopeLabel)}, promedio 2022–2025):</strong> Las denuncias llegan a su pico en <strong>${MONTH_LABELS[peakDenIdx]}</strong> (prom. <code>${fmtInt(denByMonth[peakDenIdx])}</code>/mes) y su mínimo en <strong>${MONTH_LABELS[lowDenIdx]}</strong> (<code>${fmtInt(denByMonth[lowDenIdx])}</code>/mes). En contraste, el gasto municipal PP 0030 arranca en Enero con <code>${fmtMillions(janDev)}</code> y concentra su pico recién en <strong>${MONTH_LABELS[peakDevIdx]}</strong> (<code>${fmtMillions(devByMonth[peakDevIdx])}</code>). <em>(2026*: SIDPOL llega a mar; MEF a oct.)</em>`;
    }

    const years = [2022, 2023, 2024, 2025, 2026];
    const avgMonthlyDen2225 = denByMonth.reduce((a, b) => a + b, 0) / 12;
    const avgMonthlyDev2225 = devByMonth.reduce((a, b) => a + b, 0) / 12;

    if (monthlyMode === "den_years") {
      if (titleEl) titleEl.textContent = `Denuncias Mensuales de Extorsión (2022–2026*) — ${scopeLabel}`;
      monthlyChart.setOption(
        {
          tooltip: { trigger: "axis" },
          legend: { data: years.map((y) => (y === 2026 ? "2026* (ene–mar)" : String(y))), bottom: 0 },
          grid: { top: 28, left: 60, right: 24, bottom: 52 },
          xAxis: { type: "category", data: MONTH_LABELS },
          yAxis: { type: "value", name: "Denuncias / mes", minInterval: 1, splitLine: { lineStyle: { color: "#efefef" } } },
          series: years.map((yr, idx) => {
            const name = yr === 2026 ? "2026* (ene–mar)" : String(yr);
            return {
              name,
              type: "line",
              symbolSize: yr >= 2025 ? 7 : 5,
              lineStyle: { width: yr === 2025 ? 3 : yr === 2026 ? 2.8 : 1.8, type: yr === 2026 ? "dashed" : "solid" },
              itemStyle: { color: YEAR_COLORS[yr] },
              data: MONTH_LABELS.map((_, mIdx) => {
                const hit = rawPts.find((p) => p.anio === yr && p.mes === mIdx + 1);
                return hit && hit.denuncias !== null ? hit.denuncias : null;
              }),
              markLine:
                idx === 0 && avgMonthlyDen2225 > 0
                  ? {
                      silent: true,
                      symbol: "none",
                      lineStyle: { type: "dashed", color: "#6b7280", width: 1.4 },
                      label: {
                        position: "insideEndTop",
                        formatter: `Prom. mensual 2022–2025: ${fmtInt(avgMonthlyDen2225)}`,
                        fontSize: 11,
                        color: "#4b5563",
                      },
                      data: [{ yAxis: Number(avgMonthlyDen2225.toFixed(1)) }],
                    }
                  : undefined,
            };
          }),
        },
        true
      );
      return;
    }

    if (monthlyMode === "mef_years") {
      const maxDev = Math.max(...rawPts.map((p) => p.devengado_pp0030 ?? 0), 1);
      const useMillions = maxDev >= 5_000_000;
      const div = useMillions ? 1e6 : 1e3;
      const unitTxt = useMillions ? "S/ Millones" : "S/ Miles";
      if (titleEl) titleEl.textContent = `Gasto Mensual Ejecutado PP 0030 (Devengado MEF 2022–2026*) — ${scopeLabel}`;
      const avgMonthlyDevScaled = Number((avgMonthlyDev2225 / div).toFixed(2));

      monthlyChart.setOption(
        {
          tooltip: {
            trigger: "axis",
            valueFormatter: (val: any) => (val === null || val === undefined ? "Sin reporte" : `${fmtDec(Number(val), 2)} ${unitTxt}`),
          },
          legend: { data: years.map((y) => (y === 2026 ? "2026* (ene–oct)" : String(y))), bottom: 0 },
          grid: { top: 28, left: 62, right: 24, bottom: 52 },
          xAxis: { type: "category", data: MONTH_LABELS },
          yAxis: { type: "value", name: unitTxt, splitLine: { lineStyle: { color: "#efefef" } } },
          series: years.map((yr, idx) => {
            const name = yr === 2026 ? "2026* (ene–oct)" : String(yr);
            return {
              name,
              type: "line",
              symbolSize: yr >= 2025 ? 7 : 5,
              lineStyle: { width: yr === 2025 ? 3 : yr === 2026 ? 2.8 : 1.8, type: yr === 2026 ? "dashed" : "solid" },
              itemStyle: { color: YEAR_COLORS[yr] },
              data: MONTH_LABELS.map((_, mIdx) => {
                const hit = rawPts.find((p) => p.anio === yr && p.mes === mIdx + 1);
                return hit && hit.devengado_pp0030 !== null ? Number((hit.devengado_pp0030 / div).toFixed(2)) : null;
              }),
              markLine:
                idx === 0 && avgMonthlyDevScaled > 0
                  ? {
                      silent: true,
                      symbol: "none",
                      lineStyle: { type: "dashed", color: "#6b7280", width: 1.4 },
                      label: {
                        position: "insideStartTop",
                        formatter: `Prom. mensual 2022–2025: ${fmtDec(avgMonthlyDevScaled, 2)} ${unitTxt}`,
                        fontSize: 11,
                        color: "#4b5563",
                      },
                      data: [{ yAxis: avgMonthlyDevScaled }],
                    }
                  : undefined,
            };
          }),
        },
        true
      );
      return;
    }

    // Modo dual_year: cruce denuncias mensuales vs gasto devengado mensual en año elegido
    const yr = Number(selMonthlyYear?.value || "2025");
    const yrPts = MONTH_LABELS.map((_, idx) => rawPts.find((p) => p.anio === yr && p.mes === idx + 1));
    const maxDev = Math.max(...yrPts.map((p) => p?.devengado_pp0030 ?? 0), 1);
    const useMillions = maxDev >= 5_000_000;
    const div = useMillions ? 1e6 : 1e3;
    const unitTxt = useMillions ? "S/ Millones" : "S/ Miles";
    const yrLabel = yr === 2026 ? "2026* (parcial)" : String(yr);
    if (titleEl) titleEl.textContent = `Cruce Mensual (${yrLabel}): Denuncias vs. Gasto Devengado PP 0030 — ${scopeLabel}`;

    monthlyChart.setOption(
      {
        tooltip: { trigger: "axis" },
        legend: { data: ["Denuncias extorsión (barras)", `Devengado mensual PP 0030 (${unitTxt})`], bottom: 0 },
        grid: { top: 28, left: 56, right: 64, bottom: 52 },
        xAxis: { type: "category", data: MONTH_LABELS },
        yAxis: [
          { type: "value", name: "Denuncias", minInterval: 1, splitLine: { lineStyle: { color: "#efefef" } } },
          { type: "value", name: unitTxt, splitLine: { show: false } },
        ],
        series: [
          {
            name: "Denuncias extorsión (barras)",
            type: "bar",
            barMaxWidth: 24,
            itemStyle: { color: "#9f2f2d", borderRadius: [3, 3, 0, 0] },
            data: yrPts.map((p) => (p && p.denuncias !== null ? p.denuncias : null)),
          },
          {
            name: `Devengado mensual PP 0030 (${unitTxt})`,
            type: "line",
            yAxisIndex: 1,
            symbolSize: 7,
            lineStyle: { width: 2.8, color: "#1f6c9f" },
            itemStyle: { color: "#1f6c9f" },
            data: yrPts.map((p) => (p && p.devengado_pp0030 !== null ? Number((p.devengado_pp0030 / div).toFixed(2)) : null)),
          },
        ],
      },
      true
    );
  }

  renderMonthlyChart();
  document.querySelectorAll<HTMLButtonElement>("[data-monthly-mode]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-monthly-mode]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      monthlyMode = (btn.dataset.monthlyMode as typeof monthlyMode) || "den_years";
      renderMonthlyChart();
    });
  });
  selMonthlyYear?.addEventListener("change", renderMonthlyChart);
  selMonthlyScope?.addEventListener("change", renderMonthlyChart);

  // 2. Mapa Multianual + Ranking (Departamento o Top 15 Distritos con animación Bar Chart Race)
  function renderMapAndDpto() {
    const yearData = dptoByYear.get(activeMapYear) || dptoByYear.get(2025) || [];
    const distYearData = districtsByYear.get(activeMapYear) || districtsByYear.get(2025) || [];
    const yrEvo = evoByYear.get(activeMapYear);
    const yrLabel = activeMapYear === 2026 ? "2026* (ene–mar)" : String(activeMapYear);
    const yrWatermark = activeMapYear === 2026 ? "2026*" : String(activeMapYear);

    const mapTitleEl = document.getElementById("map-card-title");
    const mapSubEl = document.getElementById("map-card-sub");
    const btnBackPeru = document.getElementById("btn-map-back-peru") as HTMLButtonElement | null;
    const rankTitleEl = document.getElementById("rank-card-title");
    const rankSubEl = document.getElementById("rank-card-sub");
    const summaryEl = document.getElementById("year-scope-summary");

    const labelMap: Record<MetricKey, string> = {
      tasa_extorsion_x100k: "Tasa por 100k hab.",
      denuncias_extorsion: "Denuncias registradas",
      devengado_pp0030_per_capita: "Gasto ejecutado (S/ / hab.)",
      pct_ejecucion: "% Ejecución del presupuesto",
    };
    const paletteMap: Record<MetricKey, string[]> = {
      tasa_extorsion_x100k: ["#f7f6f3", "#f4b9b8", "#9f2f2d"],
      denuncias_extorsion: ["#f7f6f3", "#b8b6b0", "#1f2326"],
      devengado_pp0030_per_capita: ["#f7f6f3", "#a8d3ef", "#1f6c9f"],
      pct_ejecucion: ["#fdeceb", "#f6d799", "#2e7d32"],
    };

    const activeDptoCode = selectedMapDpto ? dptoNameToCode.get(selectedMapDpto) || "" : "";
    const isDrilledDpto = Boolean(selectedMapDpto && activeDptoCode && dptoGeoCache.has(activeDptoCode));
    if (btnBackPeru) btnBackPeru.hidden = !selectedMapDpto;

    const getDistMetric = (r: PanelRow): number => {
      if (dptoMetric === "denuncias_extorsion") return r.denuncias_extorsion;
      if (dptoMetric === "tasa_extorsion_x100k") return r.tasa_extorsion_x100k ?? 0;
      if (dptoMetric === "devengado_pp0030_per_capita") return r.devengado_pp0030_per_capita ?? 0;
      return r.pct_ejecucion_pp0030 ?? 0;
    };

    if (isDrilledDpto && selectedMapDpto) {
      const geoObj = dptoGeoCache.get(activeDptoCode);
      const geoCount = Array.isArray(geoObj?.features) ? geoObj.features.length : 0;
      const dptoDistAll = distYearData.filter((d) => d.departamento_nombre === selectedMapDpto);
      if (mapTitleEl) mapTitleEl.textContent = `Mapa Distrital de ${selectedMapDpto} (${yrLabel})`;
      if (mapSubEl) {
        mapSubEl.textContent = `${geoCount} de ${dptoDistAll.length} distritos mapeados · Rueda del mouse = zoom, clic = ver ficha abajo`;
      }
      if (rankTitleEl) {
        rankTitleEl.textContent = `Top 15 Distritos de ${selectedMapDpto} — ${labelMap[dptoMetric]} (${yrLabel})`;
      }
      if (rankSubEl) {
        rankSubEl.textContent = `Ranking distrital dentro de ${selectedMapDpto} · Haz clic en una barra para ver ficha`;
      }
    } else {
      if (mapTitleEl) mapTitleEl.textContent = `Mapa Departamental del Perú (${yrLabel})`;
      if (mapSubEl) {
        mapSubEl.textContent = "Haz clic en un departamento para ampliar su mapa por distritos";
      }
      if (rankTitleEl) {
        rankTitleEl.textContent =
          rankScope === "dpto"
            ? `Top 14 Departamentos — ${labelMap[dptoMetric]} (${yrLabel})`
            : `Top 15 Distritos del Perú — ${labelMap[dptoMetric]} (${yrLabel})`;
      }
      if (rankSubEl) {
        rankSubEl.textContent =
          rankScope === "dpto"
            ? "Haz clic en un departamento para abrir su mapa por distritos"
            : activeMapYear === 2026
            ? "Corte parcial ene–mar SIDPOL · Haz clic en un distrito para inspeccionarlo abajo"
            : "Unidad real distrital del proyecto · Haz clic en un distrito para inspeccionarlo abajo";
      }
    }

    if (summaryEl && yrEvo) {
      if (selectedMapDpto) {
        const dptoDistYear = distYearData.filter((d) => d.departamento_nombre === selectedMapDpto);
        const denSum = dptoDistYear.reduce((s, r) => s + r.denuncias_extorsion, 0);
        const conDen = dptoDistYear.filter((r) => r.denuncias_extorsion > 0).length;
        summaryEl.innerHTML = `<strong>Zoom ${escapeHtml(selectedMapDpto)} (${yrLabel}):</strong> <code>${fmtInt(denSum)}</code> denuncias en <strong>${conDen} de ${dptoDistYear.length} distritos</strong> del departamento. Pasa el cursor sobre cualquier distrito para ver sus métricas o clic para abrir su ficha.`;
      } else {
        const nDistCon = yrEvo.distritos_con_extorsion;
        const nDistCero = Math.max(0, 1892 - nDistCon);
        const pctCon = ((nDistCon / 1892) * 100).toFixed(1);
        const partialNote = activeMapYear === 2026 ? " (parcial ene–mar SIDPOL; MEF hasta oct)" : "";
        summaryEl.innerHTML = `<strong>Resumen ${yrLabel}:</strong> <code>${fmtInt(yrEvo.denuncias)}</code> denuncias concentradas en <strong>${nDistCon} de 1,892 distritos (${pctCon}%)</strong>${partialNote}. Los otros <strong>${fmtInt(nDistCero)} distritos</strong> (mayormente rurales) registran <code>0</code> denuncias.`;
      }
    }

    const dptoMap = new Map(yearData.map((d) => [d.departamento_nombre, d]));
    let globalMapMax = dptoMetric === "pct_ejecucion" ? 100 : 1;
    if (dptoMetric !== "pct_ejecucion") {
      for (const yr of [2022, 2023, 2024, 2025]) {
        const rowsYr = dptoByYear.get(yr);
        if (!rowsYr) continue;
        for (const r of rowsYr) {
          if (r[dptoMetric] > globalMapMax) globalMapMax = r[dptoMetric];
        }
      }
      if (globalMapMax <= 1) {
        const vals = yearData.map((d) => d[dptoMetric]);
        globalMapMax = Math.max(1, ...vals);
      }
    }

    const curMapSig = `${dptoMetric}|${selectedMapDpto || "PERU"}|${dptoByYear.size}|${districtsByYear.size}`;
    const mapNotMerge = lastMapMetricSig !== curMapSig;
    lastMapMetricSig = curMapSig;

    if (mapChart) {
      if (isDrilledDpto && selectedMapDpto) {
        const dptoDistYear = distYearData.filter((d) => d.departamento_nombre === selectedMapDpto);
        const distByUb = new Map(dptoDistYear.map((r) => [r.ubigeo, r]));
        let dptoDistMax = dptoMetric === "pct_ejecucion" ? 100 : 1;
        if (dptoMetric !== "pct_ejecucion") {
          for (const yr of [2022, 2023, 2024, 2025]) {
            const rowsYr = districtsByYear.get(yr);
            if (!rowsYr) continue;
            for (const r of rowsYr) {
              if (r.departamento_nombre !== selectedMapDpto) continue;
              const v = getDistMetric(r);
              if (v > dptoDistMax) dptoDistMax = v;
            }
          }
          if (dptoDistMax <= 1) {
            for (const r of dptoDistYear) {
              const v = getDistMetric(r);
              if (v > dptoDistMax) dptoDistMax = v;
            }
          }
        }

        const geoObj = dptoGeoCache.get(activeDptoCode);
        const geoFeatures: any[] = Array.isArray(geoObj?.features) ? geoObj.features : [];
        const districtMapData = geoFeatures.map((f) => {
          const ub = String(f?.properties?.name || "").padStart(6, "0");
          const row = distByUb.get(ub);
          return {
            name: ub,
            value: row ? Number(getDistMetric(row).toFixed(2)) : 0,
            raw: row || null,
            geoProps: f?.properties || {},
          };
        });

        mapChart.setOption(
          {
            animationDuration: 450,
            animationDurationUpdate: 1100,
            animationEasingUpdate: "cubicInOut",
            tooltip: {
              trigger: "item",
              formatter: (params: any) => {
                const raw: PanelRow | null = params?.data?.raw || distByUb.get(String(params?.name || "").padStart(6, "0")) || null;
                const gp = params?.data?.geoProps || {};
                if (!raw) {
                  return `<strong>${escapeHtml(String(gp.distrito || params.name))}</strong> (${escapeHtml(String(gp.provincia || selectedMapDpto))})<br/>Sin registro en ${yrLabel}`;
                }
                return `<strong>${escapeHtml(raw.distrito_nombre)}</strong> (${escapeHtml(raw.provincia_nombre)} · ${yrLabel})<br/>
                  UBIGEO: <span class="mono">${raw.ubigeo}</span> · Pob.: ${fmtInt(raw.poblacion)}<br/>
                  Denuncias: <b>${fmtInt(raw.denuncias_extorsion)}</b><br/>
                  Tasa x100k hab.: <b>${fmtDec(raw.tasa_extorsion_x100k, 1)}</b><br/>
                  Gasto ejecutado/hab: <b>S/ ${fmtDec(raw.devengado_pp0030_per_capita, 1)}</b> (${fmtDec(raw.pct_ejecucion_pp0030, 1)}% ejec.)`;
              },
            },
            visualMap: {
              min: 0,
              max: dptoDistMax,
              left: 10,
              bottom: 10,
              text: ["Mayor", "Menor"],
              inRange: { color: paletteMap[dptoMetric] },
              calculable: false,
              itemWidth: 12,
              itemHeight: 88,
              textStyle: { fontSize: 11, color: "#5f5e5a" },
            },
            series: [
              {
                id: "peru-dpto-map",
                name: `${selectedMapDpto} — ${labelMap[dptoMetric]}`,
                type: "map",
                map: `dpto_${activeDptoCode}`,
                roam: true,
                layoutCenter: ["54%", "50%"],
                layoutSize: "90%",
                emphasis: {
                  label: {
                    show: true,
                    fontSize: 10.5,
                    color: "#111",
                    formatter: (p: any) => {
                      const r: PanelRow | null = p?.data?.raw || distByUb.get(String(p?.name || ""));
                      return r ? r.distrito_nombre : String(p?.data?.geoProps?.distrito || p?.name || "");
                    },
                  },
                  itemStyle: { areaColor: "#fbf3db", borderColor: "#111", borderWidth: 1.3 },
                },
                select: {
                  label: { show: false },
                  itemStyle: { areaColor: "#e1f3fe", borderColor: "#1f6c9f", borderWidth: 1.5 },
                },
                itemStyle: { borderColor: "#ffffff", borderWidth: 0.7 },
                data: districtMapData,
              },
            ],
          },
          mapNotMerge
        );
      } else {
        mapChart.setOption(
          {
            animationDuration: 450,
            animationDurationUpdate: 1350,
            animationEasingUpdate: "cubicInOut",
            tooltip: {
              trigger: "item",
              formatter: (params: any) => {
                const info = dptoMap.get(params.name);
                if (!info) return escapeHtml(params.name);
                return `<strong>${escapeHtml(info.departamento_nombre)} (${yrLabel})</strong><br/>
                  Distritos: ${info.n_distritos}<br/>
                  Denuncias: <b>${fmtInt(info.denuncias_extorsion)}</b><br/>
                  Tasa x100k hab.: <b>${fmtDec(info.tasa_extorsion_x100k, 1)}</b><br/>
                  Gasto ejecutado/hab: <b>S/ ${fmtDec(info.devengado_pp0030_per_capita, 1)}</b> (${fmtDec(info.pct_ejecucion, 1)}% ejec.)`;
              },
            },
            visualMap: {
              min: 0,
              max: globalMapMax,
              left: 10,
              bottom: 10,
              text: ["Mayor", "Menor"],
              inRange: { color: paletteMap[dptoMetric] },
              calculable: false,
              itemWidth: 12,
              itemHeight: 88,
              textStyle: { fontSize: 11, color: "#5f5e5a" },
            },
            series: [
              {
                id: "peru-dpto-map",
                name: labelMap[dptoMetric],
                type: "map",
                map: "peru",
                roam: false,
                emphasis: {
                  label: { show: true, fontSize: 11, color: "#111" },
                  itemStyle: { areaColor: "#fbf3db", borderColor: "#111", borderWidth: 1.2 },
                },
                select: {
                  label: { show: true, color: "#111" },
                  itemStyle: { areaColor: "#e1f3fe", borderColor: "#1f6c9f", borderWidth: 1.5 },
                },
                itemStyle: { borderColor: "#ffffff", borderWidth: 0.9 },
                data: yearData.map((d) => ({
                  name: d.departamento_nombre,
                  value: Number(d[dptoMetric].toFixed(2)),
                })),
              },
            ],
          },
          mapNotMerge
        );
      }
    }

    if (dptoChart) {
      const colorBar =
        dptoMetric === "tasa_extorsion_x100k"
          ? "#9f2f2d"
          : dptoMetric === "denuncias_extorsion"
          ? "#1f2326"
          : dptoMetric === "devengado_pp0030_per_capita"
          ? "#1f6c9f"
          : "#2e7d32";

      const effectiveRankScope = selectedMapDpto ? "distrito" : rankScope;
      const curRankSig = `${effectiveRankScope}|${selectedMapDpto || "PERU"}|${dptoMetric}|${dptoByYear.size}|${districtsByYear.size}`;
      const rankNotMerge = lastDptoRankSig !== curRankSig;
      lastDptoRankSig = curRankSig;

      const fmtMetricVal = (v: number): string =>
        dptoMetric === "pct_ejecucion"
          ? `${fmtDec(v, 1)}%`
          : dptoMetric === "denuncias_extorsion"
          ? fmtInt(v)
          : fmtDec(v, 1);

      if (effectiveRankScope === "dpto") {
        // Pool estable de los 25 departamentos en orden alfabético fijo; realtimeSort desliza barra + etiqueta como video
        const poolDptos = Array.from(
          new Set([
            ...Array.from(dpto2025Lookup.keys()),
            ...yearData.map((d) => d.departamento_nombre),
          ])
        ).sort((a, b) => a.localeCompare(b, "es"));

        let dptoXMax = dptoMetric === "pct_ejecucion" ? 100 : niceAxisMax(globalMapMax * 1.14);
        if (dptoMetric !== "pct_ejecucion" && dptoXMax <= 0) dptoXMax = 10;

        dptoChart.setOption(
          {
            animationDuration: 350,
            animationDurationUpdate: 1650,
            animationEasingUpdate: "linear",
            tooltip: {
              trigger: "axis",
              axisPointer: { type: "shadow" },
              formatter: (params: any[]) => {
                const dpName = params[0]?.name || "";
                const info = dptoMap.get(dpName);
                if (!info) return escapeHtml(dpName);
                return `<strong>${escapeHtml(info.departamento_nombre)} (${yrLabel})</strong><br/>
                  Denuncias: <b>${fmtInt(info.denuncias_extorsion)}</b> (${fmtDec(info.tasa_extorsion_x100k, 1)} x100k)<br/>
                  Ejecución PP 0030: <b>${fmtDec(info.pct_ejecucion, 1)}%</b> · S/ <b>${fmtDec(info.devengado_pp0030_per_capita, 1)}/hab.</b>`;
              },
            },
            grid: { top: 18, left: 112, right: 56, bottom: 28 },
            xAxis: {
              type: "value",
              min: 0,
              max: dptoXMax,
              splitLine: { lineStyle: { color: "#efefef" } },
              axisLabel: { fontSize: 11 },
            },
            yAxis: {
              type: "category",
              inverse: true,
              max: Math.min(13, Math.max(0, poolDptos.length - 1)),
              data: poolDptos,
              axisLabel: { fontSize: 11.5, width: 102, overflow: "truncate" },
              animationDuration: 350,
              animationDurationUpdate: 1150,
            },
            graphic: [
              {
                type: "text",
                right: 18,
                bottom: 36,
                silent: true,
                style: {
                  text: yrWatermark,
                  fill: "rgba(17, 24, 39, 0.08)",
                  font: "700 40px system-ui, sans-serif",
                },
              },
            ],
            series: [
              {
                id: "rank-dpto-bar",
                name: labelMap[dptoMetric],
                type: "bar",
                realtimeSort: true,
                barMaxWidth: 20,
                label: {
                  show: true,
                  position: "right",
                  valueAnimation: true,
                  fontSize: 10.5,
                  formatter: (p: any) => fmtMetricVal(Number(p.value) || 0),
                },
                data: poolDptos.map((dpName) => {
                  const row = dptoMap.get(dpName);
                  return {
                    value: row ? Number(row[dptoMetric].toFixed(2)) : 0,
                    rawType: "dpto",
                    name: dpName,
                  };
                }),
                itemStyle: { color: colorBar, borderRadius: [0, 4, 4, 0] },
              },
            ],
          },
          rankNotMerge
        );
      } else {
        const getVal = (r: PanelRow): number => {
          if (dptoMetric === "denuncias_extorsion") return r.denuncias_extorsion;
          if (dptoMetric === "tasa_extorsion_x100k") return r.tasa_extorsion_x100k ?? 0;
          if (dptoMetric === "devengado_pp0030_per_capita") return r.devengado_pp0030_per_capita ?? 0;
          return r.pct_ejecucion_pp0030 ?? 0;
        };

        // Pool estable de distritos Top 20 en cualquier año para Bar Chart Race distrital (nacional o dentro del dpto seleccionado)
        const poolDistMap = new Map<string, PanelRow>();
        let distXMax = dptoMetric === "pct_ejecucion" ? 100 : 10;
        for (const yr of [2022, 2023, 2024, 2025, 2026]) {
          const rowsYr = districtsByYear.get(yr);
          if (!rowsYr) continue;
          const scopedRows = selectedMapDpto
            ? rowsYr.filter((d) => d.departamento_nombre === selectedMapDpto)
            : rowsYr;
          const basePool =
            selectedMapDpto || dptoMetric === "denuncias_extorsion"
              ? scopedRows
              : scopedRows.filter((d) => (d.poblacion ?? 0) >= 20000);
          const rankedYr = [...basePool]
            .filter((r) => dptoMetric !== "pct_ejecucion" || (r.pim_pp0030 > 0 && r.denuncias_extorsion > 0))
            .sort((a, b) => getVal(b) - getVal(a));
          for (const r of rankedYr.slice(0, 20)) {
            if (!poolDistMap.has(r.ubigeo)) poolDistMap.set(r.ubigeo, r);
            if (dptoMetric !== "pct_ejecucion" && yr <= 2025) {
              const v = getVal(r);
              if (v > distXMax) distXMax = v;
            }
          }
        }
        if (poolDistMap.size === 0) {
          const fallbackRows = selectedMapDpto
            ? distYearData.filter((d) => d.departamento_nombre === selectedMapDpto)
            : distYearData;
          for (const r of fallbackRows.slice(0, 20)) poolDistMap.set(r.ubigeo, r);
        }
        const poolDist = Array.from(poolDistMap.values()).sort((a, b) => a.ubigeo.localeCompare(b.ubigeo));
        const distRowByUb = new Map(distYearData.map((r) => [r.ubigeo, r]));

        dptoChart.setOption(
          {
            animationDuration: 350,
            animationDurationUpdate: 1650,
            animationEasingUpdate: "linear",
            tooltip: {
              trigger: "axis",
              axisPointer: { type: "shadow" },
              formatter: (params: any[]) => {
                const raw: PanelRow = params[0]?.data?.raw;
                if (!raw) return "";
                return `<strong>${escapeHtml(raw.distrito_nombre)}</strong> (${escapeHtml(raw.departamento_nombre)})<br/>
                  Año ${yrLabel} · Pob.: ${fmtInt(raw.poblacion)}<br/>
                  Denuncias: <b>${fmtInt(raw.denuncias_extorsion)}</b> (${fmtDec(raw.tasa_extorsion_x100k, 1)} x100k)<br/>
                  Gasto/hab: <b>S/ ${fmtDec(raw.devengado_pp0030_per_capita, 1)}</b> (${fmtDec(raw.pct_ejecucion_pp0030, 1)}% ejec.)`;
              },
            },
            grid: { top: 18, left: 146, right: 56, bottom: 28 },
            xAxis: {
              type: "value",
              min: 0,
              max: dptoMetric === "pct_ejecucion" ? 100 : niceAxisMax(distXMax * 1.12),
              splitLine: { lineStyle: { color: "#efefef" } },
              axisLabel: { fontSize: 11 },
            },
            yAxis: {
              type: "category",
              inverse: true,
              max: Math.min(14, Math.max(0, poolDist.length - 1)),
              data: poolDist.map((d) =>
                selectedMapDpto ? d.distrito_nombre : `${d.distrito_nombre} (${d.departamento_nombre.slice(0, 3)})`
              ),
              axisLabel: { fontSize: 10.5, width: 136, overflow: "truncate" },
              animationDuration: 350,
              animationDurationUpdate: 1150,
            },
            graphic: [
              {
                type: "text",
                right: 18,
                bottom: 36,
                silent: true,
                style: {
                  text: yrWatermark,
                  fill: "rgba(17, 24, 39, 0.08)",
                  font: "700 40px system-ui, sans-serif",
                },
              },
            ],
            series: [
              {
                id: "rank-dist-bar",
                name: labelMap[dptoMetric],
                type: "bar",
                realtimeSort: true,
                barMaxWidth: 19,
                label: {
                  show: true,
                  position: "right",
                  valueAnimation: true,
                  fontSize: 10.5,
                  formatter: (p: any) => fmtMetricVal(Number(p.value) || 0),
                },
                data: poolDist.map((baseRow) => {
                  const active = distRowByUb.get(baseRow.ubigeo) || baseRow;
                  const eligible =
                    (selectedMapDpto !== null || dptoMetric === "denuncias_extorsion" || (active.poblacion ?? 0) >= 20000) &&
                    (dptoMetric !== "pct_ejecucion" || (active.pim_pp0030 > 0 && active.denuncias_extorsion > 0));
                  return {
                    value: eligible ? Number(getVal(active).toFixed(2)) : 0,
                    rawType: "distrito",
                    raw: active,
                  };
                }),
                itemStyle: { color: colorBar, borderRadius: [0, 4, 4, 0] },
              },
            ],
          },
          rankNotMerge
        );
      }
    }
  }
  renderMapAndDpto();

  const btnMapPlay = document.getElementById("btn-map-play") as HTMLButtonElement | null;
  const mapPlayIcon = document.getElementById("map-play-icon");
  const mapPlayLabel = document.getElementById("map-play-label");
  const mapYearSlider = document.getElementById("map-year-slider") as HTMLInputElement | null;
  const mapStoryEl = document.getElementById("map-timeline-story");
  const mapTimelineStops = document.querySelectorAll<HTMLButtonElement>("[data-map-timeline-idx]");

  function syncMapYearControls(yr: number) {
    const idx = Math.max(0, TIMELINE_YEARS.indexOf(yr as (typeof TIMELINE_YEARS)[number]));
    document.querySelectorAll<HTMLButtonElement>("[data-map-year]").forEach((b) => {
      b.classList.toggle("active", Number(b.dataset.mapYear || "2025") === yr);
    });
    if (mapYearSlider) mapYearSlider.value = String(idx);
    mapTimelineStops.forEach((s) => {
      s.classList.toggle("active", Number(s.dataset.mapTimelineIdx || "0") === idx);
    });
    if (mapStoryEl) mapStoryEl.innerHTML = YEAR_STORIES[yr] || "";
  }

  function stopMapPlayback() {
    if (mapPlayTimer !== null) {
      window.clearInterval(mapPlayTimer);
      mapPlayTimer = null;
    }
    pendingMapPlay = false;
    btnMapPlay?.classList.remove("is-playing");
    if (mapPlayIcon) mapPlayIcon.textContent = "▶";
    if (mapPlayLabel) mapPlayLabel.textContent = "Reproducir 2022–2026*";
  }

  function setMapYear(yr: number, fromPlayer = false) {
    if (!fromPlayer) stopMapPlayback();
    activeMapYear = yr;
    syncMapYearControls(yr);
    renderMapAndDpto();
  }

  function startMapPlayback() {
    if (mapPlayTimer !== null) {
      stopMapPlayback();
      return;
    }
    if (rankScope === "distrito" && districtsByYear.size < 4) {
      pendingMapPlay = true;
      if (mapPlayLabel) mapPlayLabel.textContent = "Cargando 2022–2026*...";
      return;
    }
    pendingMapPlay = false;
    btnMapPlay?.classList.add("is-playing");
    if (mapPlayIcon) mapPlayIcon.textContent = "⏸";
    if (mapPlayLabel) mapPlayLabel.textContent = "Pausar animación";

    let idx = TIMELINE_YEARS.indexOf(activeMapYear as (typeof TIMELINE_YEARS)[number]);
    if (idx < 0 || idx >= TIMELINE_YEARS.length - 1) {
      idx = 0;
      setMapYear(TIMELINE_YEARS[0], true);
    }
    mapPlayTimer = window.setInterval(() => {
      idx += 1;
      if (idx >= TIMELINE_YEARS.length) {
        stopMapPlayback();
        return;
      }
      setMapYear(TIMELINE_YEARS[idx], true);
    }, 2500);
  }

  btnMapPlay?.addEventListener("click", () => {
    if (mapPlayTimer !== null || pendingMapPlay) stopMapPlayback();
    else startMapPlayback();
  });

  mapYearSlider?.addEventListener("input", () => {
    const idx = Number(mapYearSlider.value || "3");
    const yr = TIMELINE_YEARS[idx] ?? 2025;
    setMapYear(yr);
  });

  mapTimelineStops.forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = Number(btn.dataset.mapTimelineIdx || "3");
      const yr = TIMELINE_YEARS[idx] ?? 2025;
      setMapYear(yr);
    });
  });

  document.querySelectorAll<HTMLButtonElement>("[data-map-year]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const yr = Number(btn.dataset.mapYear || "2025");
      setMapYear(yr);
    });
  });

  syncMapYearControls(activeMapYear);

  document.querySelectorAll<HTMLButtonElement>("[data-dpto-metric]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-dpto-metric]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      dptoMetric = btn.dataset.dptoMetric as MetricKey;
      renderMapAndDpto();
    });
  });

  document.querySelectorAll<HTMLButtonElement>("[data-rank-scope]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-rank-scope]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      rankScope = (btn.dataset.rankScope as "dpto" | "distrito") || "dpto";
      renderMapAndDpto();
    });
  });

  async function drillIntoDepartment(dptoName: string) {
    if (!dptoName) return;
    const ccdd = dptoNameToCode.get(dptoName);
    if (!ccdd) {
      selDpto.value = dptoName;
      populateProvinciaDropdown();
      if (selProv) selProv.value = "ALL";
      selectedUbigeo = "";
      currentTablePage = 1;
      updateExplorer();
      return;
    }
    selectedMapDpto = dptoName;
    const mapSubEl = document.getElementById("map-card-sub");
    if (!dptoGeoCache.has(ccdd)) {
      if (mapSubEl) mapSubEl.textContent = `Cargando mapa distrital de ${dptoName}...`;
      try {
        const res = await fetch(`${base}data/dptos/${ccdd}.geojson`);
        if (res.ok) {
          const geoJson = await res.json();
          echarts.registerMap(`dpto_${ccdd}`, geoJson);
          dptoGeoCache.set(ccdd, geoJson);
        }
      } catch {
        /* Fallback si falla la carga de polígonos */
      }
    }
    selDpto.value = dptoName;
    populateProvinciaDropdown();
    if (selProv) selProv.value = "ALL";
    selectedUbigeo = "";
    currentTablePage = 1;
    renderMapAndDpto();
    updateExplorer();
  }

  function exitDepartmentMap() {
    selectedMapDpto = null;
    renderMapAndDpto();
  }

  function focusDistrictFromVisual(rawDist: PanelRow) {
    if ((rawDist.poblacion ?? 0) < 20000) selSize.value = "ALL";
    selDpto.value = rawDist.departamento_nombre;
    populateProvinciaDropdown();
    if (selProv) selProv.value = "ALL";
    selDiag.value = "ALL";
    selCat.value = "ALL";
    inpSearch.value = "";
    selectedUbigeo = rawDist.ubigeo;
    const sortedRows = sortRowsByColumn(getFilteredAndSorted());
    const idxInTable = sortedRows.findIndex((r) => r.ubigeo === rawDist.ubigeo);
    currentTablePage = idxInTable >= 0 ? Math.floor(idxInTable / TABLE_PAGE_SIZE) + 1 : 1;
    updateExplorer();
    document.getElementById("explorador")?.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  mapChart?.on("click", (params: any) => {
    if (selectedMapDpto) {
      const distYearData = districtsByYear.get(activeMapYear) || districtsByYear.get(2025) || [];
      const ub = String(params?.name || "").padStart(6, "0");
      const rawDist: PanelRow | null =
        params?.data?.raw || distYearData.find((r) => r.ubigeo === ub) || null;
      if (rawDist) focusDistrictFromVisual(rawDist);
    } else if (params?.name && dpto2025Lookup.has(params.name)) {
      void drillIntoDepartment(params.name);
    }
  });

  dptoChart?.on("click", (params: any) => {
    if (params?.data?.rawType === "distrito" && params?.data?.raw?.ubigeo) {
      focusDistrictFromVisual(params.data.raw as PanelRow);
    } else if (params?.name && dpto2025Lookup.has(params.name)) {
      void drillIntoDepartment(params.name);
    }
  });

  document.getElementById("btn-map-back-peru")?.addEventListener("click", () => {
    exitDepartmentMap();
  });

  document.getElementById("btn-reset-dpto")?.addEventListener("click", () => {
    selDpto.value = "ALL";
    populateProvinciaDropdown();
    if (selProv) selProv.value = "ALL";
    selectedUbigeo = "";
    currentTablePage = 1;
    exitDepartmentMap();
    updateExplorer();
  });

  function populateProvinciaDropdown() {
    if (!selProv) return;
    const prevProv = selProv.value || "ALL";
    const dp = selDpto.value;
    const sourceRows = dp === "ALL" ? districts2025 : districts2025.filter((d) => d.departamento_nombre === dp);
    const provs = Array.from(new Set(sourceRows.map((d) => d.provincia_nombre).filter(Boolean))).sort((a, b) =>
      a.localeCompare(b, "es")
    );
    selProv.innerHTML =
      `<option value="ALL">Todas (${provs.length} prov.)</option>` +
      provs.map((pr) => `<option value="${escapeHtml(pr)}">${escapeHtml(pr)}</option>`).join("");
    selProv.value = provs.includes(prevProv) ? prevProv : "ALL";
  }

  function populateDropdowns() {
    const prevDpto = selDpto.value;
    const dptos = Array.from(new Set(districts2025.map((d) => d.departamento_nombre))).sort();
    selDpto.innerHTML =
      `<option value="ALL">Todos (${dptos.length} dptos.)</option>` +
      dptos.map((dp) => `<option value="${escapeHtml(dp)}">${escapeHtml(dp)}</option>`).join("");
    if (dptos.includes(prevDpto)) selDpto.value = prevDpto;
    populateProvinciaDropdown();
  }
  populateDropdowns();

  function getFilteredAndSorted(): ExplorerRow[] {
    const dp = selDpto.value;
    const prov = selProv?.value || "ALL";
    const cat = selCat.value;
    const diag = selDiag.value;
    const sz = selSize.value;
    const sortBy = selSort.value;
    const q = inpSearch.value.trim().toLowerCase();

    const filtered = currentDataset.rows.filter((d) => {
      if (dp !== "ALL" && d.departamento_nombre !== dp) return false;
      if (prov !== "ALL" && d.provincia_nombre !== prov) return false;
      if (cat !== "ALL" && d.categoria_prioridad !== cat) return false;
      if (
        diag !== "ALL" &&
        getManagerialDiagnosis(d, currentDataset.urbanMedianDev, currentDataset.urbanMedianTasa).code !== diag
      ) {
        return false;
      }
      if (sz === "URBAN" && (d.poblacion === null || d.poblacion < 20000)) return false;
      if (sz === "SMALL" && (d.poblacion === null || d.poblacion >= 20000)) return false;
      if (q) {
        const hay = `${d.ubigeo} ${d.distrito_nombre} ${d.provincia_nombre} ${d.departamento_nombre}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const getDeltaSortVal = (d: ExplorerRow): number => {
      if (explorerYear >= 2023 && explorerYear <= 2025) return d.denuncias - d.denuncias_2022;
      return d.delta_22_25;
    };

    filtered.sort((a, b) => {
      if (sortBy === "DEN_DESC") {
        return b.denuncias - a.denuncias || (b.tasa_x100k ?? 0) - (a.tasa_x100k ?? 0);
      }
      if (sortBy === "TASA_DESC") {
        return (b.tasa_x100k ?? -1) - (a.tasa_x100k ?? -1);
      }
      if (sortBy === "DELTA_DESC") {
        return getDeltaSortVal(b) - getDeltaSortVal(a);
      }
      if (sortBy === "EJEC_ASC") {
        const aHas = a.pim_pp0030 > 0 && a.denuncias > 0 ? 0 : 1;
        const bHas = b.pim_pp0030 > 0 && b.denuncias > 0 ? 0 : 1;
        if (aHas !== bHas) return aHas - bHas;
        return (a.pct_ejecucion ?? 999) - (b.pct_ejecucion ?? 999);
      }
      return (b.indice_brecha_prioridad ?? -999) - (a.indice_brecha_prioridad ?? -999);
    });

    return filtered;
  }

  function filterRowsForYear(yr: number): ExplorerRow[] {
    const dp = selDpto.value;
    const prov = selProv?.value || "ALL";
    const cat = selCat.value;
    const diag = selDiag.value;
    const sz = selSize.value;
    const q = inpSearch.value.trim().toLowerCase();
    const ds = buildExplorerDataset(yr);
    return ds.rows.filter((d) => {
      if (dp !== "ALL" && d.departamento_nombre !== dp) return false;
      if (prov !== "ALL" && d.provincia_nombre !== prov) return false;
      if (cat !== "ALL" && d.categoria_prioridad !== cat) return false;
      if (diag !== "ALL" && getManagerialDiagnosis(d, ds.urbanMedianDev, ds.urbanMedianTasa).code !== diag) {
        return false;
      }
      if (sz === "URBAN" && (d.poblacion === null || d.poblacion < 20000)) return false;
      if (sz === "SMALL" && (d.poblacion === null || d.poblacion >= 20000)) return false;
      if (q) {
        const hay = `${d.ubigeo} ${d.distrito_nombre} ${d.provincia_nombre} ${d.departamento_nombre}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }

  function niceAxisMax(val: number): number {
    if (!Number.isFinite(val) || val <= 0) return 10;
    const exp = Math.pow(10, Math.floor(Math.log10(val)));
    const norm = val / exp;
    const step = norm <= 1.2 ? 1.2 : norm <= 1.5 ? 1.5 : norm <= 2 ? 2 : norm <= 3 ? 3 : norm <= 5 ? 5 : norm <= 8 ? 8 : 10;
    return Math.ceil(step * exp);
  }

  function renderExplorerChart(filtered: ExplorerRow[]) {
    if (!quadChart) return;
    const titleEl = document.getElementById("explorer-chart-title");
    const subEl = document.getElementById("explorer-chart-sub");
    const sunatScaleEl = document.getElementById("sunat-scale-bar");
    if (sunatScaleEl && explorerView !== "sunat") {
      sunatScaleEl.hidden = true;
    }
    const yrLabel = explorerYear === 2026 ? "2026* (ene–mar)" : String(explorerYear);
    const yrWatermark = explorerYear === 2026 ? "2026*" : String(explorerYear);
    const scopeText =
      selSize.value === "URBAN"
        ? `${fmtInt(filtered.length)} distritos urbanos (≥ 20,000 hab.)`
        : selSize.value === "SMALL"
        ? `${fmtInt(filtered.length)} distritos pequeños (< 20,000 hab.)`
        : `${fmtInt(filtered.length)} distritos (universo completo)`;
    const provScopeTag = selProv && selProv.value !== "ALL" ? `${selProv.value}, ` : "";
    const dptoScopeTag = selDpto.value !== "ALL" ? ` en ${provScopeTag}${selDpto.value}` : "";
    const scopeInfo = `${scopeText}${dptoScopeTag}`;
    const AXIS_NAME_STYLE = {
      fontFamily: '"Plus Jakarta Sans", "Segoe UI", system-ui, sans-serif',
      fontSize: 12,
      fontWeight: 500,
      color: "#4b5563",
    };
    const isAnimatingRace = playTimer !== null || pendingPlay;
    const currentFilterSig = `${selDpto.value}|${selProv?.value || "ALL"}|${selCat.value}|${selDiag.value}|${selSize.value}|${selSort.value}|${inpSearch.value.trim()}|${districtsByYear.size}|${isAnimatingRace ? 1 : 0}`;
    const notMerge = lastRenderedExplorerView !== explorerView || lastExplorerFilterSig !== currentFilterSig;
    lastRenderedExplorerView = explorerView;
    lastExplorerFilterSig = currentFilterSig;

    if (explorerView === "ranking") {
      const sortBy = selSort.value;
      const isBarRaceDesc = sortBy !== "EJEC_ASC";
      const useRealtimeSort = isBarRaceDesc && isAnimatingRace;

      const metricGetter = (d: ExplorerRow): number => {
        if (sortBy === "TASA_DESC") return d.tasa_x100k ?? 0;
        if (sortBy === "DELTA_DESC") {
          return explorerYear >= 2023 && explorerYear <= 2025 ? d.denuncias - d.denuncias_2022 : d.delta_22_25;
        }
        if (sortBy === "BRECHA_DESC") return d.indice_brecha_prioridad ?? 0;
        if (sortBy === "EJEC_ASC") return d.pct_ejecucion ?? 0;
        return d.denuncias;
      };
      const metricNameMap: Record<string, string> = {
        DEN_DESC: `Denuncias (${yrLabel})`,
        TASA_DESC: `Tasa x100k (${yrLabel})`,
        DELTA_DESC:
          explorerYear >= 2023 && explorerYear <= 2025
            ? `Aumento 2022 → ${explorerYear}`
            : "Aumento 2022 → 2025 (cierre)",
        BRECHA_DESC: `Índice Brecha (${yrLabel})`,
        EJEC_ASC: `% Ejecución (${yrLabel})`,
      };

      // Escala X estable entre años para que las barras crezcan visualmente al reproducir
      let rankingXMax: number | undefined = undefined;
      if (sortBy === "EJEC_ASC" || sortBy === "BRECHA_DESC") {
        rankingXMax = 100;
      } else if (sortBy === "DEN_DESC" || sortBy === "TASA_DESC") {
        let maxVal = 0;
        for (const yr of [2022, 2023, 2024, 2025]) {
          if (!districtsByYear.has(yr)) continue;
          for (const row of filterRowsForYear(yr)) {
            const v = metricGetter(row);
            if (v > maxVal) maxVal = v;
          }
        }
        if (maxVal > 0) rankingXMax = niceAxisMax(maxVal * 1.12);
      }

      const focusedIdx = selectedUbigeo ? filtered.findIndex((r) => r.ubigeo === selectedUbigeo) : -1;
      const focusedRankNote =
        focusedIdx >= 0 ? ` · Foco: ${filtered[focusedIdx].distrito_nombre} (#${focusedIdx + 1})` : "";
      if (titleEl) titleEl.textContent = `Top 15 Distritos — ${metricNameMap[sortBy]} y Diagnóstico Gerencial`;
      if (subEl) {
        subEl.textContent = `Base: ${scopeInfo}${focusedRankNote} · Mediana gasto urbano ${yrLabel}: S/ ${fmtDec(currentDataset.urbanMedianDev, 1)}/hab.`;
      }

      const filteredMap = new Map(filtered.map((d) => [d.ubigeo, d]));
      const allRowMap = new Map(currentDataset.rows.map((d) => [d.ubigeo, d]));

      let renderRows: ExplorerRow[] = [];
      if (useRealtimeSort) {
        // Pool estable de candidatos Top 20 en cualquier año para que barra + etiqueta se deslicen como video durante Play
        const poolMap = new Map<string, ExplorerRow>();
        for (const yr of [2022, 2023, 2024, 2025, 2026]) {
          if (!districtsByYear.has(yr)) continue;
          const yrFiltered = filterRowsForYear(yr).sort((a, b) => metricGetter(b) - metricGetter(a));
          for (const r of yrFiltered.slice(0, 20)) {
            if (!poolMap.has(r.ubigeo)) poolMap.set(r.ubigeo, r);
          }
        }
        if (poolMap.size === 0) {
          for (const r of filtered.slice(0, 20)) poolMap.set(r.ubigeo, r);
        }
        renderRows = Array.from(poolMap.values()).sort((a, b) => a.ubigeo.localeCompare(b.ubigeo));
      } else if (isBarRaceDesc) {
        renderRows = [...filtered].slice(0, 15);
      } else {
        renderRows = [...filtered].slice(0, 15).reverse();
      }

      quadChart.setOption(
        {
          animationDuration: useRealtimeSort ? 350 : 650,
          animationDurationUpdate: 1650,
          animationEasingUpdate: useRealtimeSort ? "linear" : "cubicInOut",
          tooltip: {
            trigger: useRealtimeSort ? "item" : "axis",
            axisPointer: { type: "shadow" },
            formatter: (params: any) => {
              const item = Array.isArray(params) ? params[0] : params;
              const d: ExplorerRow | undefined = item?.data?.raw;
              if (!d) return "";
              const diag = getManagerialDiagnosis(d, currentDataset.urbanMedianDev, currentDataset.urbanMedianTasa);
              const opLabel = explorerYear === 2026 ? "RENAMU 25" : yrLabel;
              return `<strong>${escapeHtml(d.distrito_nombre)}</strong> (${escapeHtml(d.departamento_nombre)} · ${yrLabel})<br/>
                Diagnóstico: <b style="color:${diag.color}">${escapeHtml(diag.label)}</b><br/>
                Denuncias: <b>${fmtInt(d.denuncias)}</b> (${fmtDec(d.tasa_x100k, 1)} x100k)<br/>
                Empresas SUNAT RUC 20*: <b>${fmtInt(d.sunat_empresas_juridicas_20)}</b> (${fmtDec(d.empresas_juridicas_x1k_hab, 1)}/1k hab.)<br/>
                PIM: <b>${fmtMillions(d.pim_pp0030)}</b> · Ejecutado: <b>${fmtMillions(d.devengado_pp0030)}</b> (<b>${fmtDec(d.pct_ejecucion, 1)}%</b> · S/ ${fmtDec(d.devengado_per_capita, 1)}/hab)<br/>
                Capacidad (${opLabel}): <b>${fmtInt(d.serenos_total)}</b> ser. · <b>${fmtInt(d.patrullas_operativas)}</b> patr. · <b>${fmtInt(d.camaras_operativas)}</b> cám. (${fmtDec(d.serenos_x100k_hab, 0)}/${fmtDec(d.patrullas_op_x100k_hab, 0)}/${fmtDec(d.camaras_op_x100k_hab, 0)} ×100k)<br/>
                <span style="color:#64748b;font-size:11px;">Clic para ver evolución anual 2022–2026* y comparativa en la ficha</span>`;
            },
          },
          grid: { top: 22, left: 152, right: 148, bottom: 38 },
          xAxis: {
            type: "value",
            min: 0,
            max: rankingXMax,
            splitLine: { lineStyle: { color: "#efefef" } },
            axisLabel: { fontSize: 11 },
          },
          yAxis: {
            type: "category",
            inverse: isBarRaceDesc,
            max: useRealtimeSort ? Math.min(14, Math.max(0, renderRows.length - 1)) : undefined,
            data: renderRows.map((d) => `${d.distrito_nombre} (${d.departamento_nombre.slice(0, 3)})`),
            axisLabel: { fontSize: 11, width: 142, overflow: "truncate" },
            animationDuration: 350,
            animationDurationUpdate: 1150,
          },
          graphic: [
            {
              type: "text",
              right: 22,
              bottom: 48,
              silent: true,
              style: {
                text: yrWatermark,
                fill: "rgba(17, 24, 39, 0.08)",
                font: "700 42px system-ui, sans-serif",
              },
            },
          ],
          series: [
            {
              id: "ranking-bar",
              type: "bar",
              realtimeSort: useRealtimeSort,
              barMaxWidth: 20,
              label: {
                show: true,
                position: "right",
                valueAnimation: true,
                fontSize: 10.5,
                formatter: (p: any) => {
                  const d: ExplorerRow | undefined = p?.data?.raw;
                  const valTxt =
                    sortBy === "EJEC_ASC"
                      ? `${fmtDec(Number(p.value), 1)}%`
                      : sortBy === "TASA_DESC" || sortBy === "BRECHA_DESC"
                      ? fmtDec(Number(p.value), 1)
                      : fmtInt(Number(p.value));
                  if (!d) return valTxt;
                  const diag = getManagerialDiagnosis(d, currentDataset.urbanMedianDev, currentDataset.urbanMedianTasa);
                  return `${valTxt} · ${diag.shortLabel}`;
                },
              },
              data: renderRows.map((baseRow) => {
                const activeRow = filteredMap.get(baseRow.ubigeo);
                const curRow = activeRow || allRowMap.get(baseRow.ubigeo) || baseRow;
                const val = activeRow ? Number(metricGetter(activeRow).toFixed(2)) : 0;
                const diag = getManagerialDiagnosis(curRow, currentDataset.urbanMedianDev, currentDataset.urbanMedianTasa);
                const isFocused = Boolean(selectedUbigeo && curRow.ubigeo === selectedUbigeo);
                return {
                  value: val,
                  raw: curRow,
                  itemStyle: {
                    color: diag.color,
                    borderRadius: [0, 4, 4, 0],
                    borderWidth: isFocused ? 2.5 : 0,
                    borderColor: isFocused ? "#1366d6" : undefined,
                    shadowBlur: isFocused ? 10 : 0,
                    shadowColor: isFocused ? "rgba(19, 102, 214, 0.45)" : undefined,
                  },
                };
              }),
            },
          ],
        },
        notMerge
      );
      return;
    }

    if (explorerView === "delta") {
      // Para 2026* (solo 3 meses) evitamos restarlo contra 12 meses de 2022 y mostramos el cierre 2022->2025 con nota clara
      const isPartial2026 = explorerYear === 2026;
      const targetYearLabel = isPartial2026 ? "2025 (cierre)" : String(explorerYear);
      const getDeltaVal = (d: ExplorerRow): number => {
        if (isPartial2026) return d.delta_22_25;
        return d.denuncias - d.denuncias_2022;
      };

      const deltas = filtered.map(getDeltaVal);
      const nWorse = deltas.filter((v) => v > 0).length;
      const nBetter = deltas.filter((v) => v < 0).length;
      const meanDelta = deltas.length > 0 ? deltas.reduce((a, b) => a + b, 0) / deltas.length : 0;
      const medDelta = computeMedian(deltas);

      // Pool fijo de protagonistas (hasta 8 que más empeoraron + 8 que más mejoraron en 2025) para que barras y etiquetas se deslicen suavemente como video
      const refClosed = districtsByYear.has(2025) ? filterRowsForYear(2025) : filtered;
      const poolWorse = [...refClosed]
        .filter((d) => d.delta_22_25 > 0)
        .sort((a, b) => b.delta_22_25 - a.delta_22_25)
        .slice(0, 8);
      const poolBetter = [...refClosed]
        .filter((d) => d.delta_22_25 < 0)
        .sort((a, b) => a.delta_22_25 - b.delta_22_25)
        .slice(0, 8);

      const deltaPoolMap = new Map<string, ExplorerRow>();
      for (const r of [...poolWorse, ...poolBetter]) deltaPoolMap.set(r.ubigeo, r);
      if (deltaPoolMap.size === 0) {
        for (const r of filtered.slice(0, 14)) deltaPoolMap.set(r.ubigeo, r);
      }
      const deltaPool = Array.from(deltaPoolMap.values()).sort((a, b) =>
        isAnimatingRace
          ? a.ubigeo.localeCompare(b.ubigeo)
          : getDeltaVal(b) - getDeltaVal(a) || a.ubigeo.localeCompare(b.ubigeo)
      );
      const filteredMap = new Map(filtered.map((d) => [d.ubigeo, d]));
      const allRowMap = new Map(currentDataset.rows.map((d) => [d.ubigeo, d]));

      // Escala simetrica/fija entre 2022..2025 para ver crecer las barras durante el Play
      let maxPosDelta = 20;
      let maxNegDelta = 20;
      for (const yr of [2023, 2024, 2025]) {
        if (!districtsByYear.has(yr)) continue;
        for (const r of filterRowsForYear(yr)) {
          const dv = r.denuncias - r.denuncias_2022;
          if (dv > maxPosDelta) maxPosDelta = dv;
          if (dv < -maxNegDelta) maxNegDelta = Math.abs(dv);
        }
      }
      const xMinDelta = -niceAxisMax(maxNegDelta * 1.15);
      const xMaxDelta = niceAxisMax(maxPosDelta * 1.15);

      if (titleEl) {
        titleEl.textContent =
          explorerYear === 2022
            ? "Año Base 2022 · Variación acumulada de denuncias (0 = punto de partida)"
            : `Distritos que más Mejoraron vs. Empeoraron (Variación 2022 → ${targetYearLabel})`;
      }
      if (subEl) {
        if (explorerYear === 2022) {
          subEl.textContent = `Base: ${scopeInfo} · Año base 2022 (sin año previo para comparar) · Avanza a 2023–2025 para ver variación.`;
        } else if (isPartial2026) {
          subEl.textContent = `Base: ${scopeInfo} · Comparación cerrada 2025 vs. 2022 (${nWorse} empeoraron vs. ${nBetter} mejoraron). Nota: 2026* solo tiene ene–mar.`;
        } else {
          subEl.textContent = `Comparando ${explorerYear} vs. 2022 (año base) · Base: ${scopeInfo} (${nWorse} empeoraron vs. ${nBetter} mejoraron) · Media: ${meanDelta > 0 ? "+" : ""}${fmtDec(meanDelta, 1)} | Mediana: ${medDelta > 0 ? "+" : ""}${fmtDec(medDelta, 1)} | Moda: 0`;
        }
      }

      quadChart.setOption(
        {
          animationDuration: 350,
          animationDurationUpdate: 1650,
          animationEasingUpdate: "linear",
          tooltip: {
            trigger: isAnimatingRace ? "item" : "axis",
            axisPointer: { type: "shadow" },
            formatter: (params: any) => {
              const item = Array.isArray(params) ? params[0] : params;
              const d: ExplorerRow | undefined = item?.data?.raw;
              if (!d) return "";
              const dv = getDeltaVal(d);
              const sign = dv > 0 ? "+" : "";
              const endDen = isPartial2026 ? d.denuncias_2025 : d.denuncias;
              const opLabel = explorerYear === 2026 ? "RENAMU 25" : yrLabel;
              return `<strong>${escapeHtml(d.distrito_nombre)}</strong> (${escapeHtml(d.departamento_nombre)})<br/>
                2022 → ${targetYearLabel}: <b>${fmtInt(d.denuncias_2022)} → ${fmtInt(endDen)}</b> (<b>${sign}${fmtInt(dv)}</b>)<br/>
                Ejecución ${yrLabel}: <b>${fmtDec(d.pct_ejecucion, 1)}%</b> · S/ <b>${fmtDec(d.devengado_per_capita, 1)}/hab.</b><br/>
                Capacidad (${opLabel}): <b>${fmtInt(d.serenos_total)}</b> ser. · <b>${fmtInt(d.patrullas_operativas)}</b> patr. · <b>${fmtInt(d.camaras_operativas)}</b> cám.<br/>
                <span style="color:#64748b;font-size:11px;">Clic para ver evolución anual 2022–2026* en la ficha</span>`;
            },
          },
          grid: { top: 30, left: 156, right: 68, bottom: 76 },
          xAxis: {
            type: "value",
            min: xMinDelta,
            max: xMaxDelta,
            name: `Cambio en denuncias (${targetYearLabel} vs. 2022)`,
            nameLocation: "middle",
            nameGap: 30,
            nameTextStyle: AXIS_NAME_STYLE,
            axisLabel: { fontSize: 11 },
            splitLine: { lineStyle: { color: "#efefef" } },
          },
          yAxis: {
            type: "category",
            inverse: true,
            data: deltaPool.map((d) => `${d.distrito_nombre} (${d.departamento_nombre.slice(0, 3)})`),
            axisLabel: { fontSize: 10.5, width: 146, overflow: "truncate" },
            animationDuration: 350,
            animationDurationUpdate: 1150,
          },
          graphic: [
            {
              type: "text",
              right: 26,
              bottom: 84,
              silent: true,
              style: {
                text: yrWatermark,
                fill: "rgba(17, 24, 39, 0.08)",
                font: "700 42px system-ui, sans-serif",
              },
            },
            {
              type: "text",
              left: "center",
              bottom: 6,
              silent: true,
              style: {
                text: "↑ Arriba / derecha (rojo +): empeoró más vs. 2022   ·   ↓ Abajo / izquierda (verde −): mejoró (redujo casos)",
                fill: "#5f5e5a",
                font: '500 11.5px "Plus Jakarta Sans", "Segoe UI", system-ui, sans-serif',
              },
            },
            ...(explorerYear === 2022
              ? [
                  {
                    type: "text",
                    right: 78,
                    top: 40,
                    silent: true,
                    style: {
                      text: "Sin comparación en 2022\n(es el primer año del panel).\n\nNo existe un 2021 previo\npara restar denuncias.\n\nPulsa «▶ Reproducir» o\nelige 2023, 2024 o 2025\npara ver el cambio vs. 2022.",
                      fill: "#1f2326",
                      backgroundColor: "rgba(255, 255, 255, 0.96)",
                      borderColor: "#d6d5d0",
                      borderWidth: 1,
                      borderRadius: 8,
                      padding: [12, 14],
                      font: '500 12px "Plus Jakarta Sans", "Segoe UI", system-ui, sans-serif',
                      lineHeight: 18,
                      textAlign: "left",
                    },
                  },
                ]
              : []),
          ],
          series: [
            {
              id: "delta-bar",
              type: "bar",
              realtimeSort: isAnimatingRace,
              barMaxWidth: 18,
              label: {
                show: true,
                valueAnimation: true,
                fontSize: 10.5,
                formatter: (p: any) => {
                  const v = Math.round(Number(p.value) || 0);
                  return `${v > 0 ? "+" : ""}${fmtInt(v)}`;
                },
              },
              data: deltaPool.map((baseRow) => {
                const activeRow = filteredMap.get(baseRow.ubigeo);
                const curRow = activeRow || allRowMap.get(baseRow.ubigeo) || baseRow;
                const dv = activeRow ? getDeltaVal(activeRow) : 0;
                const isFocused = Boolean(selectedUbigeo && curRow.ubigeo === selectedUbigeo);
                return {
                  value: dv,
                  raw: curRow,
                  label: { position: dv >= 0 ? "right" : "left" },
                  itemStyle: {
                    color: dv > 0 ? "#c0392b" : dv < 0 ? "#2e7d32" : "#64748b",
                    borderRadius: dv >= 0 ? [0, 4, 4, 0] : [4, 0, 0, 4],
                    borderWidth: isFocused ? 2.5 : 0,
                    borderColor: isFocused ? "#1366d6" : undefined,
                    shadowBlur: isFocused ? 10 : 0,
                    shadowColor: isFocused ? "rgba(19, 102, 214, 0.45)" : undefined,
                  },
                };
              }),
              markLine: {
                silent: true,
                symbol: "none",
                lineStyle: { type: "dashed", color: "#5f5e5a", width: 1.5 },
                label: {
                  position: "insideEndTop",
                  formatter: `Mediana: ${medDelta > 0 ? "+" : ""}${fmtDec(medDelta, 1)}`,
                  fontSize: 10.5,
                },
                data: [{ xAxis: medDelta }],
              },
            },
          ],
        },
        notMerge
      );
      return;
    }

    if (explorerView === "sunat") {
      const valid = filtered.filter((d) => d.sunat_empresas_juridicas_20 > 0 && (d.poblacion ?? 0) > 0);
      const totalEmp = valid.reduce((s, d) => s + d.sunat_empresas_juridicas_20, 0);

      if (titleEl) {
        titleEl.textContent = `Empresas Formales SUNAT (RUC 20*) y Riesgo Extorsivo (${yrLabel})`;
      }
      if (subEl) {
        subEl.textContent = `Base: ${scopeInfo} · Tamaño = empresas RUC 20* (${fmtInt(totalEmp)}, padrón fijo SUNAT) · Color = tasa extorsión ${yrLabel} x100k (cambia por año).`;
      }

      if (valid.length === 0 || totalEmp <= 0) {
        if (sunatScaleEl) sunatScaleEl.hidden = true;
        quadChart.setOption(
          {
            title: {
              text: "Sin empresas RUC 20* con los filtros actuales",
              left: "center",
              top: "middle",
              textStyle: { fontSize: 13, color: "#6b7280", fontWeight: 500 },
            },
            series: [],
          },
          true
        );
        return;
      }

      // Calcular 4 tramos reales fijos entre 2022–2025 para comparar colores entre años sin perder la escala
      const crossYearTasas: number[] = [];
      for (const yr of [2022, 2023, 2024, 2025]) {
        if (!districtsByYear.has(yr)) continue;
        for (const r of filterRowsForYear(yr)) {
          if (r.sunat_empresas_juridicas_20 > 0 && (r.poblacion ?? 0) > 0) {
            crossYearTasas.push(r.tasa_x100k ?? 0);
          }
        }
      }
      if (crossYearTasas.length === 0) {
        for (const r of valid) crossYearTasas.push(r.tasa_x100k ?? 0);
      }
      crossYearTasas.sort((a, b) => a - b);
      const nonZeroTasas = crossYearTasas.filter((t) => t > 0);
      const pickQ = (arr: number[], q: number, fallback: number): number => {
        if (arr.length === 0) return fallback;
        const idx = Math.min(arr.length - 1, Math.max(0, Math.floor((arr.length - 1) * q)));
        return arr[idx];
      };

      let b1 = 0;
      let b2 = 0;
      let b3 = 0;
      const q25All = pickQ(crossYearTasas, 0.25, 0);
      if (q25All <= 0 && nonZeroTasas.length >= 3) {
        b1 = 0;
        b2 = Number(pickQ(nonZeroTasas, 0.333, 5).toFixed(1));
        b3 = Number(pickQ(nonZeroTasas, 0.667, 20).toFixed(1));
        if (b2 <= 0) b2 = 1;
        if (b3 <= b2) b3 = Number((b2 * 2).toFixed(1));
      } else {
        b1 = Number(pickQ(crossYearTasas, 0.25, 5).toFixed(1));
        b2 = Number(pickQ(crossYearTasas, 0.5, 15).toFixed(1));
        b3 = Number(pickQ(crossYearTasas, 0.75, 40).toFixed(1));
        if (b1 <= 0) b1 = 0.5;
        if (b2 <= b1) b2 = Number((b1 + 5).toFixed(1));
        if (b3 <= b2) b3 = Number((b2 + 10).toFixed(1));
      }

      const tierDefs = [
        {
          idx: 0,
          title: b1 === 0 ? "Sin casos (0.0)" : `Bajo (0–${fmtDec(b1, 1)})`,
          color: "#dce5ef",
          textColor: "#1f2326",
        },
        {
          idx: 1,
          title: b1 === 0 ? `Moderado (0.1–${fmtDec(b2, 1)})` : `Moderado (${fmtDec(b1, 1)}–${fmtDec(b2, 1)})`,
          color: "#f6d799",
          textColor: "#1f2326",
        },
        {
          idx: 2,
          title: `Alto (${fmtDec(b2, 1)}–${fmtDec(b3, 1)})`,
          color: "#e07b39",
          textColor: "#ffffff",
        },
        {
          idx: 3,
          title: `Crítico (> ${fmtDec(b3, 1)})`,
          color: "#9f2f2d",
          textColor: "#ffffff",
        },
      ];

      const getTierIdx = (tasa: number): number => {
        if (b1 === 0 ? tasa <= 0 : tasa <= b1) return 0;
        if (tasa <= b2) return 1;
        if (tasa <= b3) return 2;
        return 3;
      };

      // Porcentajes reales en 4 divisiones para el año y filtro activos
      const tierDistCounts = [0, 0, 0, 0];
      const tierEmpCounts = [0, 0, 0, 0];
      for (const r of valid) {
        const ti = getTierIdx(r.tasa_x100k ?? 0);
        tierDistCounts[ti] += 1;
        tierEmpCounts[ti] += r.sunat_empresas_juridicas_20;
      }
      if (sunatScaleEl) {
        sunatScaleEl.hidden = false;
        sunatScaleEl.innerHTML = tierDefs
          .map((t, idx) => {
            const pctDist = valid.length > 0 ? (tierDistCounts[idx] / valid.length) * 100 : 0;
            const pctEmp = totalEmp > 0 ? (tierEmpCounts[idx] / totalEmp) * 100 : 0;
            return `<div class="sunat-scale-seg">
              <div class="sunat-scale-swatch" style="background:${t.color};"></div>
              <div class="sunat-scale-range">${t.title} x100k</div>
              <div class="sunat-scale-pct"><b>${fmtDec(pctDist, 1)}%</b> distritos (${fmtInt(tierDistCounts[idx])}) · <b>${fmtDec(pctEmp, 1)}%</b> RUC 20*</div>
            </div>`;
          })
          .join("");
      }

      interface TreeNode {
        name: string;
        value: [number, number, number]; // [empresas, tasa_x100k, denuncias]
        raw?: ExplorerRow;
        isGroup?: boolean;
        groupLevel?: string;
        itemStyle?: Record<string, unknown>;
        label?: Record<string, unknown>;
        children?: TreeNode[];
      }

      const nodeStyleForTasa = (tasa: number, isFocused: boolean) => {
        const tier = tierDefs[getTierIdx(tasa)];
        return {
          itemStyle: {
            color: tier.color,
            ...(isFocused
              ? {
                  borderColor: "#1366d6",
                  borderWidth: 3.5,
                  shadowBlur: 10,
                  shadowColor: "rgba(19, 102, 214, 0.45)",
                }
              : {}),
          },
          label: {
            color: tier.textColor,
          },
        };
      };

      const makeLeaf = (d: ExplorerRow): TreeNode => {
        const isFocused = Boolean(selectedUbigeo && d.ubigeo === selectedUbigeo);
        const tasa = Number((d.tasa_x100k ?? 0).toFixed(2));
        const styled = nodeStyleForTasa(tasa, isFocused);
        return {
          name: d.distrito_nombre,
          value: [d.sunat_empresas_juridicas_20, tasa, d.denuncias],
          raw: d,
          ...styled,
        };
      };

      const aggStats = (rows: ExplorerRow[]): { emp: number; den: number; pob: number; tasa: number } => {
        const emp = rows.reduce((s, r) => s + r.sunat_empresas_juridicas_20, 0);
        const den = rows.reduce((s, r) => s + r.denuncias, 0);
        const pob = rows.reduce((s, r) => s + (r.poblacion ?? 0), 0);
        const tasa = pob > 0 ? Number(((den / pob) * 100000).toFixed(2)) : 0;
        return { emp, den, pob, tasa };
      };

      const groupMinorNodes = (nodes: TreeNode[], parentEmp: number, minorLabel: string, threshold = 0.015): TreeNode[] => {
        const sorted = [...nodes].sort((a, b) => b.value[0] - a.value[0]);
        if (sorted.length < 4 || parentEmp <= 0) return sorted;
        const majors = sorted.filter((n) => n.value[0] / parentEmp >= threshold);
        const minors = sorted.filter((n) => n.value[0] / parentEmp < threshold);
        if (minors.length < 2 || majors.length === 0) return sorted;

        const sumEmp = minors.reduce((s, n) => s + n.value[0], 0);
        const sumDen = minors.reduce((s, n) => s + n.value[2], 0);
        const weightedTasa =
          sumEmp > 0
            ? Number((minors.reduce((s, n) => s + n.value[1] * n.value[0], 0) / sumEmp).toFixed(2))
            : 0;
        const groupNode: TreeNode = {
          name: `${minorLabel} (${minors.length} · <${(threshold * 100).toFixed(1)}% c/u)`,
          value: [sumEmp, weightedTasa, sumDen],
          isGroup: true,
          groupLevel: "Grupo menor",
          ...nodeStyleForTasa(weightedTasa, false),
          children: minors,
        };
        return [...majors, groupNode];
      };

      const buildProvNodes = (rowsInDpto: ExplorerRow[], dptoEmp: number): TreeNode[] => {
        const byProv = new Map<string, ExplorerRow[]>();
        for (const r of rowsInDpto) {
          const pr = r.provincia_nombre || "SIN PROVINCIA";
          const arr = byProv.get(pr) || [];
          arr.push(r);
          byProv.set(pr, arr);
        }
        const provNodes: TreeNode[] = [];
        byProv.forEach((pRows, provName) => {
          const st = aggStats(pRows);
          const distLeaves = groupMinorNodes(pRows.map(makeLeaf), st.emp, "Otros distritos menores", 0.015);
          provNodes.push({
            name: `Prov. ${provName}`,
            value: [st.emp, st.tasa, st.den],
            groupLevel: "Provincia",
            ...nodeStyleForTasa(st.tasa, false),
            children: distLeaves,
          });
        });
        return groupMinorNodes(provNodes, dptoEmp, "Otras provincias menores", 0.015);
      };

      let treeData: TreeNode[] = [];
      let rootLabel = "Perú";
      if (selProv && selProv.value !== "ALL") {
        rootLabel = `${selProv.value} (${selDpto.value})`;
        treeData = groupMinorNodes(valid.map(makeLeaf), totalEmp, "Otros distritos menores", 0.015);
      } else if (selDpto.value !== "ALL") {
        rootLabel = selDpto.value;
        treeData = buildProvNodes(valid, totalEmp);
      } else {
        const byDpto = new Map<string, ExplorerRow[]>();
        for (const r of valid) {
          const dp = r.departamento_nombre || "OTROS";
          const arr = byDpto.get(dp) || [];
          arr.push(r);
          byDpto.set(dp, arr);
        }
        const dptoNodes: TreeNode[] = [];
        byDpto.forEach((dRows, dptoName) => {
          const st = aggStats(dRows);
          dptoNodes.push({
            name: dptoName,
            value: [st.emp, st.tasa, st.den],
            groupLevel: "Departamento",
            ...nodeStyleForTasa(st.tasa, false),
            children: buildProvNodes(dRows, st.emp),
          });
        });
        treeData = groupMinorNodes(dptoNodes, totalEmp, "Otros dptos. menores", 0.012);
      }

      quadChart.setOption(
        {
          animation: true,
          animationDuration: 550,
          animationDurationUpdate: 1400,
          animationEasingUpdate: "cubicInOut",
          tooltip: {
            trigger: "item",
            formatter: (params: any) => {
              const data = params?.data || {};
              const val: number[] = Array.isArray(data.value) ? data.value : [0, 0, 0];
              const emp = val[0] ?? 0;
              const tasa = val[1] ?? 0;
              const den = val[2] ?? 0;
              const pctTotal = totalEmp > 0 ? ((emp / totalEmp) * 100).toFixed(2) : "0.00";
              const d: ExplorerRow | undefined = data.raw;
              if (d) {
                return `<strong>${escapeHtml(d.distrito_nombre)}</strong> (${escapeHtml(d.provincia_nombre)}, ${escapeHtml(d.departamento_nombre)})<br/>
                  Empresas RUC 20* (corte único SUNAT): <b>${fmtInt(emp)}</b> (<b>${pctTotal}%</b> del filtro)<br/>
                  Denuncias ${yrLabel}: <b>${fmtInt(den)}</b> (Tasa <b>${fmtDec(tasa, 1)}</b> x100k)<br/>
                  Gasto seguridad/hab: <b>S/ ${fmtDec(d.devengado_per_capita, 1)}</b> (${fmtDec(d.pct_ejecucion, 1)}% ejec.)`;
              }
              return `<strong>${escapeHtml(String(data.name || rootLabel))}</strong><br/>
                Empresas RUC 20* (corte único SUNAT): <b>${fmtInt(emp)}</b> (<b>${pctTotal}%</b> del filtro)<br/>
                Denuncias ${yrLabel}: <b>${fmtInt(den)}</b> (Tasa ponderada <b>${fmtDec(tasa, 1)}</b> x100k)<br/>
                <em>Clic para expandir y ver el detalle interno</em>`;
            },
          },
          graphic: [
            {
              type: "text",
              right: 8,
              top: 6,
              silent: true,
              style: {
                text: `Año activo: ${yrWatermark}`,
                fill: "#1f2326",
                backgroundColor: "#f3f4f6",
                borderColor: "#d1d5db",
                borderWidth: 1,
                borderRadius: 4,
                padding: [4, 9],
                font: '600 11.5px "Plus Jakarta Sans", "Segoe UI", system-ui, sans-serif',
              },
            },
            {
              type: "text",
              left: "center",
              bottom: 4,
              silent: true,
              style: {
                text: "Lectura: área = empresas RUC 20* (corte único 23/11/2026) · color = tasa extorsión del año (densidad 2022–2024 usa población fija 2025)",
                fill: "#5f5e5a",
                font: '500 11px "Plus Jakarta Sans", "Segoe UI", system-ui, sans-serif',
              },
            },
          ],
          series: [
            {
              id: "sunat-treemap",
              name: rootLabel,
              type: "treemap",
              top: 36,
              left: 6,
              right: 6,
              bottom: 28,
              roam: false,
              nodeClick: "zoomToNode",
              leafDepth: 1,
              colorMappingBy: "value",
              animationDuration: 550,
              animationDurationUpdate: 1400,
              animationEasingUpdate: "cubicInOut",
              breadcrumb: {
                show: true,
                top: 4,
                left: 6,
                height: 24,
                itemStyle: {
                  color: "#f7f6f3",
                  borderColor: "#cbd5e1",
                  borderWidth: 1,
                  textStyle: { color: "#1f2326", fontSize: 11.5, fontWeight: 600 },
                },
                emphasis: {
                  itemStyle: {
                    color: "#e2e8f0",
                    textStyle: { color: "#0f172a" },
                  },
                },
              },
              label: {
                show: true,
                formatter: (p: any) => {
                  const emp = Number(p?.value?.[0] ?? 0);
                  const tasa = Number(p?.value?.[1] ?? 0);
                  const pct = totalEmp > 0 ? ((emp / totalEmp) * 100).toFixed(1) : "0.0";
                  return `${p.name}\n${pct}% RUC · ${fmtDec(tasa, 1)} x100k`;
                },
                fontSize: 11,
                lineHeight: 14,
              },
              upperLabel: {
                show: true,
                height: 22,
                color: "#ffffff",
                backgroundColor: "rgba(15, 23, 42, 0.78)",
                fontSize: 11,
                fontWeight: 600,
              },
              levels: [
                {
                  itemStyle: {
                    borderColor: "#ffffff",
                    borderWidth: 2,
                    gapWidth: 2,
                  },
                },
                {
                  itemStyle: {
                    borderColor: "#ffffff",
                    borderWidth: 1.5,
                    gapWidth: 1,
                  },
                },
                {
                  itemStyle: {
                    borderColor: "rgba(255,255,255,0.8)",
                    borderWidth: 1,
                    gapWidth: 1,
                  },
                },
              ],
              data: treeData,
            },
          ],
        },
        notMerge
      );
      return;
    }

    if (explorerView === "capacidad") {
      const capYearNote = explorerYear === 2026 ? "2026* · RENAMU ref. 2025" : String(explorerYear);
      const valid = filtered.filter((d) => d.devengado_per_capita !== null && (d.poblacion ?? 0) > 0);
      const devs = valid.map((d) => d.devengado_per_capita as number).sort((a, b) => a - b);
      const ops = valid.filter((d) => d.tiene_registro_renamu).map((d) => d.indice_operativo_municipal).sort((a, b) => a - b);
      const refDev = currentDataset.urbanMedianDev > 0 ? currentDataset.urbanMedianDev : computeMedian(devs);
      const refOp = computeMedian(ops);
      const p95Dev = devs.length > 0 ? devs[Math.min(devs.length - 1, Math.floor((devs.length - 1) * 0.95))] : refDev * 2;
      const xEndInit = niceAxisMax(Math.max(refDev * 3, p95Dev * 1.15, 60));
      const xMaxAll = devs.length > 0 ? niceAxisMax(devs[devs.length - 1] * 1.08) : xEndInit;

      const getCapGroup = (d: ExplorerRow): string => {
        if (!d.tiene_registro_renamu) return "Sin registro RENAMU";
        if ((d.serenos_total ?? 0) <= 0 || (d.patrullas_operativas ?? 0) <= 0) {
          return "Déficit operativo (0 ser. o 0 patr.)";
        }
        if ((d.camaras_operativas ?? 0) <= 0) {
          return "Sin cámaras activas (0 cám.)";
        }
        return "Equipado (ser. + patr. + cám.)";
      };

      const CAP_GROUPS = [
        { name: "Equipado (ser. + patr. + cám.)", color: "#0f766e" },
        { name: "Sin cámaras activas (0 cám.)", color: "#d97706" },
        { name: "Déficit operativo (0 ser. o 0 patr.)", color: "#c0392b" },
        { name: "Sin registro RENAMU", color: "#6b7280" },
      ];
      const activeGroups = CAP_GROUPS.filter((g) => valid.some((d) => getCapGroup(d) === g.name));
      const groupsToRender = activeGroups.length > 0 ? activeGroups : CAP_GROUPS;
      const focusedCap = selectedUbigeo ? valid.find((d) => d.ubigeo === selectedUbigeo) || null : null;

      if (titleEl) titleEl.textContent = `Capacidad Operativa Municipal vs. Gasto PP 0030 (${capYearNote})`;
      if (subEl) {
        subEl.textContent = `Base: ${scopeInfo} · Tamaño = denuncias · Arriba-izq = alto equipo con poco gasto · Abajo-der = alto gasto con bajo equipo o sin cámaras (desliza abajo para ver extremos).`;
      }

      quadChart.setOption(
        {
          animationDuration: 550,
          animationDurationUpdate: 1200,
          animationEasingUpdate: "cubicInOut",
          tooltip: {
            trigger: "item",
            formatter: (params: any) => {
              const d: ExplorerRow | undefined = params?.data?.raw;
              if (!d) return "";
              const opTag = explorerYear === 2026 ? "RENAMU 25" : yrLabel;
              return `<strong>${escapeHtml(d.distrito_nombre)}</strong> (${escapeHtml(d.departamento_nombre)} · ${yrLabel})<br/>
                Estado operativo: <b>${escapeHtml(getCapGroup(d))}</b><br/>
                Devengado PP 0030/hab.: <b>S/ ${fmtDec(d.devengado_per_capita, 2)}</b> (${fmtDec(d.pct_ejecucion, 1)}% ejec.)<br/>
                Índice operativo (${opTag}): <b>${fmtDec(d.indice_operativo_municipal, 1)} / 100</b><br/>
                Dotación: <b>${fmtInt(d.serenos_total)}</b> ser. (${fmtDec(d.serenos_x100k_hab, 1)}/100k) · <b>${fmtInt(d.patrullas_operativas)}</b> patr. (${fmtDec(d.patrullas_op_x100k_hab, 1)}/100k) · <b>${fmtInt(d.camaras_operativas)}</b> cám. (${fmtDec(d.camaras_op_x100k_hab, 1)}/100k)<br/>
                Denuncias ${yrLabel}: <b>${fmtInt(d.denuncias)}</b> (${fmtDec(d.tasa_x100k, 1)} x100k)<br/>
                <span style="color:#64748b;font-size:11px;">Clic para ver barras vs. mediana y evolución anual en la ficha</span>`;
            },
          },
          legend: {
            data: groupsToRender.map((g) => g.name),
            bottom: 26,
            left: "center",
            itemGap: 10,
            itemWidth: 11,
            itemHeight: 11,
            textStyle: { fontSize: 10.5 },
          },
          dataZoom: [
            { type: "inside", xAxisIndex: 0, filterMode: "none" },
            {
              type: "slider",
              xAxisIndex: 0,
              filterMode: "none",
              height: 18,
              bottom: 58,
              startValue: 0,
              endValue: Math.min(xMaxAll, xEndInit),
              labelFormatter: (v: number) => `S/ ${Math.round(v)}`,
            },
          ],
          grid: { top: 34, left: 74, right: 26, bottom: 152 },
          xAxis: {
            type: "value",
            name: "Devengado PP 0030 por habitante (S/ / hab.)",
            nameLocation: "middle",
            nameGap: 26,
            nameTextStyle: AXIS_NAME_STYLE,
            min: 0,
            max: xMaxAll,
            axisLabel: { fontSize: 11, formatter: (v: number) => `S/ ${v}` },
            splitLine: { lineStyle: { color: "#efefef" } },
          },
          yAxis: {
            type: "value",
            name: "Dotación operativa (0–100 · ×100k)",
            nameLocation: "middle",
            nameRotate: 90,
            nameGap: 46,
            nameTextStyle: AXIS_NAME_STYLE,
            min: 0,
            max: 100,
            axisLabel: { fontSize: 11 },
            splitLine: { lineStyle: { color: "#efefef" } },
          },
          graphic: [
            {
              type: "text",
              right: 26,
              bottom: 160,
              silent: true,
              style: {
                text: yrWatermark,
                fill: "rgba(17, 24, 39, 0.08)",
                font: "700 42px system-ui, sans-serif",
              },
            },
            {
              type: "text",
              left: "center",
              bottom: 4,
              silent: true,
              style: {
                text: "Lectura: Arriba-izq. = más equipo municipal con menos S/ PP 0030 · Abajo-der. = alto gasto/hab. con menos equipo o 0 cámaras (desliza abajo para ver extremos)",
                fill: "#5f5e5a",
                font: '500 11px "Plus Jakarta Sans", "Segoe UI", system-ui, sans-serif',
              },
            },
          ],
          series: [
            ...groupsToRender.map((grp, idx) => ({
              id: `cap-${grp.name}`,
              name: grp.name,
              type: "scatter",
              symbolSize: (val: number[]) => Math.max(7, Math.min(22, Math.sqrt(val[2] || 1) * 1.15)),
              itemStyle: { color: grp.color, opacity: 0.78 },
              data: valid
                .filter((d) => getCapGroup(d) === grp.name)
                .map((d) => ({
                  name: d.ubigeo,
                  value: [Number((d.devengado_per_capita ?? 0).toFixed(2)), d.indice_operativo_municipal, d.denuncias],
                  raw: d,
                })),
              markLine:
                idx === 0
                  ? {
                      silent: true,
                      symbol: "none",
                      lineStyle: { type: "dashed", color: "#64748b", width: 1.3 },
                      label: { fontSize: 10, color: "#475569" },
                      data: [
                        { xAxis: Number(refDev.toFixed(1)), name: `Med. S/ ${fmtDec(refDev, 0)}` },
                        { yAxis: Number(refOp.toFixed(1)), name: `Med. op. ${fmtDec(refOp, 0)}` },
                      ],
                    }
                  : undefined,
            })),
            {
              id: "cap-focus-ring",
              name: "Foco",
              type: "effectScatter",
              coordinateSystem: "cartesian2d",
              z: 20,
              symbolSize: (val: number[]) => Math.max(16, Math.min(28, Math.sqrt(val[2] || 1) * 1.15 + 9)),
              rippleEffect: { scale: 2.3, brushType: "stroke", period: 3.2 },
              itemStyle: {
                color: "rgba(19, 102, 214, 0.14)",
                borderColor: "#1366d6",
                borderWidth: 2.8,
              },
              label: {
                show: true,
                position: "top",
                distance: 6,
                formatter: focusedCap ? focusedCap.distrito_nombre : "",
                backgroundColor: "#0f172a",
                color: "#ffffff",
                borderColor: "#1366d6",
                borderWidth: 1,
                borderRadius: 4,
                padding: [3, 7],
                fontSize: 11,
                fontWeight: 600,
              },
              data: focusedCap
                ? [
                    {
                      name: focusedCap.ubigeo,
                      value: [
                        Number((focusedCap.devengado_per_capita ?? 0).toFixed(2)),
                        focusedCap.indice_operativo_municipal,
                        focusedCap.denuncias,
                      ],
                      raw: focusedCap,
                    },
                  ]
                : [],
            },
          ],
        },
        notMerge
      );
      return;
    }

    // Vista Cuadrante Brecha (dinámica 2022..2025 y proyección 2026* con RENAMU 2025)
    const quadYearNote = explorerYear === 2026 ? "2026* · RENAMU ref. 2025" : String(explorerYear);
    if (titleEl) titleEl.textContent = `Mapa de Cuadrantes: Riesgo Extorsivo vs. Capacidad Municipal (${quadYearNote})`;
    if (subEl) {
      subEl.textContent =
        explorerYear === 2026
          ? `Base: ${scopeInfo} · Corte parcial 2026* (tendencia 2022–2025 y capacidad RENAMU 2025) · Arriba-izq. = Zona crítica`
          : `Base: ${scopeInfo} · Arriba-izq. = Zona crítica (falta gasto/ejec.) · Arriba-der. = Problema operativo`;
    }

    const ALL_QUAD_CATS = [
      "Critico - Alta Brecha",
      "Riesgo Alto con Capacidad Activa",
      "Seguimiento Focalizado",
      "Bajo Riesgo Relativo",
    ];
    const valid = filtered.filter((d) => d.categoria_prioridad !== "Requiere Revision");
    const activeCats = ALL_QUAD_CATS.filter((c) => valid.some((d) => d.categoria_prioridad === c));
    const catsToRender = activeCats.length > 0 ? activeCats : ALL_QUAD_CATS;
    const focusedQuad = selectedUbigeo ? valid.find((d) => d.ubigeo === selectedUbigeo) || null : null;

    quadChart.setOption(
      {
        animationDuration: 600,
        animationDurationUpdate: 1500,
        animationEasingUpdate: "cubicInOut",
        tooltip: {
          trigger: "item",
          formatter: (params: any) => {
            const d: ExplorerRow | undefined = params?.data?.raw;
            if (!d) return "";
            const diag = getManagerialDiagnosis(d, currentDataset.urbanMedianDev, currentDataset.urbanMedianTasa);
            const opTag = explorerYear === 2026 ? "RENAMU 25" : yrLabel;
            return `<strong>${escapeHtml(d.distrito_nombre)}</strong> (${escapeHtml(d.departamento_nombre)} · ${yrLabel})<br/>
              Diagnóstico: <b>${escapeHtml(diag.label)}</b><br/>
              Exposición ${yrLabel}: <b>${fmtDec(d.indice_exposicion_riesgo, 1)}</b> · Capacidad: <b>${fmtDec(d.indice_capacidad_respuesta, 1)}</b><br/>
              Denuncias ${yrLabel}: <b>${fmtInt(d.denuncias)}</b> · Ejecución: <b>${fmtDec(d.pct_ejecucion, 1)}%</b> · Dev/hab: <b>S/ ${fmtDec(d.devengado_per_capita, 1)}</b><br/>
              Capacidad (${opTag}): <b>${fmtInt(d.serenos_total)}</b> ser. · <b>${fmtInt(d.patrullas_operativas)}</b> patr. · <b>${fmtInt(d.camaras_operativas)}</b> cám. (${fmtDec(d.serenos_x100k_hab, 0)}/${fmtDec(d.patrullas_op_x100k_hab, 0)}/${fmtDec(d.camaras_op_x100k_hab, 0)} ×100k)<br/>
              <span style="color:#64748b;font-size:11px;">Clic para ver barras vs. mediana y evolución anual en la ficha</span>`;
          },
        },
        legend: {
          data: catsToRender,
          bottom: 26,
          left: "center",
          itemGap: 12,
          itemWidth: 12,
          itemHeight: 12,
          textStyle: { fontSize: 11 },
        },
        grid: { top: 34, left: 74, right: 26, bottom: 132 },
        xAxis: {
          type: "value",
          name: "Capacidad Municipal (0–100 · percentil nacional)",
          nameLocation: "middle",
          nameGap: 30,
          nameTextStyle: AXIS_NAME_STYLE,
          min: 0,
          max: 100,
          axisLabel: { fontSize: 11 },
          splitLine: { lineStyle: { color: "#efefef" } },
        },
        yAxis: {
          type: "value",
          name: "Riesgo Extorsivo (0–100 · percentil nacional)",
          nameLocation: "middle",
          nameRotate: 90,
          nameGap: 46,
          nameTextStyle: AXIS_NAME_STYLE,
          min: 0,
          max: 100,
          axisLabel: { fontSize: 11 },
          splitLine: { lineStyle: { color: "#efefef" } },
        },
        graphic: [
          {
            type: "text",
            left: 82,
            top: 42,
            silent: true,
            style: { text: "ZONA CRÍTICA\n(Falta presupuesto/ejec.)", fill: "#9f2f2d", fontSize: 10.5, fontWeight: 600 },
          },
          {
            type: "text",
            right: 32,
            top: 42,
            silent: true,
            style: { text: "ALTO RIESGO CON FONDOS\n(Problema operativo/políticas)", fill: "#5b46c6", fontSize: 10.5, fontWeight: 600, textAlign: "right" },
          },
          {
            type: "text",
            left: 82,
            bottom: 142,
            silent: true,
            style: { text: "SEGUIMIENTO / BAJO RIESGO\n(Sin capacidad activa)", fill: "#1f6c9f", fontSize: 10.5, fontWeight: 600 },
          },
          {
            type: "text",
            right: 32,
            bottom: 142,
            silent: true,
            style: { text: "CAPACIDAD CONSOLIDADA /\nCONTROL PREVENTIVO", fill: "#2e7d32", fontSize: 10.5, fontWeight: 600, textAlign: "right" },
          },
          {
            type: "text",
            left: "center",
            bottom: 4,
            silent: true,
            style: {
              text: "Lectura: tamaño = denuncias · Arriba-izq. (rojo): alta extorsión y poca capacidad municipal · Arriba-der. (morado): tiene fondos pero mantiene delito alto",
              fill: "#5f5e5a",
              font: '500 11px "Plus Jakarta Sans", "Segoe UI", system-ui, sans-serif',
            },
          },
          {
            type: "text",
            right: 36,
            top: "47%",
            silent: true,
            style: {
              text: yrWatermark,
              fill: "rgba(17, 24, 39, 0.08)",
              font: "700 44px system-ui, sans-serif",
            },
          },
        ],
        series: [
          ...catsToRender.map((cat, idx) => ({
            id: `quad-${cat}`,
            name: cat,
            type: "scatter",
            universalTransition: true,
            symbolSize: (val: number[]) => Math.max(6, Math.min(20, Math.sqrt(val[2] || 1) * 1.1)),
            itemStyle: { color: CAT_COLORS[cat] || "#555", opacity: 0.74 },
            data: valid
              .filter((d) => d.categoria_prioridad === cat)
              .map((d) => ({
                name: d.ubigeo,
                value: [d.indice_capacidad_respuesta, d.indice_exposicion_riesgo, d.denuncias],
                raw: d,
              })),
            markLine:
              idx === 0
                ? {
                    silent: true,
                    symbol: "none",
                    lineStyle: { type: "dashed", color: "#888" },
                    data: [{ yAxis: 75 }, { xAxis: 50 }],
                  }
                : undefined,
          })),
          {
            id: "quad-focus-ring",
            name: "Foco",
            type: "effectScatter",
            coordinateSystem: "cartesian2d",
            z: 20,
            symbolSize: (val: number[]) => Math.max(15, Math.min(28, Math.sqrt(val[2] || 1) * 1.1 + 9)),
            rippleEffect: { scale: 2.3, brushType: "stroke", period: 3.2 },
            itemStyle: {
              color: "rgba(19, 102, 214, 0.14)",
              borderColor: "#1366d6",
              borderWidth: 2.8,
            },
            label: {
              show: true,
              position: "top",
              distance: 6,
              formatter: focusedQuad ? focusedQuad.distrito_nombre : "",
              backgroundColor: "#0f172a",
              color: "#ffffff",
              borderColor: "#1366d6",
              borderWidth: 1,
              borderRadius: 4,
              padding: [3, 7],
              fontSize: 11,
              fontWeight: 600,
            },
            data: focusedQuad
              ? [
                  {
                    name: focusedQuad.ubigeo,
                    value: [
                      focusedQuad.indice_capacidad_respuesta,
                      focusedQuad.indice_exposicion_riesgo,
                      focusedQuad.denuncias,
                    ],
                    raw: focusedQuad,
                  },
                ]
              : [],
          },
        ],
      },
      notMerge
    );
  }

  function renderDistrictDetail(ubigeo: string) {
    selectedUbigeo = ubigeo;
    const d = currentDataset.rows.find((x) => x.ubigeo === ubigeo);
    if (!d) return;

    const yrLabel = explorerYear === 2026 ? "2026* (ene–mar)" : String(explorerYear);
    const diag = getManagerialDiagnosis(d, currentDataset.urbanMedianDev, currentDataset.urbanMedianTasa);
    const dptoYearRows = dptoByYear.get(explorerYear) || dptoByYear.get(2025) || [];
    const dptoInfo = dptoYearRows.find((x) => x.departamento_nombre === d.departamento_nombre);

    const titleEl = document.getElementById("detail-title")!;
    const subEl = document.getElementById("detail-sub")!;
    const badgeEl = document.getElementById("detail-badge")!;
    const diagBadgeEl = document.getElementById("detail-diag-badge")!;
    const metricsEl = document.getElementById("detail-metrics")!;
    const prescEl = document.getElementById("detail-prescription")!;

    titleEl.textContent = `${d.distrito_nombre} (${yrLabel})`;
    subEl.textContent = `UBIGEO ${d.ubigeo} · ${d.provincia_nombre}, ${d.departamento_nombre} · ${getMacroRegion(d.departamento_nombre)} · Pob.: ${fmtInt(d.poblacion)}`;
    diagBadgeEl.className = `badge ${diag.badgeClass}`;
    diagBadgeEl.textContent = diag.label;
    badgeEl.className = `badge ${CAT_BADGE_CLASS[d.categoria_prioridad] || "badge-revision"}`;
    const modelPrefix = explorerYear === 2026 ? "Modelo 2026* (RENAMU 25)" : `Modelo ${explorerYear}`;
    badgeEl.textContent = `${modelPrefix}: ${d.categoria_prioridad}`;

    const var2225 = fmtDelta(d.delta_22_25, d.denuncias_2022);
    const dptoTasaTxt = dptoInfo ? `vs ${fmtDec(dptoInfo.tasa_extorsion_x100k, 1)} dpto.` : "";
    const dptoGastoTxt = dptoInfo ? `vs S/ ${fmtDec(dptoInfo.devengado_pp0030_per_capita, 1)} dpto.` : "";
    const ejecTxt = d.pct_ejecucion !== null ? `${fmtDec(d.pct_ejecucion, 1)}%` : "Sin PIM";
    const glTxt =
      d.pim_total_gl !== null
        ? `${fmtMillions(d.pim_total_gl)} (${fmtDec(d.pct_pim_pp0030_sobre_total, 1)}% es PP 0030)`
        : "Cargando...";

    const opTag = explorerYear === 2026 ? "RENAMU 25" : `RENAMU ${yrLabel}`;
    const opBarsHtml = [
      { label: "Serenos", total: d.serenos_total, rate: d.serenos_x100k_hab, med: currentDataset.urbanMedianSer },
      { label: "Patrullas op.", total: d.patrullas_operativas, rate: d.patrullas_op_x100k_hab, med: currentDataset.urbanMedianPat },
      { label: "Cámaras activas", total: d.camaras_operativas, rate: d.camaras_op_x100k_hab, med: currentDataset.urbanMedianCam },
    ]
      .map((item) => {
        const val = item.rate ?? 0;
        const med = item.med > 0 ? item.med : 1;
        const widthPct = item.rate === null ? 0 : Math.min(100, (val / (med * 2)) * 100);
        const hasVal = item.total !== null && item.total > 0;
        const toneClass = !d.tiene_registro_renamu || item.rate === null ? "is-zero" : !hasVal ? "is-zero" : val >= med ? "is-ok" : "is-low";
        const ratioTxt =
          !d.tiene_registro_renamu || item.rate === null
            ? "Sin RENAMU"
            : !hasVal
            ? "0 (Déficit)"
            : `${val >= med ? "+" : ""}${fmtDec(((val - med) / med) * 100, 0)}% vs med.`;
        const eachTxt =
          hasVal && d.poblacion && d.poblacion > 0 && item.total
            ? ` · 1 c/${fmtInt(Math.round(d.poblacion / item.total))} hab.`
            : "";
        return `<div class="op-bench-row">
          <div class="op-bench-head">
            <span class="op-bench-name">${item.label}</span>
            <span class="op-bench-val"><strong>${fmtInt(item.total)}</strong> (${fmtDec(item.rate, 1)}/100k${eachTxt})</span>
          </div>
          <div class="op-bench-track" data-tip="Barra comparativa del distrito vs. la mediana nacional de las 295 ciudades urbanas (≥20,000 hab.): la marca negra central representa 100% de esa mediana (${fmtDec(item.med, 1)} / 100k hab.).">
            <div class="op-bench-fill ${toneClass}" style="width:${widthPct.toFixed(1)}%"></div>
            <span class="op-bench-tick" aria-hidden="true"></span>
          </div>
          <div class="op-bench-meta">
            <span>Med. nacional ciudades ≥20k: ${fmtDec(item.med, 1)}/100k</span>
            <span class="op-bench-badge ${toneClass}">${ratioTxt}</span>
          </div>
        </div>`;
      })
      .join("");

    metricsEl.innerHTML = `
      <div class="mini-stat"><span>Den. extorsión ${yrLabel} (Var. 22→25)</span><strong>${fmtInt(d.denuncias)} (${var2225})</strong></div>
      <div class="mini-stat"><span>Tasa extorsión ${yrLabel} (${dptoTasaTxt})</span><strong>${fmtDec(d.tasa_x100k, 1)} / 100k hab.</strong></div>
      <div class="mini-stat"><span>Presupuesto Total Distrito (PIM GL)</span><strong>${glTxt}</strong></div>
      <div class="mini-stat"><span>PP 0030 Seguridad: PIM → Devengado</span><strong>${fmtMillions(d.pim_pp0030)} → ${fmtMillions(d.devengado_pp0030)} (${ejecTxt})</strong></div>
      <div class="mini-stat"><span>S/ PP 0030/hab.: PIM → Dev. (${dptoGastoTxt})</span><strong>S/ ${fmtDec(d.pim_per_capita, 1)} → S/ ${fmtDec(d.devengado_per_capita, 1)}</strong></div>
      <div class="mini-stat"><span>Empresas SUNAT RUC 20*</span><strong>${fmtInt(d.sunat_empresas_juridicas_20)} (${fmtDec(d.empresas_juridicas_x1k_hab, 1)} / 1k hab.)</strong></div>
      <div class="mini-stat mini-stat-wide">
        <span>Capacidad municipal (${opTag}) vs. mediana nacional urbana (≥20k hab. · marca central)</span>
        <div class="op-bench-list">${opBarsHtml}</div>
      </div>
    `;
    prescEl.innerHTML = `<strong>Lectura gerencial (CODISEC / MEF):</strong> ${escapeHtml(buildPrescription(d, diag, currentDataset.urbanMedianDev))}`;

    // Resumen tabular anual 2022–2026* con evolución operativa RENAMU y tooltips por celda
    if (summaryEl) {
      const series = (panelByUbigeo?.get(ubigeo) || []).sort((a, b) => a.anio - b.anio);
      if (series.length === 0) {
        summaryEl.innerHTML = `<div style="padding:10px 12px;font-size:12px;color:var(--text-muted);">Cargando serie anual 2022–2026*...</div>`;
      } else {
        const rowsHtml = series
          .map((s, idx) => {
            const isActive = s.anio === explorerYear;
            const prevFull = idx > 0 ? series[idx - 1] : null;
            let varBadge = `<span class="annual-delta-flat">Año base</span>`;
            let denTip = `${fmtInt(s.denuncias_extorsion)} denuncias por extorsión (SIDPOL, no otros delitos) en ${s.anio} (año base inicial de la serie 2022–2026*, sin año previo para comparar).`;
            if (s.es_anio_parcial) {
              varBadge = `<span class="annual-delta-flat">ene–mar</span>`;
              denTip = `${fmtInt(s.denuncias_extorsion)} denuncias por extorsión (SIDPOL) registradas solo entre enero y marzo de 2026* (corte parcial; no comparable como cierre anual contra 12 meses de 2025).`;
            } else if (prevFull) {
              const diff = s.denuncias_extorsion - prevFull.denuncias_extorsion;
              if (prevFull.denuncias_extorsion > 0) {
                const pct = (diff / prevFull.denuncias_extorsion) * 100;
                const cls = diff > 0 ? "annual-delta-up" : diff < 0 ? "annual-delta-down" : "annual-delta-flat";
                const sign = pct > 0 ? "+" : "";
                varBadge = `<span class="${cls}">${sign}${fmtDec(pct, 0)}%</span>`;
                denTip = `${fmtInt(s.denuncias_extorsion)} denuncias por extorsión (SIDPOL, no otros delitos) en ${s.anio}. La etiqueta ${sign}${fmtDec(pct, 1)}% mide el cambio vs. ${prevFull.anio} (${fmtInt(prevFull.denuncias_extorsion)} → ${fmtInt(s.denuncias_extorsion)}: ${diff > 0 ? "+" : ""}${fmtInt(diff)} casos).`;
              } else {
                const cls = diff > 0 ? "annual-delta-up" : "annual-delta-flat";
                varBadge = `<span class="${cls}">${diff > 0 ? `+${fmtInt(diff)}` : "0"}</span>`;
                denTip = `${fmtInt(s.denuncias_extorsion)} denuncias por extorsión (SIDPOL) en ${s.anio} vs. 0 casos en ${prevFull.anio} (${diff > 0 ? `+${fmtInt(diff)} casos nuevos` : "sin cambio"}).`;
              }
            }

            const dptoYr = (dptoByYear.get(s.anio) || []).find((x) => x.departamento_nombre === d.departamento_nombre);
            const dptoTasaRef = dptoYr ? `<span class="annual-delta-flat">dpto. ${fmtDec(dptoYr.tasa_extorsion_x100k, 1)}</span>` : "";
            const tasaTip = `${fmtDec(s.tasa_extorsion_x100k, 2)} denuncias de extorsión por 100,000 hab. en ${s.anio}${s.es_anio_parcial ? " (parcial ene–mar)" : ""} sobre ${fmtInt(s.poblacion)} vecinos.${dptoYr ? ` Promedio de referencia del departamento ${d.departamento_nombre} en ${s.anio}: ${fmtDec(dptoYr.tasa_extorsion_x100k, 1)} x100k.` : ""}`;

            const ejecStr =
              s.pct_ejecucion_pp0030 !== null
                ? `${fmtDec(s.pct_ejecucion_pp0030, 0)}% · S/ ${fmtDec(s.devengado_pp0030_per_capita, 1)}/h`
                : "Sin PIM";
            const ejecTip =
              s.pct_ejecucion_pp0030 !== null
                ? `PP 0030 Seguridad ${s.anio}${s.es_anio_parcial ? "* (ene–oct)" : ""}: PIM ${fmtMillions(s.pim_pp0030)} · Devengado ${fmtMillions(s.devengado_pp0030)} (${fmtDec(s.pct_ejecucion_pp0030, 1)}% ejecutado) = S/ ${fmtDec(s.devengado_pp0030_per_capita, 2)} por habitante.`
                : `En ${s.anio}, el municipio no registró presupuesto asignado (PIM = S/ 0) en el Programa Presupuestal 0030.`;

            const opCell = s.es_anio_parcial
              ? `<span class="annual-delta-flat">Ref. 2025</span>`
              : s.tiene_registro_renamu
              ? `${fmtInt(s.serenos_total)}·${fmtInt(s.patrullas_operativas)}·${fmtInt(s.camaras_operativas)}`
              : `<span class="annual-delta-flat">Sin RENAMU</span>`;
            const opTip = s.es_anio_parcial
              ? "RENAMU 2026 aún no se publica (NULL en datos). Para calcular el índice 2026* se usa temporalmente RENAMU 2025."
              : s.tiene_registro_renamu
              ? `RENAMU ${s.anio}: ${fmtInt(s.serenos_total)} serenos (${fmtDec(s.serenos_x100k_hab, 1)}/100k) · ${fmtInt(s.patrullas_operativas)} patrullas op. (${fmtDec(s.patrullas_op_x100k_hab, 1)}/100k) · ${fmtInt(s.camaras_operativas)} cámaras activas (${fmtDec(s.camaras_op_x100k_hab, 1)}/100k).`
              : `Sin registro RENAMU disponible en ${s.anio}.`;
            const yrTip = `Clic para cambiar todo el Explorador al corte ${s.anio}${s.es_anio_parcial ? "* (ene–mar)" : ""} · Población: ${fmtInt(s.poblacion)} hab.`;

            return `<tr data-yr="${s.anio}" class="${isActive ? "is-active-yr" : ""}">
              <td data-tip="${escapeHtml(yrTip)}"><span class="annual-yr-badge">${isActive ? '<span class="annual-yr-dot"></span>' : ""}${s.anio}${s.es_anio_parcial ? "*" : ""}</span></td>
              <td class="num" data-tip="${escapeHtml(denTip)}"><strong>${fmtInt(s.denuncias_extorsion)}</strong> ${varBadge}</td>
              <td class="num" data-tip="${escapeHtml(tasaTip)}">${fmtDec(s.tasa_extorsion_x100k, 1)} ${dptoTasaRef}</td>
              <td class="num" data-tip="${escapeHtml(ejecTip)}">${ejecStr}</td>
              <td class="num" data-tip="${escapeHtml(opTip)}">${opCell}</td>
            </tr>`;
          })
          .join("");

        summaryEl.innerHTML = `<table class="annual-summary-table">
          <thead>
            <tr>
              <th>Año</th>
              <th class="num" data-tip="Denuncias policiales exclusivas por extorsión (SIDPOL; no incluye otros delitos) y variación % frente al año previo del distrito.">Den. extorsión</th>
              <th class="num" data-tip="Tasa distrital de extorsión por 100,000 hab. comparada contra el promedio del departamento en ese mismo año.">Tasa x100k</th>
              <th class="num" data-tip="% del PIM ejecutado en Seguridad Ciudadana (PP 0030) y gasto devengado en soles por habitante.">Ejec. PP 0030</th>
              <th class="num" data-tip="Infraestructura municipal RENAMU: Serenos · Patrullas operativas (autos+motos) · Cámaras activas.">Ser·Patr·Cám</th>
            </tr>
          </thead>
          <tbody>${rowsHtml}</tbody>
        </table>`;
      }
    }

    tbody.querySelectorAll("tr").forEach((tr) => {
      tr.classList.toggle("selected-row", tr.getAttribute("data-ubigeo") === ubigeo);
    });
    updateFocusBanner(d);
  }

  function sortRowsByColumn(rows: ExplorerRow[]): ExplorerRow[] {
    if (tableSortCol === "chart_default") return rows;
    const textCols = new Set(["distrito", "dpto", "diag"]);
    const mul = tableSortDir === "asc" ? 1 : -1;

    return [...rows].sort((a, b) => {
      if (textCols.has(tableSortCol)) {
        const av =
          tableSortCol === "distrito"
            ? a.distrito_nombre
            : tableSortCol === "dpto"
            ? a.departamento_nombre
            : getManagerialDiagnosis(a, currentDataset.urbanMedianDev, currentDataset.urbanMedianTasa).shortLabel;
        const bv =
          tableSortCol === "distrito"
            ? b.distrito_nombre
            : tableSortCol === "dpto"
            ? b.departamento_nombre
            : getManagerialDiagnosis(b, currentDataset.urbanMedianDev, currentDataset.urbanMedianTasa).shortLabel;
        return av.localeCompare(bv, "es") * mul;
      }

      const getNum = (r: ExplorerRow): number | null => {
        if (tableSortCol === "den") return r.denuncias;
        if (tableSortCol === "tasa") return r.tasa_x100k;
        if (tableSortCol === "emp") return r.empresas_juridicas_x1k_hab;
        if (tableSortCol === "pim_gl") return r.pim_total_gl;
        if (tableSortCol === "pim") return r.pim_pp0030;
        if (tableSortCol === "dev") return r.devengado_pp0030;
        if (tableSortCol === "ejec") return r.pct_ejecucion;
        if (tableSortCol === "dev_hab") return r.devengado_per_capita;
        return r.denuncias;
      };
      const av = getNum(a);
      const bv = getNum(b);
      if (av === null && bv === null) return 0;
      if (av === null) return 1;
      if (bv === null) return -1;
      return (av - bv) * mul;
    });
  }

  function updateTableSortHeaders() {
    document.querySelectorAll<HTMLTableCellElement>("#districts-table th[data-sort-col]").forEach((th) => {
      const col = th.dataset.sortCol || "";
      const ind = th.querySelector(".sort-ind");
      const active = col === tableSortCol;
      th.classList.toggle("is-sorted", active);
      if (ind) {
        ind.textContent = active ? (tableSortDir === "asc" ? "↑" : "↓") : "↕";
      }
    });
  }

  function renderPagination(totalRows: number, totalPages: number, startIdx: number, endIdx: number, sortedRows: ExplorerRow[]) {
    const pagEl = document.getElementById("districts-pagination");
    if (!pagEl) return;
    if (totalRows === 0) {
      pagEl.innerHTML = `<span class="pagination-info">Sin distritos para paginar con los filtros actuales.</span>`;
      return;
    }

    const pages: (number | "dots")[] = [];
    if (totalPages <= 7) {
      for (let i = 1; i <= totalPages; i++) pages.push(i);
    } else {
      pages.push(1);
      if (currentTablePage > 3) pages.push("dots");
      const from = Math.max(2, currentTablePage - 1);
      const to = Math.min(totalPages - 1, currentTablePage + 1);
      for (let i = from; i <= to; i++) pages.push(i);
      if (currentTablePage < totalPages - 2) pages.push("dots");
      pages.push(totalPages);
    }

    const btnsHtml = pages
      .map((p) =>
        p === "dots"
          ? `<span class="page-ellipsis">…</span>`
          : `<button type="button" class="page-btn ${p === currentTablePage ? "active" : ""}" data-page="${p}">${p}</button>`
      )
      .join("");

    pagEl.innerHTML = `
      <span class="pagination-info">
        Mostrando <strong>${fmtInt(startIdx + 1)}–${fmtInt(endIdx)}</strong> de <strong>${fmtInt(totalRows)}</strong> distritos (Página <strong>${currentTablePage}</strong> de <strong>${totalPages}</strong>)
      </span>
      <div class="pagination-buttons">
        <button type="button" class="page-btn" data-page="${currentTablePage - 1}" ${currentTablePage <= 1 ? "disabled" : ""}>‹ Anterior</button>
        ${btnsHtml}
        <button type="button" class="page-btn" data-page="${currentTablePage + 1}" ${currentTablePage >= totalPages ? "disabled" : ""}>Siguiente ›</button>
      </div>
    `;

    pagEl.querySelectorAll<HTMLButtonElement>("button[data-page]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextPage = Number(btn.dataset.page || "1");
        if (!Number.isFinite(nextPage) || nextPage < 1 || nextPage > totalPages || nextPage === currentTablePage) return;
        currentTablePage = nextPage;
        renderTable(sortedRows);
      });
    });
  }

  function renderTable(filtered: ExplorerRow[]) {
    const yrLabel = explorerYear === 2026 ? "2026* (ene–mar)" : String(explorerYear);
    const thDen = document.getElementById("th-den");
    if (thDen) {
      const ind = thDen.querySelector(".sort-ind")?.textContent || "↕";
      thDen.innerHTML = `Den. extorsión<br/>(${yrLabel}) <span class="sort-ind">${ind}</span>`;
    }
    updateTableSortHeaders();

    const sortedTableRows = sortRowsByColumn(filtered);
    const totalRows = sortedTableRows.length;
    const totalPages = Math.max(1, Math.ceil(totalRows / TABLE_PAGE_SIZE));
    if (currentTablePage > totalPages) currentTablePage = totalPages;
    if (currentTablePage < 1) currentTablePage = 1;

    const startIdx = (currentTablePage - 1) * TABLE_PAGE_SIZE;
    const endIdx = Math.min(startIdx + TABLE_PAGE_SIZE, totalRows);
    const topRows = sortedTableRows.slice(startIdx, endIdx);
    const loadingSuffix =
      explorerYear !== 2025 && !districtsByYear.has(explorerYear) ? " · Cargando serie histórica..." : "";
    countEl.textContent =
      totalRows > 0
        ? `Año ${yrLabel}: mostrando ${startIdx + 1}–${endIdx} de ${totalRows} distritos filtrados (mediana gasto urbano: S/ ${fmtDec(currentDataset.urbanMedianDev, 1)}/hab.)${loadingSuffix}`
        : `Año ${yrLabel}: 0 distritos filtrados${loadingSuffix}`;
    tbody.innerHTML = topRows
      .map((d) => {
        const diag = getManagerialDiagnosis(d, currentDataset.urbanMedianDev, currentDataset.urbanMedianTasa);
        const ejecTxt = d.pct_ejecucion !== null ? `${fmtDec(d.pct_ejecucion, 1)}%` : "Sin PIM";
        const pimGlMain = d.pim_total_gl !== null ? fmtMillions(d.pim_total_gl) : "...";
        const pimGlSub =
          d.pct_pim_pp0030_sobre_total !== null
            ? `${fmtDec(d.pct_pim_pp0030_sobre_total, 1)}% PP0030`
            : "del total";
        const pimHabSub = d.pim_per_capita !== null ? `PIM: S/ ${fmtDec(d.pim_per_capita, 1)}` : "PIM: N/D";
        return `<tr data-ubigeo="${d.ubigeo}" class="${d.ubigeo === selectedUbigeo ? "selected-row" : ""}">
          <td>
            <div class="cell-dist">
              <strong>${escapeHtml(d.distrito_nombre)}</strong>
              <span class="mono cell-sub">${d.ubigeo}</span>
            </div>
          </td>
          <td>${escapeHtml(d.departamento_nombre)}</td>
          <td><span class="badge ${diag.badgeClass}">${escapeHtml(diag.shortLabel)}</span></td>
          <td class="num"><strong>${fmtInt(d.denuncias)}</strong></td>
          <td class="num">${fmtDec(d.tasa_x100k, 1)}</td>
          <td class="num">${fmtDec(d.empresas_juridicas_x1k_hab, 1)}</td>
          <td class="num">
            <div class="cell-dist" style="align-items:flex-end;">
              <span>${pimGlMain}</span>
              <span class="mono cell-sub">${pimGlSub}</span>
            </div>
          </td>
          <td class="num"><strong>${fmtMillions(d.pim_pp0030)}</strong></td>
          <td class="num">${fmtMillions(d.devengado_pp0030)}</td>
          <td class="num">${ejecTxt}</td>
          <td class="num">
            <div class="cell-dist" style="align-items:flex-end;">
              <strong>S/ ${fmtDec(d.devengado_per_capita, 1)}</strong>
              <span class="mono cell-sub">${pimHabSub}</span>
            </div>
          </td>
        </tr>`;
      })
      .join("");

    tbody.querySelectorAll("tr").forEach((tr) => {
      tr.addEventListener("click", () => {
        const ub = tr.getAttribute("data-ubigeo");
        if (ub) focusDistrictInExplorer(ub);
      });
    });

    renderPagination(totalRows, totalPages, startIdx, endIdx, filtered);
  }

  function updateFocusBanner(d: ExplorerRow | null) {
    const bar = document.getElementById("focus-chip-bar") as HTMLElement | null;
    const textEl = document.getElementById("focus-chip-text");
    const btnProv = document.getElementById("btn-focus-prov") as HTMLButtonElement | null;
    const btnDpto = document.getElementById("btn-focus-dpto") as HTMLButtonElement | null;
    const btnPeru = document.getElementById("btn-focus-peru") as HTMLButtonElement | null;
    if (!bar || !textEl) return;
    if (!d) {
      bar.hidden = true;
      return;
    }
    bar.hidden = false;
    textEl.innerHTML = `Foco activo (borde azul en gráficos y tabla): <strong>${escapeHtml(d.distrito_nombre)}</strong> (${escapeHtml(d.provincia_nombre)}, ${escapeHtml(d.departamento_nombre)} · <span class="mono">${d.ubigeo}</span>)`;
    if (btnProv) {
      btnProv.textContent = `Solo prov. ${d.provincia_nombre}`;
      btnProv.disabled = selDpto.value === d.departamento_nombre && selProv?.value === d.provincia_nombre;
    }
    if (btnDpto) {
      btnDpto.textContent = `Todo dpto. ${d.departamento_nombre}`;
      btnDpto.disabled = selDpto.value === d.departamento_nombre && (selProv?.value || "ALL") === "ALL";
    }
    if (btnPeru) {
      btnPeru.disabled = selDpto.value === "ALL" && (selProv?.value || "ALL") === "ALL";
    }
  }

  function focusDistrictInExplorer(ubigeo: string) {
    selectedUbigeo = ubigeo;
    renderDistrictDetail(ubigeo);
    renderExplorerChart(getFilteredAndSorted());
  }

  function updateExplorer() {
    const filtered = getFilteredAndSorted();
    if (filtered.length > 0 && (!selectedUbigeo || !filtered.some((x) => x.ubigeo === selectedUbigeo))) {
      selectedUbigeo = filtered[0].ubigeo;
    } else if (filtered.length === 0) {
      selectedUbigeo = "";
    }
    renderExplorerChart(filtered);
    renderTable(filtered);
    if (filtered.length > 0 && selectedUbigeo) {
      renderDistrictDetail(selectedUbigeo);
    } else {
      updateFocusBanner(null);
      const titleEl = document.getElementById("detail-title");
      const subEl = document.getElementById("detail-sub");
      const metricsEl = document.getElementById("detail-metrics");
      const prescEl = document.getElementById("detail-prescription");
      if (titleEl) titleEl.textContent = "0 distritos coinciden";
      if (subEl) subEl.textContent = "La combinación actual de filtros no tiene distritos.";
      if (metricsEl) metricsEl.innerHTML = "";
      if (prescEl) prescEl.innerHTML = "Pulsa <strong>↺ Limpiar filtros</strong> arriba para restaurar la selección.";
    }
  }

  document.querySelectorAll<HTMLTableCellElement>("#districts-table th[data-sort-col]").forEach((th) => {
    th.addEventListener("click", () => {
      const col = th.dataset.sortCol || "den";
      const textCols = new Set(["distrito", "dpto", "diag"]);
      if (tableSortCol === col) {
        tableSortDir = tableSortDir === "asc" ? "desc" : "asc";
      } else {
        tableSortCol = col;
        tableSortDir = textCols.has(col) || col === "ejec" ? "asc" : "desc";
      }
      currentTablePage = 1;
      renderTable(getFilteredAndSorted());
    });
  });

  // Ordenamiento tipo Excel para la tabla de 8 datasets descargables
  let dsSortCol = -1;
  let dsSortDir: "asc" | "desc" = "asc";
  document.querySelectorAll<HTMLTableCellElement>("#datasets-table th[data-ds-col]").forEach((th) => {
    th.addEventListener("click", () => {
      const colIdx = Number(th.dataset.dsCol || "0");
      const isNum = th.dataset.dsType === "num";
      if (dsSortCol === colIdx) {
        dsSortDir = dsSortDir === "asc" ? "desc" : "asc";
      } else {
        dsSortCol = colIdx;
        dsSortDir = isNum ? "desc" : "asc";
      }
      const dsTbody = document.querySelector<HTMLTableSectionElement>("#datasets-table tbody");
      if (!dsTbody) return;
      const rows = Array.from(dsTbody.querySelectorAll("tr"));
      const mul = dsSortDir === "asc" ? 1 : -1;
      rows.sort((ra, rb) => {
        const va = ra.children[colIdx]?.getAttribute("data-val") || "";
        const vb = rb.children[colIdx]?.getAttribute("data-val") || "";
        if (isNum) return (Number(va) - Number(vb)) * mul;
        return va.localeCompare(vb, "es") * mul;
      });
      rows.forEach((r) => dsTbody.appendChild(r));

      document.querySelectorAll<HTMLTableCellElement>("#datasets-table th[data-ds-col]").forEach((h) => {
        const active = Number(h.dataset.dsCol || "-1") === dsSortCol;
        h.classList.toggle("is-sorted", active);
        const ind = h.querySelector(".sort-ind");
        if (ind) ind.textContent = active ? (dsSortDir === "asc" ? "↑" : "↓") : "↕";
      });
    });
  });

  const btnPlay = document.getElementById("btn-explorer-play") as HTMLButtonElement | null;
  const playIcon = document.getElementById("play-icon");
  const playLabel = document.getElementById("play-label");
  const yearSlider = document.getElementById("explorer-year-slider") as HTMLInputElement | null;
  const storyEl = document.getElementById("timeline-story");
  const timelineStops = document.querySelectorAll<HTMLButtonElement>("[data-timeline-idx]");

  function syncYearControls(yr: number) {
    const idx = Math.max(0, TIMELINE_YEARS.indexOf(yr as (typeof TIMELINE_YEARS)[number]));
    document.querySelectorAll<HTMLButtonElement>("[data-explorer-year]").forEach((b) => {
      b.classList.toggle("active", Number(b.dataset.explorerYear || "2025") === yr);
    });
    if (yearSlider) yearSlider.value = String(idx);
    timelineStops.forEach((s) => {
      s.classList.toggle("active", Number(s.dataset.timelineIdx || "0") === idx);
    });
    if (storyEl) storyEl.innerHTML = YEAR_STORIES[yr] || "";
  }

  function stopPlayback() {
    if (playTimer !== null) {
      window.clearInterval(playTimer);
      playTimer = null;
    }
    pendingPlay = false;
    btnPlay?.classList.remove("is-playing");
    if (playIcon) playIcon.textContent = "▶";
    if (playLabel) playLabel.textContent = "Reproducir 2022–2026*";
  }

  function setExplorerYear(yr: number, fromPlayer = false) {
    if (!fromPlayer) stopPlayback();
    explorerYear = yr;
    syncYearControls(yr);
    currentDataset = buildExplorerDataset(explorerYear);
    updateExplorer();
  }

  function startPlayback() {
    if (playTimer !== null) {
      stopPlayback();
      return;
    }
    // Esperar si el CSV historico aun no termina de cargar
    if (districtsByYear.size < 4) {
      pendingPlay = true;
      if (playLabel) playLabel.textContent = "Cargando 2022–2026*...";
      return;
    }
    pendingPlay = false;
    btnPlay?.classList.add("is-playing");
    if (playIcon) playIcon.textContent = "⏸";
    if (playLabel) playLabel.textContent = "Pausar animación";

    let idx = TIMELINE_YEARS.indexOf(explorerYear as (typeof TIMELINE_YEARS)[number]);
    if (idx < 0 || idx >= TIMELINE_YEARS.length - 1) {
      idx = 0;
      setExplorerYear(TIMELINE_YEARS[0], true);
    }
    playTimer = window.setInterval(() => {
      idx += 1;
      if (idx >= TIMELINE_YEARS.length) {
        stopPlayback();
        return;
      }
      setExplorerYear(TIMELINE_YEARS[idx], true);
    }, 2500);
  }

  btnPlay?.addEventListener("click", () => {
    if (playTimer !== null || pendingPlay) stopPlayback();
    else startPlayback();
  });

  yearSlider?.addEventListener("input", () => {
    const idx = Number(yearSlider.value || "3");
    const yr = TIMELINE_YEARS[idx] ?? 2025;
    setExplorerYear(yr);
  });

  timelineStops.forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = Number(btn.dataset.timelineIdx || "3");
      const yr = TIMELINE_YEARS[idx] ?? 2025;
      setExplorerYear(yr);
    });
  });

  document.querySelectorAll<HTMLButtonElement>("[data-explorer-year]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const yr = Number(btn.dataset.explorerYear || "2025");
      setExplorerYear(yr);
    });
  });

  syncYearControls(explorerYear);

  document.querySelectorAll<HTMLButtonElement>("[data-explorer-view]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-explorer-view]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      explorerView = (btn.dataset.explorerView as "ranking" | "delta" | "quadrant" | "sunat" | "capacidad") || "ranking";
      renderExplorerChart(getFilteredAndSorted());
    });
  });

  quadChart?.on("click", (params: any) => {
    const ub = params?.data?.raw?.ubigeo;
    if (!ub) return;
    if (explorerView === "sunat") {
      // Mantiene el nivel de zoom actual en el Treemap y actualiza la ficha/tabla
      selectedUbigeo = ub;
      renderDistrictDetail(ub);
    } else {
      focusDistrictInExplorer(ub);
    }
  });

  summaryEl?.addEventListener("click", (ev) => {
    const tr = (ev.target as HTMLElement)?.closest("tr[data-yr]") as HTMLElement | null;
    if (!tr) return;
    const yr = Number(tr.dataset.yr);
    if (yr >= 2022 && yr <= 2026) setExplorerYear(yr);
  });

  // Tooltip instantáneo al pasar el mouse por las celdas de evolución anual y barras comparativas
  let tipPopover = document.getElementById("annual-tip-popover") as HTMLElement | null;
  if (!tipPopover) {
    tipPopover = document.createElement("div");
    tipPopover.id = "annual-tip-popover";
    tipPopover.className = "annual-tip-popover";
    document.body.appendChild(tipPopover);
  }
  const detailMetricsEl = document.getElementById("detail-metrics");
  const positionTipPopover = (clientX: number, clientY: number) => {
    if (!tipPopover) return;
    const pad = 12;
    const w = tipPopover.offsetWidth || 260;
    const h = tipPopover.offsetHeight || 60;
    const left = Math.min(window.innerWidth - w - pad, Math.max(pad, clientX + 12));
    const top = clientY + 14 + h > window.innerHeight ? Math.max(pad, clientY - h - 10) : clientY + 14;
    tipPopover.style.left = `${left}px`;
    tipPopover.style.top = `${top}px`;
  };
  [summaryEl, detailMetricsEl].forEach((container) => {
    container?.addEventListener("mousemove", (ev) => {
      const target = (ev.target as HTMLElement)?.closest("[data-tip]") as HTMLElement | null;
      const tipText = target?.getAttribute("data-tip") || "";
      if (!tipPopover || !tipText) {
        tipPopover?.classList.remove("is-open");
        return;
      }
      tipPopover.textContent = tipText;
      tipPopover.classList.add("is-open");
      positionTipPopover(ev.clientX, ev.clientY);
    });
    container?.addEventListener("mouseleave", () => {
      tipPopover?.classList.remove("is-open");
    });
  });
  [selSort, selDiag, selDpto, selProv, selCat, selSize].forEach((el) =>
    el?.addEventListener("change", () => {
      if (el === selDpto) {
        populateProvinciaDropdown();
        if (selProv) selProv.value = "ALL";
      }
      if (el === selSort) {
        selectedUbigeo = "";
        const v = selSort.value;
        if (v === "DEN_DESC") {
          tableSortCol = "den";
          tableSortDir = "desc";
        } else if (v === "TASA_DESC") {
          tableSortCol = "tasa";
          tableSortDir = "desc";
        } else {
          tableSortCol = "chart_default";
          tableSortDir = "desc";
        }
      }
      currentTablePage = 1;
      updateExplorer();
    })
  );
  inpSearch.addEventListener("input", () => {
    currentTablePage = 1;
    updateExplorer();
  });

  document.getElementById("btn-focus-prov")?.addEventListener("click", () => {
    const d = currentDataset.rows.find((x) => x.ubigeo === selectedUbigeo);
    if (!d) return;
    selDpto.value = d.departamento_nombre;
    populateProvinciaDropdown();
    if (selProv) selProv.value = d.provincia_nombre;
    currentTablePage = 1;
    updateExplorer();
  });

  document.getElementById("btn-focus-dpto")?.addEventListener("click", () => {
    const d = currentDataset.rows.find((x) => x.ubigeo === selectedUbigeo);
    if (!d) return;
    selDpto.value = d.departamento_nombre;
    populateProvinciaDropdown();
    if (selProv) selProv.value = "ALL";
    currentTablePage = 1;
    updateExplorer();
  });

  document.getElementById("btn-focus-peru")?.addEventListener("click", () => {
    selDpto.value = "ALL";
    populateProvinciaDropdown();
    if (selProv) selProv.value = "ALL";
    currentTablePage = 1;
    updateExplorer();
  });

  document.getElementById("btn-clear-explorer-filters")?.addEventListener("click", () => {
    selSort.value = "DEN_DESC";
    selDiag.value = "ALL";
    selCat.value = "ALL";
    selDpto.value = "ALL";
    populateProvinciaDropdown();
    if (selProv) selProv.value = "ALL";
    selSize.value = "URBAN";
    inpSearch.value = "";
    tableSortCol = "den";
    tableSortDir = "desc";
    selectedUbigeo = "";
    currentTablePage = 1;
    if (selectedMapDpto) exitDepartmentMap();
    updateExplorer();
  });

  updateExplorer();

  // Carga asíncrona del panel completo 2022–2026* (desbloquea ambos selectores multianuales, top distritos y comparador)
  fetch(`${base}data/monitor_extorsion_analitico_v1.csv`)
    .then((r) => r.text())
    .then((csvText) => {
      const parsed = Papa.parse<Record<string, string>>(csvText, { header: true, skipEmptyLines: true });
      const map = new Map<string, PanelRow[]>();
      const dptoYearAgg = new Map<number, Map<string, { nDist: number; conDen: number; pob: number; den: number; pim: number; dev: number }>>();
      const distYearMap = new Map<number, PanelRow[]>();

      for (const r of parsed.data) {
        if (!r.ubigeo) continue;
        const ub = String(r.ubigeo).trim().padStart(6, "0");
        const dp = String(r.departamento_nombre || "").trim();
        const prov = String(r.provincia_nombre || "").trim();
        const distName = String(r.distrito_nombre || "").trim();
        const yr = Number(r.anio);
        const pob = toNum(r.poblacion);
        const den = toNum(r.denuncias_extorsion) ?? 0;
        const pim = toNum(r.pim_pp0030) ?? 0;
        const dev = toNum(r.devengado_pp0030) ?? 0;

        const row: PanelRow = {
          ubigeo: ub,
          departamento_nombre: dp,
          provincia_nombre: prov,
          distrito_nombre: distName,
          anio: yr,
          es_anio_parcial: toBool(r.es_anio_parcial),
          poblacion: pob,
          denuncias_extorsion: den,
          tasa_extorsion_x100k: toNum(r.tasa_extorsion_x100k),
          pim_total_gl: toNum(r.pim_total_gl),
          pct_pim_pp0030_sobre_total: toNum(r.pct_pim_pp0030_sobre_total),
          pim_pp0030: pim,
          devengado_pp0030: dev,
          pct_ejecucion_pp0030: toNum(r.pct_ejecucion_pp0030),
          pim_pp0030_per_capita: toNum(r.pim_pp0030_per_capita),
          devengado_pp0030_per_capita: toNum(r.devengado_pp0030_per_capita),
          tiene_registro_renamu: toBool(r.tiene_registro_renamu),
          serenos_total: toNum(r.serenos_total),
          serenos_x10k_hab: toNum(r.serenos_x10k_hab),
          serenos_x100k_hab: toNum(r.serenos_x100k_hab),
          patrullas_operativas: toNum(r.patrullas_operativas),
          patrullas_op_x100k_hab: toNum(r.patrullas_op_x100k_hab),
          camaras_operativas: toNum(r.camaras_operativas),
          camaras_op_x10k_hab: toNum(r.camaras_op_x10k_hab),
          camaras_op_x100k_hab: toNum(r.camaras_op_x100k_hab),
          sunat_empresas_juridicas_20: toNum(r.sunat_empresas_juridicas_20) ?? 0,
          empresas_juridicas_x1k_hab: toNum(r.empresas_juridicas_x1k_hab),
        };

        const arr = map.get(ub) || [];
        arr.push(row);
        map.set(ub, arr);

        const dArr = distYearMap.get(yr) || [];
        dArr.push(row);
        distYearMap.set(yr, dArr);

        if (!dptoYearAgg.has(yr)) dptoYearAgg.set(yr, new Map());
        const dMap = dptoYearAgg.get(yr)!;
        const da = dMap.get(dp) || { nDist: 0, conDen: 0, pob: 0, den: 0, pim: 0, dev: 0 };
        da.nDist += 1;
        if (den > 0) da.conDen += 1;
        da.pob += pob ?? 0;
        da.den += den;
        da.pim += pim;
        da.dev += dev;
        dMap.set(dp, da);
      }

      dptoYearAgg.forEach((dMap, yr) => {
        const rows: DptoAggRow[] = [];
        dMap.forEach((v, dp) => {
          rows.push({
            departamento_nombre: dp,
            n_distritos: v.nDist,
            distritos_con_denuncia: v.conDen,
            poblacion: v.pob,
            denuncias_extorsion: v.den,
            tasa_extorsion_x100k: v.pob > 0 ? (v.den / v.pob) * 100000 : 0,
            pim_pp0030: v.pim,
            devengado_pp0030: v.dev,
            devengado_pp0030_per_capita: v.pob > 0 ? v.dev / v.pob : 0,
            pct_ejecucion: v.pim > 0 ? (v.dev / v.pim) * 100 : 0,
          });
        });
        dptoByYear.set(yr, rows);
      });

      distYearMap.forEach((rows, yr) => districtsByYear.set(yr, rows));

      panelByUbigeo = map;
      datasetCache.clear();
      currentDataset = buildExplorerDataset(explorerYear);
      populateEvoScopeSelect();
      renderEvolution();
      renderMapAndDpto();
      updateExplorer();
      if (pendingPlay) startPlayback();
      if (pendingMapPlay) startMapPlayback();
    })
    .catch(() => {
      /* Si falla la carga secundaria no bloquea la vista principal */
    });

  window.addEventListener("resize", () => {
    mapChart?.resize();
    evoChart?.resize();
    monthlyChart?.resize();
    dptoChart?.resize();
    quadChart?.resize();
  });
}

bootstrap();
