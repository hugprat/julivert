export interface SourceLink {
  label: string;
  href: string;
}

export interface SourceItem {
  name: string;
  authors: string;
  license?: string;
  description: string;
  links: SourceLink[];
}

export interface SourceSection {
  id: string;
  title: string;
  items: SourceItem[];
}

export const baseModels: SourceItem[] = [
  {
    name: 'Qwen/Qwen4-35B-A3B',
    authors: 'Qwen Team (Alibaba)',
    license: 'Apache 2.0',
    description:
      'Arquitectura base Mixture-of-Experts multimodal híbrida (~3,8B actius / 35B MoE + 20,5B PLE, 1M context) sobre la qual s’entrena julivert-35b-a3b.',
    links: [{ label: 'Hugging Face', href: 'https://huggingface.co/Qwen/Qwen4-35B-A3B' }],
  },
  {
    name: 'NousResearch/Arete-27B i arete-data-pairs',
    authors: 'Nous Research',
    license: 'Apache 2.0',
    description:
      'Referència d’alineament i metodologia de descontaminació estricta; bloc de parells generals per a replay i preservació de capacitats en SFT.',
    links: [
      { label: 'Arete-27B', href: 'https://huggingface.co/NousResearch/Arete-27B' },
      { label: 'arete-data-pairs', href: 'https://huggingface.co/datasets/NousResearch/arete-data-pairs' },
    ],
  },
  {
    name: 'Qwen3.8-27B i Qwen3.6-35B-A3B',
    authors: 'Qwen Team (Alibaba)',
    license: 'Apache 2.0',
    description:
      'Models base de referència i generació local de dades sintètiques amb pesos oberts (Qwen3.8-Flash-Next).',
    links: [{ label: 'Qwen a Hugging Face', href: 'https://huggingface.co/Qwen' }],
  },
  {
    name: 'thinkingmachines/Inkling-2-Mini',
    authors: 'Thinking Machines Lab',
    license: 'Apache 2.0',
    description:
      'Model MoE experimental de tipus looped transformer (3,4B actius / 26B totals) avaluat com a referència comparativa.',
    links: [{ label: 'Hugging Face', href: 'https://huggingface.co/thinkingmachines/Inkling-2-Mini' }],
  },
];

export const benchmarks: SourceItem[] = [
  {
    name: 'CLAM (ai-eval-catalan) i ArenaCat',
    authors: 'Softcatalà i Jordi Mas i Hernàndez (@jordimash)',
    description:
      'Harness obert d’avaluació en català (STS-ca, CatCoLA, CLUB, CaSum, Traducció FLORES+, IFEval-ca, Mantinc), taula pública i arena d’avaluació humana.',
    links: [
      { label: 'GitHub Softcatala/ai-eval-catalan', href: 'https://github.com/Softcatala/ai-eval-catalan' },
      { label: 'ArenaCat', href: 'https://arena.softcatala.org/' },
    ],
  },
  {
    name: 'Mantinc (Softcatala/mantinc-catalan-drift)',
    authors: 'Softcatalà i Jordi Mas i Hernàndez (@jordimash)',
    description:
      'Benchmark de manteniment de la llengua catalana en converses multi-torn i cross-lingües (detecció de canvi de llengua / drift).',
    links: [{ label: 'GitHub', href: 'https://github.com/Softcatala/mantinc-catalan-drift' }],
  },
  {
    name: 'avaluacio-catala-local i banc-oralitat',
    authors: 'les antípodes',
    description:
      'Orquestrador local per a CLAM (clam_run.py), calibratge d’àncores i benchmark original d’oralitat i registre col·loquial en català (La Felícia).',
    links: [{ label: 'GitHub lesantipodes/avaluacio-catala-local', href: 'https://github.com/lesantipodes/avaluacio-catala-local' }],
  },
  {
    name: 'eval250 i probes lingüístics i culturals en català',
    authors: 'Xavier Vinaixa Roselló (@xaviviro, Sorensen AI Barcelona) i Maria Sevilla Paris (UB)',
    description:
      'Conjunt d’avaluació manual d’anàlisi sintàctica (eval250, 250 oracions) i bateries de prova obertes (coca-is-not-cocaine, la-morfologia-no-surt-de-franc, llm-political-alignment-ca-es).',
    links: [
      { label: 'eval250 (Hugging Face)', href: 'https://huggingface.co/datasets/xaviviro/sintaxi-catala-eval250' },
      { label: 'destillacio-sintaxi-catala', href: 'https://github.com/xaviviro/destillacio-sintaxi-catala' },
      { label: 'coca-is-not-cocaine', href: 'https://github.com/xaviviro/coca-is-not-cocaine' },
    ],
  },
  {
    name: 'CatalanBench i tasques del Projecte AINA',
    authors: 'Projecte AINA · Barcelona Supercomputing Center (BSC-LT)',
    description:
      'Bateria pública de benchmarks en català: STS-ca, VilaQuAD, CaSum, IFEval_ca, COPA-ca, xstorycloze_ca i arc_ca.',
    links: [{ label: 'projecte-aina a Hugging Face', href: 'https://huggingface.co/projecte-aina' }],
  },
  {
    name: 'CatCoLA (split de validació)',
    authors: 'Núria Bel (nbel)',
    description: 'Corpus d’acceptabilitat lingüística i gramaticalitat en català.',
    links: [{ label: 'Hugging Face', href: 'https://huggingface.co/datasets/nbel/CatCoLA' }],
  },
  {
    name: 'lm-evaluation-harness',
    authors: 'EleutherAI',
    description: 'Motor d’execució estàndard per a CatalanBench i tasques d’opció múltiple / generatives.',
    links: [{ label: 'GitHub', href: 'https://github.com/EleutherAI/lm-evaluation-harness' }],
  },
];

export const datasets: SourceItem[] = [
  {
    name: 'softcatala/optimot-linguistic-data',
    authors: 'Softcatalà (sobre dades de l’Optimot)',
    description: 'Fitxes i consultes lingüístiques normatives per al bloc SFT de correcció, lèxic i dubtes del català (3.464 exemples a sft_v3).',
    links: [{ label: 'Hugging Face', href: 'https://huggingface.co/datasets/softcatala/optimot-linguistic-data' }],
  },
  {
    name: 'softcatala/open-source-english-catalan-corpus i Europarl-catalan',
    authors: 'Softcatalà',
    description: 'Corpus paral·lels anglès↔català i parlamentaris per a entrenament de traducció i alineament bilingüe.',
    links: [
      { label: 'English-Catalan', href: 'https://huggingface.co/datasets/softcatala/open-source-english-catalan-corpus' },
      { label: 'Europarl-catalan', href: 'https://huggingface.co/datasets/softcatala/Europarl-catalan' },
    ],
  },
  {
    name: 'Softcatalà: diccionari, sinònims, corpus textual, Web Texts i Tilde-MODEL',
    authors: 'Softcatalà',
    license: 'CC BY / domini públic',
    description:
      'Diccionari morfològic (1,18M formes), diccionari de sinònims (sinonims-cat), corpus textual públic amb refranys, textos web de Softcatalà i corpus paral·lel Tilde-MODEL-Catalan.',
    links: [
      { label: 'sinonims-cat', href: 'https://github.com/Softcatala/sinonims-cat' },
      { label: 'catalan-dictionary', href: 'https://huggingface.co/datasets/softcatala/catalan-dictionary' },
      { label: 'ca_text_corpus', href: 'https://huggingface.co/datasets/softcatala/ca_text_corpus' },
      { label: 'Softcatala-Web-Texts', href: 'https://huggingface.co/datasets/softcatala/Softcatala-Web-Texts-Dataset' },
      { label: 'Tilde-MODEL-Catalan', href: 'https://huggingface.co/datasets/softcatala/Tilde-MODEL-Catalan' },
    ],
  },
  {
    name: 'projecte-aina/InstruCAT, MentorCA, oasst1_ca i corpus AINA',
    authors: 'Projecte AINA / BSC-LT',
    description:
      'Corpus conversacionals i de raonament usats al replay general i instrucció (MentorCA 3.179, oasst1_ca 3.028, InstruCAT 1.500), juntament amb corpus textuals de referència.',
    links: [
      { label: 'MentorCA', href: 'https://huggingface.co/datasets/projecte-aina/MentorCA' },
      { label: 'oasst1_ca', href: 'https://huggingface.co/datasets/projecte-aina/oasst1_ca' },
      { label: 'InstruCAT', href: 'https://huggingface.co/datasets/projecte-aina/InstruCAT' },
      { label: 'catalan_textual_corpus', href: 'https://huggingface.co/datasets/projecte-aina/catalan_textual_corpus' },
    ],
  },
  {
    name: 'BSC-LT ALIA-2606 (SFT, Function Calling i DPO), Legal i Aranès',
    authors: 'Barcelona Supercomputing Center (BSC-LT)',
    description:
      'Conjunt oficial ALIA-2606-SFT (10.000 exemples rics seleccionats i descontaminats per a replay general a sft_v3), corpus jurídic CA↔ES i català↔aranès.',
    links: [
      { label: 'ALIA-2606-SFT', href: 'https://huggingface.co/datasets/BSC-LT/ALIA-2606-SFT' },
      { label: 'Català↔Aranès', href: 'https://huggingface.co/datasets/BSC-LT/Catalan-Aranese_Parallel_Corpus' },
      { label: 'Legal CA↔ES', href: 'https://huggingface.co/datasets/BSC-LT/Legal_Catalan_Spanish_Parallel_Corpus' },
    ],
  },
  {
    name: 'GPLSI (Universitat d’Alacant) i L’Enciclopèdia en valencià',
    authors: 'GPLSI · Universitat d’Alacant · L’Enciclopèdia',
    description:
      'Recursos en valencià: gramàtica GVA (alia_gva_grammar, 1.008), conversa (oasst2_va, 1.280), paral·lel valencià/castellà (1.500), TerretaQA i L’Enciclopèdia.',
    links: [
      { label: 'alia_gva_grammar', href: 'https://huggingface.co/datasets/gplsi/alia_gva_grammar' },
      { label: 'oasst2_va', href: 'https://huggingface.co/datasets/gplsi/oasst2_va' },
      { label: 'TerretaQA', href: 'https://huggingface.co/datasets/gplsi/TerretaQA' },
      { label: 'L’Enciclopèdia VA', href: 'https://huggingface.co/datasets/lenciclopedia/lenciclopedia-valencian-wikipedia' },
    ],
  },
  {
    name: 'Català antic, patrimoni, cultura popular i folclore (HisCat, Wikisource, PleIAs, Patufet)',
    authors: 'Marieke Meelen & Afra Pujol i Campeny (HisCat/CICA) · Wikisource · PleIAs · baiges',
    license: 'CC BY-SA 4.0 / Domini públic',
    description:
      'Textos medievals anotats (HisCat/CICA), dump complet de Wikisource en català (Tirant lo Blanc, Ramon Llull, Bernat Metge, rondalles i cançoner) i llibres en domini públic (Catalan-PD), base dels 37.631 registres extractius curats.',
    links: [
      { label: 'HisCat (GitHub)', href: 'https://github.com/mariekemeelen/catalancorpora' },
      { label: 'Wikisource CA', href: 'https://ca.wikisource.org/' },
      { label: 'PleIAs/Catalan-PD', href: 'https://huggingface.co/datasets/PleIAs/Catalan-PD' },
      { label: 'patufet-human-interactions', href: 'https://huggingface.co/datasets/baiges/patufet-human-interactions' },
    ],
  },
  {
    name: 'xaviviro/sintaxi-catala-destillada-20k-reforc2, verdaguer-poesia i maragall-poesia',
    authors: 'Xavier Vinaixa Roselló (@xaviviro)',
    license: 'CC BY 4.0',
    description: 'Dataset de sintaxi catalana destil·lada (2.500 exemples seleccionats a sft_v3, estrictament separat d’eval250) i corpus poètic clàssic.',
    links: [
      { label: 'sintaxi-20k-reforc2', href: 'https://huggingface.co/datasets/xaviviro/sintaxi-catala-destillada-20k-reforc2' },
      { label: 'verdaguer-poesia', href: 'https://huggingface.co/datasets/xaviviro/verdaguer-poesia' },
      { label: 'maragall-poesia', href: 'https://huggingface.co/datasets/xaviviro/maragall-poesia' },
    ],
  },
  {
    name: 'nbel/CatCoLA (només split train)',
    authors: 'Núria Bel (nbel)',
    description: '1.200 exemples equilibrats (600 acceptables / 600 inacceptables) d’acceptabilitat gramatical del split train, separats dels splits de validació i test.',
    links: [{ label: 'Hugging Face', href: 'https://huggingface.co/datasets/nbel/CatCoLA' }],
  },
  {
    name: 'Viquipèdia en català i DOGC',
    authors: 'Comunitat Viquipèdia (Wikimedia) · Generalitat de Catalunya',
    license: 'CC BY-SA 4.0',
    description: '23.230 articles curats de la Viquipèdia en català sobre cultura, tradicions i territori per al corpus extractiu.',
    links: [
      { label: 'Viquipèdia', href: 'https://ca.wikipedia.org/' },
      { label: 'DOGC', href: 'https://dogc.gencat.cat/' },
    ],
  },
];

export const methodology: SourceItem[] = [
  {
    name: 'SFT quirúrgic amb replay i filtratge de longitud',
    authors: 'Projecte Julivert',
    description:
      'Reducció de 127.211 exemples sorollosos a 35.676 exemples rics (p50 = 122 tokens, 53,84% replay general, pèrdua només sobre els tokens d’assistent) per evitar l’oblit lèxic.',
    links: [],
  },
  {
    name: 'Merge and Conquer (adaptació lingüística amb CPT + merge)',
    authors: 'HiTZ / UPV-EHU',
    description:
      'Metodologia d’adaptació de models a una llengua combinant preentrenament continuat lleuger amb fusió de pesos per retenir raonament.',
    links: [
      { label: 'arXiv:2603.28263', href: 'https://arxiv.org/abs/2603.28263' },
      { label: 'HiTZ a Hugging Face', href: 'https://huggingface.co/HiTZ' },
    ],
  },
  {
    name: 'Mil exemples ben triats (avaluació prèvia + reforç dirigit)',
    authors: 'Xavier Vinaixa Roselló (@xaviviro) i Maria Sevilla Paris (UB)',
    description:
      'Metodologia de diagnòstic manual previ i micro-SFT focalitzat sobre errors reals, juntament amb el connector MCP de mètrica, rimes i camps semàntics.',
    links: [
      { label: 'Article a Substack', href: 'https://xaviviro.substack.com/p/per-guanyar-sobirania-primer-cal' },
      { label: 'DOI 10.13140/RG.2.2.21560.51204', href: 'https://doi.org/10.13140/RG.2.2.21560.51204' },
      { label: 'Connector MCP', href: 'https://semantic.xaviviro.com/connector' },
    ],
  },
  {
    name: 'Descontaminació estricta per 13-grames i coincidència exacta',
    authors: 'Metodologia adaptada de Nous Research',
    description:
      'Índex sobre 23 splits d’avaluació (32.728 registres, 152.007 segments, 3.519.740 13-grames únics) amb 1.512 exemples contaminats eliminats abans d’entrenar sft_v3.',
    links: [{ label: 'Nous Research', href: 'https://huggingface.co/NousResearch' }],
  },
];

export const tooling: SourceItem[] = [
  {
    name: 'PyTorch FSDP, PEFT, TRL i Modal',
    authors: 'PyTorch · Hugging Face PEFT/TRL · Modal',
    description: 'Entrenament LoRA (r=32, alpha=64, lr=5e-6) amb gradient checkpointing i pre-empaquetat CPU.',
    links: [
      { label: 'PEFT', href: 'https://github.com/huggingface/peft' },
      { label: 'TRL', href: 'https://github.com/huggingface/trl' },
    ],
  },
  {
    name: 'LanguageTool 6.8 + regles catalanes de Softcatalà',
    authors: 'LanguageTool · Softcatalà',
    description: 'Verificació automàtica ortogràfica, gramatical i de barbarismes sobre lots de síntesi grounded.',
    links: [{ label: 'Softcatalà Corrector', href: 'https://www.softcatala.org/corrector/' }],
  },
  {
    name: 'vLLM (FP8 on-the-fly + MTP + Engram disk_offload)',
    authors: 'vLLM Project',
    description: 'Motor d’inferència en GPU Blackwell (DGX Spark GB10) amb quantització FP8 dinàmica i decodificació especulativa MTP.',
    links: [{ label: 'GitHub vllm-project/vllm', href: 'https://github.com/vllm-project/vllm' }],
  },
  {
    name: 'Com ho diria i Murmur (oralitat i code-switching)',
    authors: 'Comunitat catalana · Quico Domingo (@quicodomingo)',
    description:
      'Referents oberts de registre col·loquial català i transcripció local bilingüe català↔castellà per al disseny de proves i neteja de transcripcions.',
    links: [
      { label: 'GitHub quicodomingo/murmur', href: 'https://github.com/quicodomingo/murmur' },
      { label: 'Web Murmur', href: 'https://murmur.quicodomingo.com/' },
    ],
  },
  {
    name: 'Unsloth i comunitat DGX Spark',
    authors: 'Unsloth AI (@UnslothAI, @danielhanchen) · @MiaAI_lab · @ashxhart · @NFT_Chen · @migtissera · @javierbits',
    description: 'Receptes QLoRA/LoRA i proves compartides sobre arquitectura DGX Spark (Blackwell).',
    links: [{ label: 'GitHub unslothai/unsloth', href: 'https://github.com/unslothai/unsloth' }],
  },
];

export const sourceSections: SourceSection[] = [
  { id: 'models-base', title: '1. Models base i arquitectures', items: baseModels },
  { id: 'benchmarks', title: '2. Avaluació i benchmarks en català', items: benchmarks },
  { id: 'datasets', title: '3. Corpus i datasets d’entrenament', items: datasets },
  { id: 'metodologia', title: '4. Metodologia i descontaminació', items: methodology },
  { id: 'eines', title: '5. Eines, inferència i comunitat', items: tooling },
];
