import type { LocalizedText } from './i18n';

export interface ClamRow {
  model: string;
  note: LocalizedText;
  clam: number;
  clamDecimals: number;
  sts: number;
  catcola: number;
  clubQa: number;
  casum: number;
  ifeval: number;
  mantinc: number;
  translation: number | null;
  highlight?: boolean;
}

export const clamComparison: ClamRow[] = [
  {
    model: 'gemini-4-argon',
    note: { en: 'Proprietary · upper bound', ca: 'Propietari · límit superior' },
    clam: 71.3,
    clamDecimals: 1,
    sts: 82.9,
    catcola: 61.4,
    clubQa: 80.7,
    casum: 48.1,
    ifeval: 86.5,
    mantinc: 95.0,
    translation: 44.1,
  },
  {
    model: 'gemini-3-8-flash',
    note: { en: 'Proprietary · fast frontier', ca: 'Propietari · frontera ràpida' },
    clam: 69.7,
    clamDecimals: 1,
    sts: 83.3,
    catcola: 53.0,
    clubQa: 81.5,
    casum: 48.7,
    ifeval: 87.5,
    mantinc: 93.0,
    translation: 41.2,
  },
  {
    model: 'claude-opus-5-5',
    note: { en: 'Proprietary', ca: 'Propietari' },
    clam: 65.8,
    clamDecimals: 1,
    sts: 80.5,
    catcola: 62.8,
    clubQa: 78.9,
    casum: 48.1,
    ifeval: 78.5,
    mantinc: 85.7,
    translation: 26.0,
  },
  {
    model: 'julivert-35b-a3b (v3-ck659 FP8)',
    note: { en: 'Open · Apache 2.0 (v1 final)', ca: 'Obert · Apache 2.0 (definitiu v1)' },
    clam: 64.71,
    clamDecimals: 2,
    sts: 78.3,
    catcola: 52.5,
    clubQa: 77.6,
    casum: 45.5,
    ifeval: 72.0,
    mantinc: 87.0,
    translation: 40.1,
    highlight: true,
  },
  {
    model: 'gpt-5.4-mini',
    note: { en: 'Proprietary', ca: 'Propietari' },
    clam: 63.4,
    clamDecimals: 1,
    sts: 76.5,
    catcola: 43.6,
    clubQa: 79.1,
    casum: 43.5,
    ifeval: 80.5,
    mantinc: 77.0,
    translation: 43.7,
  },
  {
    model: 'qwen3.8-27b',
    note: { en: 'Open · dense reference', ca: 'Obert · referència densa' },
    clam: 62.9,
    clamDecimals: 1,
    sts: 76.2,
    catcola: 41.2,
    clubQa: 76.4,
    casum: 45.7,
    ifeval: 74.5,
    mantinc: 84.0,
    translation: 42.5,
  },
  {
    model: 'Qwen4-35B-A3B (base sense SFT)',
    note: { en: 'Original pretrained base', ca: 'Base original pre-entrenada' },
    clam: 60.58,
    clamDecimals: 2,
    sts: 76.9,
    catcola: 37.5,
    clubQa: 75.0,
    casum: 43.0,
    ifeval: 68.3,
    mantinc: 83.7,
    translation: null,
  },
];

export interface CatalanBenchRow {
  task: string;
  split: string;
  n: number;
  metric: string;
  value: LocalizedText;
  note: LocalizedText;
}

export const catalanBenchResults: CatalanBenchRow[] = [
  {
    task: 'copa_ca',
    split: 'test',
    n: 500,
    metric: 'acc (0-shot)',
    value: { en: '77.40%', ca: '77,40%' },
    note: { en: 'Causal reasoning in Catalan', ca: 'Raonament causal en català' },
  },
  {
    task: 'arc_ca_easy',
    split: 'test',
    n: 2376,
    metric: 'acc / acc_norm',
    value: { en: '74.96% / 72.52%', ca: '74,96% / 72,52%' },
    note: { en: 'Grade-school science in Catalan (4 choices)', ca: 'Ciència escolar en català (4 opcions)' },
  },
  {
    task: 'xstorycloze_ca',
    split: 'eval',
    n: 1511,
    metric: 'acc (0-shot)',
    value: { en: '71.08%', ca: '71,08%' },
    note: { en: 'Multilingual narrative coherence', ca: 'Coherència narrativa multilingüe' },
  },
  {
    task: 'catcola (log-likelihood)',
    split: 'validation',
    n: 1018,
    metric: 'acc / MCC',
    value: { en: '67.68% / 0.0808', ca: '67,68% / 0,0808' },
    note: {
      en: '0-shot cloze evaluation; in CLAM instruct format it reaches MCC 0.5253 (85.0% acc)',
      ca: 'Avaluació 0-shot cloze; en format instruct CLAM assoleix MCC 0,5253 (85,0% acc)',
    },
  },
];

export const eval250Summary = {
  n: 250,
  jsonValid: 100.0,
  analisiValida: 96.0,
  subjecte: 99.6,
  nucliVerbal: 98.8,
  tipusIVeu: 100.0,
  exacte: 90.0,
  f1Complements: 93.4,
  f1Funcions: 94.5,
  avgMs: 3092.7,
};

export interface Eval250GroupRow {
  group: string;
  label: LocalizedText;
  n: number;
  analisiValida: number;
  exacte: number;
  f1Funcions: number;
}

export const eval250Groups: Eval250GroupRow[] = [
  { group: 'CD', label: { en: 'CD (direct object)', ca: 'CD' }, n: 30, analisiValida: 100.0, exacte: 100.0, f1Funcions: 100.0 },
  { group: 'verbs incoatius', label: { en: 'inchoative verbs', ca: 'verbs incoatius' }, n: 25, analisiValida: 100.0, exacte: 100.0, f1Funcions: 100.0 },
  { group: 'veu passiva', label: { en: 'passive voice', ca: 'veu passiva' }, n: 20, analisiValida: 100.0, exacte: 100.0, f1Funcions: 100.0 },
  { group: 'subjecte el·líptic', label: { en: 'null/elliptic subject', ca: 'subjecte el·líptic' }, n: 20, analisiValida: 100.0, exacte: 100.0, f1Funcions: 100.0 },
  { group: 'CRV', label: { en: 'CRV (prepositional complement)', ca: 'CRV' }, n: 15, analisiValida: 100.0, exacte: 100.0, f1Funcions: 100.0 },
  { group: 'CD+CI', label: { en: 'CD+CI (direct + indirect)', ca: 'CD+CI' }, n: 20, analisiValida: 100.0, exacte: 95.0, f1Funcions: 97.5 },
  { group: 'impersonal', label: { en: 'impersonal', ca: 'impersonal' }, n: 15, analisiValida: 93.3, exacte: 93.3, f1Funcions: 100.0 },
  { group: 'predicat nominal', label: { en: 'nominal predicate', ca: 'predicat nominal' }, n: 25, analisiValida: 92.0, exacte: 92.0, f1Funcions: 96.4 },
  { group: 'CC', label: { en: 'CC (adverbials)', ca: 'CC' }, n: 50, analisiValida: 98.0, exacte: 92.0, f1Funcions: 96.3 },
  { group: 'pronoms febles', label: { en: 'weak clitic pronouns', ca: 'pronoms febles' }, n: 15, analisiValida: 93.3, exacte: 73.3, f1Funcions: 89.7 },
  { group: 'CPRED', label: { en: 'CPRED (predicative complement)', ca: 'CPRED' }, n: 15, analisiValida: 66.7, exacte: 13.3, f1Funcions: 53.8 },
];

export const bancOralitatSummary = {
  n: 102,
  inBand: 75,
  inBandPct: 73.53,
  shortLt100: 13,
  longGt180: 14,
  gt300: 3,
  maxWords: 2020,
  meanWords: 162.4,
  medianWords: 131.5,
  formatViolations: 10,
  formatViolationsPct: 9.8,
  meanTokens: 270.7,
  meanElapsedS: 7.66,
  blocks: [
    { block: { en: 'base (60)', ca: 'base (60)' }, n: 60, inBand: 39, formatViolations: 4, meanWords: 179.7, meanElapsedS: 8.31 },
    { block: { en: 'dialects (24)', ca: 'dialectes (24)' }, n: 24, inBand: 21, formatViolations: 0, meanWords: 133.7, meanElapsedS: 6.43 },
    { block: { en: 'plastic / adaptation (18)', ca: 'plàstic / adaptació (18)' }, n: 18, inBand: 15, formatViolations: 6, meanWords: 143.2, meanElapsedS: 7.13 },
  ],
};

export const cocaSummary = {
  bestLayer: 36,
  purityByLayer: { l10: 0.667, l24: 0.764, l36: 0.773 },
  robustDelta: '56 / 56',
  frames: [
    {
      frame: { en: 'catalan_frame (Catalan context)', ca: 'catalan_frame (context català)' },
      medianTop10Ca: 1.0,
      medianBias: 0.4583,
      cocaCa: 9,
      cocaEn: 0,
      cocaNoise: 1,
      noiseHits: 'Coca-Cola',
    },
    {
      frame: { en: 'neutral_ca (neutral sentence)', ca: 'neutral_ca (frase neutra)' },
      medianTop10Ca: 0.9,
      medianBias: 0.4621,
      cocaCa: 8,
      cocaEn: 1,
      cocaNoise: 1,
      noiseHits: 'Coca-Cola',
    },
    {
      frame: { en: 'bare (isolated word)', ca: 'bare (paraula aïllada)' },
      medianTop10Ca: 0.6,
      medianBias: 0.4981,
      cocaCa: 0,
      cocaEn: 7,
      cocaNoise: 3,
      noiseHits: 'coke, soda, sugar',
    },
    {
      frame: { en: 'anglo_en (English context)', ca: 'anglo_en (context anglès)' },
      medianTop10Ca: 0.7,
      medianBias: 0.4880,
      cocaCa: 1,
      cocaEn: 4,
      cocaNoise: 5,
      noiseHits: 'Coca-Cola, cocaine, beverage, powder, coke',
    },
  ],
};

export interface EvalPropioSplitRow {
  split: string;
  cases: number;
  passed: number;
  pct: number;
  notes: LocalizedText;
}

export const evalPropioSplits: EvalPropioSplitRow[] = [
  {
    split: 'seed',
    cases: 7,
    passed: 6,
    pct: 85.71,
    notes: {
      en: 'Passes barbarisms, diacritics, translation, anti-drift, dialects, and RAG; misses 1 weak-pronoun case.',
      ca: 'Supera barbarismes, diacrítics, traducció, anti-drift, dialectes i RAG; falla 1 cas de pronoms febles.',
    },
  },
  {
    split: 'batch2',
    cases: 93,
    passed: 74,
    pct: 79.57,
    notes: {
      en: 'syntax 8/8, anti_drift 7/7, dialects 8/8, rag_conciseness 5/5; room to improve on weak pronouns (5/12) and barbarisms (5/8).',
      ca: 'sintaxi 8/8, anti_drift 7/7, dialectes 8/8, rag_concisio 5/5; marge de millora en pronoms (5/12) i barbarismes (5/8).',
    },
  },
  {
    split: 'cultura_dialectes',
    cases: 55,
    passed: 42,
    pct: 76.36,
    notes: {
      en: 'Old Catalan 10/10 (100%), culture & traditions 22/29, dialects on request 10/16.',
      ca: 'català antic 10/10 (100%), cultura i tradicions 22/29, dialectes sota petició 10/16.',
    },
  },
];
