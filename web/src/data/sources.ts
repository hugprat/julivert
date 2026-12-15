import type { LocalizedText } from './i18n';

export interface SourceLink {
  label: LocalizedText;
  href: string;
}

export interface SourceItem {
  name: LocalizedText;
  authors: LocalizedText;
  license?: LocalizedText;
  description: LocalizedText;
  links: SourceLink[];
}

export interface SourceSection {
  id: string;
  title: LocalizedText;
  items: SourceItem[];
}

export const baseModels: SourceItem[] = [
  {
    name: { en: 'Qwen/Qwen4-35B-A3B', ca: 'Qwen/Qwen4-35B-A3B' },
    authors: { en: 'Qwen Team (Alibaba)', ca: 'Qwen Team (Alibaba)' },
    license: { en: 'Apache 2.0', ca: 'Apache 2.0' },
    description: {
      en: 'Hybrid multimodal Mixture-of-Experts base architecture (~3.8B active / 35B MoE + 20.5B PLE, 1M context) on which julivert-35b-a3b is trained.',
      ca: 'Arquitectura base Mixture-of-Experts multimodal híbrida (~3,8B actius / 35B MoE + 20,5B PLE, 1M context) sobre la qual s’entrena julivert-35b-a3b.',
    },
    links: [{ label: { en: 'Hugging Face', ca: 'Hugging Face' }, href: 'https://huggingface.co/Qwen/Qwen4-35B-A3B' }],
  },
  {
    name: { en: 'NousResearch/Arete-27B and arete-data-pairs', ca: 'NousResearch/Arete-27B i arete-data-pairs' },
    authors: { en: 'Nous Research', ca: 'Nous Research' },
    license: { en: 'Apache 2.0', ca: 'Apache 2.0' },
    description: {
      en: 'Alignment reference and strict decontamination methodology; general instruction pairs block used for replay and capability preservation during SFT.',
      ca: 'Referència d’alineament i metodologia de descontaminació estricta; bloc de parells generals per a replay i preservació de capacitats en SFT.',
    },
    links: [
      { label: { en: 'Arete-27B', ca: 'Arete-27B' }, href: 'https://huggingface.co/NousResearch/Arete-27B' },
      { label: { en: 'arete-data-pairs', ca: 'arete-data-pairs' }, href: 'https://huggingface.co/datasets/NousResearch/arete-data-pairs' },
    ],
  },
  {
    name: { en: 'Qwen3.8-27B and Qwen3.6-35B-A3B', ca: 'Qwen3.8-27B i Qwen3.6-35B-A3B' },
    authors: { en: 'Qwen Team (Alibaba)', ca: 'Qwen Team (Alibaba)' },
    license: { en: 'Apache 2.0', ca: 'Apache 2.0' },
    description: {
      en: 'Reference open-weight base models and local open-weight synthetic data generation (Qwen3.8-Flash-Next).',
      ca: 'Models base de referència i generació local de dades sintètiques amb pesos oberts (Qwen3.8-Flash-Next).',
    },
    links: [{ label: { en: 'Qwen on Hugging Face', ca: 'Qwen a Hugging Face' }, href: 'https://huggingface.co/Qwen' }],
  },
  {
    name: { en: 'thinkingmachines/Inkling-2-Mini', ca: 'thinkingmachines/Inkling-2-Mini' },
    authors: { en: 'Thinking Machines Lab', ca: 'Thinking Machines Lab' },
    license: { en: 'Apache 2.0', ca: 'Apache 2.0' },
    description: {
      en: 'Experimental looped-transformer MoE model (3.4B active / 26B total) evaluated as a comparative baseline.',
      ca: 'Model MoE experimental de tipus looped transformer (3,4B actius / 26B totals) avaluat com a referència comparativa.',
    },
    links: [{ label: { en: 'Hugging Face', ca: 'Hugging Face' }, href: 'https://huggingface.co/thinkingmachines/Inkling-2-Mini' }],
  },
];

export const benchmarks: SourceItem[] = [
  {
    name: { en: 'CLAM (ai-eval-catalan) and ArenaCat', ca: 'CLAM (ai-eval-catalan) i ArenaCat' },
    authors: { en: 'Softcatalà and Jordi Mas i Hernàndez (@jordimash)', ca: 'Softcatalà i Jordi Mas i Hernàndez (@jordimash)' },
    description: {
      en: 'Open Catalan evaluation harness (STS-ca, CatCoLA, CLUB, CaSum, FLORES+ translation, IFEval-ca, Mantinc), public leaderboard, and human evaluation arena.',
      ca: 'Harness obert d’avaluació en català (STS-ca, CatCoLA, CLUB, CaSum, Traducció FLORES+, IFEval-ca, Mantinc), taula pública i arena d’avaluació humana.',
    },
    links: [
      { label: { en: 'GitHub Softcatala/ai-eval-catalan', ca: 'GitHub Softcatala/ai-eval-catalan' }, href: 'https://github.com/Softcatala/ai-eval-catalan' },
      { label: { en: 'ArenaCat', ca: 'ArenaCat' }, href: 'https://arena.softcatala.org/' },
    ],
  },
  {
    name: { en: 'Mantinc (Softcatala/mantinc-catalan-drift)', ca: 'Mantinc (Softcatala/mantinc-catalan-drift)' },
    authors: { en: 'Softcatalà and Jordi Mas i Hernàndez (@jordimash)', ca: 'Softcatalà i Jordi Mas i Hernàndez (@jordimash)' },
    description: {
      en: 'Benchmark for Catalan language retention in multi-turn and cross-lingual conversations (language-drift detection).',
      ca: 'Benchmark de manteniment de la llengua catalana en converses multi-torn i cross-lingües (detecció de canvi de llengua / drift).',
    },
    links: [{ label: { en: 'GitHub', ca: 'GitHub' }, href: 'https://github.com/Softcatala/mantinc-catalan-drift' }],
  },
  {
    name: { en: 'avaluacio-catala-local and banc-oralitat', ca: 'avaluacio-catala-local i banc-oralitat' },
    authors: { en: 'les antípodes', ca: 'les antípodes' },
    description: {
      en: 'Local orchestrator for CLAM (clam_run.py), anchor calibration, and original benchmark for Catalan orality and colloquial register (La Felícia).',
      ca: 'Orquestrador local per a CLAM (clam_run.py), calibratge d’àncores i benchmark original d’oralitat i registre col·loquial en català (La Felícia).',
    },
    links: [{ label: { en: 'GitHub lesantipodes/avaluacio-catala-local', ca: 'GitHub lesantipodes/avaluacio-catala-local' }, href: 'https://github.com/lesantipodes/avaluacio-catala-local' }],
  },
  {
    name: { en: 'eval250 and Catalan linguistic & cultural probes', ca: 'eval250 i probes lingüístics i culturals en català' },
    authors: {
      en: 'Xavier Vinaixa Roselló (@xaviviro, Sorensen AI Barcelona) and Maria Sevilla Paris (UB)',
      ca: 'Xavier Vinaixa Roselló (@xaviviro, Sorensen AI Barcelona) i Maria Sevilla Paris (UB)',
    },
    description: {
      en: 'Manually curated syntactic analysis evaluation set (eval250, 250 sentences) and open probe suites (coca-is-not-cocaine, la-morfologia-no-surt-de-franc, llm-political-alignment-ca-es).',
      ca: 'Conjunt d’avaluació manual d’anàlisi sintàctica (eval250, 250 oracions) i bateries de prova obertes (coca-is-not-cocaine, la-morfologia-no-surt-de-franc, llm-political-alignment-ca-es).',
    },
    links: [
      { label: { en: 'eval250 (Hugging Face)', ca: 'eval250 (Hugging Face)' }, href: 'https://huggingface.co/datasets/xaviviro/sintaxi-catala-eval250' },
      { label: { en: 'destillacio-sintaxi-catala', ca: 'destillacio-sintaxi-catala' }, href: 'https://github.com/xaviviro/destillacio-sintaxi-catala' },
      { label: { en: 'coca-is-not-cocaine', ca: 'coca-is-not-cocaine' }, href: 'https://github.com/xaviviro/coca-is-not-cocaine' },
    ],
  },
  {
    name: { en: 'CatalanBench and Projecte AINA tasks', ca: 'CatalanBench i tasques del Projecte AINA' },
    authors: { en: 'Projecte AINA · Barcelona Supercomputing Center (BSC-LT)', ca: 'Projecte AINA · Barcelona Supercomputing Center (BSC-LT)' },
    description: {
      en: 'Public Catalan benchmark suite: STS-ca, VilaQuAD, CaSum, IFEval_ca, COPA-ca, xstorycloze_ca, and arc_ca.',
      ca: 'Bateria pública de benchmarks en català: STS-ca, VilaQuAD, CaSum, IFEval_ca, COPA-ca, xstorycloze_ca i arc_ca.',
    },
    links: [{ label: { en: 'projecte-aina on Hugging Face', ca: 'projecte-aina a Hugging Face' }, href: 'https://huggingface.co/projecte-aina' }],
  },
  {
    name: { en: 'CatCoLA (validation split)', ca: 'CatCoLA (split de validació)' },
    authors: { en: 'Núria Bel (nbel)', ca: 'Núria Bel (nbel)' },
    description: {
      en: 'Catalan linguistic acceptability and grammaticality corpus.',
      ca: 'Corpus d’acceptabilitat lingüística i gramaticalitat en català.',
    },
    links: [{ label: { en: 'Hugging Face', ca: 'Hugging Face' }, href: 'https://huggingface.co/datasets/nbel/CatCoLA' }],
  },
  {
    name: { en: 'lm-evaluation-harness', ca: 'lm-evaluation-harness' },
    authors: { en: 'EleutherAI', ca: 'EleutherAI' },
    description: {
      en: 'Standard evaluation runner for CatalanBench and multiple-choice / generative tasks.',
      ca: 'Motor d’execució estàndard per a CatalanBench i tasques d’opció múltiple / generatives.',
    },
    links: [{ label: { en: 'GitHub', ca: 'GitHub' }, href: 'https://github.com/EleutherAI/lm-evaluation-harness' }],
  },
];

export const datasets: SourceItem[] = [
  {
    name: { en: 'softcatala/optimot-linguistic-data', ca: 'softcatala/optimot-linguistic-data' },
    authors: { en: 'Softcatalà (from Optimot data)', ca: 'Softcatalà (sobre dades de l’Optimot)' },
    description: {
      en: 'Normative linguistic notes and Q&A entries for the Catalan proofreading, lexicon, and usage SFT block (3,464 examples in sft_v3).',
      ca: 'Fitxes i consultes lingüístiques normatives per al bloc SFT de correcció, lèxic i dubtes del català (3.464 exemples a sft_v3).',
    },
    links: [{ label: { en: 'Hugging Face', ca: 'Hugging Face' }, href: 'https://huggingface.co/datasets/softcatala/optimot-linguistic-data' }],
  },
  {
    name: {
      en: 'softcatala/open-source-english-catalan-corpus and Europarl-catalan',
      ca: 'softcatala/open-source-english-catalan-corpus i Europarl-catalan',
    },
    authors: { en: 'Softcatalà', ca: 'Softcatalà' },
    description: {
      en: 'Parallel English↔Catalan and parliamentary corpora for translation training and bilingual alignment.',
      ca: 'Corpus paral·lels anglès↔català i parlamentaris per a entrenament de traducció i alineament bilingüe.',
    },
    links: [
      { label: { en: 'English-Catalan', ca: 'English-Catalan' }, href: 'https://huggingface.co/datasets/softcatala/open-source-english-catalan-corpus' },
      { label: { en: 'Europarl-catalan', ca: 'Europarl-catalan' }, href: 'https://huggingface.co/datasets/softcatala/Europarl-catalan' },
    ],
  },
  {
    name: {
      en: 'Softcatalà: dictionary, synonyms, text corpus, Web Texts, and Tilde-MODEL',
      ca: 'Softcatalà: diccionari, sinònims, corpus textual, Web Texts i Tilde-MODEL',
    },
    authors: { en: 'Softcatalà', ca: 'Softcatalà' },
    license: { en: 'CC BY / public domain', ca: 'CC BY / domini públic' },
    description: {
      en: 'Morphological dictionary (1.18M forms), synonym dictionary (sinonims-cat), public text corpus with proverbs, Softcatalà Web Texts, and parallel Tilde-MODEL-Catalan.',
      ca: 'Diccionari morfològic (1,18M formes), diccionari de sinònims (sinonims-cat), corpus textual públic amb refranys, textos web de Softcatalà i corpus paral·lel Tilde-MODEL-Catalan.',
    },
    links: [
      { label: { en: 'sinonims-cat', ca: 'sinonims-cat' }, href: 'https://github.com/Softcatala/sinonims-cat' },
      { label: { en: 'catalan-dictionary', ca: 'catalan-dictionary' }, href: 'https://huggingface.co/datasets/softcatala/catalan-dictionary' },
      { label: { en: 'ca_text_corpus', ca: 'ca_text_corpus' }, href: 'https://huggingface.co/datasets/softcatala/ca_text_corpus' },
      { label: { en: 'Softcatala-Web-Texts', ca: 'Softcatala-Web-Texts' }, href: 'https://huggingface.co/datasets/softcatala/Softcatala-Web-Texts-Dataset' },
      { label: { en: 'Tilde-MODEL-Catalan', ca: 'Tilde-MODEL-Catalan' }, href: 'https://huggingface.co/datasets/softcatala/Tilde-MODEL-Catalan' },
    ],
  },
  {
    name: {
      en: 'projecte-aina/InstruCAT, MentorCA, oasst1_ca, and AINA corpora',
      ca: 'projecte-aina/InstruCAT, MentorCA, oasst1_ca i corpus AINA',
    },
    authors: { en: 'Projecte AINA / BSC-LT', ca: 'Projecte AINA / BSC-LT' },
    description: {
      en: 'Conversational and reasoning corpora used for general replay and instruction tuning (MentorCA 3,179, oasst1_ca 3,028, InstruCAT 1,500), along with reference text corpora.',
      ca: 'Corpus conversacionals i de raonament usats al replay general i instrucció (MentorCA 3.179, oasst1_ca 3.028, InstruCAT 1.500), juntament amb corpus textuals de referència.',
    },
    links: [
      { label: { en: 'MentorCA', ca: 'MentorCA' }, href: 'https://huggingface.co/datasets/projecte-aina/MentorCA' },
      { label: { en: 'oasst1_ca', ca: 'oasst1_ca' }, href: 'https://huggingface.co/datasets/projecte-aina/oasst1_ca' },
      { label: { en: 'InstruCAT', ca: 'InstruCAT' }, href: 'https://huggingface.co/datasets/projecte-aina/InstruCAT' },
      { label: { en: 'catalan_textual_corpus', ca: 'catalan_textual_corpus' }, href: 'https://huggingface.co/datasets/projecte-aina/catalan_textual_corpus' },
    ],
  },
  {
    name: {
      en: 'BSC-LT ALIA-2606 (SFT, Function Calling & DPO), Legal, and Aranese',
      ca: 'BSC-LT ALIA-2606 (SFT, Function Calling i DPO), Legal i Aranès',
    },
    authors: { en: 'Barcelona Supercomputing Center (BSC-LT)', ca: 'Barcelona Supercomputing Center (BSC-LT)' },
    description: {
      en: 'Official ALIA-2606-SFT dataset (10,000 rich examples selected and decontaminated for general replay in sft_v3), legal CA↔ES corpus, and Catalan↔Aranese.',
      ca: 'Conjunt oficial ALIA-2606-SFT (10.000 exemples rics seleccionats i descontaminats per a replay general a sft_v3), corpus jurídic CA↔ES i català↔aranès.',
    },
    links: [
      { label: { en: 'ALIA-2606-SFT', ca: 'ALIA-2606-SFT' }, href: 'https://huggingface.co/datasets/BSC-LT/ALIA-2606-SFT' },
      { label: { en: 'Catalan↔Aranese', ca: 'Català↔Aranès' }, href: 'https://huggingface.co/datasets/BSC-LT/Catalan-Aranese_Parallel_Corpus' },
      { label: { en: 'Legal CA↔ES', ca: 'Legal CA↔ES' }, href: 'https://huggingface.co/datasets/BSC-LT/Legal_Catalan_Spanish_Parallel_Corpus' },
    ],
  },
  {
    name: {
      en: 'GPLSI (University of Alicante) and L’Enciclopèdia in Valencian',
      ca: 'GPLSI (Universitat d’Alacant) i L’Enciclopèdia en valencià',
    },
    authors: { en: 'GPLSI · University of Alicante · L’Enciclopèdia', ca: 'GPLSI · Universitat d’Alacant · L’Enciclopèdia' },
    description: {
      en: 'Valencian resources: GVA grammar (alia_gva_grammar, 1,008), conversation (oasst2_va, 1,280), Valencian/Spanish parallel (1,500), TerretaQA, and L’Enciclopèdia.',
      ca: 'Recursos en valencià: gramàtica GVA (alia_gva_grammar, 1.008), conversa (oasst2_va, 1.280), paral·lel valencià/castellà (1.500), TerretaQA i L’Enciclopèdia.',
    },
    links: [
      { label: { en: 'alia_gva_grammar', ca: 'alia_gva_grammar' }, href: 'https://huggingface.co/datasets/gplsi/alia_gva_grammar' },
      { label: { en: 'oasst2_va', ca: 'oasst2_va' }, href: 'https://huggingface.co/datasets/gplsi/oasst2_va' },
      { label: { en: 'TerretaQA', ca: 'TerretaQA' }, href: 'https://huggingface.co/datasets/gplsi/TerretaQA' },
      { label: { en: 'L’Enciclopèdia VA', ca: 'L’Enciclopèdia VA' }, href: 'https://huggingface.co/datasets/lenciclopedia/lenciclopedia-valencian-wikipedia' },
    ],
  },
  {
    name: {
      en: 'Old Catalan, heritage, popular culture, and folklore (HisCat, Wikisource, PleIAs, Patufet)',
      ca: 'Català antic, patrimoni, cultura popular i folclore (HisCat, Wikisource, PleIAs, Patufet)',
    },
    authors: {
      en: 'Marieke Meelen & Afra Pujol i Campeny (HisCat/CICA) · Wikisource · PleIAs · baiges',
      ca: 'Marieke Meelen & Afra Pujol i Campeny (HisCat/CICA) · Wikisource · PleIAs · baiges',
    },
    license: { en: 'CC BY-SA 4.0 / Public domain', ca: 'CC BY-SA 4.0 / Domini públic' },
    description: {
      en: 'Annotated medieval texts (HisCat/CICA), full Catalan Wikisource dump (Tirant lo Blanc, Ramon Llull, Bernat Metge, folktales, and traditional songs), and public-domain books (Catalan-PD) forming the 37,631 curated extractive records.',
      ca: 'Textos medievals anotats (HisCat/CICA), dump complet de Wikisource en català (Tirant lo Blanc, Ramon Llull, Bernat Metge, rondalles i cançoner) i llibres en domini públic (Catalan-PD), base dels 37.631 registres extractius curats.',
    },
    links: [
      { label: { en: 'HisCat (GitHub)', ca: 'HisCat (GitHub)' }, href: 'https://github.com/mariekemeelen/catalancorpora' },
      { label: { en: 'Wikisource CA', ca: 'Wikisource CA' }, href: 'https://ca.wikisource.org/' },
      { label: { en: 'PleIAs/Catalan-PD', ca: 'PleIAs/Catalan-PD' }, href: 'https://huggingface.co/datasets/PleIAs/Catalan-PD' },
      { label: { en: 'patufet-human-interactions', ca: 'patufet-human-interactions' }, href: 'https://huggingface.co/datasets/baiges/patufet-human-interactions' },
    ],
  },
  {
    name: {
      en: 'xaviviro/sintaxi-catala-destillada-20k-reforc2, verdaguer-poesia, and maragall-poesia',
      ca: 'xaviviro/sintaxi-catala-destillada-20k-reforc2, verdaguer-poesia i maragall-poesia',
    },
    authors: { en: 'Xavier Vinaixa Roselló (@xaviviro)', ca: 'Xavier Vinaixa Roselló (@xaviviro)' },
    license: { en: 'CC BY 4.0', ca: 'CC BY 4.0' },
    description: {
      en: 'Distilled Catalan syntax dataset (2,500 examples selected for sft_v3, strictly separated from eval250) and classical poetry corpora.',
      ca: 'Dataset de sintaxi catalana destil·lada (2.500 exemples seleccionats a sft_v3, estrictament separat d’eval250) i corpus poètic clàssic.',
    },
    links: [
      { label: { en: 'sintaxi-20k-reforc2', ca: 'sintaxi-20k-reforc2' }, href: 'https://huggingface.co/datasets/xaviviro/sintaxi-catala-destillada-20k-reforc2' },
      { label: { en: 'verdaguer-poesia', ca: 'verdaguer-poesia' }, href: 'https://huggingface.co/datasets/xaviviro/verdaguer-poesia' },
      { label: { en: 'maragall-poesia', ca: 'maragall-poesia' }, href: 'https://huggingface.co/datasets/xaviviro/maragall-poesia' },
    ],
  },
  {
    name: { en: 'nbel/CatCoLA (train split only)', ca: 'nbel/CatCoLA (només split train)' },
    authors: { en: 'Núria Bel (nbel)', ca: 'Núria Bel (nbel)' },
    description: {
      en: '1,200 balanced examples (600 acceptable / 600 unacceptable) of grammatical acceptability from the train split, strictly separated from validation and test splits.',
      ca: '1.200 exemples equilibrats (600 acceptables / 600 inacceptables) d’acceptabilitat gramatical del split train, separats dels splits de validació i test.',
    },
    links: [{ label: { en: 'Hugging Face', ca: 'Hugging Face' }, href: 'https://huggingface.co/datasets/nbel/CatCoLA' }],
  },
  {
    name: { en: 'Catalan Wikipedia and DOGC', ca: 'Viquipèdia en català i DOGC' },
    authors: { en: 'Wikipedia Community (Wikimedia) · Generalitat de Catalunya', ca: 'Comunitat Viquipèdia (Wikimedia) · Generalitat de Catalunya' },
    license: { en: 'CC BY-SA 4.0', ca: 'CC BY-SA 4.0' },
    description: {
      en: '23,230 curated Catalan Wikipedia articles on culture, traditions, and territory for the extractive corpus.',
      ca: '23.230 articles curats de la Viquipèdia en català sobre cultura, tradicions i territori per al corpus extractiu.',
    },
    links: [
      { label: { en: 'Wikipedia (CA)', ca: 'Viquipèdia' }, href: 'https://ca.wikipedia.org/' },
      { label: { en: 'DOGC', ca: 'DOGC' }, href: 'https://dogc.gencat.cat/' },
    ],
  },
];

export const methodology: SourceItem[] = [
  {
    name: {
      en: 'Surgical SFT with general replay and length filtering',
      ca: 'SFT quirúrgic amb replay i filtratge de longitud',
    },
    authors: { en: 'Project Julivert', ca: 'Projecte Julivert' },
    description: {
      en: 'Reduced 127,211 noisy candidates down to 35,676 rich examples (p50 = 122 tokens, 53.84% general replay, assistant-only loss) to prevent lexical forgetting.',
      ca: 'Reducció de 127.211 exemples sorollosos a 35.676 exemples rics (p50 = 122 tokens, 53,84% replay general, pèrdua només sobre els tokens d’assistent) per evitar l’oblit lèxic.',
    },
    links: [],
  },
  {
    name: {
      en: 'Merge and Conquer (language adaptation via CPT + weight merging)',
      ca: 'Merge and Conquer (adaptació lingüística amb CPT + merge)',
    },
    authors: { en: 'HiTZ / UPV-EHU', ca: 'HiTZ / UPV-EHU' },
    description: {
      en: 'Language adaptation methodology combining lightweight continued pretraining with weight merging to preserve reasoning capabilities.',
      ca: 'Metodologia d’adaptació de models a una llengua combinant preentrenament continuat lleuger amb fusió de pesos per retenir raonament.',
    },
    links: [
      { label: { en: 'arXiv:2603.28263', ca: 'arXiv:2603.28263' }, href: 'https://arxiv.org/abs/2603.28263' },
      { label: { en: 'HiTZ on Hugging Face', ca: 'HiTZ a Hugging Face' }, href: 'https://huggingface.co/HiTZ' },
    ],
  },
  {
    name: {
      en: 'A thousand well-chosen examples (baseline evaluation + targeted reinforcement)',
      ca: 'Mil exemples ben triats (avaluació prèvia + reforç dirigit)',
    },
    authors: {
      en: 'Xavier Vinaixa Roselló (@xaviviro) and Maria Sevilla Paris (UB)',
      ca: 'Xavier Vinaixa Roselló (@xaviviro) i Maria Sevilla Paris (UB)',
    },
    description: {
      en: 'Prior manual diagnostics and focused micro-SFT on real errors, alongside the MCP connector for metrics, rhymes, and semantic fields.',
      ca: 'Metodologia de diagnòstic manual previ i micro-SFT focalitzat sobre errors reals, juntament amb el connector MCP de mètrica, rimes i camps semàntics.',
    },
    links: [
      { label: { en: 'Substack article', ca: 'Article a Substack' }, href: 'https://xaviviro.substack.com/p/per-guanyar-sobirania-primer-cal' },
      { label: { en: 'DOI 10.13140/RG.2.2.21560.51204', ca: 'DOI 10.13140/RG.2.2.21560.51204' }, href: 'https://doi.org/10.13140/RG.2.2.21560.51204' },
      { label: { en: 'MCP Connector', ca: 'Connector MCP' }, href: 'https://semantic.xaviviro.com/connector' },
    ],
  },
  {
    name: {
      en: 'Strict 13-gram and exact-match decontamination',
      ca: 'Descontaminació estricta per 13-grames i coincidència exacta',
    },
    authors: { en: 'Methodology adapted from Nous Research', ca: 'Metodologia adaptada de Nous Research' },
    description: {
      en: 'Index across 23 evaluation splits (32,728 records, 152,007 segments, 3,519,740 unique 13-grams) removing 1,512 contaminated examples before training sft_v3.',
      ca: 'Índex sobre 23 splits d’avaluació (32.728 registres, 152.007 segments, 3.519.740 13-grames únics) amb 1.512 exemples contaminats eliminats abans d’entrenar sft_v3.',
    },
    links: [{ label: { en: 'Nous Research', ca: 'Nous Research' }, href: 'https://huggingface.co/NousResearch' }],
  },
];

export const tooling: SourceItem[] = [
  {
    name: { en: 'PyTorch FSDP, PEFT, TRL, and Modal', ca: 'PyTorch FSDP, PEFT, TRL i Modal' },
    authors: { en: 'PyTorch · Hugging Face PEFT/TRL · Modal', ca: 'PyTorch · Hugging Face PEFT/TRL · Modal' },
    description: {
      en: 'LoRA training (r=32, alpha=64, lr=5e-6) with gradient checkpointing and CPU pre-packing.',
      ca: 'Entrenament LoRA (r=32, alpha=64, lr=5e-6) amb gradient checkpointing i pre-empaquetat CPU.',
    },
    links: [
      { label: { en: 'PEFT', ca: 'PEFT' }, href: 'https://github.com/huggingface/peft' },
      { label: { en: 'TRL', ca: 'TRL' }, href: 'https://github.com/huggingface/trl' },
    ],
  },
  {
    name: { en: 'LanguageTool 6.8 + Softcatalà Catalan rules', ca: 'LanguageTool 6.8 + regles catalanes de Softcatalà' },
    authors: { en: 'LanguageTool · Softcatalà', ca: 'LanguageTool · Softcatalà' },
    description: {
      en: 'Automated spelling, grammar, and barbarism checking over grounded synthesis batches.',
      ca: 'Verificació automàtica ortogràfica, gramatical i de barbarismes sobre lots de síntesi grounded.',
    },
    links: [{ label: { en: 'Softcatalà Corrector', ca: 'Softcatalà Corrector' }, href: 'https://www.softcatala.org/corrector/' }],
  },
  {
    name: { en: 'vLLM (FP8 on-the-fly + MTP + Engram disk_offload)', ca: 'vLLM (FP8 on-the-fly + MTP + Engram disk_offload)' },
    authors: { en: 'vLLM Project', ca: 'vLLM Project' },
    description: {
      en: 'Inference engine on Blackwell GPUs (DGX Spark GB10) with dynamic FP8 quantization and MTP speculative decoding.',
      ca: 'Motor d’inferència en GPU Blackwell (DGX Spark GB10) amb quantització FP8 dinàmica i decodificació especulativa MTP.',
    },
    links: [{ label: { en: 'GitHub vllm-project/vllm', ca: 'GitHub vllm-project/vllm' }, href: 'https://github.com/vllm-project/vllm' }],
  },
  {
    name: { en: 'Com ho diria and Murmur (orality and code-switching)', ca: 'Com ho diria i Murmur (oralitat i code-switching)' },
    authors: {
      en: 'Catalan community · Quico Domingo (@quicodomingo)',
      ca: 'Comunitat catalana · Quico Domingo (@quicodomingo)',
    },
    description: {
      en: 'Open references for colloquial Catalan register and local Catalan↔Spanish bilingual transcription used in probe design and transcript cleanup.',
      ca: 'Referents oberts de registre col·loquial català i transcripció local bilingüe català↔castellà per al disseny de proves i neteja de transcripcions.',
    },
    links: [
      { label: { en: 'GitHub quicodomingo/murmur', ca: 'GitHub quicodomingo/murmur' }, href: 'https://github.com/quicodomingo/murmur' },
      { label: { en: 'Murmur Web', ca: 'Web Murmur' }, href: 'https://murmur.quicodomingo.com/' },
    ],
  },
  {
    name: { en: 'Unsloth and the DGX Spark community', ca: 'Unsloth i comunitat DGX Spark' },
    authors: {
      en: 'Unsloth AI (@UnslothAI, @danielhanchen) · @MiaAI_lab · @ashxhart · @NFT_Chen · @migtissera · @javierbits',
      ca: 'Unsloth AI (@UnslothAI, @danielhanchen) · @MiaAI_lab · @ashxhart · @NFT_Chen · @migtissera · @javierbits',
    },
    description: {
      en: 'QLoRA/LoRA recipes and shared benchmarks on DGX Spark (Blackwell) hardware.',
      ca: 'Receptes QLoRA/LoRA i proves compartides sobre arquitectura DGX Spark (Blackwell).',
    },
    links: [{ label: { en: 'GitHub unslothai/unsloth', ca: 'GitHub unslothai/unsloth' }, href: 'https://github.com/unslothai/unsloth' }],
  },
];

export const sourceSections: SourceSection[] = [
  { id: 'models-base', title: { en: '1. Base models & architectures', ca: '1. Models base i arquitectures' }, items: baseModels },
  { id: 'benchmarks', title: { en: '2. Catalan evaluation & benchmarks', ca: '2. Avaluació i benchmarks en català' }, items: benchmarks },
  { id: 'datasets', title: { en: '3. Training corpora & datasets', ca: '3. Corpus i datasets d’entrenament' }, items: datasets },
  { id: 'metodologia', title: { en: '4. Methodology & decontamination', ca: '4. Metodologia i descontaminació' }, items: methodology },
  { id: 'eines', title: { en: '5. Tooling, inference & community', ca: '5. Eines, inferència i comunitat' }, items: tooling },
];
