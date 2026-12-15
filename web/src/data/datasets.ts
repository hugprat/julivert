export interface DatasetBlockRow {
  source: string;
  category: string;
  raw: number;
  kept: number;
  contamDropped: number;
  p50Tokens: number;
  license: string;
  redistributableHf: string;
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
  { source: 'alia_sft (BSC-LT)', category: 'Replay general ric', raw: 86849, kept: 10000, contamDropped: 885, p50Tokens: 141, license: 'CC BY 4.0', redistributableHf: 'Font externa (BSC-LT)' },
  { source: 'mentor_ca (AINA)', category: 'Replay general ric', raw: 7119, kept: 3179, contamDropped: 1, p50Tokens: 34, license: 'Apache 2.0', redistributableHf: 'Font externa (AINA)' },
  { source: 'oasst1_ca (AINA)', category: 'Replay general ric', raw: 3401, kept: 3028, contamDropped: 0, p50Tokens: 108, license: 'Apache 2.0', redistributableHf: 'Font externa (AINA)' },
  { source: 'arete_alignment (Nous)', category: 'Replay general ric', raw: 29236, kept: 3000, contamDropped: 0, p50Tokens: 1002, license: 'Apache 2.0', redistributableHf: 'Font externa (Nous)' },
  { source: 'optimot (Softcatalà)', category: 'Normativa i correcció', raw: 4011, kept: 3464, contamDropped: 0, p50Tokens: 96, license: 'CC BY', redistributableHf: 'Font externa (Softcatalà)' },
  { source: 'xavi_sintaxi (train+reforç2)', category: 'Sintaxi catalana', raw: 8600, kept: 2500, contamDropped: 0, p50Tokens: 65, license: 'CC BY 4.0', redistributableHf: 'Font externa (@xaviviro)' },
  { source: 'parallel_es_ca (GPLSI)', category: 'Traducció CA↔ES', raw: 2159587, kept: 1500, contamDropped: 391, p50Tokens: 63, license: 'CC BY', redistributableHf: 'Font externa (GPLSI)' },
  { source: 'instrucat (AINA)', category: 'Instruccions llargues', raw: 165096, kept: 1500, contamDropped: 235, p50Tokens: 79, license: 'CC BY 4.0', redistributableHf: 'Font externa (AINA)' },
  { source: 'oasst2_va (GPLSI)', category: 'Valencià conversacional', raw: 1387, kept: 1280, contamDropped: 0, p50Tokens: 153, license: 'CC BY', redistributableHf: 'Font externa (GPLSI)' },
  { source: 'catcola_balanced (train)', category: 'Acceptabilitat IEC', raw: 1200, kept: 1200, contamDropped: 0, p50Tokens: 13, license: 'CC BY 4.0', redistributableHf: 'Derivat de nbel/CatCoLA train' },
  { source: 'gva_grammar (GPLSI)', category: 'Gramàtica valenciana', raw: 1088, kept: 1008, contamDropped: 0, p50Tokens: 88, license: 'CC BY', redistributableHf: 'Font externa (GPLSI)' },
  { source: 'synth_cultura_qa', category: 'Cultura (grounded)', raw: 1358, kept: 1358, contamDropped: 0, p50Tokens: 216, license: 'Mixt (exclosos Gemini)', redistributableHf: 'Exclòs de HF v1 (revisió parcial)' },
  { source: 'synth_catala_antic', category: 'Català antic (Qwen3.8-FN)', raw: 763, kept: 763, contamDropped: 0, p50Tokens: 711, license: 'Apache 2.0 (grounded)', redistributableHf: 'Pendent Fase 2' },
  { source: 'synth_dialectes_murmur', category: 'Dialectes/Murmur (Qwen3.8-FN)', raw: 571, kept: 571, contamDropped: 0, p50Tokens: 219, license: 'Apache 2.0 (grounded)', redistributableHf: 'Pendent Fase 2' },
  { source: 'synth_ifeval_ca', category: 'Restriccions IFEval', raw: 500, kept: 500, contamDropped: 0, p50Tokens: 160, license: 'Ús intern (no redist.)', redistributableHf: 'Exclòs de HF' },
  { source: 'synth_pronoms_barbarismes', category: 'Normativa i pronoms', raw: 200, kept: 200, contamDropped: 0, p50Tokens: 180, license: 'Ús intern (no redist.)', redistributableHf: 'Exclòs de HF' },
  { source: 'synth_arete_ca', category: 'Raonament en català', raw: 194, kept: 194, contamDropped: 0, p50Tokens: 382, license: 'Ús intern (no redist.)', redistributableHf: 'Exclòs de HF' },
  { source: 'synth_algueres', category: 'Alguerès', raw: 164, kept: 164, contamDropped: 0, p50Tokens: 170, license: 'Ús intern (no redist.)', redistributableHf: 'Exclòs de HF' },
  { source: 'synth_balear_salat', category: 'Balear salat', raw: 150, kept: 150, contamDropped: 0, p50Tokens: 218, license: 'Ús intern (no redist.)', redistributableHf: 'Exclòs de HF' },
  { source: 'synth_julivert_identity', category: 'Identitat Julivert', raw: 120, kept: 117, contamDropped: 0, p50Tokens: 91, license: 'Ús intern (no redist.)', redistributableHf: 'Exclòs de HF' },
];

export const curatedDatasets = [
  {
    name: 'cultura_qa_sources',
    rows: 27951,
    composition: '23.230 Viquipèdia CA + 4.661 L’Enciclopèdia VA + 56 TerretaQA + 4 PleIAs Catalan-PD',
    license: 'CC BY-SA 4.0',
    hfRepo: 'Cyberdinu/julivert-curated-ca',
  },
  {
    name: 'catala_antic',
    rows: 5274,
    composition: '4.126 textos medievals (HisCat/CICA, Wikisource) + 1.148 moderns pre-XX',
    license: 'CC BY-SA 4.0 / Domini públic',
    hfRepo: 'Cyberdinu/julivert-curated-ca',
  },
  {
    name: 'folclore_rondalles',
    rows: 4242,
    composition: '2.292 costums + 1.651 cançons + 246 rondalles + 42 parèmies + 11 endevinalles',
    license: 'CC BY-SA 4.0 / Domini públic',
    hfRepo: 'Cyberdinu/julivert-curated-ca',
  },
  {
    name: 'algueres_sources',
    rows: 164,
    composition: 'Fragments verificats sobre història, llengua i tradicions de l’Alguer',
    license: 'CC BY-SA 4.0',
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

export const excludedFromSftV3 = [
  { source: 'synth_argot_macarra', reason: 'Soroll lèxic i castellanismes col·loquials que degradaven CatCoLA' },
  { source: 'es_vaca / sinonims / accents', reason: 'Farciment curt (< 35 tokens) responsable de l’oblit lèxic en sft_v2' },
  { source: 'instrucat_qa / catcola_train cru', reason: 'Respostes telegràfiques de 2–15 tokens sense raonament ni context' },
  { source: 'ALIA-2606-SFT-fc', reason: '0 files en català al conjunt original' },
  { source: 'dpo_v3 (alia_dpo) / sft_v4 / dpo_v4', reason: 'Descartats després d’avaluar-los: dpo_v3 baixà CatCoLA (52,5→47,7) i v4 sobreentrenà respecte a v3-ck659' },
];
