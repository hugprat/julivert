import type { LocalizedText } from './i18n';

export interface DatasetBlockRow {
  source: string;
  category: LocalizedText;
  raw: number;
  kept: number;
  contamDropped: number;
  p50Tokens: number;
  license: LocalizedText;
  redistributableHf: LocalizedText;
}

export const sftV3Summary = {
  totalRaw: 2471594,
  totalKept: 35676,
  packedSequences: 10544,
  assistantTokensM: 11.19,
  replayCount: 19207,
  replayPct: 53.84,
  p10: 29,
  p50: 122,
  p90: 542,
  shortDropped: 987705,
  alienIdDropped: 29,
  dedupDropped: 2110,
  contamDropped: 1512,
};

export const sftV3Blocks: DatasetBlockRow[] = [
  {
    source: 'alia_sft (BSC-LT)',
    category: { en: 'Rich general replay', ca: 'Replay general ric' },
    raw: 86849,
    kept: 10000,
    contamDropped: 885,
    p50Tokens: 141,
    license: { en: 'CC BY 4.0', ca: 'CC BY 4.0' },
    redistributableHf: { en: 'External source (BSC-LT)', ca: 'Font externa (BSC-LT)' },
  },
  {
    source: 'mentor_ca (AINA)',
    category: { en: 'Rich general replay', ca: 'Replay general ric' },
    raw: 7119,
    kept: 3179,
    contamDropped: 1,
    p50Tokens: 34,
    license: { en: 'Apache 2.0', ca: 'Apache 2.0' },
    redistributableHf: { en: 'External source (AINA)', ca: 'Font externa (AINA)' },
  },
  {
    source: 'oasst1_ca (AINA)',
    category: { en: 'Rich general replay', ca: 'Replay general ric' },
    raw: 3401,
    kept: 3028,
    contamDropped: 0,
    p50Tokens: 108,
    license: { en: 'Apache 2.0', ca: 'Apache 2.0' },
    redistributableHf: { en: 'External source (AINA)', ca: 'Font externa (AINA)' },
  },
  {
    source: 'arete_alignment (Nous)',
    category: { en: 'Rich general replay', ca: 'Replay general ric' },
    raw: 29236,
    kept: 3000,
    contamDropped: 0,
    p50Tokens: 1002,
    license: { en: 'Apache 2.0', ca: 'Apache 2.0' },
    redistributableHf: { en: 'External source (Nous)', ca: 'Font externa (Nous)' },
  },
  {
    source: 'optimot (Softcatalà)',
    category: { en: 'Normative & proofreading', ca: 'Normativa i correcció' },
    raw: 4011,
    kept: 3464,
    contamDropped: 0,
    p50Tokens: 96,
    license: { en: 'CC BY', ca: 'CC BY' },
    redistributableHf: { en: 'External source (Softcatalà)', ca: 'Font externa (Softcatalà)' },
  },
  {
    source: 'xavi_sintaxi (train+reforç2)',
    category: { en: 'Catalan syntax', ca: 'Sintaxi catalana' },
    raw: 8600,
    kept: 2500,
    contamDropped: 0,
    p50Tokens: 65,
    license: { en: 'CC BY 4.0', ca: 'CC BY 4.0' },
    redistributableHf: { en: 'External source (@xaviviro)', ca: 'Font externa (@xaviviro)' },
  },
  {
    source: 'parallel_es_ca (GPLSI)',
    category: { en: 'CA↔ES translation', ca: 'Traducció CA↔ES' },
    raw: 2159587,
    kept: 1500,
    contamDropped: 391,
    p50Tokens: 63,
    license: { en: 'CC BY', ca: 'CC BY' },
    redistributableHf: { en: 'External source (GPLSI)', ca: 'Font externa (GPLSI)' },
  },
  {
    source: 'instrucat (AINA)',
    category: { en: 'Long instructions', ca: 'Instruccions llargues' },
    raw: 165096,
    kept: 1500,
    contamDropped: 235,
    p50Tokens: 79,
    license: { en: 'CC BY 4.0', ca: 'CC BY 4.0' },
    redistributableHf: { en: 'External source (AINA)', ca: 'Font externa (AINA)' },
  },
  {
    source: 'oasst2_va (GPLSI)',
    category: { en: 'Conversational Valencian', ca: 'Valencià conversacional' },
    raw: 1387,
    kept: 1280,
    contamDropped: 0,
    p50Tokens: 153,
    license: { en: 'CC BY', ca: 'CC BY' },
    redistributableHf: { en: 'External source (GPLSI)', ca: 'Font externa (GPLSI)' },
  },
  {
    source: 'catcola_balanced (train)',
    category: { en: 'IEC acceptability', ca: 'Acceptabilitat IEC' },
    raw: 1200,
    kept: 1200,
    contamDropped: 0,
    p50Tokens: 13,
    license: { en: 'CC BY 4.0', ca: 'CC BY 4.0' },
    redistributableHf: { en: 'Derived from nbel/CatCoLA train', ca: 'Derivat de nbel/CatCoLA train' },
  },
  {
    source: 'gva_grammar (GPLSI)',
    category: { en: 'Valencian grammar', ca: 'Gramàtica valenciana' },
    raw: 1088,
    kept: 1008,
    contamDropped: 0,
    p50Tokens: 88,
    license: { en: 'CC BY', ca: 'CC BY' },
    redistributableHf: { en: 'External source (GPLSI)', ca: 'Font externa (GPLSI)' },
  },
  {
    source: 'synth_cultura_qa',
    category: { en: 'Culture (grounded)', ca: 'Cultura (grounded)' },
    raw: 1358,
    kept: 1358,
    contamDropped: 0,
    p50Tokens: 216,
    license: { en: 'Mixed (Gemini excluded)', ca: 'Mixt (exclosos Gemini)' },
    redistributableHf: { en: 'Excluded from HF v1 (partial review)', ca: 'Exclòs de HF v1 (revisió parcial)' },
  },
  {
    source: 'synth_catala_antic',
    category: { en: 'Old Catalan (Qwen3.8-FN)', ca: 'Català antic (Qwen3.8-FN)' },
    raw: 763,
    kept: 763,
    contamDropped: 0,
    p50Tokens: 711,
    license: { en: 'Apache 2.0 (grounded)', ca: 'Apache 2.0 (grounded)' },
    redistributableHf: { en: 'Pending Phase 2', ca: 'Pendent Fase 2' },
  },
  {
    source: 'synth_dialectes_murmur',
    category: { en: 'Dialects/Murmur (Qwen3.8-FN)', ca: 'Dialectes/Murmur (Qwen3.8-FN)' },
    raw: 571,
    kept: 571,
    contamDropped: 0,
    p50Tokens: 219,
    license: { en: 'Apache 2.0 (grounded)', ca: 'Apache 2.0 (grounded)' },
    redistributableHf: { en: 'Pending Phase 2', ca: 'Pendent Fase 2' },
  },
  {
    source: 'synth_ifeval_ca',
    category: { en: 'IFEval constraints', ca: 'Restriccions IFEval' },
    raw: 500,
    kept: 500,
    contamDropped: 0,
    p50Tokens: 160,
    license: { en: 'Internal use (non-redist.)', ca: 'Ús intern (no redist.)' },
    redistributableHf: { en: 'Excluded from HF', ca: 'Exclòs de HF' },
  },
  {
    source: 'synth_pronoms_barbarismes',
    category: { en: 'Normative & clitic pronouns', ca: 'Normativa i pronoms' },
    raw: 200,
    kept: 200,
    contamDropped: 0,
    p50Tokens: 180,
    license: { en: 'Internal use (non-redist.)', ca: 'Ús intern (no redist.)' },
    redistributableHf: { en: 'Excluded from HF', ca: 'Exclòs de HF' },
  },
  {
    source: 'synth_arete_ca',
    category: { en: 'Catalan reasoning', ca: 'Raonament en català' },
    raw: 194,
    kept: 194,
    contamDropped: 0,
    p50Tokens: 382,
    license: { en: 'Internal use (non-redist.)', ca: 'Ús intern (no redist.)' },
    redistributableHf: { en: 'Excluded from HF', ca: 'Exclòs de HF' },
  },
  {
    source: 'synth_algueres',
    category: { en: 'Algherese', ca: 'Alguerès' },
    raw: 164,
    kept: 164,
    contamDropped: 0,
    p50Tokens: 170,
    license: { en: 'Internal use (non-redist.)', ca: 'Ús intern (no redist.)' },
    redistributableHf: { en: 'Excluded from HF', ca: 'Exclòs de HF' },
  },
  {
    source: 'synth_balear_salat',
    category: { en: 'Balearic (salat article)', ca: 'Balear salat' },
    raw: 150,
    kept: 150,
    contamDropped: 0,
    p50Tokens: 218,
    license: { en: 'Internal use (non-redist.)', ca: 'Ús intern (no redist.)' },
    redistributableHf: { en: 'Excluded from HF', ca: 'Exclòs de HF' },
  },
  {
    source: 'synth_julivert_identity',
    category: { en: 'Julivert identity', ca: 'Identitat Julivert' },
    raw: 120,
    kept: 117,
    contamDropped: 0,
    p50Tokens: 91,
    license: { en: 'Internal use (non-redist.)', ca: 'Ús intern (no redist.)' },
    redistributableHf: { en: 'Excluded from HF', ca: 'Exclòs de HF' },
  },
];

export interface CuratedDatasetItem {
  name: string;
  rows: number;
  composition: LocalizedText;
  license: LocalizedText;
  hfRepo: string;
}

export const curatedDatasets: CuratedDatasetItem[] = [
  {
    name: 'cultura_qa_sources',
    rows: 27951,
    composition: {
      en: '23,230 Catalan Wikipedia + 4,661 L’Enciclopèdia VA + 56 TerretaQA + 4 PleIAs Catalan-PD',
      ca: '23.230 Viquipèdia CA + 4.661 L’Enciclopèdia VA + 56 TerretaQA + 4 PleIAs Catalan-PD',
    },
    license: { en: 'CC BY-SA 4.0', ca: 'CC BY-SA 4.0' },
    hfRepo: 'Cyberdinu/julivert-curated-ca',
  },
  {
    name: 'catala_antic',
    rows: 5274,
    composition: {
      en: '4,126 medieval texts (HisCat/CICA, Wikisource) + 1,148 pre-20th-century modern texts',
      ca: '4.126 textos medievals (HisCat/CICA, Wikisource) + 1.148 moderns pre-XX',
    },
    license: { en: 'CC BY-SA 4.0 / Public domain', ca: 'CC BY-SA 4.0 / Domini públic' },
    hfRepo: 'Cyberdinu/julivert-curated-ca',
  },
  {
    name: 'folclore_rondalles',
    rows: 4242,
    composition: {
      en: '2,292 customs + 1,651 folk songs + 246 folktales + 42 proverbs + 11 riddles',
      ca: '2.292 costums + 1.651 cançons + 246 rondalles + 42 parèmies + 11 endevinalles',
    },
    license: { en: 'CC BY-SA 4.0 / Public domain', ca: 'CC BY-SA 4.0 / Domini públic' },
    hfRepo: 'Cyberdinu/julivert-curated-ca',
  },
  {
    name: 'algueres_sources',
    rows: 164,
    composition: {
      en: 'Verified excerpts on Algherese history, language, and traditions',
      ca: 'Fragments verificats sobre història, llengua i tradicions de l’Alguer',
    },
    license: { en: 'CC BY-SA 4.0', ca: 'CC BY-SA 4.0' },
    hfRepo: 'Cyberdinu/julivert-curated-ca',
  },
];

export const decontaminationStats = {
  splitsCount: 23,
  recordsIndexed: 32728,
  segmentsIndexed: 152007,
  ngrams13: 3519740,
  exactHashes: 60481,
  droppedTotal: 1512,
  droppedBreakdown: [
    { source: 'alia_sft', dropped: 885 },
    { source: 'parallel_es_ca', dropped: 391 },
    { source: 'instrucat', dropped: 235 },
    { source: 'mentor_ca', dropped: 1 },
  ],
};

export interface ExcludedSourceItem {
  source: string;
  reason: LocalizedText;
}

export const excludedFromSftV3: ExcludedSourceItem[] = [
  {
    source: 'synth_argot_macarra',
    reason: {
      en: 'Lexical noise and colloquial Spanishisms that degraded CatCoLA acceptability scores',
      ca: 'Soroll lèxic i castellanismes col·loquials que degradaven CatCoLA',
    },
  },
  {
    source: 'es_vaca / sinonims / accents',
    reason: {
      en: 'Short filler (< 35 tokens) responsible for lexical forgetting in sft_v2',
      ca: 'Farciment curt (< 35 tokens) responsable de l’oblit lèxic en sft_v2',
    },
  },
  {
    source: 'instrucat_qa / catcola_train cru',
    reason: {
      en: 'Telegraphic 2–15 token answers lacking reasoning or context',
      ca: 'Respostes telegràfiques de 2–15 tokens sense raonament ni context',
    },
  },
  {
    source: 'ALIA-2606-SFT-fc',
    reason: {
      en: '0 Catalan rows in the original dataset',
      ca: '0 files en català al conjunt original',
    },
  },
  {
    source: 'dpo_v3 (alia_dpo) / sft_v4 / dpo_v4',
    reason: {
      en: 'Discarded after evaluation: dpo_v3 lowered CatCoLA (52.5→47.7) and v4 overfit relative to v3-ck659',
      ca: 'Descartats després d’avaluar-los: dpo_v3 baixà CatCoLA (52,5→47,7) i v4 sobreentrenà respecte a v3-ck659',
    },
  },
];
